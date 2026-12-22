import { createApp } from 'vue'
import { createPinia } from 'pinia'
import PrimeVue from 'primevue/config'
import Aura from '@primeuix/themes/aura'
import { definePreset } from '@primeuix/themes'
import ToastService from 'primevue/toastservice'
import ConfirmationService from 'primevue/confirmationservice'
import Tooltip from 'primevue/tooltip'
import router from './router'
import App from './App.vue'
import { initTheme } from './utils/theme'
import { APP_NAME } from './config/branding'

import 'primeicons/primeicons.css'
import 'primeflex/primeflex.css'
import './assets/styles/main.css'

const DektoGlassPreset = definePreset(Aura, {
  semantic: {
    primary: {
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
    },
    colorScheme: {
      light: {
        primary: {
          color: '#0055D4',
          contrastColor: '#FFFFFF',
          inverseColor: '#FFFFFF',
          hoverColor: '#0071E3',
          activeColor: '#0044AB',
        },
        highlight: {
          background: 'rgba(0, 85, 212, 0.12)',
          focusBackground: 'rgba(0, 85, 212, 0.18)',
          color: '#0055D4',
          focusColor: '#0044AB',
        },
        surface: {
          0: '#FFFFFF',
          50: '#F5F8FF',
          100: '#EFF4FF',
          200: '#E5EEFF',
          300: '#DCE9FF',
          400: '#D2E4FF',
          500: '#B8CEEE',
          600: '#5A7DA9',
          700: '#445E7E',
          800: '#133463',
          900: '#0B2545',
          950: '#00142A',
        },
      },
      dark: {
        primary: {
          color: '#0055D4',
          contrastColor: '#FFFFFF',
          inverseColor: '#FFFFFF',
          hoverColor: '#0071E3',
          activeColor: '#0044AB',
        },
        highlight: {
          background: 'rgba(130, 180, 255, 0.16)',
          focusBackground: 'rgba(130, 180, 255, 0.24)',
          color: '#82B4FF',
          focusColor: '#D7E6FF',
        },
        surface: {
          0: '#040D1A',
          50: '#071324',
          100: '#0B1C30',
          200: '#10243E',
          300: '#172E4D',
          400: '#1E385B',
          500: '#244A73',
          600: '#5477A4',
          700: '#94B3DC',
          800: '#B0C7F5',
          900: '#D7E6FF',
          950: '#F5F8FF',
        },
      },
    },
  },
})

initTheme()
document.title = APP_NAME

const app = createApp(App)

app.use(createPinia())
app.use(router)
app.use(PrimeVue, {
  theme: {
    preset: DektoGlassPreset,
    options: {
      darkModeSelector: '.dark',
      cssLayer: false,
    },
  },
})
app.use(ToastService)
app.use(ConfirmationService)
app.directive('tooltip', Tooltip)

app.mount('#app')
