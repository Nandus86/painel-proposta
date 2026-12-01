<template>
  <div class="clientes-view fade-in">
    <div class="page-header">
      <div>
        <h2>Clientes</h2>
        <p class="page-desc">Gerencie sua carteira de clientes</p>
      </div>
      <Button label="Novo Cliente" icon="pi pi-plus" @click="openDialog()" />
    </div>

    <!-- Search -->
    <div class="search-bar glass">
      <span class="p-input-icon-left w-full">
        <i class="pi pi-search"></i>
        <InputText v-model="search" placeholder="Buscar por razão social, fantasia, CNPJ ou CPF..." class="w-full" @input="debouncedFetch" />
      </span>
      <div class="search-stats" v-if="total > 0">
        <span>{{ total }} cliente{{ total !== 1 ? 's' : '' }}</span>
      </div>
    </div>

    <!-- Desktop Table View -->
    <div class="desktop-table-container">
      <div class="table-card glass">
        <DataTable
          :value="clientes"
          :loading="loading"
          stripedRows
          responsiveLayout="scroll"
        >
          <Column field="razao_social" header="Cliente" sortable>
            <template #body="{ data }">
              <div>
                <div class="cell-primary">{{ data.nome_fantasia || data.razao_social }}</div>
                <div class="cell-secondary" v-if="data.nome_fantasia">{{ data.razao_social }}</div>
              </div>
            </template>
          </Column>
          <Column header="Documento">
            <template #body="{ data }">
              <span class="mono">{{ data.cnpj || data.cpf || '—' }}</span>
            </template>
          </Column>
          <Column field="contato_nome" header="Contato">
            <template #body="{ data }">
              <div v-if="data.contato_nome">
                <div class="cell-primary">{{ data.contato_nome }}</div>
                <div class="cell-secondary">{{ data.contato_cargo }}</div>
              </div>
              <span v-else class="text-muted">—</span>
            </template>
          </Column>
          <Column field="email" header="Email">
            <template #body="{ data }">
              <span>{{ data.email || '—' }}</span>
            </template>
          </Column>
          <Column field="cidade" header="Cidade">
            <template #body="{ data }">
              <span>{{ data.cidade ? `${data.cidade}/${data.estado}` : '—' }}</span>
            </template>
          </Column>
          <Column header="Ações" style="width: 120px">
            <template #body="{ data }">
              <div class="action-buttons">
                <Button icon="pi pi-pencil" severity="secondary" text rounded size="small" @click="openDialog(data)" />
                <Button icon="pi pi-trash" severity="danger" text rounded size="small" @click="confirmDelete(data)" />
              </div>
            </template>
          </Column>

          <template #empty>
            <div class="empty-table">
              <i class="pi pi-address-book"></i>
              <p>Nenhum cliente encontrado</p>
              <Button label="Cadastrar Primeiro Cliente" icon="pi pi-plus" size="small" @click="openDialog()" />
            </div>
          </template>
        </DataTable>
      </div>
    </div>

    <!-- Mobile Cards View -->
    <div class="mobile-cards-container">
      <div v-if="loading" class="mobile-loading-state glass">
        <i class="pi pi-spin pi-spinner text-2xl text-primary mb-2"></i>
        <span>Carregando clientes...</span>
      </div>

      <div v-else-if="!clientes || clientes.length === 0" class="mobile-empty-state glass">
        <i class="pi pi-address-book text-4xl text-muted mb-2"></i>
        <p>Nenhum cliente encontrado.</p>
        <Button label="Cadastrar Cliente" icon="pi pi-plus" size="small" @click="openDialog()" />
      </div>

      <div v-else class="mobile-card glass" v-for="data in clientes" :key="data.id">
        <div class="mobile-card-header">
          <div class="mobile-card-num-title">
            <span class="mobile-card-title">{{ data.nome_fantasia || data.razao_social }}</span>
            <span class="text-xs text-muted" v-if="data.nome_fantasia && data.nome_fantasia !== data.razao_social">{{ data.razao_social }}</span>
          </div>
          <span class="mono text-xs">{{ data.cnpj || data.cpf || '' }}</span>
        </div>

        <div class="mobile-card-body">
          <div class="mobile-card-info-row" v-if="data.contato_nome">
            <span class="mobile-card-label"><i class="pi pi-user"></i> Contato</span>
            <span class="mobile-card-value font-medium">{{ data.contato_nome }} <span v-if="data.contato_cargo" class="text-muted">({{ data.contato_cargo }})</span></span>
          </div>
          <div class="mobile-card-info-row" v-if="data.email">
            <span class="mobile-card-label"><i class="pi pi-envelope"></i> Email</span>
            <span class="mobile-card-value">{{ data.email }}</span>
          </div>
          <div class="mobile-card-info-row" v-if="data.telefone">
            <span class="mobile-card-label"><i class="pi pi-phone"></i> Tel</span>
            <span class="mobile-card-value">{{ data.telefone }}</span>
          </div>
          <div class="mobile-card-info-row" v-if="data.cidade || data.estado">
            <span class="mobile-card-label"><i class="pi pi-map-marker"></i> Cidade</span>
            <span class="mobile-card-value">{{ data.cidade ? `${data.cidade}/${data.estado}` : data.estado }}</span>
          </div>
        </div>

        <div class="mobile-card-actions">
          <Button icon="pi pi-pencil" label="Editar" severity="secondary" text size="small" @click="openDialog(data)" />
          <Button icon="pi pi-trash" label="Excluir" severity="danger" text size="small" @click="confirmDelete(data)" />
        </div>
      </div>
    </div>

    <!-- Pagination -->
    <div class="pagination-bar" v-if="total > limit">
      <Button
        icon="pi pi-angle-left"
        severity="secondary"
        text
        :disabled="skip === 0"
        @click="skip = Math.max(0, skip - limit); fetchClientes()"
      />
      <span class="pagination-info">
        {{ skip + 1 }}–{{ Math.min(skip + limit, total) }} de {{ total }}
      </span>
      <Button
        icon="pi pi-angle-right"
        severity="secondary"
        text
        :disabled="skip + limit >= total"
        @click="skip += limit; fetchClientes()"
      />
    </div>

    <!-- Dialog -->
    <Dialog
      v-model:visible="dialogVisible"
      :header="editingCliente ? 'Editar Cliente' : 'Novo Cliente'"
      modal
      :style="{ width: '600px' }"
    >
      <form @submit.prevent="handleSave" class="dialog-form">
        <div class="form-section-title">Dados da Empresa</div>
        <div class="field-row">
          <div class="field flex-2">
            <label>Razão Social *</label>
            <InputText v-model="form.razao_social" required />
          </div>
          <div class="field flex-1">
            <label>Nome Fantasia</label>
            <InputText v-model="form.nome_fantasia" />
          </div>
        </div>
        <div class="field-row">
          <div class="field">
            <label>CNPJ</label>
            <InputText
              :modelValue="form.cnpj"
              @input="onCnpjInput"
              placeholder="00.000.000/0000-00"
              maxlength="18"
              inputmode="numeric"
            />
          </div>
          <div class="field">
            <label>CPF</label>
            <InputText
              :modelValue="form.cpf"
              @input="onCpfInput"
              placeholder="000.000.000-00"
              maxlength="14"
              inputmode="numeric"
            />
          </div>
        </div>

        <div class="form-section-title">Contato</div>
        <div class="field-row">
          <div class="field">
            <label>Email</label>
            <InputText v-model="form.email" type="email" />
          </div>
          <div class="field">
            <label>Telefone</label>
            <InputText v-model="form.telefone" />
          </div>
        </div>
        <div class="field-row">
          <div class="field">
            <label>Nome do Contato</label>
            <InputText v-model="form.contato_nome" />
          </div>
          <div class="field">
            <label>Cargo do Contato</label>
            <InputText v-model="form.contato_cargo" />
          </div>
        </div>

        <div class="form-section-title">Endereço</div>
        <div class="field-row">
          <div class="field flex-1">
            <label>
              CEP
              <i v-if="loadingCep" class="pi pi-spin pi-spinner" style="margin-left: 0.35rem; font-size: 0.75rem;" />
            </label>
            <InputText
              :modelValue="form.cep"
              @input="onCepInput"
              placeholder="00000-000"
              maxlength="9"
              inputmode="numeric"
            />
          </div>
          <div class="field flex-2">
            <label>Endereço</label>
            <InputText v-model="form.endereco" placeholder="Rua, Avenida..." />
          </div>
        </div>
        <div class="field-row">
          <div class="field flex-1">
            <label>Número</label>
            <InputText v-model="form.numero" placeholder="Ex: 123 ou S/N" maxlength="20" />
          </div>
          <div class="field flex-2">
            <label>Complemento</label>
            <InputText v-model="form.complemento" placeholder="Apto, Sala, Bloco..." maxlength="150" />
          </div>
        </div>
        <div class="field-row">
          <div class="field flex-2">
            <label>Bairro</label>
            <InputText v-model="form.bairro" maxlength="100" />
          </div>
          <div class="field flex-2">
            <label>Cidade</label>
            <InputText v-model="form.cidade" />
          </div>
          <div class="field flex-1">
            <label>Estado</label>
            <InputText v-model="form.estado" maxlength="2" />
          </div>
        </div>

        <div class="field">
          <label>Observações</label>
          <Textarea v-model="form.observacoes" rows="2" class="w-full" />
        </div>

        <div class="dialog-actions">
          <Button label="Cancelar" severity="secondary" outlined @click="dialogVisible = false" />
          <Button type="submit" :label="editingCliente ? 'Salvar' : 'Criar'" icon="pi pi-check" :loading="saving" />
        </div>
      </form>
    </Dialog>
  </div>
</template>

<script setup>
import { errorMessage } from '@/utils/errors'
import { ref, reactive, onMounted } from 'vue'
import { useToast } from 'primevue/usetoast'
import { useConfirm } from 'primevue/useconfirm'
import InputText from 'primevue/inputtext'
import Textarea from 'primevue/textarea'
import Button from 'primevue/button'
import DataTable from 'primevue/datatable'
import Column from 'primevue/column'
import Dialog from 'primevue/dialog'
import api from '../services/api'
import { formatCpf, formatCnpj, formatCep, onlyDigits, lookupCep } from '../utils/brFormatters'

const toast = useToast()
const confirm = useConfirm()

const clientes = ref([])
const loading = ref(false)
const saving = ref(false)
const loadingCep = ref(false)
const lastSearchedCep = ref('')
const search = ref('')
const total = ref(0)
const skip = ref(0)
const limit = 20
const dialogVisible = ref(false)
const editingCliente = ref(null)

const defaultForm = {
  razao_social: '', nome_fantasia: '', cnpj: '', cpf: '',
  email: '', telefone: '', contato_nome: '', contato_cargo: '',
  endereco: '', numero: '', complemento: '', bairro: '',
  cidade: '', estado: '', cep: '', observacoes: '',
}

const form = reactive({ ...defaultForm })

function onCnpjInput(event) {
  const formatted = formatCnpj(event.target.value)
  form.cnpj = formatted
  event.target.value = formatted
}

function onCpfInput(event) {
  const formatted = formatCpf(event.target.value)
  form.cpf = formatted
  event.target.value = formatted
}

async function buscarEnderecoPorCep(digits) {
  lastSearchedCep.value = digits
  loadingCep.value = true
  try {
    const res = await lookupCep(digits)
    if (onlyDigits(form.cep) !== digits) return
    if (res?.notFound) {
      toast.add({ severity: 'warn', summary: 'CEP não encontrado', detail: 'Confira o CEP digitado.', life: 3000 })
      return
    }
    if (res?.error) {
      toast.add({ severity: 'warn', summary: 'Consulta de CEP', detail: 'Não foi possível consultar o CEP no momento.', life: 3000 })
      return
    }
    if (res) {
      form.cep = res.cep
      if (res.logradouro) form.endereco = res.logradouro
      else if (res.endereco) form.endereco = res.endereco
      if (res.bairro) form.bairro = res.bairro
      if (res.cidade) form.cidade = res.cidade
      if (res.estado) form.estado = res.estado
    }
  } finally {
    loadingCep.value = false
  }
}

function onCepInput(event) {
  const formatted = formatCep(event.target.value)
  form.cep = formatted
  event.target.value = formatted
  const digits = onlyDigits(formatted)
  if (digits.length === 8 && digits !== lastSearchedCep.value) {
    buscarEnderecoPorCep(digits)
  } else if (digits.length < 8) {
    lastSearchedCep.value = ''
  }
}

let debounceTimer = null
function debouncedFetch() {
  clearTimeout(debounceTimer)
  debounceTimer = setTimeout(() => { skip.value = 0; fetchClientes() }, 300)
}

async function fetchClientes() {
  loading.value = true
  try {
    const params = { skip: skip.value, limit }
    if (search.value) params.search = search.value
    const { data } = await api.get('/api/clientes', { params })
    clientes.value = data.items
    total.value = data.total
  } catch {
    toast.add({ severity: 'error', summary: 'Erro', detail: 'Erro ao carregar clientes', life: 3000 })
  } finally {
    loading.value = false
  }
}

function openDialog(cliente = null) {
  editingCliente.value = cliente
  if (cliente) {
    Object.keys(defaultForm).forEach(key => {
      form[key] = cliente[key] || ''
    })
    if (form.cpf) form.cpf = formatCpf(form.cpf)
    if (form.cnpj) form.cnpj = formatCnpj(form.cnpj)
    if (form.cep) form.cep = formatCep(form.cep)
  } else {
    Object.assign(form, defaultForm)
  }
  lastSearchedCep.value = onlyDigits(form.cep || '')
  dialogVisible.value = true
}

async function handleSave() {
  saving.value = true
  try {
    const payload = {}
    Object.keys(defaultForm).forEach(key => {
      const val = typeof form[key] === 'string' ? form[key].trim() : form[key]
      if (key === 'razao_social') {
        payload[key] = val
      } else {
        payload[key] = val ? val : null
      }
    })
    if (editingCliente.value) {
      await api.put(`/api/clientes/${editingCliente.value.id}`, payload)
      toast.add({ severity: 'success', summary: 'Sucesso', detail: 'Cliente atualizado', life: 3000 })
    } else {
      await api.post('/api/clientes', payload)
      toast.add({ severity: 'success', summary: 'Sucesso', detail: 'Cliente cadastrado', life: 3000 })
    }
    dialogVisible.value = false
    await fetchClientes()
  } catch (e) {
    toast.add({ severity: 'error', summary: 'Erro', detail: errorMessage(e, 'Erro ao salvar'), life: 3000 })
  } finally {
    saving.value = false
  }
}

function confirmDelete(cliente) {
  confirm.require({
    message: `Deseja excluir o cliente "${cliente.nome_fantasia || cliente.razao_social}"?`,
    header: 'Confirmar Exclusão',
    icon: 'pi pi-exclamation-triangle',
    acceptLabel: 'Excluir',
    rejectLabel: 'Cancelar',
    accept: async () => {
      try {
        await api.delete(`/api/clientes/${cliente.id}`)
        toast.add({ severity: 'success', summary: 'Sucesso', detail: 'Cliente excluído', life: 3000 })
        await fetchClientes()
      } catch (e) {
        toast.add({ severity: 'error', summary: 'Erro', detail: 'Erro ao excluir', life: 3000 })
      }
    },
  })
}

onMounted(fetchClientes)
</script>

<style scoped>
.clientes-view {
  display: flex;
  flex-direction: column;
  gap: 1.25rem;
}

.page-header {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
}

.page-header h2 {
  font-size: 1.35rem;
  font-weight: 700;
}

.page-desc {
  color: var(--text-muted);
  font-size: 0.9rem;
  margin-top: 0.25rem;
}

.search-bar {
  padding: 0.75rem 1rem;
  display: flex;
  align-items: center;
  gap: 1rem;
}

.search-bar .p-input-icon-left {
  width: 100%;
  position: relative;
}

.search-bar .p-input-icon-left > i {
  position: absolute;
  left: 0.75rem;
  top: 50%;
  transform: translateY(-50%);
  color: var(--text-muted);
  z-index: 1;
}

.search-bar :deep(.p-inputtext) {
  padding-left: 2.25rem !important;
}

.w-full { width: 100%; }

.search-stats {
  font-size: 0.8rem;
  color: var(--text-muted);
  white-space: nowrap;
}

.table-card {
  padding: 0;
  overflow-x: auto;
  -webkit-overflow-scrolling: touch;
}

.cell-primary {
  font-weight: 600;
  font-size: 0.9rem;
}

.cell-secondary {
  font-size: 0.8rem;
  color: var(--text-muted);
}

.mono {
  font-family: 'Courier New', monospace;
  font-size: 0.85rem;
}

.text-muted {
  color: var(--text-muted);
}

.action-buttons {
  display: flex;
  gap: 0.25rem;
}

.empty-table {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 3rem;
  gap: 0.75rem;
  color: var(--text-muted);
}

.empty-table i {
  font-size: 2rem;
}

/* Pagination */
.pagination-bar {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 0.75rem;
}

.pagination-info {
  font-size: 0.85rem;
  color: var(--text-secondary);
}

/* Dialog */
.dialog-form {
  display: flex;
  flex-direction: column;
  gap: 1rem;
  padding-top: 0.5rem;
}

.form-section-title {
  font-size: 0.85rem;
  font-weight: 700;
  color: var(--primary-400);
  text-transform: uppercase;
  letter-spacing: 0.5px;
  margin-top: 0.5rem;
  padding-bottom: 0.25rem;
  border-bottom: 1px solid var(--border-color);
}

.field {
  display: flex;
  flex-direction: column;
  gap: 0.4rem;
  flex: 1;
}

.field label {
  font-size: 0.8rem;
  font-weight: 600;
  color: var(--text-secondary);
}

.field :deep(.p-inputtext),
.field :deep(.p-textarea) {
  width: 100%;
}

.field-row {
  display: flex;
  gap: 1rem;
}

.flex-1 { flex: 1; }
.flex-2 { flex: 2; }

.dialog-actions {
  display: flex;
  justify-content: flex-end;
  gap: 0.75rem;
  margin-top: 0.5rem;
}

@media (max-width: 640px) {
  .field-row {
    flex-direction: column;
    gap: 0.75rem;
  }
}
</style>
