import { updatePrimaryPalette } from '@primeuix/themes'

const DEFAULT_PRIMARY_PALETTE = {
  50: '#EDF3FF',
  100: '#D8E7FF',
  200: '#B8CEEE',
  300: '#82B4FF',
  400: '#3B82F6',
  500: '#0055D4',
  600: '#0071E3',
  700: '#0044AB',
  800: '#003280',
  900: '#002B66',
  950: '#00142A',
}

function safeUpdatePrimaryPalette(palette) {
  try {
    updatePrimaryPalette(palette)
  } catch {
    // PrimeVue theme service may not be mounted yet during early boot
  }
}

export function applyTheme(hexColor) {
  if (!hexColor) {
    resetTheme()
    return
  }

  const hex = hexColor.replace('#', '')
  let r, g, b

  if (hex.length === 3) {
    r = parseInt(hex.charAt(0) + hex.charAt(0), 16)
    g = parseInt(hex.charAt(1) + hex.charAt(1), 16)
    b = parseInt(hex.charAt(2) + hex.charAt(2), 16)
  } else if (hex.length === 6) {
    r = parseInt(hex.substring(0, 2), 16)
    g = parseInt(hex.substring(2, 4), 16)
    b = parseInt(hex.substring(4, 6), 16)
  } else {
    return
  }

  const root = document.documentElement

  root.style.setProperty('--primary-50', `color-mix(in srgb, ${hexColor} 8%, white)`)
  root.style.setProperty('--primary-100', `color-mix(in srgb, ${hexColor} 16%, white)`)
  root.style.setProperty('--primary-200', `color-mix(in srgb, ${hexColor} 32%, white)`)
  root.style.setProperty('--primary-300', `color-mix(in srgb, ${hexColor} 60%, white)`)
  root.style.setProperty('--primary-400', `color-mix(in srgb, ${hexColor} 80%, white)`)
  root.style.setProperty('--primary-500', hexColor)
  root.style.setProperty('--primary-600', `color-mix(in srgb, ${hexColor} 85%, black)`)
  root.style.setProperty('--primary-700', `color-mix(in srgb, ${hexColor} 68%, black)`)
  root.style.setProperty('--primary-800', `color-mix(in srgb, ${hexColor} 50%, black)`)
  root.style.setProperty('--primary-900', `color-mix(in srgb, ${hexColor} 32%, black)`)
  root.style.setProperty('--primary-rgb', `${r}, ${g}, ${b}`)
  root.style.setProperty('--p-primary-500', hexColor)
  root.style.setProperty('--p-primary-color', hexColor)
  root.style.setProperty('--p-primary-hover-color', `color-mix(in srgb, ${hexColor} 85%, black)`)

  safeUpdatePrimaryPalette({
    50: `color-mix(in srgb, ${hexColor} 8%, white)`,
    100: `color-mix(in srgb, ${hexColor} 16%, white)`,
    200: `color-mix(in srgb, ${hexColor} 32%, white)`,
    300: `color-mix(in srgb, ${hexColor} 60%, white)`,
    400: `color-mix(in srgb, ${hexColor} 80%, white)`,
    500: hexColor,
    600: `color-mix(in srgb, ${hexColor} 85%, black)`,
    700: `color-mix(in srgb, ${hexColor} 68%, black)`,
    800: `color-mix(in srgb, ${hexColor} 50%, black)`,
    900: `color-mix(in srgb, ${hexColor} 32%, black)`,
    950: `color-mix(in srgb, ${hexColor} 18%, black)`,
  })
}

export function resetTheme() {
  const root = document.documentElement
  const props = [
    '--primary-50',
    '--primary-100',
    '--primary-200',
    '--primary-300',
    '--primary-400',
    '--primary-500',
    '--primary-600',
    '--primary-700',
    '--primary-800',
    '--primary-900',
    '--primary-rgb',
    '--p-primary-500',
    '--p-primary-color',
    '--p-primary-hover-color',
  ]
  for (const prop of props) {
    root.style.removeProperty(prop)
  }
  safeUpdatePrimaryPalette(DEFAULT_PRIMARY_PALETTE)
}

export function initTheme() {
  const isDark = localStorage.getItem('theme') === 'dark'
  if (isDark) {
    document.documentElement.classList.add('dark')
  } else {
    document.documentElement.classList.remove('dark')
  }
}

export function toggleDarkTheme() {
  const isDark = document.documentElement.classList.toggle('dark')
  localStorage.setItem('theme', isDark ? 'dark' : 'light')
  return isDark
}

export function isDarkMode() {
  return document.documentElement.classList.contains('dark')
}
