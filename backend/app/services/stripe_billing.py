"""Serviço de cobrança recorrente via Stripe (Checkout, Portal e Webhooks).

Usa apenas httpx + hmac/hashlib (sem dependências extras).
As chaves do Stripe do SaaS são lidas de `SistemaConfig` (criptografadas)
com fallback para variáveis de ambiente `STRIPE_*`.
"""
import hashlib
import hmac
import logging
import time
from datetime import datetime, timezone
from typing import Optional

import httpx
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.core.security import decrypt_data
from app.models.empresa import Empresa
from app.models.log_admin import LogAdmin
from app.models.plano import Plano
from app.models.sistema_config import SistemaConfig

logger = logging.getLogger(__name__)

STRIPE_API_BASE = "https://api.stripe.com/v1"


def _safe_decrypt(value: Optional[str]) -> Optional[str]:
    if not value:
        return None
    try:
        return decrypt_data(value)
    except Exception:
        return None


async def get_stripe_credentials(db: AsyncSession) -> dict:
    """Retorna as credenciais Stripe globais do SaaS."""
    config = await db.get(SistemaConfig, 1)
    secret_key = (
        (_safe_decrypt(config.stripe_secret_key) if config and config.stripe_secret_key else None)
        or settings.STRIPE_SECRET_KEY
        or None
    )
    publishable_key = (
        (config.stripe_publishable_key if config and config.stripe_publishable_key else None)
        or settings.STRIPE_PUBLISHABLE_KEY
        or None
    )
    webhook_secret = (
        (_safe_decrypt(config.stripe_webhook_secret) if config and config.stripe_webhook_secret else None)
        or settings.STRIPE_WEBHOOK_SECRET
        or None
    )
    return {
        "secret_key": secret_key.strip() if secret_key else None,
        "publishable_key": publishable_key.strip() if publishable_key else None,
        "webhook_secret": webhook_secret.strip() if webhook_secret else None,
        "enabled": bool(secret_key and secret_key.strip()),
    }


def verify_webhook_signature(
    payload: bytes,
    sig_header: str,
    secret: str,
    tolerance: int = 300,
) -> bool:
    """Valida o cabeçalho `Stripe-Signature` usando HMAC-SHA256 e proteção contra replay."""
    if not sig_header or not secret:
        return False

    timestamp: Optional[str] = None
    signatures: list[str] = []
    for part in sig_header.split(","):
        if "=" not in part:
            continue
        k, v = part.split("=", 1)
        k, v = k.strip(), v.strip()
        if k == "t":
            timestamp = v
        elif k == "v1":
            signatures.append(v)

    if not timestamp or not signatures:
        return False

    try:
        ts_int = int(timestamp)
    except ValueError:
        return False

    if tolerance > 0 and abs(time.time() - ts_int) > tolerance:
        return False

    signed_payload = f"{timestamp}.".encode("utf-8") + payload
    expected = hmac.new(secret.encode("utf-8"), signed_payload, hashlib.sha256).hexdigest()
    return any(hmac.compare_digest(expected, sig) for sig in signatures)


async def _stripe_request(method: str, path: str, secret_key: str, data: Optional[dict] = None, params: Optional[dict] = None) -> dict:
    headers = {"Authorization": f"Bearer {secret_key}"}
    async with httpx.AsyncClient(timeout=20.0) as client:
        resp = await client.request(
            method,
            f"{STRIPE_API_BASE}{path}",
            headers=headers,
            data=data,
            params=params,
        )
    if resp.status_code >= 400:
        try:
            err_msg = resp.json().get("error", {}).get("message") or resp.text
        except Exception:
            err_msg = resp.text
        logger.warning("Erro na API Stripe (%s %s): %s - %s", method, path, resp.status_code, err_msg)
        raise RuntimeError(f"Stripe: {err_msg}")
    return resp.json()


async def create_customer(secret_key: str, empresa: Empresa, email: str) -> str:
    payload = {
        "email": email,
        "name": empresa.nome_fantasia or empresa.razao_social,
        "metadata[empresa_id]": str(empresa.id),
    }
    res = await _stripe_request("POST", "/customers", secret_key, data=payload)
    return res["id"]


async def create_checkout_session(
    secret_key: str,
    customer_id: str,
    empresa: Empresa,
    plano: Plano,
    ciclo: str,
    success_url: str,
    cancel_url: str,
) -> dict:
    ciclo_norm = "anual" if ciclo == "anual" else "mensal"
    interval = "year" if ciclo_norm == "anual" else "month"

    data: dict[str, str] = {
        "mode": "subscription",
        "customer": customer_id,
        "client_reference_id": str(empresa.id),
        "success_url": success_url,
        "cancel_url": cancel_url,
        "allow_promotion_codes": "true",
        "line_items[0][quantity]": "1",
        "metadata[empresa_id]": str(empresa.id),
        "metadata[plano_slug]": plano.slug,
        "metadata[ciclo]": ciclo_norm,
        "subscription_data[metadata][empresa_id]": str(empresa.id),
        "subscription_data[metadata][plano_slug]": plano.slug,
        "subscription_data[metadata][ciclo]": ciclo_norm,
    }

    price_id = plano.stripe_price_id_anual if ciclo_norm == "anual" else plano.stripe_price_id_mensal
    if price_id:
        data["line_items[0][price]"] = price_id
    else:
        preco = plano.preco_anual if ciclo_norm == "anual" else plano.preco_mensal
        if not preco or float(preco) <= 0:
            if ciclo_norm == "anual" and plano.preco_mensal and float(plano.preco_mensal) > 0:
                preco = float(plano.preco_mensal) * 12
            else:
                raise ValueError("Este plano não possui preço configurado para cobrança.")
        unit_amount = int(round(float(preco) * 100))
        currency = (plano.moeda or "BRL").lower()
        nome_ciclo = "Anual" if ciclo_norm == "anual" else "Mensal"
        data["line_items[0][price_data][currency]"] = currency
        data["line_items[0][price_data][unit_amount]"] = str(unit_amount)
        data["line_items[0][price_data][recurring][interval]"] = interval
        data["line_items[0][price_data][product_data][name]"] = f"{settings.APP_NAME} — Plano {plano.nome} ({nome_ciclo})"

    return await _stripe_request("POST", "/checkout/sessions", secret_key, data=data)


async def retrieve_checkout_session(secret_key: str, session_id: str) -> dict:
    return await _stripe_request(
        "GET",
        f"/checkout/sessions/{session_id}",
        secret_key,
        params={"expand[]": "subscription"},
    )


async def create_portal_session(secret_key: str, customer_id: str, return_url: str) -> dict:
    return await _stripe_request(
        "POST",
        "/billing_portal/sessions",
        secret_key,
        data={"customer": customer_id, "return_url": return_url},
    )


def _ts_to_dt(ts: Optional[int | float]) -> Optional[datetime]:
    if not ts:
        return None
    return datetime.fromtimestamp(float(ts), tz=timezone.utc)


async def ativar_assinatura_empresa(
    db: AsyncSession,
    empresa: Empresa,
    plano_slug: str,
    ciclo: Optional[str] = None,
    customer_id: Optional[str] = None,
    subscription_id: Optional[str] = None,
    status_sub: Optional[str] = "active",
    period_end_ts: Optional[int | float] = None,
    actor_id=None,
) -> Empresa:
    plano = await db.get(Plano, plano_slug)
    plano_anterior = empresa.plano

    if plano:
        empresa.plano = plano.slug
        empresa.ai_credits_limit = plano.ai_credits_limit
    else:
        empresa.plano = plano_slug

    if ciclo in ("mensal", "anual"):
        empresa.plano_ciclo = ciclo
    if customer_id:
        empresa.stripe_customer_id = customer_id
    if subscription_id:
        empresa.stripe_subscription_id = subscription_id
    if status_sub:
        empresa.stripe_subscription_status = status_sub
    if period_end_ts:
        empresa.plano_renovacao_em = _ts_to_dt(period_end_ts)

    empresa.plano_solicitado = None
    empresa.status_pagamento = "em_dia"

    if actor_id:
        db.add(LogAdmin(
            empresa_id=empresa.id,
            superadmin_id=actor_id,
            acao="assinatura_stripe_ativada",
            detalhes={
                "plano_anterior": plano_anterior,
                "plano_novo": empresa.plano,
                "ciclo": empresa.plano_ciclo,
                "subscription_id": empresa.stripe_subscription_id,
                "status": empresa.stripe_subscription_status,
            },
        ))

    await db.flush()
    return empresa


async def cancelar_assinatura_empresa(db: AsyncSession, empresa: Empresa) -> Empresa:
    gratuito = await db.get(Plano, "gratuito")
    empresa.plano = "gratuito"
    empresa.ai_credits_limit = gratuito.ai_credits_limit if gratuito else 20
    empresa.stripe_subscription_id = None
    empresa.stripe_subscription_status = "canceled"
    empresa.plano_ciclo = None
    empresa.plano_renovacao_em = None
    empresa.status_pagamento = "em_dia"
    empresa.plano_solicitado = None
    await db.flush()
    return empresa
