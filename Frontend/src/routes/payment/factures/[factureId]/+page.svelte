<script lang="ts">
  import { paymentStore } from '$lib/stores/payment';
  import Alert from '$lib/components/ui/Alert.svelte';
  import Button from '$lib/components/ui/Button.svelte';
  import LoadingSpinner from '$lib/components/ui/LoadingSpinner.svelte';
  import { get } from 'svelte/store';
  
  const { loading, error, currentInvoice } = get(paymentStore);
    
  const formatDate = (dateString: string) => {
    return new Date(dateString).toLocaleDateString('fr-FR', {
      day: '2-digit',
      month: 'long',
      year: 'numeric'
    });
  };
  
  const printInvoice = () => {
    window.print();
  };
  
  const downloadInvoice = () => {
    if (currentInvoice?.pdf_url) {
      window.open(currentInvoice.pdf_url, '_blank');
    }
  };
  
  const getStatusInfo = (status: string) => {
    switch (status) {
      case 'paid':
        return { 
          text: 'Payée', 
          color: 'text-green-500', 
          bg: 'bg-green-100',
          icon: '✓'
        };
        case 'pending':
          return { 
            text: 'En attente', 
            color: 'text-yellow-500', 
            bg: 'bg-yellow-100',
            icon: '⏳'
          };
          case 'overdue':
            return { 
              text: 'En retard', 
              color: 'text-red-500', 
              bg: 'bg-red-100',
              icon: '⚠️'
            };
            default:
              return { 
                text: 'Non payée', 
                color: 'text-gray-500', 
                bg: 'bg-gray-100',
                icon: '❓'
              };
            }
          };
        // Variable pour stocker le statut calculé
  let statusInfo = $derived(currentInvoice ? getStatusInfo(currentInvoice.status) : null);
</script>

<div class="container mx-auto px-4 py-8 max-w-4xl">
  <!-- Navigation -->
  <nav class="mb-8">
    <a href="/paiement/historique" class="text-blue-600 hover:text-blue-800 flex items-center gap-2">
      <svg xmlns="http://www.w3.org/2000/svg" class="h-5 w-5" viewBox="0 0 20 20" fill="currentColor">
        <path fill-rule="evenodd" d="M9.707 16.707a1 1 0 01-1.414 0l-6-6a1 1 0 010-1.414l6-6a1 1 0 011.414 1.414L5.414 9H17a1 1 0 110 2H5.414l4.293 4.293a1 1 0 010 1.414z" clip-rule="evenodd" />
      </svg>
      Retour à l'historique
    </a>
  </nav>

  {#if error}
    <div class="mb-6">
      <Alert type="error" message={error} />
    </div>
  {/if}

  {#if loading && !currentInvoice}
    <div class="flex justify-center items-center h-64">
      <LoadingSpinner size="large" />
    </div>
  {:else if !currentInvoice}
    <div class="text-center py-12">
      <svg xmlns="http://www.w3.org/2000/svg" class="h-12 w-12 text-red-500 mx-auto mb-4" viewBox="0 0 20 20" fill="currentColor">
        <path fill-rule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zM8.707 7.293a1 1 0 00-1.414 1.414L8.586 10l-1.293 1.293a1 1 0 101.414 1.414L10 11.414l1.293 1.293a1 1 0 001.414-1.414L11.414 10l1.293-1.293a1 1 0 00-1.414-1.414L10 8.586 8.707 7.293z" clip-rule="evenodd" />
      </svg>
      <h2 class="text-2xl font-bold text-gray-900 mb-2">Facture non trouvée</h2>
      <p class="text-gray-600 mb-6">La facture que vous recherchez n'existe pas ou a été supprimée.</p>
      <Button variant="primary" href="/paiement/historique">Voir l'historique</Button>
    </div>
  {:else}
    <!-- Actions -->
    <div class="flex justify-between items-center mb-8">
      <div>
        <h1 class="text-3xl font-bold text-gray-900">Facture #{currentInvoice.invoice_number}</h1>
        <p class="text-gray-600">Émise le {formatDate(currentInvoice.created_at)}</p>
      </div>
      <div class="flex gap-3">
        {#if currentInvoice.pdf_url}
          <Button variant="secondary" on:click={downloadInvoice}>
            <svg xmlns="http://www.w3.org/2000/svg" class="h-5 w-5 mr-2" viewBox="0 0 20 20" fill="currentColor">
              <path fill-rule="evenodd" d="M3 17a1 1 0 011-1h12a1 1 0 110 2H4a1 1 0 01-1-1zm3.293-7.707a1 1 0 011.414 0L9 10.586V3a1 1 0 112 0v7.586l1.293-1.293a1 1 0 111.414 1.414l-3 3a1 1 0 01-1.414 0l-3-3a1 1 0 010-1.414z" clip-rule="evenodd" />
            </svg>
            Télécharger PDF
          </Button>
        {/if}
        <Button variant="secondary" on:click={printInvoice}>
          <svg xmlns="http://www.w3.org/2000/svg" class="h-5 w-5 mr-2" viewBox="0 0 20 20" fill="currentColor">
            <path fill-rule="evenodd" d="M5 4v3H4a2 2 0 00-2 2v3a2 2 0 002 2h1v2a2 2 0 002 2h6a2 2 0 002-2v-2h1a2 2 0 002-2V9a2 2 0 00-2-2h-1V4a2 2 0 00-2-2H7a2 2 0 00-2 2zm8 0H7v3h6V4zm0 8H7v4h6v-4z" clip-rule="evenodd" />
          </svg>
          Imprimer
        </Button>
      </div>
    </div>

    <div class="bg-white rounded-lg shadow-md overflow-hidden">
      <!-- En-tête de la facture -->
      <div class="p-8 border-b border-gray-200">
        <div class="grid grid-cols-1 md:grid-cols-2 gap-8">
          <div>
            <h2 class="text-lg font-semibold text-gray-800 mb-4">Facturé à</h2>
            <p class="text-gray-700">Vous</p>
            <p class="text-gray-700">Membre depuis {formatDate(currentInvoice.created_at)}</p>
          </div>
          <div class="text-right">
            <div class="inline-block">
              {#if statusInfo}
                <div class={`inline-flex items-center px-4 py-2 rounded-lg ${statusInfo.bg} mb-4`}>
                  <span class={`font-bold text-lg mr-2 ${statusInfo.color}`}>{statusInfo.icon}</span>
                  <span class={`font-semibold ${statusInfo.color}`}>{statusInfo.text}</span>
                </div>
              {/if}
              <p class="text-sm text-gray-500">
                {#if currentInvoice.due_date}
                  Échéance : {formatDate(currentInvoice.due_date)}
                {/if}
              </p>
            </div>
          </div>
        </div>
      </div>

      <!-- Détails de la facture -->
      <div class="p-8">
        <div class="mb-8">
          <h3 class="text-lg font-semibold text-gray-800 mb-4">Détails de la facture</h3>
          <table class="min-w-full">
            <thead>
              <tr class="border-b border-gray-200">
                <th class="text-left py-3 text-sm font-medium text-gray-500">Description</th>
                <th class="text-right py-3 text-sm font-medium text-gray-500">Montant</th>
              </tr>
            </thead>
            <tbody>
              <tr class="border-b border-gray-100">
                <td class="py-4 text-gray-700">Abonnement</td>
                <td class="py-4 text-right font-medium">{currentInvoice.amount.toLocaleString()} {currentInvoice.currency}</td>
              </tr>
              {#if currentInvoice.tax_amount > 0}
                <tr class="border-b border-gray-100">
                  <td class="py-4 text-gray-700">Taxes</td>
                  <td class="py-4 text-right font-medium">{currentInvoice.tax_amount.toLocaleString()} {currentInvoice.currency}</td>
                </tr>
              {/if}
              <tr class="bg-gray-50">
                <td class="py-4 font-semibold text-gray-900">Total</td>
                <td class="py-4 text-right font-bold text-lg text-gray-900">
                  {currentInvoice.total_amount.toLocaleString()} {currentInvoice.currency}
                </td>
              </tr>
            </tbody>
          </table>
        </div>

        <!-- Période de facturation -->
        {#if currentInvoice.period_start && currentInvoice.period_end}
          <div class="mb-8">
            <h3 class="text-lg font-semibold text-gray-800 mb-4">Période de facturation</h3>
            <div class="flex items-center gap-4">
              <div class="bg-blue-50 rounded-lg p-4 flex-1">
                <p class="text-sm text-gray-500">Du</p>
                <p class="font-medium">{formatDate(currentInvoice.period_start)}</p>
              </div>
              <div class="text-gray-400">→</div>
              <div class="bg-blue-50 rounded-lg p-4 flex-1">
                <p class="text-sm text-gray-500">Au</p>
                <p class="font-medium">{formatDate(currentInvoice.period_end)}</p>
              </div>
            </div>
          </div>
        {/if}

        <!-- Informations de paiement -->
        <div>
          <h3 class="text-lg font-semibold text-gray-800 mb-4">Informations de paiement</h3>
          <div class="bg-gray-50 rounded-lg p-6">
            <div class="grid grid-cols-1 md:grid-cols-2 gap-6">
              <div>
                <p class="text-sm text-gray-500 mb-1">Numéro de facture</p>
                <p class="font-medium">{currentInvoice.invoice_number}</p>
              </div>
              <div>
                <p class="text-sm text-gray-500 mb-1">Date d'émission</p>
                <p class="font-medium">{formatDate(currentInvoice.created_at)}</p>
              </div>
              {#if currentInvoice.paid_at}
                <div>
                  <p class="text-sm text-gray-500 mb-1">Date de paiement</p>
                  <p class="font-medium">{formatDate(currentInvoice.paid_at)}</p>
                </div>
              {/if}
              {#if currentInvoice.due_date}
                <div>
                  <p class="text-sm text-gray-500 mb-1">Date d'échéance</p>
                  <p class="font-medium">{formatDate(currentInvoice.due_date)}</p>
                </div>
              {/if}
            </div>
          </div>
        </div>

        <!-- Notes -->
        {#if currentInvoice.notes}
          <div class="mt-8">
            <h3 class="text-lg font-semibold text-gray-800 mb-4">Notes</h3>
            <div class="bg-yellow-50 border border-yellow-200 rounded-lg p-4">
              <p class="text-yellow-800">{currentInvoice.notes}</p>
            </div>
          </div>
        {/if}
      </div>

      <!-- Pied de page -->
      <div class="bg-gray-50 p-8 border-t border-gray-200">
        <div class="flex flex-col md:flex-row justify-between items-center gap-4">
          <div class="text-center md:text-left">
            <p class="text-sm text-gray-500">Merci pour votre confiance</p>
            <p class="font-medium text-gray-900">L'équipe de LearnLab</p>
          </div>
          <div class="text-center md:text-right">
            <p class="text-sm text-gray-500">Questions concernant cette facture ?</p>
            <a href="/support" class="text-blue-600 hover:text-blue-800 font-medium">Contactez notre support</a>
          </div>
        </div>
      </div>
    </div>

    <!-- Information supplémentaire -->
    <div class="mt-8 grid grid-cols-1 md:grid-cols-3 gap-6">
      <div class="bg-white rounded-lg shadow p-6">
        <div class="h-8 w-8 text-blue-500 mb-3">📄</div>
        <h4 class="font-semibold text-gray-800 mb-2">Besoin d'une copie ?</h4>
        <p class="text-sm text-gray-600">
          Téléchargez un PDF de cette facture pour vos archives.
        </p>
      </div>
      <div class="bg-white rounded-lg shadow p-6">
        <div class="h-8 w-8 text-green-500 mb-3">✓</div>
        <h4 class="font-semibold text-gray-800 mb-2">Paiement sécurisé</h4>
        <p class="text-sm text-gray-600">
          Tous les paiements sont traités de manière sécurisée et cryptée.
        </p>
      </div>
      <div class="bg-white rounded-lg shadow p-6">
        <div class="h-8 w-8 text-yellow-500 mb-3">⏰</div>
        <h4 class="font-semibold text-gray-800 mb-2">Facturation récurrente</h4>
        <p class="text-sm text-gray-600">
          Vos factures sont automatiquement générées à chaque période de facturation.
        </p>
      </div>
    </div>
  {/if}
</div>

<style>
  @media print {
    :global(nav),
    :global(.flex > .hidden.print\:hidden),
    :global(button) {
      display: none !important;
    }

    .container {
      max-width: 100% !important;
      padding: 0 !important;
    }

    .shadow,
    .shadow-md {
      box-shadow: none !important;
    }

    .border {
      border: 1px solid #e5e7eb !important;
    }
  }
</style>
