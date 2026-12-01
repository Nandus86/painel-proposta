/**
 * Utilitários de formatação para documentos brasileiros (CPF/CNPJ/CEP)
 * e consulta automática de endereço via CEP (ViaCEP com fallback BrasilAPI).
 */

export function onlyDigits(value) {
  return String(value ?? '').replace(/\D/g, '')
}

export function formatCpf(value) {
  const d = onlyDigits(value).slice(0, 11)
  if (d.length <= 3) return d
  if (d.length <= 6) return `${d.slice(0, 3)}.${d.slice(3)}`
  if (d.length <= 9) return `${d.slice(0, 3)}.${d.slice(3, 6)}.${d.slice(6)}`
  return `${d.slice(0, 3)}.${d.slice(3, 6)}.${d.slice(6, 9)}-${d.slice(9, 11)}`
}

export function formatCnpj(value) {
  const d = onlyDigits(value).slice(0, 14)
  if (d.length <= 2) return d
  if (d.length <= 5) return `${d.slice(0, 2)}.${d.slice(2)}`
  if (d.length <= 8) return `${d.slice(0, 2)}.${d.slice(2, 5)}.${d.slice(5)}`
  if (d.length <= 12) return `${d.slice(0, 2)}.${d.slice(2, 5)}.${d.slice(5, 8)}/${d.slice(8)}`
  return `${d.slice(0, 2)}.${d.slice(2, 5)}.${d.slice(5, 8)}/${d.slice(8, 12)}-${d.slice(12, 14)}`
}

export function formatCpfCnpj(value) {
  const d = onlyDigits(value).slice(0, 14)
  return d.length <= 11 ? formatCpf(d) : formatCnpj(d)
}

export function formatCep(value) {
  const d = onlyDigits(value).slice(0, 8)
  if (d.length <= 5) return d
  return `${d.slice(0, 5)}-${d.slice(5, 8)}`
}

async function fetchWithTimeout(url, timeoutMs = 6000) {
  const controller = new AbortController()
  const timer = setTimeout(() => controller.abort(), timeoutMs)
  try {
    return await fetch(url, { signal: controller.signal })
  } finally {
    clearTimeout(timer)
  }
}

export async function lookupCep(cep) {
  const digits = onlyDigits(cep)
  if (digits.length !== 8) return null

  let viaCepNotFound = false

  try {
    const res = await fetchWithTimeout(`https://viacep.com.br/ws/${digits}/json/`)
    if (res.ok) {
      const data = await res.json()
      if (!data.erro) {
        const logradouro = data.logradouro || ''
        const bairro = data.bairro || ''
        return {
          cep: formatCep(digits),
          logradouro,
          bairro,
          endereco: [logradouro, bairro].filter(Boolean).join(' - '),
          cidade: data.localidade || '',
          estado: (data.uf || '').toUpperCase(),
        }
      }
      viaCepNotFound = true
    }
  } catch {
    // Segue para o fallback BrasilAPI
  }

  try {
    const res = await fetchWithTimeout(`https://brasilapi.com.br/api/cep/v1/${digits}`)
    if (res.ok) {
      const data = await res.json()
      const logradouro = data.street || ''
      const bairro = data.neighborhood || ''
      return {
        cep: formatCep(digits),
        logradouro,
        bairro,
        endereco: [logradouro, bairro].filter(Boolean).join(' - '),
        cidade: data.city || '',
        estado: (data.state || '').toUpperCase(),
      }
    }
    if (res.status === 404) {
      return { notFound: true }
    }
  } catch {
    // Falha também no fallback
  }

  return viaCepNotFound ? { notFound: true } : { error: true }
}
