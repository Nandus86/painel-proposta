"""Rotas de faturamento e assinatura recorrente (Stripe)."""
import logging
import uuid
from typing import Literal, Optional

from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.core.dependencies import get_current_user, require_admin
from app.database import get_db
from app.models.empresa import Empresa
from app.models.plano import Plano
from app.models.usuario import UserRole, Usuario
from app.services.notificacoes import notificar
from app.services.stripe_billing import (
    _ts_to_dt,
    ativar_assinatura_empresa,
    cancelar_assinatura_empresa,
    create_checkout_session,
    create_customer,
    create_portal_session,
    get_stripe_credentials,
    retrieve_checkout_session,
    verify_webhook_signature,
)

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/billing", tags=["Billing"])


class CheckoutRequest(BaseModel):
    slug: str
    ciclo: Literal["mensal", "anual"] = "mensal"


class ConfirmCheckoutRequest(BaseModel):
    session_id: str


def _serialize_status(empresa: Empresa, creds: dict) -> dict:
    return {
        "stripe_enabled": creds["enabled"],
        "publishable_key": creds["publishable_key"],
        "plano": empresa.plano,
        "plano_solicitado": empresa.plano_solicitado,
        "plano_ciclo": empresa.plano_ciclo,
        "status_pagamento": empresa.status_pagamento,
        "stripe_subscription_status": empresa.stripe_subscription_status,
        "plano_renovacao_em": empresa.plano_renovacao_em.isoformat() if empresa.plano_renovacao_em else None,
        "has_portal": bool(empresa.stripe_customer_id and creds["enabled"]),
    }


@router.get("/status")
async def billing_status(
    current_user: Usuario = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    empresa = await db.get(Empresa, current_user.empresa_id)
    if not empresa:
        raise HTTPException(status_code=404, detail="Empresa não encontrada")
    creds = await get_stripe_credentials(db)
    return _serialize_status(empresa, creds)


@router.post("/checkout")
async def iniciar_checkout(
    data: CheckoutRequest,
    current_user: Usuario = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    creds = await get_stripe_credentials(db)
    if not creds["enabled"]:
        raise HTTPException(
            status_code=503,
            detail="O pagamento online (Stripe) ainda não foi configurado pelo administrador.",
        )

    plano = await db.get(Plano, data.slug)
    if not plano or not plano.ativo:
        raise HTTPException(status_code=404, detail="Plano não encontrado ou inativo.")

    if not plano.preco_mensal or float(plano.preco_mensal) <= 0:
        raise HTTPException(status_code=400, detail="Este plano é gratuito e não requer checkout.")

    empresa = await db.get(Empresa, current_user.empresa_id)
    if not empresa:
        raise HTTPException(status_code=404, detail="Empresa não encontrada.")

    try:
        if not empresa.stripe_customer_id:
            customer_id = await create_customer(
                creds["secret_key"],
                empresa,
                empresa.email or current_user.email,
            )
            empresa.stripe_customer_id = customer_id
            await db.commit()
            await db.refresh(empresa)

        base_url = settings.FRONTEND_URL.rstrip("/")
        success_url = f"{base_url}/?checkout=sucesso&session_id={{CHECKOUT_SESSION_ID}}"
        cancel_url = f"{base_url}/?checkout=cancelado"

        session = await create_checkout_session(
            secret_key=creds["secret_key"],
            customer_id=empresa.stripe_customer_id,
            empresa=empresa,
            plano=plano,
            ciclo=data.ciclo,
            success_url=success_url,
            cancel_url=cancel_url,
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except RuntimeError as e:
        raise HTTPException(status_code=502, detail=str(e))

    return {
        "checkout_url": session["url"],
        "session_id": session["id"],
    }


@router.post("/confirm")
async def confirmar_checkout(
    data: ConfirmCheckoutRequest,
    current_user: Usuario = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    creds = await get_stripe_credentials(db)
    if not creds["enabled"]:
        raise HTTPException(status_code=503, detail="Stripe não está configurado.")

    empresa = await db.get(Empresa, current_user.empresa_id)
    if not empresa:
        raise HTTPException(status_code=404, detail="Empresa não encontrada.")

    try:
        session = await retrieve_checkout_session(creds["secret_key"], data.session_id)
    except RuntimeError as e:
        raise HTTPException(status_code=502, detail=str(e))

    if session.get("client_reference_id") != str(empresa.id):
        raise HTTPException(status_code=403, detail="Sessão de pagamento não pertence a esta empresa.")

    payment_status = session.get("payment_status")
    if payment_status not in ("paid", "no_payment_required"):
        raise HTTPException(
            status_code=400,
            detail="Pagamento ainda não foi confirmado pelo Stripe.",
        )

    metadata = session.get("metadata") or {}
    plano_slug = metadata.get("plano_slug")
    if not plano_slug:
        raise HTTPException(status_code=400, detail="Sessão de pagamento sem identificação do plano.")

    ciclo = metadata.get("ciclo")
    sub = session.get("subscription")
    sub_id = sub.get("id") if isinstance(sub, dict) else sub
    sub_status = sub.get("status", "active") if isinstance(sub, dict) else "active"
    period_end = sub.get("current_period_end") if isinstance(sub, dict) else None

    await ativar_assinatura_empresa(
        db=db,
        empresa=empresa,
        plano_slug=plano_slug,
        ciclo=ciclo,
        customer_id=session.get("customer") or empresa.stripe_customer_id,
        subscription_id=sub_id,
        status_sub=sub_status,
        period_end_ts=period_end,
        actor_id=current_user.id,
    )
    await db.commit()
    await db.refresh(empresa)

    return _serialize_status(empresa, creds)


@router.post("/portal")
async def abrir_portal(
    current_user: Usuario = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    creds = await get_stripe_credentials(db)
    if not creds["enabled"]:
        raise HTTPException(status_code=503, detail="Stripe não está configurado.")

    empresa = await db.get(Empresa, current_user.empresa_id)
    if not empresa or not empresa.stripe_customer_id:
        raise HTTPException(
            status_code=400,
            detail="Nenhuma assinatura Stripe vinculada a esta empresa ainda.",
        )

    return_url = settings.FRONTEND_URL.rstrip("/")
    try:
        portal = await create_portal_session(creds["secret_key"], empresa.stripe_customer_id, return_url)
    except RuntimeError as e:
        raise HTTPException(status_code=502, detail=str(e))

    return {"portal_url": portal["url"]}


async def _find_empresa(
    db: AsyncSession,
    empresa_id: Optional[str] = None,
    customer_id: Optional[str] = None,
    subscription_id: Optional[str] = None,
) -> Optional[Empresa]:
    if empresa_id:
        try:
            emp = await db.get(Empresa, uuid.UUID(empresa_id))
            if emp:
                return emp
        except ValueError:
            pass
    if subscription_id:
        res = await db.execute(select(Empresa).where(Empresa.stripe_subscription_id == subscription_id))
        emp = res.scalar_one_or_none()
        if emp:
            return emp
    if customer_id:
        res = await db.execute(select(Empresa).where(Empresa.stripe_customer_id == customer_id))
        emp = res.scalar_one_or_none()
        if emp:
            return emp
    return None


@router.post("/webhook")
async def stripe_webhook(
    request: Request,
    db: AsyncSession = Depends(get_db),
):
    creds = await get_stripe_credentials(db)
    webhook_secret = creds.get("webhook_secret")
    if not webhook_secret:
        raise HTTPException(status_code=400, detail="Webhook Secret do Stripe não configurado.")

    payload = await request.body()
    sig_header = request.headers.get("stripe-signature", "")
    if not verify_webhook_signature(payload, sig_header, webhook_secret):
        raise HTTPException(status_code=400, detail="Assinatura do webhook inválida.")

    event = await request.json()
    event_type = event.get("type", "")
    obj = (event.get("data") or {}).get("object") or {}
    metadata = obj.get("metadata") or {}

    if event_type == "checkout.session.completed":
        empresa = await _find_empresa(
            db,
            empresa_id=obj.get("client_reference_id") or metadata.get("empresa_id"),
            customer_id=obj.get("customer"),
        )
        plano_slug = metadata.get("plano_slug")
        if empresa and plano_slug:
            await ativar_assinatura_empresa(
                db=db,
                empresa=empresa,
                plano_slug=plano_slug,
                ciclo=metadata.get("ciclo"),
                customer_id=obj.get("customer"),
                subscription_id=obj.get("subscription"),
                status_sub="active",
            )
            await db.commit()

    elif event_type == "customer.subscription.updated":
        empresa = await _find_empresa(
            db,
            empresa_id=metadata.get("empresa_id"),
            customer_id=obj.get("customer"),
            subscription_id=obj.get("id"),
        )
        if empresa:
            sub_status = obj.get("status")
            empresa.stripe_subscription_status = sub_status
            empresa.stripe_subscription_id = obj.get("id") or empresa.stripe_subscription_id
            if obj.get("current_period_end"):
                empresa.plano_renovacao_em = _ts_to_dt(obj.get("current_period_end"))
            if sub_status in ("past_due", "unpaid"):
                empresa.status_pagamento = "atrasado"
            elif sub_status in ("active", "trialing"):
                empresa.status_pagamento = "em_dia"
                plano_slug = metadata.get("plano_slug")
                if plano_slug and plano_slug != empresa.plano:
                    plano = await db.get(Plano, plano_slug)
                    if plano:
                        empresa.plano = plano.slug
                        empresa.ai_credits_limit = plano.ai_credits_limit
            await db.commit()

    elif event_type == "customer.subscription.deleted":
        empresa = await _find_empresa(
            db,
            empresa_id=metadata.get("empresa_id"),
            customer_id=obj.get("customer"),
            subscription_id=obj.get("id"),
        )
        if empresa:
            await cancelar_assinatura_empresa(db, empresa)
            await db.commit()

    elif event_type == "invoice.paid":
        empresa = await _find_empresa(
            db,
            customer_id=obj.get("customer"),
            subscription_id=obj.get("subscription"),
        )
        if empresa:
            empresa.status_pagamento = "em_dia"
            if obj.get("period_end"):
                empresa.plano_renovacao_em = _ts_to_dt(obj.get("period_end"))
            await db.commit()

    elif event_type == "invoice.payment_failed":
        empresa = await _find_empresa(
            db,
            customer_id=obj.get("customer"),
            subscription_id=obj.get("subscription"),
        )
        if empresa:
            empresa.status_pagamento = "atrasado"
            empresa.stripe_subscription_status = "past_due"
            res_admins = await db.execute(
                select(Usuario).where(
                    Usuario.empresa_id == empresa.id,
                    Usuario.role == UserRole.ADMIN,
                    Usuario.ativo == True,
                )
            )
            for admin in res_admins.scalars().all():
                await notificar(
                    db=db,
                    empresa_id=empresa.id,
                    usuario_id=admin.id,
                    tipo="pagamento_atrasado",
                    titulo="Falha no pagamento da assinatura",
                    mensagem="Não foi possível renovar seu plano no cartão cadastrado. Atualize seus dados no portal de faturamento.",
                    link="/empresa",
                )
            await db.commit()

    return {"received": True, "type": event_type}
