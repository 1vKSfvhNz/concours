<!-- src/routes/payment/succes/+page.svelte -->
<script lang="ts">
  import { onMount } from 'svelte';
  import { paymentStore, subscriptionSummary } from '$lib/stores/payment';
  import { goto } from '$app/navigation';

  let error: string | null = null;
  let loading = false;

  onMount(async () => {
    // Si l'abonnement n'est pas déjà dans le store, on le charge
    if (!$paymentStore.subscription) {
      loading = true;
      try {
        await paymentStore.fetchSubscription();
      } catch (err: any) {
        error = err.message || 'Impossible de charger les détails de l’abonnement.';
      } finally {
        loading = false;
      }
    }
  });

  // Utilisation du store dérivé pour un affichage simplifié
  $: summary = $subscriptionSummary;
</script>

<div class="min-h-screen bg-gray-50 py-12 px-4 sm:px-6 lg:px-8">
  <div class="max-w-3xl mx-auto">
    {#if loading}
      <div class="text-center py-12">
        <div class="inline-block animate-spin rounded-full h-8 w-8 border-4 border-blue-600 border-t-transparent"></div>
        <p class="mt-4 text-gray-600">Chargement de votre abonnement...</p>
      </div>
    {:else if error}
      <div class="bg-red-50 border border-red-200 text-red-700 p-4 rounded-lg">
        {error}
        <button
          on:click={() => goto('/payment')}
          class="mt-2 text-sm underline"
        >
          Retour aux plans
        </button>
      </div>
    {:else if summary}
      <div class="bg-white rounded-2xl shadow-xl overflow-hidden">
        <!-- En-tête avec succès -->
        <div class="bg-gradient-to-r from-green-500 to-green-600 px-6 py-8 text-center">
          <div class="inline-flex items-center justify-center w-16 h-16 bg-white rounded-full mb-4">
            <svg class="w-8 h-8 text-green-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M5 13l4 4L19 7" />
            </svg>
          </div>
          <h1 class="text-2xl font-bold text-white">Paiement réussi !</h1>
          <p class="text-green-100 mt-1">Votre abonnement est maintenant actif</p>
        </div>

        <!-- Détails de l'abonnement -->
        <div class="p-6 space-y-6">
          <div class="border-b border-gray-200 pb-4">
            <h2 class="text-lg font-semibold text-gray-900">Récapitulatif</h2>
          </div>

          <div class="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div class="bg-gray-50 p-4 rounded-lg">
              <p class="text-sm text-gray-500">Plan</p>
              <p class="text-lg font-medium text-gray-900">{summary.planName}</p>
            </div>
            <div class="bg-gray-50 p-4 rounded-lg">
              <p class="text-sm text-gray-500">Montant</p>
              <p class="text-lg font-medium text-gray-900">
                {summary.price.toLocaleString()} {summary.currency}
                <span class="text-sm font-normal text-gray-500">/mois</span>
              </p>
            </div>
            <div class="bg-gray-50 p-4 rounded-lg">
              <p class="text-sm text-gray-500">Début</p>
              <p class="text-base text-gray-900">
                {new Date(summary.startDate).toLocaleDateString('fr-FR', {
                  day: '2-digit',
                  month: 'long',
                  year: 'numeric'
                })}
              </p>
            </div>
            <div class="bg-gray-50 p-4 rounded-lg">
              <p class="text-sm text-gray-500">Fin</p>
              <p class="text-base text-gray-900">
                {summary.endDate
                  ? new Date(summary.endDate).toLocaleDateString('fr-FR', {
                      day: '2-digit',
                      month: 'long',
                      year: 'numeric'
                    })
                  : '—'}
              </p>
            </div>
            <div class="bg-gray-50 p-4 rounded-lg">
              <p class="text-sm text-gray-500">Renouvellement</p>
              <p class="text-base text-gray-900">
                {summary.autoRenew ? 'Automatique' : 'Manuel'}
              </p>
            </div>
            <div class="bg-gray-50 p-4 rounded-lg">
              <p class="text-sm text-gray-500">Méthode de paiement</p>
              <p class="text-base text-gray-900 capitalize">
                {summary.paymentMethod?.replace('_', ' ') || 'Non spécifié'}
              </p>
            </div>
          </div>

          <!-- Actions -->
          <div class="flex flex-col sm:flex-row gap-3 pt-4">
            <button
              on:click={() => goto('/dashboard')}
              class="flex-1 px-4 py-2 bg-blue-600 text-white font-medium rounded-lg hover:bg-blue-700 transition-colors"
            >
              Accéder au tableau de bord
            </button>
            <button
              on:click={() => goto(`/payment/factures/${$paymentStore.subscription?.id}`)}
              class="flex-1 px-4 py-2 bg-white border border-gray-300 text-gray-700 font-medium rounded-lg hover:bg-gray-50 transition-colors"
            >
              Voir mes factures
            </button>
          </div>
        </div>
      </div>
    {:else}
      <div class="text-center py-12">
        <p class="text-gray-600">Aucun abonnement trouvé.</p>
        <button
          on:click={() => goto('/payment_index')}
          class="mt-4 px-4 py-2 bg-blue-600 text-white rounded-lg"
        >
          Voir les plans
        </button>
      </div>
    {/if}
  </div>
</div>