<template>
  <aside class="sidebar" :class="{ collapsed }">
    <!-- Logo -->
    <div class="sidebar-header">
      <div class="logo" @click="$router.push('/admin')">
        <div class="logo-icon admin-icon">
          <i class="pi pi-globe"></i>
        </div>
        <transition name="fade-text">
          <div v-if="!collapsed" class="logo-text">
            <span class="logo-title">{{ APP_NAME }}</span>
            <span class="logo-subtitle">SUPER ADMIN</span>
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
        <span v-if="!collapsed" class="nav-label">SISTEMA</span>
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
      
      <!-- Back to Normal App -->
      <div class="nav-section mt-4">
        <router-link to="/" class="nav-item nav-item-back">
          <i class="pi pi-arrow-left"></i>
          <transition name="fade-text">
            <span v-if="!collapsed" class="nav-text">Voltar ao App</span>
          </transition>
        </router-link>
      </div>
    </nav>

    <!-- Footer -->
    <div class="sidebar-footer">
      <div v-if="!collapsed" class="version-badge">v{{ APP_VERSION }}</div>
    </div>
  </aside>
</template>

<script setup>
import { useRoute } from 'vue-router'
import { computed } from 'vue'
import { APP_NAME, APP_VERSION } from '../../config/branding'

const props = defineProps({
  collapsed: Boolean,
})

defineEmits(['toggle'])

const route = useRoute()

const navItems = computed(() => {
  return [
    { path: '/admin', icon: 'pi pi-chart-bar', label: 'Dashboard' },
    { path: '/admin/empresas', icon: 'pi pi-building', label: 'Gestão de Empresas' },
    { path: '/admin/configuracoes', icon: 'pi pi-cog', label: 'Configurações Globais' },
  ]
})

function isActive(path) {
  if (path === '/admin') return route.path === '/admin'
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

.logo-icon.admin-icon {
  width: 34px;
  height: 34px;
  border-radius: 10px;
  background: #0B2545;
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
  font-size: 0.65rem;
  color: var(--danger-500);
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.08em;
}

:global(html.dark) .logo-subtitle {
  color: #FFB3AE;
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
  font-size: 0.68rem;
  font-weight: 600;
  color: var(--text-muted);
  letter-spacing: 0.08em;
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
}

.nav-item:hover {
  background: rgba(var(--primary-rgb), 0.06);
  color: var(--text-primary);
}

.nav-item.active {
  background: rgba(168, 56, 54, 0.12);
  color: var(--danger-500);
  font-weight: 600;
}

:global(html.dark) .nav-item.active {
  background: rgba(255, 179, 174, 0.14);
  color: #FFB3AE;
}

.nav-item i {
  font-size: 1rem;
  width: 20px;
  text-align: center;
  flex-shrink: 0;
}

.nav-item-back {
  color: var(--text-muted);
}

.nav-text {
  font-size: 0.875rem;
  font-weight: 500;
}

.sidebar-footer {
  padding: 0.75rem 1rem;
  border-top: 1px solid var(--border-color);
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
  flex-direction: column;
  justify-content: center;
  gap: 0.5rem;
  padding: 1rem 0.5rem;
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
