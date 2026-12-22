from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from sqlalchemy.orm import selectinload
from app.database import get_db
from app.models.usuario import Usuario
from app.models.empresa import Empresa
from app.models.plano import Plano
from app.models.log_admin import LogAdmin
from app.schemas.plano import PlanoResponse, PlanoCreate, PlanoUpdate, SolicitacaoPlano
from app.core.dependencies import get_current_user, require_admin, require_superuser
from app.services.stripe_billing import get_stripe_credentials

router = APIRouter(prefix="/api/planos", tags=["Planos"])


@router.get("", response_model=list[PlanoResponse])
async def listar_planos(
    current_user: Usuario = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Plano).where(Plano.ativo == True).order_by(Plano.ordem)
    )
    return result.scalars().all()


@router.get("/admin/todos", response_model=list[PlanoResponse])
async def listar_todos_planos(
    current_user: Usuario = Depends(require_superuser),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(Plano).order_by(Plano.ordem))
    return result.scalars().all()


@router.post("/admin", response_model=PlanoResponse, status_code=status.HTTP_201_CREATED)
async def criar_plano(
    data: PlanoCreate,
    current_user: Usuario = Depends(require_superuser),
    db: AsyncSession = Depends(get_db),
):
    existing = await db.get(Plano, data.slug)
    if existing:
        raise HTTPException(status_code=400, detail="Slug já existe")
    plano = Plano(**data.model_dump())
    db.add(plano)
    await db.commit()
    await db.refresh(plano)
    return plano


@router.put("/admin/{slug}", response_model=PlanoResponse)
async def atualizar_plano(
    slug: str,
    data: PlanoUpdate,
    current_user: Usuario = Depends(require_superuser),
    db: AsyncSession = Depends(get_db),
):
    plano = await db.get(Plano, slug)
    if not plano:
        raise HTTPException(status_code=404, detail="Plano não encontrado")
    update_data = data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(plano, field, value)
    await db.commit()
    await db.refresh(plano)
    return plano


@router.delete("/admin/{slug}", status_code=status.HTTP_204_NO_CONTENT)
async def excluir_plano(
    slug: str,
    current_user: Usuario = Depends(require_superuser),
    db: AsyncSession = Depends(get_db),
):
    plano = await db.get(Plano, slug)
    if not plano:
        raise HTTPException(status_code=404, detail="Plano não encontrado")
    await db.delete(plano)
    await db.commit()


@router.post("/me/solicitar")
@router.post("/me/alterar")
async def solicitar_ou_alterar_plano(
    data: SolicitacaoPlano,
    current_user: Usuario = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    """
    Gerencia troca de plano da empresa.
    - Planos pagos NUNCA são ativados gratuitamente aqui:
      * Se o Stripe estiver configurado, orienta usar POST /api/billing/checkout.
      * Caso contrário, registra uma solicitação pendente para aprovação no SuperAdmin.
    - Plano gratuito só pode ser aplicado diretamente se não houver assinatura Stripe ativa.
    """
    plano = await db.get(Plano, data.slug)
    if not plano or not plano.ativo:
        raise HTTPException(status_code=404, detail="Plano não encontrado ou inativo")

    result = await db.execute(
        select(Empresa).where(Empresa.id == current_user.empresa_id)
    )
    empresa = result.scalar_one_or_none()
    if not empresa:
        raise HTTPException(status_code=404, detail="Empresa não encontrada")

    plano_anterior = empresa.plano
    if plano.slug == plano_anterior:
        return {
            "mode": "atual",
            "message": f"Sua empresa já está no plano {plano.nome}",
            "plano": plano.slug,
            "detalhes": {
                "slug": plano.slug,
                "nome": plano.nome,
                "max_usuarios": plano.max_usuarios,
                "max_propostas_mes": plano.max_propostas_mes,
                "ai_credits_limit": plano.ai_credits_limit,
                "permite_dominio_proprio": plano.permite_dominio_proprio,
            }
        }

    creds = await get_stripe_credentials(db)
    is_paid = bool(plano.preco_mensal and float(plano.preco_mensal) > 0)

    if is_paid:
        if creds["enabled"]:
            raise HTTPException(
                status_code=400,
                detail="Planos pagos devem ser contratados pelo checkout Stripe.",
            )

        empresa.plano_solicitado = plano.slug
        empresa.status_pagamento = "pendente"
        db.add(LogAdmin(
            empresa_id=empresa.id,
            superadmin_id=current_user.id,
            acao="solicitacao_plano",
            detalhes={
                "plano_anterior": plano_anterior,
                "plano_solicitado": plano.slug,
                "status": "pendente",
            },
        ))
        await db.commit()
        await db.refresh(empresa)

        return {
            "mode": "solicitacao",
            "message": f"Solicitação para o plano {plano.nome} enviada! Nossa equipe entrará em contato para ativar.",
            "plano": empresa.plano,
            "plano_solicitado": plano.slug,
        }

    # Downgrade para plano gratuito: se há assinatura Stripe ativa, deve cancelar pelo portal
    if empresa.stripe_subscription_id and empresa.stripe_subscription_status in ("active", "trialing", "past_due"):
        raise HTTPException(
            status_code=400,
            detail="Para cancelar ou mudar para o plano Gratuito, gerencie sua assinatura pelo portal de faturamento.",
        )

    empresa.plano = plano.slug
    empresa.plano_solicitado = None
    empresa.plano_ciclo = None
    empresa.status_pagamento = "em_dia"
    empresa.ai_credits_limit = plano.ai_credits_limit

    db.add(LogAdmin(
        empresa_id=empresa.id,
        superadmin_id=current_user.id,
        acao="alteracao_plano",
        detalhes={
            "plano_anterior": plano_anterior,
            "plano_novo": plano.slug,
            "status": "em_dia",
        },
    ))
    await db.commit()
    await db.refresh(empresa)

    return {
        "mode": "alterado",
        "message": f"Plano alterado com sucesso para {plano.nome}!",
        "plano": plano.slug,
        "detalhes": {
            "slug": plano.slug,
            "nome": plano.nome,
            "max_usuarios": plano.max_usuarios,
            "max_propostas_mes": plano.max_propostas_mes,
            "ai_credits_limit": plano.ai_credits_limit,
            "permite_dominio_proprio": plano.permite_dominio_proprio,
        }
    }


@router.get("/me/atual")
async def plano_atual(
    current_user: Usuario = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Empresa).where(Empresa.id == current_user.empresa_id)
    )
    empresa = result.scalar_one_or_none()
    if not empresa:
        raise HTTPException(status_code=404, detail="Empresa não encontrada")

    plano = await db.get(Plano, empresa.plano)
    creds = await get_stripe_credentials(db)
    plano_data = None
    if plano:
        plano_data = {
            "slug": plano.slug,
            "nome": plano.nome,
            "descricao": plano.descricao,
            "preco_mensal": float(plano.preco_mensal) if plano.preco_mensal else None,
            "preco_anual": float(plano.preco_anual) if plano.preco_anual else None,
            "max_usuarios": plano.max_usuarios,
            "max_propostas_mes": plano.max_propostas_mes,
            "ai_credits_limit": plano.ai_credits_limit,
            "permite_dominio_proprio": plano.permite_dominio_proprio,
            "destaque": plano.destaque,
        }

    return {
        "plano": empresa.plano,
        "plano_solicitado": empresa.plano_solicitado,
        "plano_ciclo": empresa.plano_ciclo,
        "status_pagamento": empresa.status_pagamento,
        "stripe_subscription_status": empresa.stripe_subscription_status,
        "plano_renovacao_em": empresa.plano_renovacao_em.isoformat() if empresa.plano_renovacao_em else None,
        "stripe_enabled": creds["enabled"],
        "has_portal": bool(empresa.stripe_customer_id and creds["enabled"]),
        "detalhes": plano_data,
    }
