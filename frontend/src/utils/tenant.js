import api from '../services/api'
import { ROOT_DOMAIN } from '../config/branding'

let cachedTenant = null
let pendingPromise = null

export async function fetchTenantBranding() {
  if (cachedTenant) return cachedTenant
  if (pendingPromise) return pendingPromise

  const host = typeof window !== 'undefined' ? window.location.hostname : ''
  pendingPromise = api
    .get('/api/public/tenant', { params: { host } })
    .then(({ data }) => {
      cachedTenant = {
        found: Boolean(data?.found),
        base_domain: data?.base_domain || ROOT_DOMAIN,
        public_links_use_tenant_domain: Boolean(data?.public_links_use_tenant_domain),
        empresa: data?.empresa || null,
      }
      return cachedTenant
    })
    .catch(() => ({
      found: false,
      base_domain: ROOT_DOMAIN,
      public_links_use_tenant_domain: false,
      empresa: null,
    }))
    .finally(() => {
      pendingPromise = null
    })

  return pendingPromise
}

export function clearTenantCache() {
  cachedTenant = null
}
