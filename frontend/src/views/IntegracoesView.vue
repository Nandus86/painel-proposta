<template>
  <div class="integracoes-view fade-in">
    <div class="page-header">
      <h2>Integrações</h2>
      <p class="page-desc">Conecte sua conta a outros serviços e plataformas.</p>
    </div>

    <div class="content-card glass">
      <h3 class="section-title"><i class="pi pi-whatsapp" style="color:#22c55e;"></i> WhatsApp</h3>
      <p class="section-desc">Envie propostas e orçamentos pelo WhatsApp dos seus clientes.</p>
      <WhatsAppConnect />
    </div>
  </div>
</template>

<script setup>
import WhatsAppConnect from '../components/WhatsAppConnect.vue'
</script>

<style scoped>
.page-header {
  margin-bottom: 1.5rem;
}
.page-header h2 {
  font-family: var(--font-headline);
  font-size: 1.375rem;
  font-weight: 600;
  color: var(--text-primary);
}
.page-desc {
  color: var(--text-secondary);
  font-size: 0.9rem;
  margin-top: 0.25rem;
}
.content-card {
  padding: 1.75rem;
  border-radius: var(--border-radius-md);
}
.section-title {
  font-family: var(--font-headline);
  font-size: 1.1rem;
  font-weight: 600;
  display: flex;
  align-items: center;
  gap: 0.5rem;
  margin-bottom: 0.4rem;
  color: var(--text-primary);
}
.section-desc {
  color: var(--text-secondary);
  font-size: 0.88rem;
  margin-bottom: 1.25rem;
}
</style>
