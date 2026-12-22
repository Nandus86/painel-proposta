<template>
  <div class="login-page">
    <div class="login-container fade-in">
      <div class="login-card glass">
        <div class="login-header">
          <div
            v-if="logoUrl"
            class="logo-img-wrap"
            :style="brandColor ? { borderColor: brandColor } : null"
          >
            <img :src="assetUrl(logoUrl)" :alt="title" class="tenant-logo-img" />
          </div>
          <div
            v-else
            class="logo-icon"
            :style="brandColor ? { background: brandColor } : null"
          >
            <i :class="icon"></i>
          </div>
          <h1 class="login-title">{{ title }}</h1>
          <p v-if="subtitle" class="login-subtitle">{{ subtitle }}</p>
        </div>

        <slot />
      </div>

      <slot name="footer" />
      <p class="login-copyright">
        © {{ year }} {{ brandName || APP_NAME }} • Todos os direitos reservados
      </p>
    </div>
  </div>
</template>

<script setup>
import { APP_NAME } from '../config/branding'
import { assetUrl } from '../utils/assetUrl'

defineProps({
  title: { type: String, required: true },
  subtitle: { type: String, default: '' },
  icon: { type: String, default: 'pi pi-bolt' },
  logoUrl: { type: String, default: '' },
  brandColor: { type: String, default: '' },
  brandName: { type: String, default: '' },
})

const year = new Date().getFullYear()
</script>

<style scoped>
.login-page {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 1.5rem;
  position: relative;
}

.login-container {
  position: relative;
  z-index: 1;
  width: 100%;
  max-width: 420px;
}

.login-card {
  padding: 2rem;
  border-radius: var(--border-radius-lg);
  background: var(--glass-bg);
  backdrop-filter: blur(24px);
  -webkit-backdrop-filter: blur(24px);
  border: 1px solid var(--border-color);
  box-shadow: var(--glass-shadow);
}

@media (max-width: 480px) {
  .login-page {
    padding: 1rem;
  }
  .login-card {
    padding: 1.5rem 1.25rem;
  }
}

.login-header {
  text-align: center;
  margin-bottom: 1.75rem;
}

.logo-icon {
  width: 44px;
  height: 44px;
  border-radius: 12px;
  background: var(--primary-500);
  display: flex;
  align-items: center;
  justify-content: center;
  margin: 0 auto 0.9rem;
  box-shadow: var(--shadow-sm);
}

.logo-icon i {
  font-size: 1.25rem;
  color: #ffffff;
}

.logo-img-wrap {
  width: 68px;
  height: 68px;
  border-radius: 16px;
  background: var(--bg-card);
  border: 1px solid var(--border-color);
  display: flex;
  align-items: center;
  justify-content: center;
  margin: 0 auto 0.9rem;
  padding: 0.4rem;
  overflow: hidden;
  box-shadow: var(--shadow-sm);
}

.tenant-logo-img {
  max-width: 100%;
  max-height: 100%;
  object-fit: contain;
}

.login-title {
  font-family: var(--font-headline);
  font-size: 1.375rem;
  font-weight: 600;
  color: var(--text-primary);
  letter-spacing: -0.02em;
  line-height: 1.25;
}

.login-subtitle {
  color: var(--text-secondary);
  font-size: 0.875rem;
  margin-top: 0.35rem;
  line-height: 1.4;
}

.login-copyright {
  text-align: center;
  font-size: 0.75rem;
  color: var(--text-muted);
  margin-top: 1rem;
}
</style>

<!-- Estilos do formulário: valem para o conteúdo passado no slot -->
<style>
.auth-form {
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.auth-form .field {
  display: flex;
  flex-direction: column;
  gap: 0.35rem;
}

.auth-form .field label {
  font-size: 0.78rem;
  font-weight: 500;
  color: var(--text-primary);
}

.auth-form .label-row {
  display: flex;
  justify-content: space-between;
  align-items: baseline;
}

.auth-form .forgot-link {
  font-size: 0.75rem;
  color: var(--primary-500);
  text-decoration: none;
  font-weight: 500;
}

html.dark .auth-form .forgot-link {
  color: var(--primary-400);
}

.auth-form .forgot-link:hover {
  text-decoration: underline;
}

.auth-form .input-wrapper {
  position: relative;
  display: flex;
  align-items: center;
}

.auth-form .input-wrapper > i {
  position: absolute;
  left: 0.85rem;
  color: var(--text-muted);
  font-size: 0.9rem;
  z-index: 1;
}

.auth-form .input-wrapper .p-inputtext {
  padding-left: 2.4rem !important;
  width: 100%;
  height: 42px;
  border-radius: var(--border-radius-sm) !important;
}

.auth-form .toggle-password {
  position: absolute;
  right: 0.75rem;
  background: none;
  border: none;
  color: var(--text-muted);
  cursor: pointer;
  padding: 4px;
  z-index: 1;
}

.auth-form .toggle-password:hover {
  color: var(--text-primary);
}

.auth-message {
  display: flex;
  align-items: flex-start;
  gap: 0.5rem;
  padding: 0.75rem 0.9rem;
  border-radius: var(--border-radius-sm);
  font-size: 0.85rem;
  line-height: 1.45;
}

.auth-message.error {
  background: var(--danger-container);
  border: 1px solid rgba(168, 56, 54, 0.2);
  color: var(--on-danger-container);
}

.auth-message.success {
  background: var(--success-container);
  border: 1px solid rgba(22, 121, 74, 0.2);
  color: var(--on-success-container);
}

.auth-message i {
  margin-top: 2px;
}

.auth-btn {
  width: 100%;
  height: 42px;
  font-weight: 500 !important;
  background: var(--primary-500) !important;
  border: none !important;
  border-radius: var(--border-radius) !important;
  color: #ffffff !important;
  box-shadow: var(--shadow-sm);
  margin-top: 0.35rem;
}

.auth-btn:hover {
  background: var(--primary-600) !important;
}

.auth-footer {
  text-align: center;
  font-size: 0.875rem;
  color: var(--text-secondary);
  margin-top: 1.25rem;
}

.auth-link {
  color: var(--primary-500) !important;
  font-weight: 500;
  text-decoration: none;
}

html.dark .auth-link {
  color: var(--primary-400) !important;
}

.auth-link:hover {
  text-decoration: underline;
}

.shake-enter-active {
  animation: auth-shake 0.35s ease;
}

@keyframes auth-shake {
  0%, 100% { transform: translateX(0); }
  25% { transform: translateX(-6px); }
  50% { transform: translateX(6px); }
  75% { transform: translateX(-3px); }
}
</style>
