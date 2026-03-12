<!-- Composant 2: PaymentReceipt.svelte -->
<script lang="ts">
  import type { PaymentResponse } from '$lib/types/payment';
  import Button from '$lib/components/ui/Button.svelte';

  export let payment: PaymentResponse;
  export let onClose: () => void = () => {};

  const formatDate = (dateString: string) => {
    return new Date(dateString).toLocaleDateString('fr-FR', {
      day: '2-digit',
      month: 'long',
      year: 'numeric',
      hour: '2-digit',
      minute: '2-digit'
    });
  };

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'completed': return 'text-green-600';
      case 'pending': return 'text-yellow-600';
      case 'failed': return 'text-red-600';
      case 'refunded': return 'text-blue-600';
      default: return 'text-gray-600';
    }
  };

  const getStatusText = (status: string) => {
    switch (status) {
      case 'completed': return 'Paiement réussi';
      case 'pending': return 'En attente';
      case 'failed': return 'Échec du paiement';
      case 'refunded': return 'Remboursé';
      default: return 'Inconnu';
    }
  };

  const getPaymentMethodIcon = (method: string) => {
    switch (method) {
      case 'card': return '💳 Carte bancaire';
      case 'orange_money': return '🟠 Orange Money';
      case 'moov_money': return '🔵 Moov Money';
      case 'wave': return '🌊 Wave';
      default: return '💳 ' + method.replace('_', ' ');
    }
  };
</script>

<div class="bg-white rounded-lg shadow-xl max-w-md mx-auto">
  <!-- En-tête -->
  <div class="bg-gradient-to-r from-blue-600 to-purple-600 rounded-t-lg p-6 text-white">
    <div class="flex justify-between items-start">
      <div>
        <h2 class="text-2xl font-bold">Reçu de paiement</h2>
        <p class="text-blue-100">Transaction #{payment.transaction_id.substring(0, 8)}</p>
      </div>
      <div class="text-right">
        <div class="text-3xl font-bold">{payment.amount.toLocaleString()} {payment.currency}</div>
        <div class={`font-medium ${getStatusColor(payment.status)}`}>
          {getStatusText(payment.status)}
        </div>
      </div>
    </div>
  </div>

  <!-- Contenu -->
  <div class="p-6">
    <!-- Informations de transaction -->
    <div class="space-y-4 mb-6">
      <div class="flex justify-between">
        <span class="text-gray-600">Date</span>
        <span class="font-medium">{formatDate(payment.paid_at || payment.created_at)}</span>
      </div>
      
      <div class="flex justify-between">
        <span class="text-gray-600">Méthode de paiement</span>
        <span class="font-medium">{getPaymentMethodIcon(payment.payment_method)}</span>
      </div>
      
      {#if payment.card_last4}
        <div class="flex justify-between">
          <span class="text-gray-600">Carte</span>
          <span class="font-medium">•••• {payment.card_last4}</span>
        </div>
      {/if}
      
      <div class="flex justify-between">
        <span class="text-gray-600">Type de transaction</span>
        <span class="font-medium capitalize">{payment.transaction_type}</span>
      </div>
    </div>

    <!-- Description -->
    {#if payment.description}
      <div class="border-t border-gray-200 pt-4 mb-6">
        <h3 class="font-semibold text-gray-800 mb-2">Description</h3>
        <p class="text-gray-700">{payment.description}</p>
      </div>
    {/if}

    <!-- Actions -->
    <div class="border-t border-gray-200 pt-6">
      <div class="flex flex-col sm:flex-row gap-3">
        <Button
          variant="primary"
          on:click={() => window.print()}
        >
          <svg xmlns="http://www.w3.org/2000/svg" class="h-5 w-5 mr-2" viewBox="0 0 20 20" fill="currentColor">
            <path fill-rule="evenodd" d="M5 4v3H4a2 2 0 00-2 2v3a2 2 0 002 2h1v2a2 2 0 002 2h6a2 2 0 002-2v-2h1a2 2 0 002-2V9a2 2 0 00-2-2h-1V4a2 2 0 00-2-2H7a2 2 0 00-2 2zm8 0H7v3h6V4zm0 8H7v4h6v-4z" clip-rule="evenodd" />
          </svg>
          Imprimer
        </Button>
        
        <Button
          variant="secondary"
          on:click={onClose}
        >
          Fermer
        </Button>
      </div>
      
      <div class="text-center mt-4">
        <a
          href={`/paiement/historique`}
          class="text-blue-600 hover:text-blue-800 text-sm font-medium"
        >
          Voir l'historique des paiements →
        </a>
      </div>
    </div>
  </div>

  <!-- Pied de page -->
  <div class="bg-gray-50 rounded-b-lg p-4 border-t border-gray-200">
    <div class="flex items-center justify-center">
      <svg xmlns="http://www.w3.org/2000/svg" class="h-5 w-5 text-green-500 mr-2" viewBox="0 0 20 20" fill="currentColor">
        <path fill-rule="evenodd" d="M2.166 4.999A11.954 11.954 0 0010 1.944 11.954 11.954 0 0017.834 5c.11.65.166 1.32.166 2.001 0 5.225-3.34 9.67-8 11.317C5.34 16.67 2 12.225 2 7c0-.682.057-1.35.166-2.001zm11.541 3.708a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clip-rule="evenodd" />
      </svg>
      <span class="text-sm text-gray-600">
        Transaction sécurisée et cryptée
      </span>
    </div>
  </div>
</div>

<style>
  @media print {
    button {
      display: none !important;
    }
    
    a {
      display: none !important;
    }
  }
</style>