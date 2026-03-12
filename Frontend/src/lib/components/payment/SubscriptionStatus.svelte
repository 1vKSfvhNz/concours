<script lang="ts">
  import type { SubscriptionResponse } from '$lib/types/payment';

  const { summary }: { summary: SubscriptionResponse } = $props<{
    summary: SubscriptionResponse;
  }>();

  // Calcul des jours restants (dérivé réactif)
  const daysRemaining = $derived(() => {
    if (!summary.end_date) return Infinity; // ou gérer comme vous voulez
    const end = new Date(summary.end_date).getTime();
    const now = Date.now();
    const diffMs = end - now;
    return Math.ceil(diffMs / (1000 * 60 * 60 * 24));
  });

  // Détermine un statut plus fin pour l'affichage (si l'API ne fournit pas 'expiring_today')
  const displayStatus = $derived(() => {
    if (summary.status === 'expired') return 'expired';
    if (summary.status === 'active' && daysRemaining() === 0) return 'expiring_today';
    return summary.status;
  });

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'active':
        return 'bg-green-100 text-green-800 border-green-200';
      case 'expiring_today':
        return 'bg-yellow-100 text-yellow-800 border-yellow-200';
      case 'expired':
        return 'bg-red-100 text-red-800 border-red-200';
      default:
        return 'bg-gray-100 text-gray-800 border-gray-200';
    }
  };

  const getStatusText = (status: string) => {
    switch (status) {
      case 'active':
        return 'Actif';
      case 'expiring_today':
        return 'Expire aujourd\'hui';
      case 'expired':
        return 'Expiré';
      default:
        return 'Inconnu';
    }
  };

  const formatDate = (dateString?: string) => {
    if (!dateString) return '—';
    return new Date(dateString).toLocaleDateString('fr-FR', {
      day: '2-digit',
      month: 'long',
      year: 'numeric'
    });
  };

  const getPaymentMethodIcon = (method?: string) => {
    switch (method) {
      case 'card':
        return '💳';
      case 'orange_money':
        return '🟠';
      case 'moov_money':
        return '🔵';
      default:
        return '💳';
    }
  };

  // Fonction pour calculer le pourcentage de progression
  const progressPercentage = $derived(() => {
    if (!summary.start_date || !summary.end_date) return 0;
    const start = new Date(summary.start_date).getTime();
    const end = new Date(summary.end_date).getTime();
    const now = Date.now();
    const total = end - start;
    const elapsed = now - start;
    const percentage = (elapsed / total) * 100;
    return Math.min(100, Math.max(0, percentage));
  });
</script>

{#if summary}
  <div class="bg-white rounded-lg shadow-md border border-gray-200 p-6">
    <div class="flex flex-col md:flex-row md:items-center justify-between gap-4">
      <!-- Informations de base -->
      <div class="flex-1">
        <div class="flex items-center gap-3 mb-2">
          <h3 class="text-lg font-semibold text-gray-900">Votre abonnement</h3>
          <span
            class={`px-3 py-1 rounded-full text-sm font-medium border ${getStatusColor(displayStatus())}`}
          >
            {getStatusText(displayStatus())}
          </span>
        </div>

        <p class="text-gray-700 mb-1">
          <span class="font-medium">{summary.plan.name}</span> •
          {summary.plan.price.toLocaleString()} {summary.plan.currency}/
          {summary.auto_renew ? 'mois (renouvellement automatique)' : 'mois'}
        </p>

        <div class="flex flex-wrap gap-4 text-sm text-gray-600">
          <div class="flex items-center">
            <svg
              xmlns="http://www.w3.org/2000/svg"
              class="h-4 w-4 mr-1"
              viewBox="0 0 20 20"
              fill="currentColor"
            >
              <path
                fill-rule="evenodd"
                d="M6 2a1 1 0 00-1 1v1H4a2 2 0 00-2 2v10a2 2 0 002 2h12a2 2 0 002-2V6a2 2 0 00-2-2h-1V3a1 1 0 10-2 0v1H7V3a1 1 0 00-1-1zm0 5a1 1 0 000 2h8a1 1 0 100-2H6z"
                clip-rule="evenodd"
              />
            </svg>
            Début : {formatDate(summary.start_date)}
          </div>
          {#if summary.end_date}
            <div class="flex items-center">
              <svg
                xmlns="http://www.w3.org/2000/svg"
                class="h-4 w-4 mr-1"
                viewBox="0 0 20 20"
                fill="currentColor"
              >
                <path
                  fill-rule="evenodd"
                  d="M10 18a8 8 0 100-16 8 8 0 000 16zm1-12a1 1 0 10-2 0v4a1 1 0 00.293.707l2.828 2.829a1 1 0 101.415-1.415L11 9.586V6z"
                  clip-rule="evenodd"
                />
              </svg>
              Fin : {formatDate(summary.end_date)}
            </div>
          {/if}
          {#if summary.payment_method}
            <div class="flex items-center">
              <span class="mr-1">{getPaymentMethodIcon(summary.payment_method)}</span>
              Paiement : {summary.payment_method.replace('_', ' ')}
            </div>
          {/if}
        </div>
      </div>

      <!-- Jours restants et actions -->
      <div class="flex flex-col items-end gap-3">
        {#if summary.end_date}
          {#if daysRemaining() > 0}
            <div class="text-center">
              <div class="text-2xl font-bold text-blue-600">{daysRemaining()}</div>
              <div class="text-sm text-gray-600">jour(s) restant(s)</div>
            </div>
          {:else if daysRemaining() === 0}
            <div class="text-center">
              <div class="text-lg font-bold text-yellow-600">Expire aujourd'hui</div>
              <div class="text-sm text-gray-600">Renouvelez maintenant</div>
            </div>
          {:else}
            <div class="text-center">
              <div class="text-lg font-bold text-red-600">Expiré</div>
              <div class="text-sm text-gray-600">Il y a {-daysRemaining()} jour(s)</div>
            </div>
          {/if}
        {/if}

        <div class="flex gap-1">
          {#if displayStatus() !== 'expired'}
            <a
              href="/payment/abonnement/{summary.plan.id}"
              class="px-4 py-2 bg-gray-200 text-gray-800 text-sm font-medium rounded-lg hover:bg-gray-300 transition-colors"
            >
              Gérer
            </a>
          {/if}
        </div>
      </div>
    </div>

    <!-- Barre de progression -->
    {#if summary.end_date && daysRemaining() >= 0}
      <div class="mt-4">
        <div class="flex justify-between text-sm text-gray-600 mb-1">
          <span>Temps écoulé</span>
          <span>{daysRemaining()} jour(s) restant(s)</span>
        </div>
        <div class="w-full bg-gray-200 rounded-full h-2">
          <div
            class="bg-blue-600 h-2 rounded-full transition-all duration-300"
            style="width: {progressPercentage()}%"
          ></div>
        </div>
      </div>
    {/if}
  </div>
{/if}