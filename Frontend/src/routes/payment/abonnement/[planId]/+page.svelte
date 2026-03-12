<script lang="ts">
  import { goto } from '$app/navigation';
  import { paymentStore, subscriptionSummary } from '$lib/stores/payment';
  import PaymentMethodSelector from '$lib/components/payment/PaymentMethodSelector.svelte';
  import Alert from '$lib/components/ui/Alert.svelte';
  import LoadingSpinner from '$lib/components/ui/LoadingSpinner.svelte';
  import type { PlanResponse } from '$lib/types';
  import Button from '$lib/components/ui/Button.svelte';
  import Swal from 'sweetalert2';

  export let data: {
    title: string;
    description: string;
    currentPlan: PlanResponse;
  };

  const { currentPlan } = data;
  
  $: loading = $paymentStore.loading;
  $: error = $paymentStore.error;
  $: subscription = $paymentStore.subscription;
  $: summary = $subscriptionSummary;
  
  let selectedPaymentMethod = 'card';

  const getErrorMessage = (error: any): string => {
    return error.response?.data?.detail || 
           error.response?.data?.message || 
           error.message || 
           'Une erreur inconnue est survenue';
  };

  const handleSubscribe = async () => {
    if (!currentPlan) return;
    
    try {
      await paymentStore.subscribeToPlan(currentPlan.id, selectedPaymentMethod);
      goto('/payment/succes');
    } catch (err) {
      console.error('Erreur lors de la souscription:', err);
      await Swal.fire({
        icon: 'error',
        title: 'Échec de la souscription',
        text: getErrorMessage(err),
        confirmButtonText: 'OK'
      });
    }
  };

  const handlePaymentMethodChange = (method: string) => {
    selectedPaymentMethod = method;
  };
</script>

<div class="container mx-auto px-4 py-8 max-w-4xl">
  <!-- Navigation -->
  <nav class="mb-8">
    <a href="/payment_index" class="inline-flex items-center px-4 py-3 bg-white/80 backdrop-blur-sm text-blue-700 font-medium rounded-lg hover:bg-white hover:shadow-md transition-all duration-200 border border-gray-200 hover:border-gray-300 group">
      <svg xmlns="http://www.w3.org/2000/svg" class="h-5 w-5" viewBox="0 0 20 20" fill="currentColor">
        <path fill-rule="evenodd" d="M9.707 16.707a1 1 0 01-1.414 0l-6-6a1 1 0 010-1.414l6-6a1 1 0 011.414 1.414L5.414 9H17a1 1 0 110 2H5.414l4.293 4.293a1 1 0 010 1.414z" clip-rule="evenodd" />
      </svg>
      Retour aux plans
    </a>
  </nav>

  {#if error}
    <div class="mb-6">
      <Alert type="error" message={error} />
    </div>
  {/if}

  {#if loading && !currentPlan}
    <div class="flex justify-center items-center h-64">
      <LoadingSpinner size="large" />
    </div>
  {:else if !currentPlan}
    <div class="text-center py-12">
      <svg xmlns="http://www.w3.org/2000/svg" class="h-12 w-12 text-red-500 mx-auto mb-4" viewBox="0 0 20 20" fill="currentColor">
        <path fill-rule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zM8.707 7.293a1 1 0 00-1.414 1.414L8.586 10l-1.293 1.293a1 1 0 101.414 1.414L10 11.414l1.293 1.293a1 1 0 001.414-1.414L11.414 10l1.293-1.293a1 1 0 00-1.414-1.414L10 8.586 8.707 7.293z" clip-rule="evenodd" />
      </svg>
      <h2 class="text-2xl font-bold text-gray-900 mb-2">Plan non trouvé</h2>
      <p class="text-gray-600 mb-6">Le plan que vous recherchez n'existe pas ou a été supprimé.</p>
      <Button variant="primary" href="/payment"> Voir tous les plans </Button>
    </div>
  {:else}
    <!-- En-tête -->
    <div class="mb-8">
      <h1 class="text-3xl font-bold text-gray-900 mb-2">{currentPlan.name}</h1>
      <p class="text-gray-600">{currentPlan.description}</p>
    </div>

    <div class="grid grid-cols-1 lg:grid-cols-3 gap-8">
      <!-- Détails du plan -->
      <div class="lg:col-span-2">
        <div class="bg-white rounded-lg shadow-md p-6 mb-6">
          <div class="flex justify-between items-start mb-6">
            <div>
              <span class="text-4xl font-bold text-gray-900">
                {currentPlan.price.toLocaleString()} {currentPlan.currency}
              </span>
              <span class="text-gray-600 ml-2">/{currentPlan.billing_period}</span>
            </div>
            {#if currentPlan.plan_type === 'premium'}
              <span class="px-3 py-1 bg-blue-100 text-blue-800 text-sm font-medium rounded-full">
                Premium
              </span>
            {/if}
          </div>

          <!-- Fonctionnalités -->
          <h3 class="text-lg font-semibold text-gray-800 mb-4">Ce plan inclut :</h3>
          <ul class="space-y-3 mb-6">
            {#each currentPlan.features as feature}
              <li class="flex items-start">
                <svg xmlns="http://www.w3.org/2000/svg" class="h-5 w-5 text-green-500 mr-3 mt-0.5 flex-shrink-0" viewBox="0 0 20 20" fill="currentColor">
                  <path fill-rule="evenodd" d="M16.707 5.293a1 1 0 010 1.414l-8 8a1 1 0 01-1.414 0l-4-4a1 1 0 011.414-1.414L8 12.586l7.293-7.293a1 1 0 011.414 0z" clip-rule="evenodd" />
                </svg>
                <span class="text-gray-700">{feature}</span>
              </li>
            {/each}
          </ul>

          <!-- Spécifications (avec max_devices et custom_branding ajoutés) -->
          <h3 class="text-lg font-semibold text-gray-800 mb-4">Caractéristiques détaillées</h3>
          <div class="grid grid-cols-2 md:grid-cols-3 gap-4 mb-6">
            <!-- Appareils max -->
            <div>
              <p class="text-sm text-gray-500">Appareils maximum</p>
              <p class="font-semibold">{currentPlan.max_devices}</p>
            </div>
            <!-- Questions max -->
            <div>
              <p class="text-sm text-gray-500">Questions maximum par cours</p>
              <p class="font-semibold">{currentPlan.max_questions}</p>
            </div>
            <!-- Examens simultanés -->
            <div>
              <p class="text-sm text-gray-500">Examens simultanés</p>
              <p class="font-semibold">{currentPlan.max_concurrent_tests}</p>
            </div>
            <!-- Analytics -->
            <div>
              <p class="text-sm text-gray-500">Analyses</p>
              <p class="font-semibold">
                {#if currentPlan.has_analytics}
                  <svg xmlns="http://www.w3.org/2000/svg" class="h-5 w-5 text-green-500 inline" viewBox="0 0 20 20" fill="currentColor">
                    <path fill-rule="evenodd" d="M16.707 5.293a1 1 0 010 1.414l-8 8a1 1 0 01-1.414 0l-4-4a1 1 0 011.414-1.414L8 12.586l7.293-7.293a1 1 0 011.414 0z" clip-rule="evenodd" />
                  </svg>
                {:else}
                  <svg xmlns="http://www.w3.org/2000/svg" class="h-5 w-5 text-red-500 inline" viewBox="0 0 20 20" fill="currentColor">
                    <path fill-rule="evenodd" d="M4.293 4.293a1 1 0 011.414 0L10 8.586l4.293-4.293a1 1 0 111.414 1.414L11.414 10l4.293 4.293a1 1 0 01-1.414 1.414L10 11.414l-4.293 4.293a1 1 0 01-1.414-1.414L8.586 10 4.293 5.707a1 1 0 010-1.414z" clip-rule="evenodd" />
                  </svg>
                {/if}
              </p>
            </div>
            <!-- Branding personnalisé -->
            <div>
              <p class="text-sm text-gray-500">Branding personnalisé</p>
              <p class="font-semibold">
                {#if currentPlan.has_custom_branding}
                  <svg xmlns="http://www.w3.org/2000/svg" class="h-5 w-5 text-green-500 inline" viewBox="0 0 20 20" fill="currentColor">
                    <path fill-rule="evenodd" d="M16.707 5.293a1 1 0 010 1.414l-8 8a1 1 0 01-1.414 0l-4-4a1 1 0 011.414-1.414L8 12.586l7.293-7.293a1 1 0 011.414 0z" clip-rule="evenodd" />
                  </svg>
                {:else}
                  <svg xmlns="http://www.w3.org/2000/svg" class="h-5 w-5 text-red-500 inline" viewBox="0 0 20 20" fill="currentColor">
                    <path fill-rule="evenodd" d="M4.293 4.293a1 1 0 011.414 0L10 8.586l4.293-4.293a1 1 0 111.414 1.414L11.414 10l4.293 4.293a1 1 0 01-1.414 1.414L10 11.414l-4.293 4.293a1 1 0 01-1.414-1.414L8.586 10 4.293 5.707a1 1 0 010-1.414z" clip-rule="evenodd" />
                  </svg>
                {/if}
              </p>
            </div>
            <!-- Support prioritaire -->
            <div>
              <p class="text-sm text-gray-500">Support prioritaire</p>
              <p class="font-semibold">
                {#if currentPlan.has_priority_support}
                  <svg xmlns="http://www.w3.org/2000/svg" class="h-5 w-5 text-green-500 inline" viewBox="0 0 20 20" fill="currentColor">
                    <path fill-rule="evenodd" d="M16.707 5.293a1 1 0 010 1.414l-8 8a1 1 0 01-1.414 0l-4-4a1 1 0 011.414-1.414L8 12.586l7.293-7.293a1 1 0 011.414 0z" clip-rule="evenodd" />
                  </svg>
                {:else}
                  <svg xmlns="http://www.w3.org/2000/svg" class="h-5 w-5 text-red-500 inline" viewBox="0 0 20 20" fill="currentColor">
                    <path fill-rule="evenodd" d="M4.293 4.293a1 1 0 011.414 0L10 8.586l4.293-4.293a1 1 0 111.414 1.414L11.414 10l4.293 4.293a1 1 0 01-1.414 1.414L10 11.414l-4.293 4.293a1 1 0 01-1.414-1.414L8.586 10 4.293 5.707a1 1 0 010-1.414z" clip-rule="evenodd" />
                  </svg>
                {/if}
              </p>
            </div>
          </div>
        </div>

        <!-- Méthode de paiement -->
        <div class="bg-white rounded-lg shadow-md p-6">
          <h3 class="text-lg font-semibold text-gray-800 mb-4">Méthode de paiement</h3>
          <PaymentMethodSelector onSelect={handlePaymentMethodChange} />
        </div>
      </div>

      <!-- Résumé et paiement -->
      <div class="lg:col-span-1">
        <div class="bg-white rounded-lg shadow-md p-6 sticky top-8">
          <h3 class="text-lg font-semibold text-gray-800 mb-4">Résumé</h3>
          
          <div class="space-y-4 mb-6">
            <div class="flex justify-between">
              <span class="text-gray-600">Plan</span>
              <span class="font-semibold">{currentPlan.name}</span>
            </div>
            <div class="flex justify-between">
              <span class="text-gray-600">Période</span>
              <span class="font-semibold">{currentPlan.billing_period}</span>
            </div>
            <div class="flex justify-between text-lg font-bold">
              <span>Total</span>
              <span>{currentPlan.price.toLocaleString()} {currentPlan.currency}</span>
            </div>
          </div>

          <!-- Informations abonnement existant -->
          {#if subscription && subscription.plan.id === currentPlan.id}
            <div class="bg-blue-50 border border-blue-200 rounded-lg p-4 mb-6">
              <div class="flex items-start">
                <svg xmlns="http://www.w3.org/2000/svg" class="h-5 w-5 text-blue-500 mr-2 mt-0.5" viewBox="0 0 20 20" fill="currentColor">
                  <path fill-rule="evenodd" d="M16.707 5.293a1 1 0 010 1.414l-8 8a1 1 0 01-1.414 0l-4-4a1 1 0 011.414-1.414L8 12.586l7.293-7.293a1 1 0 011.414 0z" clip-rule="evenodd" />
                </svg>
                <p class="text-blue-800 text-sm">
                  Vous êtes déjà abonné à ce plan. Il sera renouvelé automatiquement le {summary?.endDate ? new Date(summary.endDate).toLocaleDateString() : ''}.
                </p>
              </div>
            </div>
          {:else if subscription}
            <div class="bg-yellow-50 border border-yellow-200 rounded-lg p-4 mb-6">
              <div class="flex items-start">
                <svg xmlns="http://www.w3.org/2000/svg" class="h-5 w-5 text-yellow-500 mr-2 mt-0.5" viewBox="0 0 20 20" fill="currentColor">
                  <path fill-rule="evenodd" d="M8.257 3.099c.765-1.36 2.722-1.36 3.486 0l5.58 9.92c.75 1.334-.213 2.98-1.742 2.98H4.42c-1.53 0-2.493-1.646-1.743-2.98l5.58-9.92zM11 13a1 1 0 11-2 0 1 1 0 012 0zm-1-8a1 1 0 00-1 1v3a1 1 0 002 0V6a1 1 0 00-1-1z" clip-rule="evenodd" />
                </svg>
                <p class="text-yellow-800 text-sm">
                  Vous avez déjà un abonnement actif. En souscrivant à ce plan, votre abonnement actuel sera remplacé.
                </p>
              </div>
            </div>
          {/if}

          <div class="w-full mb-4 text-center">
            <button
              on:click={handleSubscribe}
              disabled={loading}
              class="inline-flex items-center justify-center px-8 py-4 text-lg font-semibold text-white bg-blue-600 hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed rounded-lg transition-colors duration-200 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-offset-2 min-w-[200px]"
            >
              {#if loading}
                <LoadingSpinner size="medium" />
              {/if}
              {subscription && subscription.plan.id === currentPlan.id ? 'Renouveler maintenant' : 'Souscrire maintenant'}
            </button>
          </div>

          <p class="text-xs text-gray-500 text-center">
            En cliquant sur "Souscrire", vous acceptez nos 
            <a href="/terms" class="text-blue-600 hover:underline">Conditions d'utilisation</a> et notre 
            <a href="/privacy" class="text-blue-600 hover:underline">Politique de confidentialité</a>.
          </p>
        </div>
      </div>
    </div>
  {/if}
</div>