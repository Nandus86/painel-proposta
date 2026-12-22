<template>
  <div class="gamification-card glass fade-in">
    <div class="gamification-header">
      <div class="tier-badge-container">
        <div class="tier-badge-icon" :class="currentTier.slug">
          <i :class="currentTier.icon"></i>
        </div>
        <div class="tier-info">
          <div class="tier-label-row">
            <span class="tier-title">{{ currentTier.name }}</span>
            <span class="tier-pill" :class="currentTier.slug">Plano {{ currentTier.planName }}</span>
          </div>
          <span class="tier-subtitle">{{ currentTier.description }}</span>
        </div>
      </div>

      <div class="header-actions">
        <Button
          :label="isEnterprise ? 'Gerenciar Plano' : '⚡ Subir de Nível / Upgrade'"
          icon="pi pi-sparkles"
          size="small"
          class="btn-upgrade-gamification"
          @click="$emit('open-planos')"
        />
      </div>
    </div>

    <!-- Progress & XP Bar -->
    <div class="xp-section">
      <div class="xp-header">
        <div class="xp-title">
          <i class="pi pi-trophy xp-icon"></i>
          <span>Progresso da Conta: <strong>{{ totalXP }} / {{ maxXP }} XP</strong></span>
        </div>
        <span class="xp-percentage">{{ progressPercent }}% Concluído</span>
      </div>

      <div class="xp-bar-track">
        <div class="xp-bar-fill" :style="{ width: `${progressPercent}%` }"></div>
      </div>
    </div>

    <!-- Quests / Missions Grid -->
    <div class="missions-grid">
      <div
        v-for="mission in missions"
        :key="mission.id"
        class="mission-item"
        :class="{ completed: mission.done }"
      >
        <div class="mission-status-icon">
          <i :class="mission.done ? 'pi pi-check' : 'pi pi-circle'"></i>
        </div>
        <div class="mission-details">
          <span class="mission-title">{{ mission.title }}</span>
          <span class="mission-reward">+{{ mission.xp }} XP</span>
        </div>
      </div>
    </div>

    <!-- Limits / Resource Perks Meter -->
    <div class="perks-footer">
      <div class="perk-item">
        <i class="pi pi-file perk-icon"></i>
        <div class="perk-text">
          <span class="perk-label">Propostas & Orçamentos:</span>
          <span class="perk-val">
            {{ propostasCriadas }}p / {{ orcamentosCriados }}o (Limite: {{ maxPropostasLabel }}/mês)
          </span>
        </div>
      </div>

      <div class="perk-item">
        <i class="pi pi-sparkles perk-icon"></i>
        <div class="perk-text">
          <span class="perk-label">Créditos de IA:</span>
          <span class="perk-val">{{ aiCreditsLimit }} / dia</span>
        </div>
      </div>

      <div class="perk-item">
        <i class="pi pi-globe perk-icon"></i>
        <div class="perk-text">
          <span class="perk-label">Domínio Próprio:</span>
          <span class="perk-val" :class="{ active: permiteDominio }">
            {{ permiteDominio ? 'Liberado' : 'Requer Plano Pro' }}
          </span>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed, ref, onMounted, watch } from 'vue'
import { useAuthStore } from '../stores/auth'
import Button from 'primevue/button'
import api from '../services/api'

const props = defineProps({
  metrics: {
    type: Object,
    default: () => ({ total_propostas: 0 }),
  },
})

defineEmits(['open-planos'])

const authStore = useAuthStore()
const planoInfo = ref(null)
const empresaData = ref(null)
const totalServicos = ref(0)
const totalModelos = ref(0)

const tiers = {
  gratuito: {
    slug: 'gratuito',
    name: '🥉 Nível Bronze',
    planName: 'Gratuito',
    icon: 'pi pi-shield',
    description: 'Iniciando sua jornada no fechamento de propostas',
  },
  inicial: {
    slug: 'inicial',
    name: '🥈 Nível Prata',
    planName: 'Inicial',
    icon: 'pi pi-compass',
    description: 'Empresa em aceleração com mais capacidade comercial',
  },
  pro: {
    slug: 'pro',
    name: '🥇 Nível Ouro (PRO)',
    planName: 'Pro',
    icon: 'pi pi-bolt',
    description: 'Alta conversão com domínio próprio e limites ampliados',
  },
  empresarial: {
    slug: 'empresarial',
    name: '💎 Nível Diamante (Black)',
    planName: 'Empresarial',
    icon: 'pi pi-crown',
    description: 'Operação ilimitada de máxima escala e potência comercial',
  },
}

const currentTier = computed(() => {
  const slug = (authStore.empresaPlano || planoInfo.value?.plano || 'gratuito').toLowerCase()
  return tiers[slug] || tiers.gratuito
})

const isEnterprise = computed(() => currentTier.value.slug === 'empresarial')

const propostasCriadas = computed(() => props.metrics?.total_propostas || 0)
const orcamentosCriados = computed(() => props.metrics?.total_orcamentos || 0)

const maxPropostasLabel = computed(() => {
  const max = planoInfo.value?.detalhes?.max_propostas_mes
  return max ? `${max}` : 'Ilimitado'
})

const aiCreditsLimit = computed(() => {
  return planoInfo.value?.detalhes?.ai_credits_limit || (currentTier.value.slug === 'gratuito' ? 20 : 100)
})

const permiteDominio = computed(() => {
  return !!planoInfo.value?.detalhes?.permite_dominio_proprio || ['pro', 'empresarial'].includes(currentTier.value.slug)
})

// Missions
const missions = computed(() => {
  const isUpgraded = currentTier.value.slug !== 'gratuito'
  const hasEmpresaInfo = !!(empresaData.value?.telefone || empresaData.value?.cnpj)
  const hasServicos = totalServicos.value > 0
  const hasModelos = totalModelos.value > 0
  const hasPropostasOrOrcamentos = propostasCriadas.value > 0 || orcamentosCriados.value > 0

  return [
    { id: 'empresa', title: 'Completar dados da empresa', xp: 20, done: hasEmpresaInfo },
    { id: 'servicos', title: 'Cadastrar produtos ou serviços', xp: 20, done: hasServicos },
    { id: 'modelos', title: 'Personalizar modelo de proposta', xp: 20, done: hasModelos },
    { id: 'proposta', title: 'Criar 1ª proposta ou orçamento', xp: 20, done: hasPropostasOrOrcamentos },
    { id: 'upgrade', title: 'Desbloquear plano superior', xp: 50, done: isUpgraded },
  ]
})

const maxXP = computed(() => {
  return missions.value.reduce((acc, m) => acc + m.xp, 0)
})

const totalXP = computed(() => {
  return missions.value.filter((m) => m.done).reduce((acc, m) => acc + m.xp, 0)
})

const progressPercent = computed(() => {
  if (!maxXP.value) return 0
  return Math.min(100, Math.round((totalXP.value / maxXP.value) * 100))
})

async function fetchGamificationData() {
  try {
    const [pRes, empRes, sRes, mRes] = await Promise.allSettled([
      api.get('/api/planos/me/atual'),
      api.get('/api/empresas/me'),
      api.get('/api/servicos?limit=1'),
      api.get('/api/modelos?limit=1'),
    ])

    if (pRes.status === 'fulfilled') planoInfo.value = pRes.value.data
    if (empRes.status === 'fulfilled') empresaData.value = empRes.value.data
    if (sRes.status === 'fulfilled') totalServicos.value = sRes.value.data?.total || sRes.value.data?.length || 0
    if (mRes.status === 'fulfilled') totalModelos.value = mRes.value.data?.total || mRes.value.data?.length || 0
  } catch (e) {
    console.error('Erro ao carregar dados de gamificação:', e)
  }
}

watch(
  () => authStore.empresaPlano,
  () => {
    fetchGamificationData()
  }
)

onMounted(() => {
  fetchGamificationData()
})

defineExpose({
  refresh: fetchGamificationData,
})
</script>

<style scoped>
.gamification-card {
  background: var(--glass-bg);
  border: 1px solid var(--border-color);
  border-radius: var(--border-radius-md);
  padding: 1.5rem;
  display: flex;
  flex-direction: column;
  gap: 1.15rem;
  backdrop-filter: blur(20px);
  -webkit-backdrop-filter: blur(20px);
  position: relative;
  overflow: hidden;
  box-shadow: var(--glass-shadow);
}

.gamification-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  flex-wrap: wrap;
  gap: 1rem;
}

.tier-badge-container {
  display: flex;
  align-items: center;
  gap: 0.9rem;
}

.tier-badge-icon {
  width: 44px;
  height: 44px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 1.25rem;
  flex-shrink: 0;
}

.tier-badge-icon.gratuito {
  background: var(--surface-200);
  color: var(--text-secondary);
}
.tier-badge-icon.inicial {
  background: rgba(0, 99, 122, 0.14);
  color: #00637A;
}
.tier-badge-icon.pro {
  background: rgba(var(--primary-rgb), 0.14);
  color: var(--primary-500);
}
.tier-badge-icon.empresarial {
  background: var(--warning-container);
  color: var(--on-warning-container);
}

:global(html.dark) .tier-badge-icon.pro {
  background: rgba(130, 180, 255, 0.18);
  color: #82B4FF;
}
:global(html.dark) .tier-badge-icon.inicial {
  color: #7BD3EA;
}

.tier-info {
  display: flex;
  flex-direction: column;
  gap: 0.15rem;
}

.tier-label-row {
  display: flex;
  align-items: center;
  gap: 0.55rem;
  flex-wrap: wrap;
}

.tier-title {
  font-family: var(--font-headline);
  font-size: 1.1rem;
  font-weight: 600;
  color: var(--text-primary);
  letter-spacing: -0.02em;
}

.tier-pill {
  font-size: 0.72rem;
  font-weight: 500;
  padding: 0.15rem 0.6rem;
  border-radius: 9999px;
  background: var(--surface-100);
  color: var(--text-secondary);
  border: 1px solid var(--border-color);
}

.tier-pill.pro {
  background: rgba(var(--primary-rgb), 0.12);
  color: var(--primary-500);
  border-color: rgba(var(--primary-rgb), 0.24);
}

:global(html.dark) .tier-pill.pro {
  color: #82B4FF;
  background: rgba(130, 180, 255, 0.16);
}

.tier-pill.empresarial {
  background: var(--warning-container);
  color: var(--on-warning-container);
  border-color: transparent;
}

.tier-subtitle {
  font-size: 0.82rem;
  color: var(--text-secondary);
}

.btn-upgrade-gamification {
  background: var(--primary-500) !important;
  border: none !important;
  color: #ffffff !important;
  font-weight: 500 !important;
  padding: 0.5rem 1rem !important;
  border-radius: var(--border-radius) !important;
  box-shadow: var(--shadow-sm) !important;
}

.btn-upgrade-gamification:hover {
  background: var(--primary-600) !important;
}

.xp-section {
  display: flex;
  flex-direction: column;
  gap: 0.4rem;
}

.xp-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 0.82rem;
  font-variant-numeric: tabular-nums;
}

.xp-title {
  display: flex;
  align-items: center;
  gap: 0.4rem;
  color: var(--text-secondary);
}

.xp-icon {
  color: var(--primary-500);
}

:global(html.dark) .xp-icon {
  color: #82B4FF;
}

.xp-percentage {
  font-weight: 600;
  color: var(--primary-500);
}

:global(html.dark) .xp-percentage {
  color: #82B4FF;
}

.xp-bar-track {
  width: 100%;
  height: 6px;
  background: var(--surface-200);
  border-radius: 9999px;
  overflow: hidden;
}

.xp-bar-fill {
  height: 100%;
  background: var(--primary-500);
  border-radius: 9999px;
  transition: width 0.5s cubic-bezier(0.16, 1, 0.3, 1);
}

:global(html.dark) .xp-bar-fill {
  background: #82B4FF;
}

.missions-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
  gap: 0.6rem;
}

.mission-item {
  background: var(--surface-100);
  border: 1px solid var(--border-color);
  border-radius: var(--border-radius-sm);
  padding: 0.55rem 0.75rem;
  display: flex;
  align-items: center;
  gap: 0.6rem;
  transition: border-color var(--transition-fast), background-color var(--transition-fast);
}

.mission-item.completed {
  border-color: rgba(22, 121, 74, 0.25);
  background: var(--success-container);
}

.mission-status-icon {
  width: 20px;
  height: 20px;
  border-radius: 9999px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 0.65rem;
  flex-shrink: 0;
  background: var(--surface-200);
  color: var(--text-muted);
}

.mission-item.completed .mission-status-icon {
  background: var(--success-500);
  color: #ffffff;
}

.mission-details {
  display: flex;
  flex-direction: column;
  min-width: 0;
}

.mission-title {
  font-size: 0.76rem;
  color: var(--text-secondary);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.mission-item.completed .mission-title {
  color: var(--on-success-container);
  font-weight: 500;
}

.mission-reward {
  font-family: var(--font-mono);
  font-size: 0.68rem;
  color: var(--text-muted);
  font-weight: 500;
}

.mission-item.completed .mission-reward {
  color: var(--on-success-container);
  opacity: 0.85;
}

.perks-footer {
  display: flex;
  align-items: center;
  gap: 1.5rem;
  padding-top: 0.75rem;
  border-top: 1px solid var(--border-color);
  flex-wrap: wrap;
}

.perk-item {
  display: flex;
  align-items: center;
  gap: 0.45rem;
}

.perk-icon {
  color: var(--primary-500);
  font-size: 0.9rem;
}

:global(html.dark) .perk-icon {
  color: #82B4FF;
}

.perk-text {
  display: flex;
  align-items: center;
  gap: 0.35rem;
  font-size: 0.8rem;
  font-variant-numeric: tabular-nums;
}

.perk-label {
  color: var(--text-muted);
}

.perk-val {
  font-weight: 600;
  color: var(--text-primary);
}

.perk-val.active {
  color: var(--success-500);
}

:global(html.dark) .perk-val.active {
  color: #86EFAC;
}

@media (max-width: 768px) {
  .gamification-header {
    flex-direction: column;
    align-items: flex-start;
  }
  .btn-upgrade-gamification {
    width: 100%;
  }
  .perks-footer {
    gap: 0.75rem;
  }
}
</style>
