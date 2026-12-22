#!/usr/bin/env bash
# Configura SSL wildcard + roteamento de subdomínios (*.seudominio.com.br)
# no Traefik v3 do Easypanel usando Cloudflare Origin Certificate.
#
# Uso:
#   sudo ./deploy/setup-wildcard-ssl.sh seudominio.com.br origin.pem origin.key
#
# Obs.: não edite /etc/easypanel/traefik/config/main.yaml (o Easypanel sobrescreve).
# Este script cria um arquivo dinâmico separado: proposta-wildcard.yaml.

set -euo pipefail

if [[ $# -ne 3 ]]; then
  echo "Uso: $0 <dominio_base> <caminho_certificado.pem> <caminho_chave.key>"
  exit 1
fi

BASE_DOMAIN="${1#.}"
CERT_SRC="$2"
KEY_SRC="$3"

if [[ ! -f "$CERT_SRC" || ! -f "$KEY_SRC" ]]; then
  echo "Erro: certificado ou chave não encontrados."
  exit 1
fi

CERT_DIR="/etc/easypanel/traefik/certs"
CFG_FILE="/etc/easypanel/traefik/config/proposta-wildcard.yaml"

mkdir -p "$CERT_DIR"
cp "$CERT_SRC" "$CERT_DIR/${BASE_DOMAIN}.crt"
cp "$KEY_SRC" "$CERT_DIR/${BASE_DOMAIN}.key"
chmod 644 "$CERT_DIR/${BASE_DOMAIN}.crt"
chmod 600 "$CERT_DIR/${BASE_DOMAIN}.key"

cat > "$CFG_FILE" <<EOF
http:
  routers:
    http-proposta-wildcard:
      entryPoints:
        - http
      rule: Host(\`${BASE_DOMAIN}\`) || HostRegexp(\`^[a-z0-9-]+\\.${BASE_DOMAIN//./\\\\.}$\`)
      middlewares:
        - redirect-to-https
      service: proposta_frontend-0
    https-proposta-wildcard:
      entryPoints:
        - https
      rule: Host(\`${BASE_DOMAIN}\`) || HostRegexp(\`^[a-z0-9-]+\\.${BASE_DOMAIN//./\\\\.}$\`)
      service: proposta_frontend-0
      tls: {}

tls:
  certificates:
    - certFile: /data/certs/${BASE_DOMAIN}.crt
      keyFile: /data/certs/${BASE_DOMAIN}.key
EOF

echo "Configuração gravada em $CFG_FILE"
echo ""
echo "Agora atualize as variáveis do serviço proposta_backend (ajuste os valores se necessário):"
cat <<EOF

docker service update \\
  --env-add ENVIRONMENT=production \\
  --env-add FRONTEND_URL=https://${BASE_DOMAIN} \\
  --env-add BASE_DOMAIN=${BASE_DOMAIN} \\
  --env-add CORS_ORIGINS=https://${BASE_DOMAIN} \\
  --env-add PUBLIC_LINKS_USE_TENANT_DOMAIN=true \\
  proposta_backend

EOF
echo "No DNS da Cloudflare, crie dois registros com Proxy (nuvem laranja) ligado:"
echo "  A   @   -> IP_DA_VPS"
echo "  A   *   -> IP_DA_VPS"
echo "E em SSL/TLS, selecione o modo: Full (strict)."
