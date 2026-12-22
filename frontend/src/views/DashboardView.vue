<template>
  <div class="dashboard fade-in">
    <!-- Gamification & Tier System -->
    <GamificationCard
      ref="gamificationRef"
      :metrics="metrics"
      @open-planos="showPlanosModal = true"
    />

    <!-- Quick Actions & Period Filter -->
    <div class="dashboard-filters">
      <div class="filter-quick-actions">
        <router-link to="/propostas/nova" class="action-btn primary">
          <i class="pi pi-plus"></i>
          <span>Nova proposta</span>
        </router-link>
        <router-link to="/orcamentos/novo" class="action-btn secondary">
          <i class="pi pi-calculator"></i>
          <span>Novo orçamento</span>
        </router-link>
      </div>

      <div class="filter-actions">
        <select v-model="selectedPeriod" class="custom-select period-select" aria-label="Selecionar período" @change="fetchDashboardData">
          <option value="tudo">Todo o período</option>
          <option value="hoje">Hoje</option>
          <option value="7dias">Últimos 7 dias</option>
          <option value="30dias">Últimos 30 dias</option>
          <option value="mes_atual">Este mês</option>
          <option value="ano_atual">Este ano</option>
        </select>
      </div>
    </div>

    <div v-if="metricsError" class="dashboard-error" role="alert">
      <i class="pi pi-exclamation-triangle"></i>
      <span>Não foi possível carregar os indicadores. Verifique sua conexão.</span>
      <button class="text-btn" @click="fetchMetrics">Tentar novamente</button>
    </div>

    <!-- KPI Stats Grid (3-col Desktop / 2-col Tablet / 1-col Mobile) -->
    <section aria-label="Indicadores principais" class="stats-grid">
      <article class="stat-card">
        <header class="card-header">
          <span class="stat-label">Propostas preparadas</span>
          <i class="pi pi-file stat-icon primary"></i>
        </header>
        <div class="stat-body">
          <p class="stat-value tabular-nums">{{ metrics.total_propostas }}</p>
          <p class="stat-sub">Propostas comerciais geradas</p>
        </div>
      </article>

      <article class="stat-card">
        <header class="card-header">
          <span class="stat-label">Orçamentos criados</span>
          <i class="pi pi-calculator stat-icon secondary"></i>
        </header>
        <div class="stat-body">
          <p class="stat-value tabular-nums">{{ metrics.total_orcamentos }}</p>
          <p class="stat-sub">Orçamentos detalhados</p>
        </div>
      </article>

      <article class="stat-card">
        <header class="card-header">
          <span class="stat-label">Visualizações</span>
          <i class="pi pi-eye stat-icon tertiary"></i>
        </header>
        <div class="stat-body">
          <p class="stat-value tabular-nums">{{ metrics.total_visualizacoes }}</p>
          <p class="stat-sub">Aberturas por clientes</p>
        </div>
      </article>

      <article class="stat-card">
        <header class="card-header">
          <span class="stat-label">Negociações pendentes</span>
          <i class="pi pi-clock stat-icon warning"></i>
        </header>
        <div class="stat-body">
          <p class="stat-value tabular-nums">{{ metrics.pagamentos_pendentes }}</p>
          <p class="stat-sub tabular-nums">
            Total: <strong>{{ formatCurrency(metrics.pagamentos_pendentes_valor) }}</strong>
          </p>
        </div>
      </article>

      <article class="stat-card">
        <header class="card-header">
          <span class="stat-label">Vendas fechadas</span>
          <i class="pi pi-check-circle stat-icon success"></i>
        </header>
        <div class="stat-body">
          <p class="stat-value tabular-nums">{{ metrics.vendas_fechadas }}</p>
          <p class="stat-sub tabular-nums">
            Conversão: <strong>{{ metrics.taxa_conversao }}%</strong>
          </p>
        </div>
      </article>

      <article class="stat-card">
        <header class="card-header">
          <span class="stat-label">Receita total</span>
          <i class="pi pi-chart-line stat-icon success"></i>
        </header>
        <div class="stat-body">
          <p class="stat-value revenue tabular-nums">{{ formatCurrency(metrics.receita_total) }}</p>
          <p class="stat-sub tabular-nums">
            Ticket médio: <strong>{{ formatCurrency(metrics.ticket_medio) }}</strong>
          </p>
        </div>
      </article>
    </section>

    <!-- Recent Activity Section -->
    <section aria-label="Atividade recente" class="recent-activity">
      <div class="activity-header">
        <div class="header-title-group">
          <h3>Atividade recente</h3>
          <span v-if="activities.length > 0" class="activity-counter tabular-nums">
            {{ activities.length }} {{ activities.length === 1 ? 'item' : 'itens' }}
          </span>
        </div>

        <div class="activity-actions">
          <div class="filter-tabs" role="tablist" aria-label="Filtrar atividades">
            <button role="tab" :aria-selected="!onlyMeFilter" :class="{ active: !onlyMeFilter }" @click="setOnlyMe(false)">
              Todos
            </button>
            <button role="tab" :aria-selected="onlyMeFilter" :class="{ active: onlyMeFilter }" @click="setOnlyMe(true)">
              Somente os meus
            </button>
          </div>

          <button class="text-btn" @click="fetchActivities" title="Recarregar atividades">
            <i class="pi pi-refresh"></i>
            <span>Atualizar</span>
          </button>

          <button class="collapse-btn" @click="showActivities = !showActivities">
            <i :class="showActivities ? 'pi pi-angle-up' : 'pi pi-angle-down'"></i>
            <span>{{ showActivities ? 'Ocultar' : 'Exibir' }}</span>
          </button>
        </div>
      </div>

      <!-- Activity Content -->
      <div v-show="showActivities" class="activity-container">
        <div v-if="loadingActivities" class="activity-loading">
          <i class="pi pi-spin pi-spinner"></i>
          <span>Carregando histórico...</span>
        </div>

        <div v-else-if="activities.length > 0" class="activity-list">
          <div
            v-for="item in activities"
            :key="item.tipo + '-' + item.id"
            class="activity-row"
            @click="$router.push(item.link)"
          >
            <div class="activity-left">
              <div class="activity-type-badge" :class="item.tipo">
                <i :class="item.tipo === 'proposta' ? 'pi pi-file' : 'pi pi-calculator'"></i>
              </div>
              <div class="activity-main-info">
                <div class="activity-title-line">
                  <span class="activity-number">#{{ item.numero }}</span>
                  <span class="activity-title">{{ item.titulo }}</span>
                </div>
                <div class="activity-meta">
                  <span>{{ item.cliente_nome }}</span>
                  <span class="dot" aria-hidden="true">·</span>
                  <span>{{ item.usuario_nome }}</span>
                  <span class="dot" aria-hidden="true">·</span>
                  <span>{{ formatRelativeTime(item.data) }}</span>
                </div>
              </div>
            </div>

            <div class="activity-right">
              <span class="status-tag" :class="item.status">{{ formatStatus(item.status) }}</span>
              <span class="activity-price tabular-nums">{{ formatCurrency(item.valor_total) }}</span>
              <i class="pi pi-chevron-right arrow-icon" aria-hidden="true"></i>
            </div>
          </div>
        </div>

        <div v-else class="activity-empty">
          <i class="pi pi-inbox empty-icon"></i>
          <p>Ainda não há atividade no período selecionado.</p>
          <div class="empty-actions">
            <router-link to="/propostas/nova" class="action-btn primary small">
              <i class="pi pi-plus"></i> Criar proposta
            </router-link>
            <router-link to="/orcamentos/novo" class="action-btn secondary small">
              <i class="pi pi-calculator"></i> Criar orçamento
            </router-link>
          </div>
        </div>
      </div>
    </section>

    <!-- Modal de Planos -->
    <PlanosModal
      v-model:visible="showPlanosModal"
      @plano-alterado="onPlanoAlterado"
    />
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue';
import api from '@/services/api';
import GamificationCard from '@/components/GamificationCard.vue';
import PlanosModal from '@/components/PlanosModal.vue';

const gamificationRef = ref(null);
const showPlanosModal = ref(false);

const selectedPeriod = ref('tudo');
const metricsError = ref(false);
const onlyMeFilter = ref(false);
const showActivities = ref(true);
const loadingActivities = ref(false);
const activities = ref([]);

const metrics = ref({
  total_propostas: 0,
  total_orcamentos: 0,
  total_visualizacoes: 0,
  pagamentos_pendentes: 0,
  pagamentos_pendentes_valor: 0,
  solicitacoes_retorno: 0,
  vendas_fechadas: 0,
  receita_total: 0,
  taxa_conversao: 0,
  ticket_medio: 0,
});

const formatCurrency = (val) => {
  const num = Number(val) || 0;
  return new Intl.NumberFormat('pt-BR', { style: 'currency', currency: 'BRL' }).format(num);
};

const formatStatus = (st) => {
  const map = {
    rascunho: 'Rascunho',
    enviada: 'Enviada',
    enviado: 'Enviado',
    em_analise: 'Em análise',
    aceita: 'Aceita',
    aprovado: 'Aprovado',
    rejeitada: 'Rejeitada',
    rejeitado: 'Rejeitado',
    vencida: 'Vencida',
    vencido: 'Vencido',
  };
  return map[st] || (st ? st.charAt(0).toUpperCase() + st.slice(1) : 'Pendente');
};

const formatRelativeTime = (dateStr) => {
  if (!dateStr) return 'Recente';
  const date = new Date(dateStr);
  const now = new Date();
  const diffSec = Math.floor((now - date) / 1000);

  if (diffSec < 60) return 'Agora mesmo';
  if (diffSec < 3600) return `${Math.floor(diffSec / 60)} min atrás`;
  if (diffSec < 86400) return `${Math.floor(diffSec / 3600)}h atrás`;
  if (diffSec < 172800) return 'Ontem';
  return date.toLocaleDateString('pt-BR');
};

const fetchMetrics = async () => {
  metricsError.value = false;
  try {
    const res = await api.get('/api/dashboard/metrics', { params: { periodo: selectedPeriod.value } });
    if (res.data) {
      metrics.value = res.data;
    }
  } catch (error) {
    metricsError.value = true;
  }
};

const fetchActivities = async () => {
  loadingActivities.value = true;
  try {
    const res = await api.get(`/api/dashboard/activities?only_me=${onlyMeFilter.value}&limit=15`);
    if (res.data) {
      activities.value = res.data;
    }
  } catch (error) {
    console.error('Erro ao carregar atividades recentes:', error);
    activities.value = [];
  } finally {
    loadingActivities.value = false;
  }
};

const setOnlyMe = (val) => {
  onlyMeFilter.value = val;
  fetchActivities();
};

const fetchDashboardData = () => {
  fetchMetrics();
  fetchActivities();
};

const onPlanoAlterado = () => {
  fetchDashboardData();
  if (gamificationRef.value?.refresh) {
    gamificationRef.value.refresh();
  }
};

onMounted(() => {
  fetchDashboardData();
});
</script>

<style scoped>
.dashboard {
  display: flex;
  flex-direction: column;
  gap: 1.5rem;
  padding-bottom: 2.5rem;
}

/* Quick Actions & Period Filter */
.dashboard-filters {
  display: flex;
  justify-content: space-between;
  align-items: center;
  flex-wrap: wrap;
  gap: 1rem;
}

.filter-quick-actions {
  display: flex;
  align-items: center;
  gap: 0.6rem;
}

.action-btn {
  display: inline-flex;
  align-items: center;
  gap: 0.45rem;
  padding: 0.55rem 1rem;
  border-radius: var(--border-radius);
  font-size: 0.875rem;
  font-weight: 500;
  text-decoration: none;
  transition: transform var(--transition-fast), background-color var(--transition-fast), border-color var(--transition-fast);
  cursor: pointer;
}

.action-btn:active {
  transform: scale(0.98);
}

.action-btn.primary {
  background: var(--primary-500);
  color: #ffffff;
  box-shadow: var(--shadow-sm);
}

.action-btn.primary:hover {
  background: var(--primary-600);
  color: #ffffff;
}

.action-btn.secondary {
  background: var(--glass-bg);
  backdrop-filter: blur(12px);
  -webkit-backdrop-filter: blur(12px);
  border: 1px solid var(--border-color);
  color: var(--text-primary);
}

.action-btn.secondary:hover {
  background: var(--bg-card-hover);
  border-color: var(--border-color-hover);
}

.action-btn.small {
  padding: 0.4rem 0.85rem;
  font-size: 0.8rem;
}

.filter-actions {
  display: flex;
  gap: 0.75rem;
  align-items: center;
}

.custom-select {
  background: var(--glass-bg);
  backdrop-filter: blur(12px);
  -webkit-backdrop-filter: blur(12px);
  color: var(--text-primary);
  border: 1px solid var(--border-color);
  padding: 0.5rem 0.9rem;
  border-radius: var(--border-radius-sm);
  outline: none;
  cursor: pointer;
  font-family: var(--font-body);
  font-size: 0.82rem;
  font-weight: 500;
  transition: border-color var(--transition-fast), box-shadow var(--transition-fast);
}

.custom-select:hover,
.custom-select:focus {
  border-color: var(--primary-500);
  box-shadow: 0 0 0 3px rgba(var(--primary-rgb), 0.14);
}

/* KPI Stats Grid */
.stats-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 1rem;
}

.stat-card {
  background: var(--glass-bg);
  backdrop-filter: blur(20px);
  -webkit-backdrop-filter: blur(20px);
  border: 1px solid var(--border-color);
  border-radius: var(--border-radius-md);
  padding: 1.35rem 1.5rem;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  gap: 0.65rem;
  box-shadow: var(--glass-shadow);
  transition: background-color var(--transition-fast), border-color var(--transition-fast);
}

.stat-card:hover {
  background: var(--bg-card-hover);
  border-color: var(--border-color-hover);
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 0.5rem;
}

.stat-label {
  font-size: 0.8rem;
  font-weight: 500;
  color: var(--text-secondary);
}

.stat-icon {
  font-size: 1rem;
  color: var(--text-muted);
}

.stat-icon.primary { color: var(--primary-500); }
.stat-icon.secondary { color: var(--text-secondary); }
.stat-icon.tertiary { color: var(--accent-cyan); }
.stat-icon.warning { color: var(--warning-500); }
.stat-icon.success { color: var(--success-500); }

:global(html.dark) .stat-icon.primary { color: #82B4FF; }
:global(html.dark) .stat-icon.tertiary { color: #7BD3EA; }
:global(html.dark) .stat-icon.warning { color: #FCD34D; }
:global(html.dark) .stat-icon.success { color: #86EFAC; }

.stat-value {
  font-family: var(--font-headline);
  font-size: 1.75rem;
  font-weight: 600;
  line-height: 1.2;
  color: var(--text-primary);
  letter-spacing: -0.02em;
}

.stat-value.revenue {
  color: var(--success-500);
}

:global(html.dark) .stat-value.revenue {
  color: #86EFAC;
}

.stat-sub {
  font-size: 0.78rem;
  color: var(--text-muted);
  margin-top: 0.25rem;
}

.stat-sub strong {
  color: var(--text-primary);
  font-weight: 600;
}

/* Recent Activity */
.recent-activity {
  background: var(--glass-bg);
  backdrop-filter: blur(20px);
  -webkit-backdrop-filter: blur(20px);
  border: 1px solid var(--border-color);
  border-radius: var(--border-radius-md);
  box-shadow: var(--glass-shadow);
  overflow: hidden;
}

.activity-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 1.15rem 1.5rem;
  border-bottom: 1px solid var(--border-color);
  flex-wrap: wrap;
  gap: 0.85rem;
}

.header-title-group {
  display: flex;
  align-items: center;
  gap: 0.6rem;
}

.header-title-group h3 {
  font-family: var(--font-headline);
  margin: 0;
  font-size: 1.05rem;
  font-weight: 600;
  color: var(--text-primary);
}

.activity-counter {
  font-size: 0.72rem;
  font-weight: 500;
  background: var(--surface-100);
  color: var(--text-secondary);
  padding: 0.15rem 0.55rem;
  border-radius: 9999px;
  border: 1px solid var(--border-color);
}

.activity-actions {
  display: flex;
  align-items: center;
  gap: 0.6rem;
  flex-wrap: wrap;
}

.filter-tabs {
  display: flex;
  background: var(--surface-100);
  border-radius: 9999px;
  padding: 3px;
  border: 1px solid var(--border-color);
}

.filter-tabs button {
  background: transparent;
  border: none;
  color: var(--text-secondary);
  padding: 0.3rem 0.75rem;
  border-radius: 9999px;
  cursor: pointer;
  font-size: 0.78rem;
  font-weight: 500;
  transition: background-color var(--transition-fast), color var(--transition-fast), box-shadow var(--transition-fast);
}

.filter-tabs button.active {
  background: var(--surface-0);
  color: var(--text-primary);
  box-shadow: var(--shadow-sm);
}

:global(html.dark) .filter-tabs button.active {
  background: var(--surface-300);
  color: var(--text-primary);
}

.text-btn {
  background: transparent;
  border: none;
  color: var(--text-secondary);
  cursor: pointer;
  font-size: 0.8rem;
  font-weight: 500;
  display: flex;
  align-items: center;
  gap: 0.35rem;
  padding: 0.35rem 0.6rem;
  border-radius: var(--border-radius-sm);
  transition: background-color var(--transition-fast), color var(--transition-fast);
}

.text-btn:hover {
  color: var(--text-primary);
  background: rgba(var(--primary-rgb), 0.06);
}

.collapse-btn {
  background: var(--glass-bg);
  border: 1px solid var(--border-color);
  color: var(--text-primary);
  padding: 0.35rem 0.75rem;
  border-radius: var(--border-radius-sm);
  cursor: pointer;
  display: flex;
  align-items: center;
  gap: 0.35rem;
  font-size: 0.8rem;
  font-weight: 500;
  transition: background-color var(--transition-fast), border-color var(--transition-fast);
}

.collapse-btn:hover {
  background: var(--bg-card-hover);
  border-color: var(--border-color-hover);
}

.activity-list {
  display: flex;
  flex-direction: column;
}

.activity-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0.9rem 1.5rem;
  border-bottom: 1px solid var(--border-color);
  cursor: pointer;
  transition: background-color var(--transition-fast);
}

.activity-row:last-child {
  border-bottom: none;
}

.activity-row:hover {
  background: rgba(var(--primary-rgb), 0.045);
}

.activity-left {
  display: flex;
  align-items: center;
  gap: 0.85rem;
  min-width: 0;
}

.activity-type-badge {
  width: 36px;
  height: 36px;
  border-radius: 10px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 0.95rem;
  flex-shrink: 0;
}

.activity-type-badge.proposta {
  background: rgba(var(--primary-rgb), 0.1);
  color: var(--primary-500);
}

:global(html.dark) .activity-type-badge.proposta {
  background: rgba(130, 180, 255, 0.15);
  color: #82B4FF;
}

.activity-type-badge.orcamento {
  background: var(--success-container);
  color: var(--on-success-container);
}

.activity-main-info {
  display: flex;
  flex-direction: column;
  gap: 0.2rem;
  min-width: 0;
}

.activity-title-line {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  min-width: 0;
}

.activity-number {
  font-family: var(--font-mono);
  font-size: 0.72rem;
  font-weight: 500;
  font-variant-numeric: tabular-nums;
  color: var(--primary-500);
  background: rgba(var(--primary-rgb), 0.1);
  padding: 0.12rem 0.4rem;
  border-radius: 6px;
  flex-shrink: 0;
}

:global(html.dark) .activity-number {
  color: #82B4FF;
  background: rgba(130, 180, 255, 0.15);
}

.activity-title {
  font-size: 0.9rem;
  font-weight: 600;
  color: var(--text-primary);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.activity-meta {
  display: flex;
  align-items: center;
  gap: 0.35rem;
  font-size: 0.76rem;
  color: var(--text-muted);
  flex-wrap: wrap;
}

.dot {
  opacity: 0.6;
}

.activity-right {
  display: flex;
  align-items: center;
  gap: 1rem;
  flex-shrink: 0;
}

.status-tag {
  font-size: 0.72rem;
  font-weight: 500;
  padding: 0.2rem 0.65rem;
  border-radius: 9999px;
}

.status-tag.rascunho {
  background: var(--surface-100);
  color: var(--text-secondary);
  border: 1px solid var(--border-color);
}
.status-tag.enviada,
.status-tag.enviado {
  background: rgba(var(--primary-rgb), 0.12);
  color: var(--primary-500);
}
:global(html.dark) .status-tag.enviada,
:global(html.dark) .status-tag.enviado {
  background: rgba(130, 180, 255, 0.18);
  color: #82B4FF;
}
.status-tag.em_analise {
  background: var(--warning-container);
  color: var(--on-warning-container);
}
.status-tag.aceita,
.status-tag.aprovado {
  background: var(--success-container);
  color: var(--on-success-container);
}
.status-tag.rejeitada,
.status-tag.rejeitado {
  background: var(--danger-container);
  color: var(--on-danger-container);
}
.status-tag.vencida,
.status-tag.vencido {
  background: var(--surface-200);
  color: var(--text-muted);
}

.activity-price {
  font-size: 0.92rem;
  font-weight: 600;
  color: var(--text-primary);
  min-width: 100px;
  text-align: right;
}

.arrow-icon {
  font-size: 0.75rem;
  color: var(--text-muted);
}

.activity-empty {
  padding: 3.5rem 1.5rem;
  text-align: center;
  color: var(--text-muted);
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 0.75rem;
}

.empty-icon {
  font-size: 2.25rem;
  color: var(--text-muted);
  opacity: 0.5;
}

.empty-actions {
  display: flex;
  gap: 0.6rem;
  margin-top: 0.4rem;
}

.activity-loading {
  padding: 3rem;
  text-align: center;
  color: var(--text-muted);
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 0.6rem;
  font-size: 0.9rem;
}

@media (max-width: 1024px) {
  .stats-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}

@media (max-width: 768px) {
  .stats-grid {
    grid-template-columns: 1fr;
  }
  .dashboard-filters {
    flex-direction: column;
    align-items: stretch;
  }
  .filter-quick-actions,
  .filter-actions {
    width: 100%;
    justify-content: space-between;
  }
  .action-btn {
    flex: 1;
    justify-content: center;
  }
  .activity-row {
    flex-direction: column;
    align-items: flex-start;
    gap: 0.65rem;
    padding: 0.9rem 1.1rem;
  }
  .activity-right {
    width: 100%;
    justify-content: space-between;
  }
}

.dashboard-error {
  display: flex;
  align-items: center;
  gap: 0.75rem;
  padding: 0.85rem 1rem;
  border-radius: var(--border-radius-sm);
  background: var(--danger-container);
  border: 1px solid rgba(168, 56, 54, 0.2);
  color: var(--on-danger-container);
  font-size: 0.875rem;
}

.dashboard-error .text-btn {
  margin-left: auto;
  color: inherit;
}
</style>
