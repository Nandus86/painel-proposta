<template>
  <aside class="sidebar" :class="{ collapsed }">
    <!-- Logo -->
    <div class="sidebar-header">
      <div class="logo" @click="$router.push('/')">
        <div class="logo-icon">
          <i class="pi pi-bolt"></i>
        </div>
        <transition name="fade-text">
          <div v-if="!collapsed" class="logo-text">
            <span class="logo-title">{{ APP_NAME }}</span>
            <span class="logo-subtitle">Propostas</span>
          </div>
        </transition>
      </div>
      <button class="toggle-btn" @click="$emit('toggle')">
        <i :class="collapsed ? 'pi pi-angle-right' : 'pi pi-angle-left'"></i>
      </button>
    </div>

    <!-- Navigation -->
    <nav class="sidebar-nav">
      <div class="nav-section">
        <router-link
          v-for="item in navItems"
          :key="item.path"
          :to="item.path"
          class="nav-item"
          :class="{ active: isActive(item.path) }"
        >
          <i :class="item.icon"></i>
          <transition name="fade-text">
            <span v-if="!collapsed" class="nav-text">{{ item.label }}</span>
          </transition>
        </router-link>
      </div>
    </nav>

    <!-- Plan & Upgrade Section (Menu Principal - Final) -->
    <div class="sidebar-plan-section" :class="{ collapsed }">
      <!-- Expanded State -->
      <div v-if="!collapsed" class="plan-card-sidebar">
        <div class="plan-info-mini">
          <div class="plan-icon-wrapper" :class="currentPlanSlug">
            <i :class="currentPlanIcon"></i>
          </div>
          <div class="plan-text-wrapper">
            <span class="plan-title-sidebar">Plano {{ currentPlanTitle }}</span>
            <span class="plan-status-sidebar">Ativo</span>
          </div>
        </div>
        <button type="button" class="btn-change-plan" @click="showPlanosModal = true">
          <span>Alterar plano</span>
        </button>
      </div>

      <!-- Collapsed State -->
      <button
        v-else
        type="button"
        class="plan-btn-collapsed"
        :title="`Plano ${currentPlanTitle} - Clique para alterar`"
        @click="showPlanosModal = true"
      >
        <i class="pi pi-bolt"></i>
      </button>
    </div>

    <!-- Footer -->
    <div class="sidebar-footer">
      <div v-if="!collapsed" class="version-badge">v{{ APP_VERSION }}</div>
    </div>

    <!-- Modal de Planos -->
    <PlanosModal
      v-model:visible="showPlanosModal"
      @plano-alterado="onPlanoAlterado"
    />
  </aside>
</template>

<script setup>
import { ref, computed } from 'vue'
import { useRoute } from 'vue-router'
import { useAuthStore } from '../../stores/auth'
import { APP_NAME, APP_VERSION } from '../../config/branding'
import PlanosModal from '../PlanosModal.vue'

const props = defineProps({
  collapsed: Boolean,
})

defineEmits(['toggle'])

const route = useRoute()
const authStore = useAuthStore()
const showPlanosModal = ref(false)

const currentPlanSlug = computed(() => {
  return (authStore.empresaPlano || 'gratuito').toLowerCase()
})

const currentPlanTitle = computed(() => {
  const titles = {
    gratuito: 'Gratuito',
    inicial: 'Inicial',
    pro: 'Pro',
    empresarial: 'Empresarial',
  }
  return titles[currentPlanSlug.value] || authStore.empresaPlanoNome || 'Gratuito'
})

const currentPlanIcon = computed(() => {
  const icons = {
    gratuito: 'pi pi-seedling',
    inicial: 'pi pi-compass',
    pro: 'pi pi-bolt',
    empresarial: 'pi pi-crown',
  }
  return icons[currentPlanSlug.value] || 'pi pi-sparkles'
})

function onPlanoAlterado() {
  authStore.fetchUser()
}

const navItems = computed(() => {
  const items = [
    { path: '/', icon: 'pi pi-th-large', label: 'Painel' },
    { path: '/orcamentos', icon: 'pi pi-calculator', label: 'Orçamentos' },
    { path: '/propostas', icon: 'pi pi-file', label: 'Propostas' },
    { path: '/clientes', icon: 'pi pi-users', label: 'Clientes' },
    { path: '/categorias', icon: 'pi pi-tags', label: 'Categorias' },
    { path: '/servicos', icon: 'pi pi-box', label: 'Produtos e Serviços' },
    { path: '/modelos', icon: 'pi pi-copy', label: 'Modelos de Proposta' },
  ]
  if (authStore.isAdmin) {
    items.push({ path: '/usuarios', icon: 'pi pi-id-card', label: 'Usuários' })
  }
  items.push(
    { path: '/integracoes', icon: 'pi pi-share-alt', label: 'Integrações' },
    { path: '/empresa', icon: 'pi pi-building', label: 'Dados da Empresa' },
    { path: '/configuracoes', icon: 'pi pi-cog', label: 'Configurações' },
  )
  if (authStore.isAdmin) {
    items.push({ path: '/setup', icon: 'pi pi-sliders-v', label: 'Reabrir Assistente' })
  }
  if (authStore.isSuperuser) {
    items.push({ path: '/admin', icon: 'pi pi-chart-bar', label: 'Admin Dashboard' })
    items.push({ path: '/admin/empresas', icon: 'pi pi-globe', label: 'Admin Empresas' })
  }
  return items
})

function isActive(path) {
  if (path === '/' || path === '/admin') return route.path === path
  return route.path === path || route.path.startsWith(`${path}/`)
}
</script>

<style scoped>
.sidebar {
  position: fixed;
  top: 0;
  left: 0;
  height: 100vh;
  width: var(--sidebar-width);
  background: var(--bg-sidebar);
  backdrop-filter: blur(24px);
  -webkit-backdrop-filter: blur(24px);
  border-right: 1px solid var(--border-color);
  display: flex;
  flex-direction: column;
  z-index: 100;
  transition: transform var(--transition-normal), width var(--transition-normal);
  overflow: hidden;
}

.sidebar.collapsed {
  width: var(--sidebar-collapsed-width);
}

/* Header */
.sidebar-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 1rem 0.85rem;
  border-bottom: 1px solid var(--border-color);
  min-height: var(--topbar-height);
}

.logo {
  display: flex;
  align-items: center;
  gap: 0.75rem;
  cursor: pointer;
}

.logo-icon {
  width: 34px;
  height: 34px;
  border-radius: 10px;
  background: var(--primary-500);
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  box-shadow: var(--shadow-sm);
}

.logo-icon i {
  font-size: 0.95rem;
  color: #ffffff;
}

.logo-text {
  display: flex;
  flex-direction: column;
  line-height: 1.1;
}

.logo-title {
  font-family: var(--font-headline);
  font-weight: 600;
  font-size: 1.125rem;
  color: var(--text-primary);
  letter-spacing: -0.02em;
}

.logo-subtitle {
  font-size: 0.72rem;
  font-weight: 500;
  color: var(--text-muted);
}

.toggle-btn {
  width: 28px;
  height: 28px;
  border: 1px solid var(--border-color);
  border-radius: 8px;
  background: var(--glass-bg);
  color: var(--text-secondary);
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: background-color var(--transition-fast), color var(--transition-fast);
  flex-shrink: 0;
}

.toggle-btn:hover {
  background: var(--bg-card-hover);
  color: var(--text-primary);
}

/* Navigation */
.sidebar-nav {
  flex: 1;
  padding: 1rem 0.65rem;
  overflow-y: auto;
  display: flex;
  flex-direction: column;
  gap: 0.2rem;
}

.nav-section {
  margin-bottom: 1rem;
  display: flex;
  flex-direction: column;
  gap: 0.2rem;
}

.nav-label {
  font-size: 0.7rem;
  font-weight: 600;
  color: var(--text-muted);
  letter-spacing: 0.06em;
  padding: 0 0.75rem;
  margin-bottom: 0.4rem;
  display: block;
}

.nav-item {
  display: flex;
  align-items: center;
  gap: 0.7rem;
  padding: 0.6rem 0.75rem;
  border-radius: var(--border-radius);
  color: var(--text-secondary);
  transition: background-color var(--transition-fast), color var(--transition-fast);
  text-decoration: none;
  white-space: nowrap;
  position: relative;
}

.nav-item:hover {
  background: rgba(var(--primary-rgb), 0.06);
  color: var(--text-primary);
}

.nav-item.active {
  background: rgba(var(--primary-rgb), 0.11);
  color: var(--primary-500);
  font-weight: 600;
}

:global(html.dark) .nav-item.active {
  background: rgba(130, 180, 255, 0.15);
  color: #82B4FF;
}

.nav-item i {
  font-size: 1rem;
  width: 20px;
  text-align: center;
  flex-shrink: 0;
}

.nav-text {
  font-size: 0.875rem;
  font-weight: 500;
}

/* Plan Section (Menu Principal - Final) */
.sidebar-plan-section {
  padding: 0.75rem 0.75rem 0.6rem;
  border-top: 1px solid var(--border-color);
}

.plan-card-sidebar {
  background: var(--glass-bg);
  backdrop-filter: blur(20px);
  -webkit-backdrop-filter: blur(20px);
  border: 1px solid var(--border-color);
  border-radius: var(--border-radius-md);
  padding: 0.85rem;
  display: flex;
  flex-direction: column;
  gap: 0.65rem;
  box-shadow: var(--shadow-sm);
  transition: border-color var(--transition-fast), background-color var(--transition-fast);
}

.plan-card-sidebar:hover {
  border-color: var(--border-color-hover);
  background: var(--bg-card-hover);
}

.plan-info-mini {
  display: flex;
  align-items: center;
  gap: 0.6rem;
}

.plan-icon-wrapper {
  width: 32px;
  height: 32px;
  border-radius: 10px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 0.9rem;
  flex-shrink: 0;
  background: rgba(var(--primary-rgb), 0.1);
  color: var(--primary-500);
  border: 1px solid rgba(var(--primary-rgb), 0.18);
}

.plan-icon-wrapper.gratuito {
  color: var(--text-secondary);
  background: rgba(90, 125, 169, 0.12);
  border-color: var(--border-color);
}
.plan-icon-wrapper.inicial {
  color: #00637A;
  background: rgba(0, 99, 122, 0.1);
  border-color: rgba(0, 99, 122, 0.2);
}
.plan-icon-wrapper.pro {
  color: var(--primary-500);
  background: rgba(var(--primary-rgb), 0.12);
  border-color: rgba(var(--primary-rgb), 0.24);
}
.plan-icon-wrapper.empresarial {
  color: #9A5B00;
  background: rgba(154, 91, 0, 0.1);
  border-color: rgba(154, 91, 0, 0.2);
}

:global(html.dark) .plan-icon-wrapper.pro {
  color: #82B4FF;
}
:global(html.dark) .plan-icon-wrapper.inicial {
  color: #7BD3EA;
}

.plan-text-wrapper {
  display: flex;
  flex-direction: column;
  min-width: 0;
}

.plan-title-sidebar {
  font-size: 0.875rem;
  font-weight: 600;
  color: var(--text-primary);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.plan-status-sidebar {
  font-size: 0.72rem;
  color: var(--success-500);
  font-weight: 500;
}

:global(html.dark) .plan-status-sidebar {
  color: #7BD3EA;
}

.btn-change-plan {
  width: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 0.4rem;
  padding: 0.45rem 0.65rem;
  background: var(--surface-100);
  color: var(--text-primary);
  border: 1px solid var(--border-color);
  border-radius: var(--border-radius-sm);
  font-size: 0.78rem;
  font-weight: 500;
  cursor: pointer;
  transition: background-color var(--transition-fast), border-color var(--transition-fast);
}

.btn-change-plan:hover {
  background: var(--surface-200);
  border-color: var(--border-color-hover);
}

:global(html.dark) .btn-change-plan {
  background: var(--surface-200);
  color: var(--text-primary);
}

:global(html.dark) .btn-change-plan:hover {
  background: var(--surface-300);
}

.plan-btn-collapsed {
  width: 38px;
  height: 38px;
  margin: 0 auto;
  border-radius: 10px;
  background: var(--primary-500);
  color: #ffffff;
  border: none;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 1rem;
  cursor: pointer;
  box-shadow: var(--shadow-sm);
  transition: background-color var(--transition-fast), transform var(--transition-fast);
}

.plan-btn-collapsed:hover {
  background: var(--primary-600);
  transform: scale(1.04);
}

/* Footer */
.sidebar-footer {
  padding: 0.6rem 1rem 0.8rem;
  display: flex;
  justify-content: center;
}

.version-badge {
  font-family: var(--font-mono);
  font-size: 0.7rem;
  color: var(--text-muted);
  background: var(--surface-100);
  border: 1px solid var(--border-color);
  padding: 0.15rem 0.55rem;
  border-radius: 9999px;
}

/* Transitions */
.fade-text-enter-active,
.fade-text-leave-active {
  transition: opacity 0.14s ease;
}
.fade-text-enter-from,
.fade-text-leave-to {
  opacity: 0;
}

.sidebar.collapsed .nav-item {
  justify-content: center;
  padding: 0.65rem;
}

.sidebar.collapsed .nav-label {
  display: none;
}

.sidebar.collapsed .sidebar-header {
  justify-content: center;
  padding: 1rem 0.5rem;
  flex-direction: column;
  gap: 0.75rem;
}

@media (max-width: 768px) {
  .sidebar {
    transform: translateX(0);
    width: var(--sidebar-width) !important;
  }
  .sidebar.collapsed {
    transform: translateX(-100%);
  }
  .sidebar.collapsed .sidebar-header {
    flex-direction: row;
    padding: 1rem 0.85rem;
    justify-content: space-between;
  }
}
</style>
