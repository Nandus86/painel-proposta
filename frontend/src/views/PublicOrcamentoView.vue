<template>
  <div class="public-page min-h-screen">
    <!-- Sticky frosted glass bar -->
    <header v-if="!loading && !error && orcamento" class="public-topbar">
      <div class="public-topbar-inner">
        <div class="topbar-brand">
          <img
            v-if="orcamento.empresa.logo_url"
            :src="backendUrl(orcamento.empresa.logo_url)"
            alt="Logo"
            class="topbar-logo"
          />
          <div
            v-else
            class="topbar-brand-icon"
            :style="{ background: orcamento?.empresa?.cor_marca || 'var(--primary-500)' }"
          >
            <i class="pi pi-bolt"></i>
          </div>
          <div class="topbar-brand-text">
            <span class="topbar-company">{{ orcamento.empresa.nome_fantasia || orcamento.empresa.razao_social }}</span>
            <span class="topbar-doc-num tabular-nums">Orçamento #{{ orcamento.numero }}</span>
          </div>
        </div>

        <div class="topbar-actions">
          <Button
            label="Imprimir / PDF"
            icon="pi pi-print"
            severity="secondary"
            outlined
            size="small"
            class="print-btn"
            @click="printDoc"
          />
          <Button
            v-if="canApprove"
            label="Aprovar orçamento"
            icon="pi pi-check-circle"
            size="small"
            @click="scrollToAccept"
          />
        </div>
      </div>
    </header>

    <div v-if="loading" class="public-center">
      <i class="pi pi-spin pi-spinner text-primary text-5xl"></i>
    </div>

    <div v-else-if="error" class="public-center">
      <div class="error-sheet glass">
        <i class="pi pi-exclamation-triangle error-icon"></i>
        <h2>Ops! Tivemos um problema.</h2>
        <p>{{ error }}</p>
      </div>
    </div>

    <main v-else class="public-main">
      <article class="doc-sheet">
        <!-- Brand top accent -->
        <div
          class="doc-top-border"
          :style="{ background: orcamento?.empresa?.cor_marca || 'var(--primary-500)' }"
        ></div>

        <div class="doc-content">
          <!-- Header Section -->
          <header class="doc-header">
            <div class="header-left">
              <img
                v-if="orcamento.empresa.logo_url"
                :src="backendUrl(orcamento.empresa.logo_url)"
                alt="Logo"
                class="doc-logo"
              />
              <span class="doc-eyebrow">Orçamento Comercial</span>
              <h1 class="doc-company">{{ orcamento.empresa.nome_fantasia || orcamento.empresa.razao_social }}</h1>
              <div class="doc-company-meta">
                <p v-if="orcamento.empresa.cnpj">CNPJ: {{ orcamento.empresa.cnpj }}</p>
                <p v-if="orcamento.empresa.email">{{ orcamento.empresa.email }}</p>
                <p v-if="orcamento.empresa.telefone">{{ orcamento.empresa.telefone }}</p>
              </div>
            </div>

            <div class="header-right">
              <Tag :value="publicStatus.label" :severity="publicStatus.severity" class="doc-status-tag" />
              <div class="doc-meta-list tabular-nums">
                <p><strong>Orçamento</strong> <span class="font-mono">#{{ orcamento.numero }}</span></p>
                <p><strong>Data:</strong> {{ formatDate(orcamento.data_emissao) }}</p>
                <p v-if="orcamento.data_validade"><strong>Validade:</strong> {{ formatDate(orcamento.data_validade) }}</p>
              </div>
            </div>
          </header>

          <!-- Informações do Cliente -->
          <section class="client-box">
            <h3>Preparado para</h3>
            <p class="client-name">{{ orcamento.cliente.razao_social }}</p>
            <p class="client-doc tabular-nums">CNPJ/CPF: {{ orcamento.cliente.cnpj_cpf }}</p>
          </section>

          <!-- Título do Orçamento -->
          <h2 class="doc-title">{{ orcamento.titulo }}</h2>

          <!-- Tabela de Investimento -->
          <section class="doc-section">
            <h3 class="section-heading">Investimento</h3>
            <div class="table-responsive">
              <table class="doc-table">
                <thead>
                  <tr>
                    <th>Descrição</th>
                    <th class="text-center">Qtd</th>
                    <th class="text-right">Unitário</th>
                    <th class="text-right">Subtotal</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="(item, index) in orcamento.items" :key="index">
                    <td>{{ item.descricao }}</td>
                    <td class="text-center tabular-nums">{{ item.quantidade }}</td>
                    <td class="text-right tabular-nums">{{ formatCurrency(item.preco_unitario) }}</td>
                    <td class="text-right font-medium tabular-nums">{{ formatCurrency(item.subtotal) }}</td>
                  </tr>
                  <tr class="total-row">
                    <td colspan="3" class="text-right total-label">Total geral</td>
                    <td class="text-right total-value tabular-nums">{{ formatCurrency(orcamento.valor_total) }}</td>
                  </tr>
                </tbody>
              </table>
            </div>
          </section>

          <!-- Condições de Pagamento -->
          <section v-if="orcamento.condicoes_pagamento" class="doc-section">
            <h3 class="section-heading">Condições de pagamento</h3>
            <div class="payment-terms">{{ orcamento.condicoes_pagamento }}</div>
          </section>
        </div>

        <!-- Footer Action Area -->
        <footer id="aceite" class="doc-footer">
          <div v-if="canApprove" class="footer-state">
            <h3>Aprovação do orçamento</h3>
            <p>Ao aprovar, você concorda formalmente com os termos e valores apresentados neste documento.</p>
            <Button
              label="Aprovar orçamento"
              icon="pi pi-check-circle"
              size="large"
              class="approve-btn"
              @click="aceitarOrcamento"
              :loading="saving"
            />
          </div>

          <div v-else-if="orcamento.status === 'aprovado'" class="footer-state approved">
            <i class="pi pi-check-circle state-icon approved"></i>
            <h3>Orçamento aprovado</h3>
            <p>Assinatura digital registrada em {{ formatDate(orcamento.assinatura_data, true) }}</p>
          </div>

          <div v-else class="footer-state closed">
            <i class="pi pi-lock state-icon"></i>
            <h3>{{ orcamento.expirado || orcamento.status === 'vencido' ? 'Orçamento vencido' : 'Orçamento encerrado' }}</h3>
            <p>{{ orcamento.expirado || orcamento.status === 'vencido' ? 'O prazo de validade deste orçamento terminou. Entre em contato para solicitar uma nova versão.' : 'Este documento não pode mais ser alterado ou aprovado.' }}</p>
          </div>
        </footer>
      </article>
    </main>
  </div>
</template>

<script setup>
import { errorMessage } from '@/utils/errors'
import { statusLabel, statusSeverity } from '@/utils/status';
import { ref, onMounted, computed } from 'vue';
import { useRoute } from 'vue-router';
import { useToast } from 'primevue/usetoast';
import Button from 'primevue/button';
import Tag from 'primevue/tag';
import api from '@/services/api';
import { assetUrl } from '@/utils/assetUrl';

const route = useRoute();
const toast = useToast();

const loading = ref(true);
const saving = ref(false);
const error = ref(null);
const orcamento = ref(null);

const token = route.params.token;

const backendUrl = (path) => {
  return assetUrl(path)
};

const canApprove = computed(() => {
  if (!orcamento.value) return false;
  return (orcamento.value.status === 'rascunho' || orcamento.value.status === 'enviado') && !orcamento.value.expirado;
});

const printDoc = () => {
  window.print();
};

const scrollToAccept = () => {
  document.getElementById('aceite')?.scrollIntoView({ behavior: 'smooth', block: 'center' });
};

const loadOrcamento = async () => {
  try {
    const response = await api.get(`/api/public/orcamentos/${token}`);
    orcamento.value = response.data;
  } catch (err) {
    error.value = errorMessage(err, "Não foi possível carregar o orçamento.");
  } finally {
    loading.value = false;
  }
};

const aceitarOrcamento = async () => {
  saving.value = true;
  try {
    const response = await api.post(`/api/public/orcamentos/${token}/aceitar`, { aceite: true });
    toast.add({ severity: 'success', summary: 'Sucesso', detail: 'Orçamento aprovado com sucesso!', life: 4000 });
    orcamento.value.status = 'aprovado';
    orcamento.value.assinatura_data = response.data.assinatura_data;
  } catch (err) {
    const msg = errorMessage(err, "Erro ao aprovar o orçamento.");
    toast.add({ severity: 'error', summary: 'Erro', detail: msg, life: 4000 });
  } finally {
    saving.value = false;
  }
};

const formatCurrency = (v) => new Intl.NumberFormat('pt-BR', { style: 'currency', currency: 'BRL' }).format(v);

const publicStatus = computed(() => {
  const doc = orcamento.value;
  if (!doc) return { label: '', severity: 'info' };
  const pendente = ['rascunho', 'enviada', 'enviado'].includes(doc.status);
  if (pendente && doc.expirado) return { label: 'Vencido', severity: 'secondary' };
  if (pendente) return { label: 'Aguardando aprovação', severity: 'warn' };
  return { label: statusLabel('orcamento', doc.status), severity: statusSeverity('orcamento', doc.status) };
});

const formatDate = (dateStr, includeTime = false) => {
  if (!dateStr) return '';
  const opts = { day: '2-digit', month: '2-digit', year: 'numeric' };
  if (includeTime) {
    opts.hour = '2-digit';
    opts.minute = '2-digit';
  }
  return new Date(dateStr).toLocaleDateString('pt-BR', opts);
};

onMounted(() => {
  loadOrcamento();
});
</script>

<style scoped>
.public-page {
  font-family: var(--font-body);
  color: var(--text-primary);
}

.public-topbar {
  position: sticky;
  top: 0;
  z-index: 30;
  height: 64px;
  padding: 0 1.25rem;
  background: var(--glass-bg);
  backdrop-filter: blur(20px);
  -webkit-backdrop-filter: blur(20px);
  border-bottom: 1px solid var(--border-color);
}

.public-topbar-inner {
  max-width: 920px;
  height: 100%;
  margin: 0 auto;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 1rem;
}

.topbar-brand {
  display: flex;
  align-items: center;
  gap: 0.7rem;
  min-width: 0;
}

.topbar-logo {
  height: 32px;
  width: 32px;
  object-fit: contain;
  border-radius: 8px;
}

.topbar-brand-icon {
  width: 32px;
  height: 32px;
  border-radius: 10px;
  color: #ffffff;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.topbar-brand-text {
  display: flex;
  flex-direction: column;
  min-width: 0;
  line-height: 1.2;
}

.topbar-company {
  font-family: var(--font-headline);
  font-weight: 600;
  font-size: 0.95rem;
  color: var(--text-primary);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.topbar-doc-num {
  font-family: var(--font-mono);
  font-size: 0.72rem;
  color: var(--text-muted);
}

.topbar-actions {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  flex-shrink: 0;
}

.public-center {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 1.5rem;
}

.error-sheet {
  padding: 2.5rem 2rem;
  text-align: center;
  max-width: 440px;
  border-radius: var(--border-radius-lg);
}

.error-icon {
  font-size: 3rem;
  color: var(--danger-500);
  margin-bottom: 1rem;
}

.error-sheet h2 {
  font-family: var(--font-headline);
  font-size: 1.35rem;
  margin-bottom: 0.5rem;
}

.error-sheet p {
  color: var(--text-secondary);
}

.public-main {
  max-width: 920px;
  margin: 0 auto;
  padding: 2rem 1.25rem 3rem;
}

.doc-sheet {
  background: var(--glass-bg);
  backdrop-filter: blur(24px);
  -webkit-backdrop-filter: blur(24px);
  border: 1px solid var(--border-color);
  border-radius: var(--border-radius-lg);
  box-shadow: var(--glass-shadow);
  overflow: hidden;
}

.doc-top-border {
  height: 6px;
  width: 100%;
}

.doc-content {
  padding: 2.25rem 2.5rem;
  display: flex;
  flex-direction: column;
  gap: 1.75rem;
}

.doc-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 1.5rem;
  padding-bottom: 1.5rem;
  border-bottom: 1px solid var(--border-color);
}

.header-left {
  display: flex;
  flex-direction: column;
  gap: 0.3rem;
  max-width: 420px;
}

.doc-logo {
  max-height: 56px;
  max-width: 180px;
  object-fit: contain;
  margin-bottom: 0.5rem;
}

.doc-eyebrow {
  font-size: 0.72rem;
  font-weight: 600;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  color: var(--primary-500);
}

:global(html.dark) .doc-eyebrow {
  color: #82B4FF;
}

.doc-company {
  font-family: var(--font-headline);
  font-size: 1.5rem;
  font-weight: 600;
  color: var(--text-primary);
  line-height: 1.2;
}

.doc-company-meta {
  font-size: 0.85rem;
  color: var(--text-secondary);
  line-height: 1.5;
  margin-top: 0.2rem;
}

.header-right {
  display: flex;
  flex-direction: column;
  align-items: flex-end;
  gap: 0.65rem;
  text-align: right;
  flex-shrink: 0;
}

.doc-meta-list {
  font-size: 0.85rem;
  color: var(--text-secondary);
  line-height: 1.6;
}

.doc-meta-list strong {
  color: var(--text-primary);
}

.client-box {
  background: var(--surface-100);
  border: 1px solid var(--border-color);
  border-radius: var(--border-radius);
  padding: 1.15rem 1.35rem;
}

.client-box h3 {
  font-size: 0.72rem;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.06em;
  color: var(--text-muted);
  margin-bottom: 0.35rem;
}

.client-name {
  font-family: var(--font-headline);
  font-size: 1.05rem;
  font-weight: 600;
  color: var(--text-primary);
  margin-bottom: 0.15rem;
}

.client-doc {
  font-size: 0.85rem;
  color: var(--text-secondary);
}

.doc-title {
  font-family: var(--font-headline);
  font-size: 1.4rem;
  font-weight: 600;
  color: var(--text-primary);
  margin: 0;
}

.doc-section {
  display: flex;
  flex-direction: column;
  gap: 0.75rem;
}

.section-heading {
  font-family: var(--font-headline);
  font-size: 1.1rem;
  font-weight: 600;
  color: var(--text-primary);
}

.doc-table {
  width: 100%;
  border-collapse: collapse;
  border: 1px solid var(--border-color);
  border-radius: var(--border-radius);
  overflow: hidden;
}

.doc-table th {
  background: var(--surface-100);
  color: var(--text-secondary);
  font-size: 0.75rem;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.04em;
  padding: 0.75rem 1rem;
  border-bottom: 1px solid var(--border-color);
  text-align: left;
}

.doc-table th.text-center,
.doc-table td.text-center {
  text-align: center;
}

.doc-table th.text-right,
.doc-table td.text-right {
  text-align: right;
}

.doc-table td {
  padding: 0.8rem 1rem;
  border-bottom: 1px solid var(--border-color);
  font-size: 0.92rem;
  color: var(--text-primary);
}

.doc-table tr:last-child td {
  border-bottom: none;
}

.total-row {
  background: rgba(var(--primary-rgb), 0.08);
}

.total-row td {
  border-top: 1px solid rgba(var(--primary-rgb), 0.25);
  padding: 1rem;
}

.total-label {
  font-size: 0.8rem;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.05em;
  color: var(--text-secondary);
}

.total-value {
  font-family: var(--font-headline);
  font-size: 1.25rem;
  font-weight: 700;
  color: var(--primary-500);
}

:global(html.dark) .total-value {
  color: #82B4FF;
}

.payment-terms {
  color: var(--text-secondary);
  line-height: 1.6;
  white-space: pre-wrap;
  font-size: 0.92rem;
}

.doc-footer {
  padding: 2rem 2.5rem;
  background: var(--surface-100);
  border-top: 1px solid var(--border-color);
}

.footer-state {
  text-align: center;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 0.6rem;
}

.footer-state h3 {
  font-family: var(--font-headline);
  font-size: 1.2rem;
  font-weight: 600;
  color: var(--text-primary);
}

.footer-state p {
  font-size: 0.9rem;
  color: var(--text-secondary);
  max-width: 480px;
}

.state-icon {
  font-size: 2.25rem;
  color: var(--text-muted);
}

.state-icon.approved {
  color: var(--success-500);
}

.approve-btn {
  margin-top: 0.5rem;
  padding: 0.75rem 1.75rem !important;
  font-weight: 600 !important;
}

@media (max-width: 640px) {
  .print-btn :deep(.p-button-label) {
    display: none;
  }
  .public-main {
    padding: 1rem 0.75rem 2rem;
  }
  .doc-content,
  .doc-footer {
    padding: 1.5rem 1.15rem;
  }
  .doc-header {
    flex-direction: column;
  }
  .header-right {
    align-items: flex-start;
    text-align: left;
  }
}

@media print {
  .public-topbar,
  .doc-footer .approve-btn {
    display: none !important;
  }
  .public-main {
    padding: 0;
    max-width: none;
  }
  .doc-sheet {
    border: none;
    box-shadow: none;
    background: #ffffff;
  }
}
</style>
