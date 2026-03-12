<script lang="ts">
  import { onMount } from 'svelte';
  import { paymentStore, recentPayments, financialSummary } from '$lib/stores/payment';
  import Alert from '$lib/components/ui/Alert.svelte';
  import Button from '$lib/components/ui/Button.svelte';
  import LoadingSpinner from '$lib/components/ui/LoadingSpinner.svelte';
  import type { PaymentResponse } from '$lib/types/payment';

  // Variables réactives pour les stores
  let loading = $state(false);
  let error = $state<string | null>(null);
  let paymentHistory = $state<PaymentResponse[]>([]);
  
  // Variables pour les stores dérivés avec types explicites
  let summary = $state<{
    totalSpent: number;
    totalRefunded: number;
    netSpent: number;
    credits: number;
    lastPayment: {
      date: string;
      amount: number;
      method: string;
    } | null;
    invoicesCount: number;
    activeSubscription: boolean;
  }>({
    totalSpent: 0,
    totalRefunded: 0,
    netSpent: 0,
    credits: 0,
    lastPayment: null,
    invoicesCount: 0,
    activeSubscription: false
  });
  
  let recent = $state<Array<{
    id: number;
    date: string;
    amount: number;
    currency: string;
    method: string;
    status: string;
    description?: string;
  }>>([]);
  
  // Variables locales
  let filterStatus = $state('all');
  let filterMethod = $state('all');

  // S'abonner aux stores
  $effect(() => {
    // Abonnement au store principal
    const unsubscribePayment = paymentStore.subscribe((state) => {
      loading = state.loading;
      error = state.error;
      paymentHistory = state.paymentHistory;
    });
    
    // Abonnement au store dérivé financialSummary
    const unsubscribeSummary = financialSummary.subscribe((state) => {
      summary = state;
    });
    
    // Abonnement au store dérivé recentPayments
    const unsubscribeRecent = recentPayments.subscribe((state) => {
      recent = state;
    });
    
    return () => {
      unsubscribePayment();
      unsubscribeSummary();
      unsubscribeRecent();
    };
  });

  onMount(async () => {
    await paymentStore.fetchPaymentHistory();
  });

  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'completed':
        return { color: 'text-green-500', bg: 'bg-green-100', symbol: '✓' };
      case 'failed':
        return { color: 'text-red-500', bg: 'bg-red-100', symbol: '✗' };
      case 'pending':
        return { color: 'text-yellow-500', bg: 'bg-yellow-100', symbol: '⏳' };
      case 'refunded':
        return { color: 'text-blue-500', bg: 'bg-blue-100', symbol: '↩' };
      default:
        return { color: 'text-gray-500', bg: 'bg-gray-100', symbol: '?' };
    }
  };

  const getMethodIcon = (method: string) => {
    switch (method) {
      case 'card':
        return '💳';
      case 'orange_money':
        return '🟠';
      case 'moov_money':
        return '🔵';
      case 'wave':
        return '🌊';
      default:
        return '💳';
    }
  };

  const formatDate = (dateString: string) => {
    return new Date(dateString).toLocaleDateString('fr-FR', {
      day: '2-digit',
      month: '2-digit',
      year: 'numeric',
      hour: '2-digit',
      minute: '2-digit'
    });
  };

  const filteredPayments = $derived(
    paymentHistory.filter(payment => {
      const statusMatch = filterStatus === 'all' || payment.status === filterStatus;
      const methodMatch = filterMethod === 'all' || payment.payment_method === filterMethod;
      return statusMatch && methodMatch;
    })
  );
</script>

<div class="container mx-auto px-4 py-8">
  <!-- En-tête -->
  <div class="mb-8">
    <h1 class="text-3xl font-bold text-gray-900 mb-2">Historique des paiements</h1>
    <p class="text-gray-600">Suivez tous vos paiements et transactions</p>
  </div>

  <!-- Résumé financier -->
  <div class="grid grid-cols-1 md:grid-cols-4 gap-6 mb-8">
    <div class="bg-white rounded-lg shadow p-6">
      <p class="text-sm text-gray-500 mb-2">Dépenses totales</p>
      <p class="text-2xl font-bold text-gray-900">
        {summary.totalSpent.toLocaleString()} XOF
      </p>
    </div>
    <div class="bg-white rounded-lg shadow p-6">
      <p class="text-sm text-gray-500 mb-2">Remboursements</p>
      <p class="text-2xl font-bold text-blue-600">
        {summary.totalRefunded.toLocaleString()} XOF
      </p>
    </div>
    <div class="bg-white rounded-lg shadow p-6">
      <p class="text-sm text-gray-500 mb-2">Dépenses nettes</p>
      <p class="text-2xl font-bold text-green-600">
        {summary.netSpent.toLocaleString()} XOF
      </p>
    </div>
    <div class="bg-white rounded-lg shadow p-6">
      <p class="text-sm text-gray-500 mb-2">Crédits disponibles</p>
      <p class="text-2xl font-bold text-purple-600">
        {summary.credits.toLocaleString()} XOF
      </p>
    </div>
  </div>

  <!-- Filtres -->
  <div class="bg-white rounded-lg shadow p-4 mb-6">
    <div class="flex flex-wrap gap-4">
      <div>
        <!-- svelte-ignore a11y_label_has_associated_control -->
        <label class="block text-sm font-medium text-gray-700 mb-1">Statut</label>
        <select 
          bind:value={filterStatus}
          class="block w-full rounded-md border border-gray-300 bg-white py-2 px-3 shadow-sm focus:border-blue-500 focus:outline-none focus:ring-blue-500 sm:text-sm"
        >
          <option value="all">Tous les statuts</option>
          <option value="completed">Complété</option>
          <option value="pending">En attente</option>
          <option value="failed">Échoué</option>
          <option value="refunded">Remboursé</option>
        </select>
      </div>
      
      <div>
        <!-- svelte-ignore a11y_label_has_associated_control -->
        <label class="block text-sm font-medium text-gray-700 mb-1">Méthode</label>
        <select 
          bind:value={filterMethod}
          class="block w-full rounded-md border border-gray-300 bg-white py-2 px-3 shadow-sm focus:border-blue-500 focus:outline-none focus:ring-blue-500 sm:text-sm"
        >
          <option value="all">Toutes les méthodes</option>
          <option value="card">Carte bancaire</option>
          <option value="orange_money">Orange Money</option>
          <option value="moov_money">Moov Money</option>
          <option value="wave">Wave</option>
        </select>
      </div>

      <div class="flex items-end">
        <Button
          variant="secondary"
          on:click={() => paymentStore.fetchPaymentHistory()}
          disabled={loading}
        >
          {#if loading}
            <LoadingSpinner size="medium"/>
          {/if}
          Actualiser
        </Button>
      </div>
    </div>
  </div>

  <!-- Liste des paiements -->
  <div class="bg-white rounded-lg shadow overflow-hidden">
    {#if error}
      <div class="p-6">
        <Alert type="error" message={error}/>
      </div>
    {:else if loading && paymentHistory.length === 0}
      <div class="flex justify-center items-center h-64">
        <LoadingSpinner size="large" />
      </div>
    {:else if filteredPayments.length === 0}
      <div class="text-center py-12">
        <p class="text-gray-500 mb-4">Aucun paiement trouvé</p>
        <Button variant="primary" href="/paiement">Explorer les plans</Button>
      </div>
    {:else}
      <table class="min-w-full divide-y divide-gray-200">
        <thead class="bg-gray-50">
          <tr>
            <th scope="col" class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
              Transaction
            </th>
            <th scope="col" class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
              Montant
            </th>
            <th scope="col" class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
              Méthode
            </th>
            <th scope="col" class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
              Statut
            </th>
            <th scope="col" class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
              Date
            </th>
          </tr>
        </thead>
        <tbody class="bg-white divide-y divide-gray-200">
          {#each filteredPayments as payment}
            {@const statusInfo = getStatusIcon(payment.status)}

            <tr class="hover:bg-gray-50">
              <td class="px-6 py-4">
                <div class="flex items-center">
                  <div class="flex-shrink-0">
                    <div class={`h-8 w-8 rounded-full flex items-center justify-center ${statusInfo.bg}`}>
                      <span class={`font-bold ${statusInfo.color}`}>
                        {statusInfo.symbol}
                      </span>
                    </div>
                  </div>

                  <div class="ml-4">
                    <div class="text-sm font-medium text-gray-900">
                      {payment.description || 'Paiement'}
                    </div>
                    <div class="text-sm text-gray-500">
                      {payment.transaction_id.substring(0, 8)}...
                    </div>
                  </div>
                </div>
              </td>

              <td class="px-6 py-4">
                <div class="text-sm font-semibold text-gray-900">
                  {payment.amount.toLocaleString()} {payment.currency}
                </div>
              </td>

              <td class="px-6 py-4">
                <div class="flex items-center">
                  <span class="text-lg mr-2">
                    {getMethodIcon(payment.payment_method)}
                  </span>
                  <span class="text-sm text-gray-900 capitalize">
                    {payment.payment_method.replace('_', ' ')}
                  </span>
                </div>
              </td>

              <td class="px-6 py-4">
                <span
                  class={`inline-flex items-center px-3 py-0.5 rounded-full text-sm font-medium ${
                    payment.status === 'completed'
                      ? 'bg-green-100 text-green-800'
                      : payment.status === 'pending'
                      ? 'bg-yellow-100 text-yellow-800'
                      : payment.status === 'failed'
                      ? 'bg-red-100 text-red-800'
                      : 'bg-blue-100 text-blue-800'
                  }`}
                >
                  {payment.status === 'completed'
                    ? 'Complété'
                    : payment.status === 'pending'
                    ? 'En attente'
                    : payment.status === 'failed'
                    ? 'Échoué'
                    : 'Remboursé'}
                </span>
              </td>

              <td class="px-6 py-4 text-sm text-gray-500">
                {formatDate(payment.paid_at || payment.created_at)}
              </td>
            </tr>
          {/each}
        </tbody>
      </table>
      
      <!-- Pagination -->
      <div class="bg-gray-50 px-6 py-3 border-t border-gray-200">
        <div class="flex items-center justify-between">
          <div class="text-sm text-gray-500">
            Affichage de <span class="font-medium">{filteredPayments.length}</span> transactions
          </div>
          <Button
            variant="secondary"
            size="medium"
            on:click={() => paymentStore.fetchPaymentHistory(100)}
          >
            Voir plus
          </Button>
        </div>
      </div>
    {/if}
  </div>
</div>