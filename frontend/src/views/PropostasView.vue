<template>
  <div class="propostas-view fade-in">
    <div class="page-header mb-4">
      <div class="header-info">
        <h2 class="m-0">Propostas comerciais</h2>
        <p class="text-muted">Acompanhe envios, visualizações dos clientes e aceites em tempo real.</p>
      </div>
      <div class="header-actions">
        <Button label="Nova Proposta" icon="pi pi-plus" class="shadow-glow" @click="handleNovoClick" :loading="checkLoading" />
        <Popover ref="reqPopover">
          <div class="p-3" style="max-width: 320px">
            <h3 class="text-sm font-bold mb-2"><i class="pi pi-exclamation-triangle text-orange-500 mr-2"></i>Ação Necessária</h3>
            <p class="text-sm mb-3 text-color-secondary">Para criar uma proposta, você precisa antes:</p>
            <ul class="pl-3 m-0 text-sm mb-3">
              <li v-if="!checks.clientes" class="text-red-500 font-medium mb-1">Cadastrar pelo menos 1 Cliente</li>
              <li v-if="!checks.categorias" class="text-red-500 font-medium mb-1">Cadastrar pelo menos 1 Categoria</li>
              <li v-if="!checks.servicos" class="text-red-500 font-medium mb-1">Cadastrar pelo menos 1 Produto/Serviço</li>
              <li v-if="!checks.modelos" class="text-red-500 font-medium">Criar pelo menos 1 Modelo de Proposta</li>
            </ul>
          </div>
        </Popover>
      </div>
    </div>

    <!-- Summary Strip -->
    <section aria-label="Resumo de propostas" class="summary-strip">
      <article class="summary-card">
        <div class="summary-top">
          <span class="summary-label">Em aberto</span>
          <i class="pi pi-send summary-icon primary"></i>
        </div>
        <p class="summary-value tabular-nums">{{ formatCurrency(summaryStats.abertoValor) }}</p>
        <span class="summary-sub tabular-nums">{{ summaryStats.abertoCount }} propostas enviadas</span>
      </article>
      <article class="summary-card">
        <div class="summary-top">
          <span class="summary-label">Aprovadas</span>
          <i class="pi pi-check-circle summary-icon success"></i>
        </div>
        <p class="summary-value tabular-nums">{{ formatCurrency(summaryStats.aprovadasValor) }}</p>
        <span class="summary-sub success tabular-nums">{{ summaryStats.aprovadasCount }} fechadas</span>
      </article>
      <article class="summary-card">
        <div class="summary-top">
          <span class="summary-label">Rascunhos</span>
          <i class="pi pi-file-edit summary-icon warning"></i>
        </div>
        <p class="summary-value tabular-nums">{{ summaryStats.rascunhosCount }}</p>
        <span class="summary-sub">Em elaboração</span>
      </article>
      <article class="summary-card">
        <div class="summary-top">
          <span class="summary-label">Valor total</span>
          <i class="pi pi-chart-line summary-icon"></i>
        </div>
        <p class="summary-value tabular-nums">{{ formatCurrency(summaryStats.totalValor) }}</p>
        <span class="summary-sub tabular-nums">{{ propostas.length }} propostas listadas</span>
      </article>
    </section>

    <!-- Desktop Table View -->
    <div class="desktop-table-container">
      <div class="table-card glass">
        <DataTable 
          :value="propostas" 
          :loading="loading" 
          stripedRows 
          responsiveLayout="scroll" 
          class="custom-table"
        >
          <template #header>
            <div class="flex justify-content-between align-items-center table-header-wrapper">
              <div class="table-title">Todas as Propostas</div>
              <span class="p-input-icon-left search-icon-wrapper">
                <i class="pi pi-search" />
                <InputText v-model="filters.search" placeholder="Pesquisar..." @input="fetchPropostas" class="search-input" />
              </span>
            </div>
          </template>

          <Column field="numero" header="Nº" sortable style="width: 100px">
            <template #body="{ data }">
              <span class="numero-badge">#{{ data.numero }}</span>
            </template>
          </Column>
          
          <Column field="titulo" header="Título" sortable>
            <template #body="{ data }">
              <div class="font-bold text-primary">{{ data.titulo }}</div>
            </template>
          </Column>
          
          <Column field="cliente_nome" header="Cliente" sortable></Column>
          
          <Column field="valor_total" header="Valor Total" sortable>
            <template #body="{ data }">
              <span class="font-bold">{{ formatCurrency(data.valor_total) }}</span>
            </template>
          </Column>
          
          <Column field="status" header="Status" sortable>
            <template #body="{ data }">
              <Tag :value="statusLabel('proposta', data.status)" :severity="statusSeverity('proposta', data.status)" class="status-tag" />
            </template>
          </Column>
          
          <Column field="data_emissao" header="Emissão" sortable>
            <template #body="{ data }">
              <div class="text-xs text-muted">{{ formatDate(data.data_emissao) }}</div>
            </template>
          </Column>

          <Column header="Ações" style="width: 240px; min-width: 220px">
            <template #body="{ data }">
              <div class="action-buttons flex gap-1">
                <Button icon="pi pi-eye" severity="info" text rounded @click="previewExistingProposta(data)" v-tooltip="'Visualizar'" />
                <Button icon="pi pi-pencil" severity="secondary" text rounded @click="editProposta(data)" v-tooltip="'Editar'" />
                <Button icon="pi pi-file-pdf" severity="help" text rounded @click="downloadPdf(data)" v-tooltip="'Baixar PDF'" />
                <Button icon="pi pi-link" severity="success" text rounded @click="copyMagicLink(data)" v-tooltip="'Copiar Link Mágico'" />
                <Button icon="pi pi-envelope" severity="secondary" text rounded @click="sendEmail(data)" v-tooltip="'Enviar via E-mail'" />
                <Button 
                  icon="pi pi-whatsapp" 
                  :severity="whatsappConectado ? 'success' : 'secondary'" 
                  text 
                  rounded 
                  :disabled="!whatsappConectado || sendingWhatsappId === data.id"
                  :loading="sendingWhatsappId === data.id"
                  @click="sendWhatsapp(data)" 
                  v-tooltip="whatsappConectado ? 'Enviar via WhatsApp' : 'WhatsApp não conectado (conecte em Integrações)'" 
                />
                <Button icon="pi pi-trash" severity="danger" text rounded @click="confirmDelete(data)" v-tooltip="'Excluir'" />
              </div>
            </template>
          </Column>
          
          <template #empty>
            <div class="empty-state p-5 text-center">
              <i class="pi pi-file-o text-4xl text-muted mb-3"></i>
              <p>Nenhuma proposta encontrada.</p>
              <Button label="Criar Primeira Proposta" icon="pi pi-plus" class="p-button-text" @click="createNew" />
            </div>
          </template>
        </DataTable>
      </div>
    </div>

    <!-- Mobile Cards View -->
    <div class="mobile-cards-container">
      <div class="mobile-search-bar">
        <span class="p-input-icon-left w-full">
          <i class="pi pi-search" />
          <InputText v-model="filters.search" placeholder="Pesquisar proposta..." @input="fetchPropostas" class="w-full search-input" />
        </span>
      </div>

      <div v-if="loading" class="mobile-loading-state glass">
        <i class="pi pi-spin pi-spinner text-2xl text-primary mb-2"></i>
        <span>Carregando propostas...</span>
      </div>

      <div v-else-if="!propostas || propostas.length === 0" class="mobile-empty-state glass">
        <i class="pi pi-file-o text-4xl text-muted mb-2"></i>
        <p>Nenhuma proposta encontrada.</p>
        <Button label="Criar Primeira Proposta" icon="pi pi-plus" size="small" @click="createNew" />
      </div>

      <div v-else class="mobile-card glass" v-for="data in propostas" :key="data.id">
        <div class="mobile-card-header">
          <div class="mobile-card-num-title">
            <span class="numero-badge">#{{ data.numero }}</span>
            <span class="mobile-card-title">{{ data.titulo }}</span>
          </div>
          <Tag :value="statusLabel('proposta', data.status)" :severity="statusSeverity('proposta', data.status)" class="status-tag" />
        </div>

        <div class="mobile-card-body">
          <div class="mobile-card-info-row">
            <span class="mobile-card-label"><i class="pi pi-user"></i> Cliente</span>
            <span class="mobile-card-value font-medium">{{ data.cliente_nome || '—' }}</span>
          </div>
          <div class="mobile-card-info-row">
            <span class="mobile-card-label"><i class="pi pi-dollar"></i> Valor</span>
            <span class="mobile-card-value font-bold text-primary">{{ formatCurrency(data.valor_total) }}</span>
          </div>
          <div class="mobile-card-info-row">
            <span class="mobile-card-label"><i class="pi pi-calendar"></i> Emissão</span>
            <span class="mobile-card-value text-muted text-xs">{{ formatDate(data.data_emissao) }}</span>
          </div>
        </div>

        <div class="mobile-card-actions">
          <Button icon="pi pi-eye" severity="info" text rounded size="small" @click="previewExistingProposta(data)" v-tooltip="'Visualizar'" />
          <Button icon="pi pi-pencil" severity="secondary" text rounded size="small" @click="editProposta(data)" v-tooltip="'Editar'" />
          <Button icon="pi pi-file-pdf" severity="help" text rounded size="small" @click="downloadPdf(data)" v-tooltip="'Baixar PDF'" />
          <Button icon="pi pi-link" severity="success" text rounded size="small" @click="copyMagicLink(data)" v-tooltip="'Copiar Link'" />
          <Button icon="pi pi-envelope" severity="secondary" text rounded size="small" @click="sendEmail(data)" v-tooltip="'Enviar E-mail'" />
          <Button 
            icon="pi pi-whatsapp" 
            :severity="whatsappConectado ? 'success' : 'secondary'" 
            text 
            rounded 
            size="small"
            :disabled="!whatsappConectado || sendingWhatsappId === data.id"
            :loading="sendingWhatsappId === data.id"
            @click="sendWhatsapp(data)" 
            v-tooltip="whatsappConectado ? 'WhatsApp' : 'WhatsApp não conectado'" 
          />
          <Button icon="pi pi-trash" severity="danger" text rounded size="small" @click="confirmDelete(data)" v-tooltip="'Excluir'" />
        </div>
      </div>
    </div>


  </div>
</template>

<script setup>
import { errorMessage } from '@/utils/errors'
import { statusLabel, statusSeverity } from '@/utils/status';
import { ref, computed, onMounted } from 'vue';
import { useRouter } from 'vue-router';
import { useToast } from 'primevue/usetoast';
import { useConfirm } from 'primevue/useconfirm';
import { downloadFile } from '@/utils/download';
import Button from 'primevue/button';
import DataTable from 'primevue/datatable';
import Column from 'primevue/column';
import Tag from 'primevue/tag';
import Dialog from 'primevue/dialog';
import Popover from 'primevue/popover';
import InputText from 'primevue/inputtext';
import api from '@/services/api';

const router = useRouter();
const toast = useToast();
const confirm = useConfirm();

const propostas = ref([]);
const loading = ref(false);

const summaryStats = computed(() => {
  const list = propostas.value || [];
  let abertoCount = 0;
  let abertoValor = 0;
  let aprovadasCount = 0;
  let aprovadasValor = 0;
  let rascunhosCount = 0;
  let totalValor = 0;
  for (const p of list) {
    const val = Number(p.valor_total) || 0;
    totalValor += val;
    if (p.status === 'enviada' || p.status === 'em_analise') {
      abertoCount += 1;
      abertoValor += val;
    } else if (p.status === 'aceita') {
      aprovadasCount += 1;
      aprovadasValor += val;
    } else if (p.status === 'rascunho') {
      rascunhosCount += 1;
    }
  }
  return { abertoCount, abertoValor, aprovadasCount, aprovadasValor, rascunhosCount, totalValor };
});
const totalRecords = ref(0);
const filters = ref({
  search: '',
  status: null
});

const checks = ref({
  clientes: false,
  categorias: false,
  servicos: false,
  modelos: false
});
const whatsappConectado = ref(false);
const sendingWhatsappId = ref(null);

async function checkWhatsappStatus() {
  try {
    const { data } = await api.get('/api/empresas/me');
    whatsappConectado.value = Boolean(data.whatsapp_conectado || data.whatsapp_status === 'connected');
  } catch (e) {
    whatsappConectado.value = false;
  }
}
const checkLoading = ref(false);
const reqPopover = ref(null);

async function checkRequirements() {
  checkLoading.value = true;
  try {
    const [cRes, catRes, sRes, mRes] = await Promise.all([
      api.get('/api/clientes', { params: { limit: 1 } }),
      api.get('/api/categorias', { params: { limit: 1 } }),
      api.get('/api/servicos', { params: { limit: 1 } }),
      api.get('/api/modelos', { params: { limit: 1 } })
    ]);
    checks.value.clientes = cRes.data.total > 0;
    checks.value.categorias = catRes.data.total > 0;
    checks.value.servicos = sRes.data.total > 0;
    checks.value.modelos = mRes.data.length > 0;
  } catch (e) {
    console.error('Erro ao verificar requisitos:', e);
  } finally {
    checkLoading.value = false;
  }
}

const handleNovoClick = (event) => {
  if (!checks.value.clientes || !checks.value.categorias || !checks.value.servicos || !checks.value.modelos) {
    reqPopover.value.toggle(event);
  } else {
    createNew();
  }
};

const fetchPropostas = async () => {
  loading.value = true;
  try {
    const params = {
      skip: 0,
      limit: 100,
      search: filters.value.search
    };
    const response = await api.get('/api/propostas', { params });
    propostas.value = response.data.items;
    totalRecords.value = response.data.total;
  } catch (error) {
    console.error('Erro ao buscar propostas:', error);
    toast.add({ severity: 'error', summary: 'Erro', detail: 'Falha ao carregar propostas', life: 3000 });
  } finally {
    loading.value = false;
  }
};

const createNew = () => {
  router.push({ name: 'PropostaCreate' });
};

const editProposta = (proposta) => {
  router.push({ name: 'PropostaEdit', params: { id: proposta.id } });
};

const copyMagicLink = (proposta) => {
  const url = `${window.location.origin}/p/${proposta.token_publico}`;
  navigator.clipboard.writeText(url)
    .then(() => {
      toast.add({ severity: 'success', summary: 'Copiado', detail: 'Link mágico copiado para a área de transferência!', life: 3000 });
    })
    .catch(err => {
      console.error('Erro ao copiar', err);
      toast.add({ severity: 'error', summary: 'Erro', detail: 'Falha ao copiar o link', life: 3000 });
    });
};

const previewExistingProposta = (proposta) => {
  const url = `${window.location.origin}/p/${proposta.token_publico}`;
  window.open(url, '_blank');
};


const downloadPdf = async (proposta) => {
  try {
    await downloadFile(`/api/propostas/${proposta.id}/pdf`, `proposta_${proposta.numero}.pdf`);
  } catch (error) {
    toast.add({ severity: 'error', summary: 'Erro', detail: 'Não foi possível gerar o PDF.', life: 4000 });
  }
};

const confirmDelete = (proposta) => {
  confirm.require({
    message: `Excluir a proposta #${proposta.numero} - ${proposta.titulo}? Esta ação não pode ser desfeita.`,
    header: 'Excluir Proposta',
    icon: 'pi pi-exclamation-triangle',
    rejectLabel: 'Cancelar',
    acceptLabel: 'Excluir',
    acceptClass: 'p-button-danger',
    accept: async () => {
      try {
        await api.delete(`/api/propostas/${proposta.id}`);
        toast.add({ severity: 'success', summary: 'Excluído', detail: 'Proposta excluída com sucesso.', life: 3000 });
        fetchPropostas();
      } catch (error) {
        toast.add({ severity: 'error', summary: 'Erro', detail: errorMessage(error, 'Não foi possível excluir.'), life: 5000 });
      }
    },
  });
};

const sendEmail = async (proposta) => {
  try {
    toast.add({ severity: 'info', summary: 'Enviando...', detail: 'Processando o envio do e-mail.', life: 2000 });
    await api.post(`/api/propostas/${proposta.id}/enviar-email`);
    toast.add({ severity: 'success', summary: 'E-mail', detail: 'E-mail enviado com sucesso para o cliente.', life: 3000 });
  } catch (error) {
    console.error('Erro ao enviar e-mail:', error);
    const msg = errorMessage(error, 'Falha ao enviar o e-mail.');
    toast.add({ severity: 'error', summary: 'Erro', detail: msg, life: 4000 });
  }
};

const sendWhatsapp = async (proposta) => {
  if (!whatsappConectado.value) {
    toast.add({
      severity: 'warn',
      summary: 'WhatsApp Desconectado',
      detail: 'Conecte seu WhatsApp no menu Integrações antes de enviar.',
      life: 4000
    });
    return;
  }

  sendingWhatsappId.value = proposta.id;
  try {
    toast.add({ severity: 'info', summary: 'Enviando...', detail: 'Disparando proposta via WhatsApp...', life: 2500 });
    await api.post(`/api/propostas/${proposta.id}/enviar-whatsapp`);
    toast.add({ severity: 'success', summary: 'WhatsApp Enviado', detail: 'Proposta enviada com sucesso para o cliente!', life: 3500 });
    if (proposta.status === 'rascunho') {
      proposta.status = 'enviada';
    }
  } catch (error) {
    console.error('Erro ao enviar WhatsApp:', error);
    const msg = errorMessage(error, 'Falha ao enviar via WhatsApp.');
    toast.add({ severity: 'error', summary: 'Erro no WhatsApp', detail: msg, life: 5000 });
  } finally {
    sendingWhatsappId.value = null;
  }
};


const formatCurrency = (value) => {
  return new Intl.NumberFormat('pt-BR', { style: 'currency', currency: 'BRL' }).format(value || 0);
};

const formatDate = (dateString) => {
  if (!dateString) return '-';
  const date = new Date(dateString);
  return date.toLocaleDateString('pt-BR');
};

onMounted(() => {
  fetchPropostas();
  checkRequirements();
  checkWhatsappStatus();
});
</script>

<style scoped>
.propostas-view {
  max-width: 1200px;
  margin: 0 auto;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.header-info h2 {
  font-family: var(--font-headline);
  font-size: 1.375rem;
  font-weight: 600;
  color: var(--text-primary);
  letter-spacing: -0.02em;
}

.summary-strip {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 0.9rem;
  margin-bottom: 1.25rem;
}

.summary-card {
  background: var(--glass-bg);
  backdrop-filter: blur(20px);
  -webkit-backdrop-filter: blur(20px);
  border: 1px solid var(--border-color);
  border-radius: var(--border-radius-md);
  padding: 1rem 1.15rem;
  display: flex;
  flex-direction: column;
  gap: 0.3rem;
  box-shadow: var(--glass-shadow);
}

.summary-top {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 0.5rem;
}

.summary-label {
  font-size: 0.78rem;
  font-weight: 500;
  color: var(--text-secondary);
}

.summary-icon {
  font-size: 0.95rem;
  color: var(--text-muted);
}

.summary-icon.primary { color: var(--primary-500); }
.summary-icon.success { color: var(--success-500); }
.summary-icon.warning { color: var(--warning-500); }

:global(html.dark) .summary-icon.primary { color: #82B4FF; }
:global(html.dark) .summary-icon.success { color: #86EFAC; }
:global(html.dark) .summary-icon.warning { color: #FCD34D; }

.summary-value {
  font-family: var(--font-headline);
  font-size: 1.25rem;
  font-weight: 600;
  color: var(--text-primary);
  line-height: 1.2;
}

.summary-sub {
  font-size: 0.75rem;
  color: var(--text-muted);
}

.summary-sub.success {
  color: var(--success-500);
}

:global(html.dark) .summary-sub.success {
  color: #86EFAC;
}

@media (max-width: 1024px) {
  .summary-strip {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}

@media (max-width: 480px) {
  .summary-strip {
    grid-template-columns: 1fr;
  }
}

.table-card {
  border-radius: var(--border-radius-md);
  overflow-x: auto;
  -webkit-overflow-scrolling: touch;
  padding: 0;
}

.custom-table :deep(.p-datatable-header) {
  background: transparent;
  border-bottom: 1px solid var(--border-color);
  padding: 1.15rem 1.25rem;
}

.table-title {
  font-weight: 600;
  color: var(--text-primary);
}

.search-input {
  width: 300px;
  max-width: 100%;
  border-radius: var(--border-radius-sm);
}

.status-tag {
  font-size: 0.72rem;
  font-weight: 500;
}

.text-primary {
  color: var(--primary-500);
}

:global(html.dark) .text-primary {
  color: #82B4FF;
}

.pdf-container {
  border-radius: var(--border-radius-sm);
  overflow: hidden;
  box-shadow: var(--shadow-sm);
}
</style>
