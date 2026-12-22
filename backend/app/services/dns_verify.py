"""Verificação real de DNS para domínios personalizados via DNS-over-HTTPS."""
import logging
from urllib.parse import urlparse

import httpx

from app.config import settings

logger = logging.getLogger(__name__)

_DOH_PROVIDERS = (
    "https://cloudflare-dns.com/dns-query",
    "https://dns.google/resolve",
)


async def _doh_query(name: str, record_type: str) -> list[str]:
    """Consulta registros DNS (CNAME, A, TXT) via DoH com fallback Cloudflare -> Google."""
    params = {"name": name, "type": record_type}
    headers = {"Accept": "application/dns-json"}

    async with httpx.AsyncClient(timeout=6.0) as client:
        for url in _DOH_PROVIDERS:
            try:
                resp = await client.get(url, params=params, headers=headers)
                if resp.status_code != 200:
                    continue
                data = resp.json()
                answers = data.get("Answer") or []
                values = []
                for ans in answers:
                    raw = str(ans.get("data", "")).strip()
                    if record_type == "CNAME":
                        values.append(raw.rstrip(".").lower())
                    elif record_type == "TXT":
                        values.append(raw.strip('"'))
                    else:
                        values.append(raw)
                return values
            except Exception as exc:
                logger.warning("Falha na consulta DoH (%s %s via %s): %s", name, record_type, url, exc)
    return []


async def verify_custom_domain(dominio: str, empresa_id: str) -> dict:
    """Verifica se o domínio personalizado aponta para a plataforma ou possui TXT de propriedade."""
    dominio_norm = dominio.strip().lower().rstrip(".")
    base_domain = (settings.BASE_DOMAIN or "").strip().lower().rstrip(".")
    frontend_host = (urlparse(settings.FRONTEND_URL).hostname or base_domain).strip().lower().rstrip(".")

    target_value = base_domain or frontend_host
    txt_host = f"_painel.{dominio_norm}"
    txt_token = f"painel-verify={empresa_id}"

    registros_esperados = [
        {
            "tipo": "CNAME",
            "host": dominio_norm,
            "valor": target_value,
            "descricao": "Aponte seu domínio via CNAME para o domínio principal da plataforma.",
        },
        {
            "tipo": "TXT",
            "host": txt_host,
            "valor": txt_token,
            "descricao": "Registro TXT para confirmar propriedade (obrigatório se usar Proxy da Cloudflare).",
        },
    ]

    allowed_targets = {t for t in (base_domain, frontend_host, f"cname.{base_domain}" if base_domain else "") if t}

    cnames = await _doh_query(dominio_norm, "CNAME")
    if any(c in allowed_targets for c in cnames):
        return {
            "valido": True,
            "metodo": "CNAME",
            "detalhes": f"Domínio verificado com sucesso via CNAME ({cnames[0]}).",
            "registros_esperados": registros_esperados,
        }

    txts = await _doh_query(txt_host, "TXT")
    if any(txt_token in t for t in txts):
        return {
            "valido": True,
            "metodo": "TXT",
            "detalhes": "Domínio verificado com sucesso via registro TXT de propriedade.",
            "registros_esperados": registros_esperados,
        }

    domain_ips = set(await _doh_query(dominio_norm, "A"))
    if domain_ips and allowed_targets:
        target_ips: set[str] = set()
        for target in (frontend_host, base_domain):
            if target:
                target_ips.update(await _doh_query(target, "A"))
        if domain_ips & target_ips:
            return {
                "valido": True,
                "metodo": "A",
                "detalhes": "Domínio verificado com sucesso via registro A apontando para o servidor.",
                "registros_esperados": registros_esperados,
            }

    return {
        "valido": False,
        "metodo": None,
        "detalhes": (
            f"DNS ainda não validado. Configure o registro CNAME apontando para {target_value} "
            f"ou o registro TXT em {txt_host} e aguarde a propagação."
        ),
        "registros_esperados": registros_esperados,
    }
