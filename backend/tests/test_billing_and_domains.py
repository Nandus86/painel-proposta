import hashlib
import hmac
import json
import time
import uuid
from unittest.mock import AsyncMock, patch

import pytest

from app.config import settings
from app.core.security import encrypt_data
from app.models.empresa import Empresa
from app.models.plano import Plano
from app.models.sistema_config import SistemaConfig
from app.services.links import build_public_url
from app.services.stripe_billing import verify_webhook_signature


def _sign_stripe_payload(payload: bytes, secret: str, ts: int | None = None) -> str:
    timestamp = ts if ts is not None else int(time.time())
    signed = f"{timestamp}.".encode("utf-8") + payload
    sig = hmac.new(secret.encode("utf-8"), signed, hashlib.sha256).hexdigest()
    return f"t={timestamp},v1={sig}"


async def _ensure_paid_plano(db_session, slug="pro", preco_mensal=69.0, permite_dominio=True):
    plano = await db_session.get(Plano, slug)
    if not plano:
        plano = Plano(
            slug=slug,
            nome=slug.capitalize(),
            preco_mensal=preco_mensal,
            preco_anual=preco_mensal * 11,
            moeda="BRL",
            max_usuarios=5,
            max_propostas_mes=50,
            ai_credits_limit=100,
            permite_dominio_proprio=permite_dominio,
            ativo=True,
        )
        db_session.add(plano)
    else:
        plano.preco_mensal = preco_mensal
        plano.preco_anual = preco_mensal * 11
        plano.permite_dominio_proprio = permite_dominio
        plano.ativo = True
    await db_session.commit()
    return plano


async def test_webhook_signature_validation():
    payload = b'{"type":"invoice.paid"}'
    secret = "whsec_test_123"
    valid_sig = _sign_stripe_payload(payload, secret)
    assert verify_webhook_signature(payload, valid_sig, secret) is True
    assert verify_webhook_signature(payload, "t=123,v1=deadbeef", secret) is False
    expired_sig = _sign_stripe_payload(payload, secret, ts=int(time.time()) - 999)
    assert verify_webhook_signature(payload, expired_sig, secret) is False


async def test_plano_pago_nao_ativa_de_graca_sem_stripe(conta, db_session):
    await _ensure_paid_plano(db_session, slug="pro", preco_mensal=69.0)

    sc = await db_session.get(SistemaConfig, 1)
    old_sk = sc.stripe_secret_key if sc else None
    if sc:
        sc.stripe_secret_key = None
        await db_session.commit()

    try:
        r = await conta.post("/api/planos/me/alterar", json={"slug": "pro"})
        assert r.status_code == 200, r.text
        body = r.json()
        assert body["mode"] == "solicitacao"
        assert body["plano"] == "gratuito"
        assert body["plano_solicitado"] == "pro"

        me = await conta.get("/api/empresas/me")
        assert me.json()["plano"] == "gratuito"
        assert me.json()["plano_solicitado"] == "pro"
        assert me.json()["status_pagamento"] == "pendente"
    finally:
        if sc:
            sc.stripe_secret_key = old_sk
            await db_session.commit()


async def test_stripe_checkout_confirm_portal_e_webhook(client, conta, db_session):
    await _ensure_paid_plano(db_session, slug="pro", preco_mensal=69.0)

    sc = await db_session.get(SistemaConfig, 1)
    if not sc:
        sc = SistemaConfig(id=1)
        db_session.add(sc)
    old_sk = sc.stripe_secret_key
    old_wh = sc.stripe_webhook_secret
    old_pk = sc.stripe_publishable_key
    sc.stripe_secret_key = encrypt_data("sk_test_fake")
    sc.stripe_webhook_secret = encrypt_data("whsec_test_secret")
    sc.stripe_publishable_key = "pk_test_fake"
    await db_session.commit()

    try:
        # Com Stripe ativo, /alterar recusa upgrade gratuito
        r_block = await conta.post("/api/planos/me/alterar", json={"slug": "pro"})
        assert r_block.status_code == 400

        # Checkout cria customer + session
        emp_id = (await conta.get("/api/empresas/me")).json()["id"]
        with patch("app.routers.billing.create_customer", new_callable=AsyncMock, return_value="cus_test123"), \
             patch("app.routers.billing.create_checkout_session", new_callable=AsyncMock, return_value={"id": "cs_test123", "url": "https://checkout.stripe.com/c/pay/cs_test123"}):
            r_ck = await conta.post("/api/billing/checkout", json={"slug": "pro", "ciclo": "anual"})
        assert r_ck.status_code == 200, r_ck.text
        assert r_ck.json()["session_id"] == "cs_test123"
        assert r_ck.json()["checkout_url"].startswith("https://checkout.stripe.com/")

        # Confirmar checkout ativa o plano
        fake_session = {
            "id": "cs_test123",
            "client_reference_id": emp_id,
            "payment_status": "paid",
            "customer": "cus_test123",
            "metadata": {"empresa_id": emp_id, "plano_slug": "pro", "ciclo": "anual"},
            "subscription": {"id": "sub_test123", "status": "active", "current_period_end": 1893456000},
        }
        with patch("app.routers.billing.retrieve_checkout_session", new_callable=AsyncMock, return_value=fake_session):
            r_conf = await conta.post("/api/billing/confirm", json={"session_id": "cs_test123"})
        assert r_conf.status_code == 200, r_conf.text
        assert r_conf.json()["plano"] == "pro"
        assert r_conf.json()["plano_ciclo"] == "anual"
        assert r_conf.json()["has_portal"] is True

        # Portal do cliente
        with patch("app.routers.billing.create_portal_session", new_callable=AsyncMock, return_value={"url": "https://billing.stripe.com/p/session/123"}):
            r_portal = await conta.post("/api/billing/portal")
        assert r_portal.status_code == 200
        assert "billing.stripe.com" in r_portal.json()["portal_url"]

        # Webhook com assinatura inválida é rejeitado
        bad_payload = json.dumps({"type": "invoice.payment_failed", "data": {"object": {"customer": "cus_test123"}}}).encode()
        r_bad = await client.post("/api/billing/webhook", content=bad_payload, headers={"stripe-signature": "t=1,v1=bad"})
        assert r_bad.status_code == 400

        # Webhook invoice.payment_failed marca status atrasado
        fail_payload = json.dumps({
            "type": "invoice.payment_failed",
            "data": {"object": {"customer": "cus_test123", "subscription": "sub_test123"}},
        }).encode()
        r_fail = await client.post(
            "/api/billing/webhook",
            content=fail_payload,
            headers={"stripe-signature": _sign_stripe_payload(fail_payload, "whsec_test_secret")},
        )
        assert r_fail.status_code == 200
        assert (await conta.get("/api/empresas/me")).json()["status_pagamento"] == "atrasado"

        # Webhook customer.subscription.deleted reverte para gratuito
        del_payload = json.dumps({
            "type": "customer.subscription.deleted",
            "data": {"object": {"id": "sub_test123", "customer": "cus_test123", "metadata": {"empresa_id": emp_id}}},
        }).encode()
        r_del = await client.post(
            "/api/billing/webhook",
            content=del_payload,
            headers={"stripe-signature": _sign_stripe_payload(del_payload, "whsec_test_secret")},
        )
        assert r_del.status_code == 200
        emp_after = (await conta.get("/api/empresas/me")).json()
        assert emp_after["plano"] == "gratuito"
        assert emp_after["stripe_subscription_status"] == "canceled"
    finally:
        sc.stripe_secret_key = old_sk
        sc.stripe_webhook_secret = old_wh
        sc.stripe_publishable_key = old_pk
        await db_session.commit()


async def test_dns_verification_e_tenant_branding(client, conta, db_session, monkeypatch):
    await _ensure_paid_plano(db_session, slug="pro", preco_mensal=69.0, permite_dominio=True)

    emp_json = (await conta.get("/api/empresas/me")).json()
    emp = await db_session.get(Empresa, uuid.UUID(emp_json["id"]))
    emp.plano = "pro"
    await db_session.commit()

    sub = f"acme-{uuid.uuid4().hex[:6]}"
    dom = f"propostas-{uuid.uuid4().hex[:6]}.exemplo.com.br"
    r_dom = await conta.put("/api/empresas/me/dominio", json={
        "subdominio": sub,
        "dominio_personalizado": dom,
    })
    assert r_dom.status_code == 200, r_dom.text
    assert r_dom.json()["dominio_verificado"] is False

    # Antes de verificar, link público usa subdomínio (quando flag ligada)
    monkeypatch.setattr(settings, "BASE_DOMAIN", "dekto.test")
    monkeypatch.setattr(settings, "PUBLIC_LINKS_USE_TENANT_DOMAIN", True)
    await db_session.refresh(emp)
    assert build_public_url(emp, "tok123") == f"https://{sub}.dekto.test/p/tok123"

    # Resolve tenant pelo subdomínio
    r_t1 = await client.get("/api/public/tenant", params={"host": f"{sub}.dekto.test"})
    assert r_t1.status_code == 200
    assert r_t1.json()["found"] is True
    assert r_t1.json()["empresa"]["subdominio"] == sub

    # Subdomínio reservado não resolve tenant
    r_res = await client.get("/api/public/tenant", params={"host": "www.dekto.test"})
    assert r_res.json()["found"] is False

    # Verificação DNS real via mock DoH (CNAME válido)
    async def fake_doh(name: str, record_type: str):
        if name == dom and record_type == "CNAME":
            return ["dekto.test"]
        return []

    with patch("app.services.dns_verify._doh_query", side_effect=fake_doh):
        r_ver = await conta.post("/api/empresas/me/dominio/verificar")
    assert r_ver.status_code == 200, r_ver.text
    assert r_ver.json()["valido"] is True
    assert r_ver.json()["metodo"] == "CNAME"

    await db_session.refresh(emp)
    assert emp.dominio_verificado is True
    assert build_public_url(emp, "tok123") == f"https://{dom}/p/tok123"

    # Resolve tenant pelo domínio próprio
    r_t2 = await client.get("/api/public/tenant", params={"host": dom})
    assert r_t2.json()["found"] is True
    assert r_t2.json()["empresa"]["dominio_personalizado"] == dom

    # Verificação DNS falha quando registros não apontam
    with patch("app.services.dns_verify._doh_query", new_callable=AsyncMock, return_value=[]):
        r_fail = await conta.post("/api/empresas/me/dominio/verificar")
    assert r_fail.json()["valido"] is False
    await db_session.refresh(emp)
    assert emp.dominio_verificado is False
