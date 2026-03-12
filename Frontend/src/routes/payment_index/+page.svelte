<script lang="ts">
  import { onMount } from 'svelte';
  import { paymentStore } from '$lib/stores/payment';
  import PaymentPlanCard from '$lib/components/payment/PaymentPlanCard.svelte';
  import SubscriptionStatus from '$lib/components/payment/SubscriptionStatus.svelte';
  import LoadingSpinner from '$lib/components/ui/LoadingSpinner.svelte';
  import type { PlanResponse, SubscriptionResponse } from '$lib/types/payment';

  // Props depuis le load function
  const { data } = $props<{
    plans: PlanResponse[];
    subscription: SubscriptionResponse | null;
    seo: {
      title: string;
      description: string;
      keywords: string[];
    };
  }>();

  // Variables locales avec $state
  let loading = $state(false);
  let error = $state<string | null>(null);
  
  // Stocker TOUS les plans initialement
  // svelte-ignore state_referenced_locally
  let allPlans = $state<PlanResponse[]>(data.plans || []);
  // svelte-ignore state_referenced_locally
  let subscription = $state<SubscriptionResponse | null>(data.subscription || null);
  let activeTab = $state<'all' | 'popular' | 'free'>('popular');

  // Variables calculées pour chaque catégorie
  let popularPlans = $state<PlanResponse[]>([]);
  let freePlans = $state<PlanResponse[]>([]);
  let otherPlans = $state<PlanResponse[]>([]);

  // Mettre à jour les catégories quand allPlans change
  $effect(() => {
    // Plans premium populaires (top 3 par prix)
    popularPlans = allPlans
      .filter(plan => plan.plan_type === 'premium')
      .sort((a, b) => a.price - b.price)
      .slice(0, 3);

    // Plan gratuit
    freePlans = allPlans.filter(plan => plan.plan_type === 'free');

    // Tous les autres plans (sauf gratuit)
    otherPlans = allPlans.filter(plan => plan.plan_type !== 'free');
  });

  // Initialiser avec les données SSR
  onMount(() => {    
    // Charger les données fraîches en arrière-plan
    refreshData();
  });

  // Rafraîchir les données
  const refreshData = async () => {
    try {
      loading = true;
      await Promise.all([
        paymentStore.fetchPlans(),
        paymentStore.fetchSubscription()
      ]);
    } catch (err) {
      console.error('Erreur lors du rafraîchissement:', err);
      if (allPlans.length === 0) {
        error = 'Impossible de charger les données. Veuillez réessayer.';
      }
    } finally {
      loading = false;
    }
  };

  // Observer les changements du store avec $effect
  $effect(() => {
    // Mettre à jour depuis le store
    if ($paymentStore.plans && $paymentStore.plans.length > 0) {
      allPlans = $paymentStore.plans;
    }
    
    if ($paymentStore.subscription) {
      subscription = $paymentStore.subscription;
    }
    
    // Gérer l'état de chargement et les erreurs
    if ($paymentStore.error) {
      error = $paymentStore.error;
    }
  });
</script>

<svelte:head>
  <title>{data.seo.title}</title>
  <meta name="description" content={data.seo.description} />
  <meta name="keywords" content={data.seo.keywords.join(', ')} />
</svelte:head>

<!-- En-tête avec gradient bleu/orange -->
<div class="relative">
  <div class="absolute inset-0 bg-gradient-to-r from-orange-500 via-blue-500 to-purple-600 opacity-95"></div>
  <div class="relative z-10 pt-12 pb-20 px-4 sm:px-6 lg:px-8">
    <div class="max-w-7xl mx-auto">
      <div class="text-center">
        <h1 class="text-4xl md:text-5xl font-bold text-white mb-4">Plans d'abonnement</h1>
        <p class="text-xl text-blue-100 max-w-3xl mx-auto mb-6">
          Choisissez le plan qui correspond le mieux à vos besoins d'apprentissage
        </p>
        
        <!-- Badge statut abonnement actuel -->
        {#if subscription}
          <div class="inline-flex items-center px-6 py-3 bg-white/10 backdrop-blur-sm rounded-2xl border border-white/20">
            <SubscriptionStatus summary={subscription} />
          </div>
        {/if}
      </div>
    </div>
  </div>
</div>

<div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 -mt-8 relative z-20">
  <!-- Gestion des erreurs -->
  {#if error}
    <div class="mb-6 p-4 bg-red-50 border-l-4 border-red-500 rounded-lg shadow-sm">
      <div class="flex items-start">
        <svg class="w-5 h-5 text-red-500 mr-3 mt-0.5 flex-shrink-0" fill="currentColor" viewBox="0 0 20 20">
          <path fill-rule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zM8.707 7.293a1 1 0 00-1.414 1.414L8.586 10l-1.293 1.293a1 1 0 101.414 1.414L10 11.414l1.293 1.293a1 1 0 001.414-1.414L11.414 10l1.293-1.293a1 1 0 00-1.414-1.414L10 8.586 8.707 7.293z" clip-rule="evenodd" />
        </svg>
        <div class="flex-1">
          <p class="text-red-800 font-medium mb-1">Erreur</p>
          <p class="text-red-600 text-sm">{error}</p>
        </div>
        <!-- svelte-ignore a11y_consider_explicit_label -->
        <!-- svelte-ignore event_directive_deprecated -->
        <button 
          on:click={() => error = null}
          class="ml-4 text-red-400 hover:text-red-600"
        >
          <svg class="w-4 h-4" fill="currentColor" viewBox="0 0 20 20">
            <path fill-rule="evenodd" d="M4.293 4.293a1 1 0 011.414 0L10 8.586l4.293-4.293a1 1 0 111.414 1.414L11.414 10l4.293 4.293a1 1 0 01-1.414 1.414L10 11.414l-4.293 4.293a1 1 0 01-1.414-1.414L8.586 10 4.293 5.707a1 1 0 010-1.414z" clip-rule="evenodd" />
          </svg>
        </button>
      </div>
    </div>
  {/if}

  <!-- Onglets de navigation -->
  <div class="flex justify-center mb-10">
    <div class="inline-flex bg-gradient-to-br from-gray-50 to-white p-2 rounded-2xl shadow-lg border border-gray-100">
      <!-- svelte-ignore event_directive_deprecated -->
      <button
        class={`px-6 py-3 rounded-xl font-medium transition-all ${activeTab === 'popular' ? 'bg-gradient-to-r from-blue-600 to-blue-700 text-white shadow-lg' : 'text-gray-600 hover:text-gray-900 hover:bg-gray-100'}`}
        on:click={() => activeTab = 'popular'}
      >
        Plans Premium
      </button>
      <!-- svelte-ignore event_directive_deprecated -->
      <button
        class={`px-6 py-3 rounded-xl font-medium transition-all ${activeTab === 'free' ? 'bg-gradient-to-r from-blue-600 to-blue-700 text-white shadow-lg' : 'text-gray-600 hover:text-gray-900 hover:bg-gray-100'}`}
        on:click={() => activeTab = 'free'}
      >
        Plan Gratuit
      </button>
      <!-- svelte-ignore event_directive_deprecated -->
      <button
        class={`px-6 py-3 rounded-xl font-medium transition-all ${activeTab === 'all' ? 'bg-gradient-to-r from-blue-600 to-blue-700 text-white shadow-lg' : 'text-gray-600 hover:text-gray-900 hover:bg-gray-100'}`}
        on:click={() => activeTab = 'all'}
      >
        Tous les autres Plans
      </button>
    </div>
  </div>

  <!-- Plans Premium -->
  {#if activeTab === 'popular'}
    <section class="mb-12">
      <div class="text-center mb-10">
        <h2 class="text-3xl font-bold text-gray-900 mb-3">Plans Premium</h2>
        <p class="text-gray-600 max-w-2xl mx-auto">
          Débloquez toutes les fonctionnalités avancées pour maximiser votre préparation
        </p>
      </div>
      
      {#if popularPlans.length > 0}
        <div class="grid grid-cols-1 md:grid-cols-3 gap-8 max-w-5xl mx-auto">
          {#each popularPlans as plan (plan.id)}
            <div class="relative">
              <PaymentPlanCard
                plan={plan}
                currentSubscription={subscription}
              />
            </div>
          {/each}
        </div>
      {:else if loading}
        <div class="flex justify-center items-center h-64">
          <LoadingSpinner size="large" />
          <span class="ml-3 text-gray-600">Chargement des plans premium...</span>
        </div>
      {:else}
        <div class="text-center py-12 bg-gradient-to-br from-gray-50 to-white rounded-2xl border border-gray-200">
          <div class="w-16 h-16 bg-gray-100 rounded-full flex items-center justify-center mx-auto mb-4">
            <svg class="w-8 h-8 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 8v13m0-13V6a2 2 0 112 2h-2zm0 0V5.5A2.5 2.5 0 109.5 8H12zm-7 4h14M5 12a2 2 0 110-4h14a2 2 0 110 4M5 12v7a2 2 0 002 2h10a2 2 0 002-2v-7" />
            </svg>
          </div>
          <p class="text-gray-500">Aucun plan premium disponible pour le moment</p>
        </div>
      {/if}
    </section>
  {/if}

  <!-- Plan Gratuit -->
  {#if activeTab === 'free'}
    <section class="mb-12">
      <div class="text-center mb-10">
        <h2 class="text-3xl font-bold text-gray-900 mb-3">Plan Gratuit</h2>
        <p class="text-gray-600 max-w-2xl mx-auto">
          Commencez votre préparation sans engagement avec nos fonctionnalités de base
        </p>
      </div>
      
      {#if freePlans.length > 0}
        <div class="max-w-4xl mx-auto">
          <div class="flex flex-col md:flex-row gap-8 items-center">
            <div class="md:w-2/3">
              <PaymentPlanCard
                plan={freePlans[0]}
                currentSubscription={subscription}
              />
            </div>
            <div class="md:w-1/3">
              <div class="bg-gradient-to-br from-blue-50 to-white p-6 rounded-2xl border border-blue-100 shadow-lg">
                <h3 class="text-lg font-semibold text-gray-900 mb-3">Inclus gratuitement</h3>
                <ul class="space-y-3">
                  <li class="flex items-center text-gray-700">
                    <svg class="w-5 h-5 text-green-500 mr-3" fill="currentColor" viewBox="0 0 20 20">
                      <path fill-rule="evenodd" d="M16.707 5.293a1 1 0 010 1.414l-8 8a1 1 0 01-1.414 0l-4-4a1 1 0 011.414-1.414L8 12.586l7.293-7.293a1 1 0 011.414 0z" clip-rule="evenodd" />
                    </svg>
                    <span>Accès aux examens de démo</span>
                  </li>
                  <li class="flex items-center text-gray-700">
                    <svg class="w-5 h-5 text-green-500 mr-3" fill="currentColor" viewBox="0 0 20 20">
                      <path fill-rule="evenodd" d="M16.707 5.293a1 1 0 010 1.414l-8 8a1 1 0 01-1.414 0l-4-4a1 1 0 011.414-1.414L8 12.586l7.293-7.293a1 1 0 011.414 0z" clip-rule="evenodd" />
                    </svg>
                    <span>Quiz quotidiens limités</span>
                  </li>
                  <li class="flex items-center text-gray-700">
                    <svg class="w-5 h-5 text-green-500 mr-3" fill="currentColor" viewBox="0 0 20 20">
                      <path fill-rule="evenodd" d="M16.707 5.293a1 1 0 010 1.414l-8 8a1 1 0 01-1.414 0l-4-4a1 1 0 011.414-1.414L8 12.586l7.293-7.293a1 1 0 011.414 0z" clip-rule="evenodd" />
                    </svg>
                    <span>Statistiques de base</span>
                  </li>
                </ul>
              </div>
            </div>
          </div>
        </div>
      {:else if loading}
        <div class="flex justify-center items-center h-64">
          <LoadingSpinner size="large" />
          <span class="ml-3 text-gray-600">Chargement du plan gratuit...</span>
        </div>
      {/if}
    </section>
  {/if}

  <!-- Tous les plans -->
  {#if activeTab === 'all'}
    <section class="mb-12">
      <div class="text-center mb-10">
        <h2 class="text-3xl font-bold text-gray-900 mb-3">Tous les Plans Disponibles</h2>
        <p class="text-gray-600 max-w-2xl mx-auto">
          Comparez tous nos plans pour trouver celui qui correspond parfaitement à vos besoins
        </p>
      </div>
      
      {#if otherPlans.length > 0}
        <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
          {#each otherPlans as plan (plan.id)}
            <PaymentPlanCard
              plan={plan}
              currentSubscription={subscription}
            />
          {/each}
        </div>
      {:else if loading}
        <div class="flex justify-center items-center h-64">
          <LoadingSpinner size="large" />
          <span class="ml-3 text-gray-600">Chargement des plans...</span>
        </div>
      {:else}
        <div class="text-center py-12 bg-gradient-to-br from-gray-50 to-white rounded-2xl border border-gray-200">
          <div class="w-16 h-16 bg-gray-100 rounded-full flex items-center justify-center mx-auto mb-4">
            <svg class="w-8 h-8 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9.172 16.172a4 4 0 015.656 0M9 10h.01M15 10h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
            </svg>
          </div>
          <p class="text-gray-500">Aucun plan disponible pour le moment</p>
        </div>
      {/if}
    </section>
  {/if}

  <!-- FAQ avec design moderne -->
  <div class="bg-gradient-to-br from-gray-50 to-white rounded-2xl border border-gray-200 p-8 mt-12 shadow-lg">
    <div class="text-center mb-10">
      <h3 class="text-2xl font-bold text-gray-900 mb-3">Questions Fréquentes</h3>
      <p class="text-gray-600 max-w-3xl mx-auto">
        Tout ce que vous devez savoir sur nos abonnements et paiements
      </p>
    </div>
    
    <div class="grid grid-cols-1 md:grid-cols-2 gap-8">
      <div class="space-y-6">
        <div class="bg-white p-6 rounded-xl border border-gray-100 shadow-sm hover:shadow-md transition-shadow">
          <div class="flex items-start mb-3">
            <div class="w-10 h-10 bg-gradient-to-r from-blue-100 to-blue-50 rounded-lg flex items-center justify-center mr-4 flex-shrink-0">
              <svg class="w-5 h-5 text-blue-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M8 7V3m8 4V3m-9 8h10M5 21h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v12a2 2 0 002 2z" />
              </svg>
            </div>
            <div>
              <h4 class="font-semibold text-gray-900 mb-2">Puis-je changer de plan à tout moment ?</h4>
              <p class="text-gray-600 text-sm">
                Oui, vous pouvez passer à un plan supérieur à tout moment. La différence de prix sera calculée au prorata. Le changement vers un plan inférieur prend effet à la fin de votre période de facturation actuelle.
              </p>
            </div>
          </div>
        </div>
        
        <div class="bg-white p-6 rounded-xl border border-gray-100 shadow-sm hover:shadow-md transition-shadow">
          <div class="flex items-start mb-3">
            <div class="w-10 h-10 bg-gradient-to-r from-green-100 to-green-50 rounded-lg flex items-center justify-center mr-4 flex-shrink-0">
              <svg class="w-5 h-5 text-green-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M17 9V7a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2m2 4h10a2 2 0 002-2v-6a2 2 0 00-2-2H9a2 2 0 00-2 2v6a2 2 0 002 2z" />
              </svg>
            </div>
            <div>
              <h4 class="font-semibold text-gray-900 mb-2">Quels modes de paiement acceptez-vous ?</h4>
              <p class="text-gray-600 text-sm">
                Nous acceptons les cartes bancaires (Visa, MasterCard), Orange Money, Moov Money, Wave, et les virements bancaires. Tous les paiements sont sécurisés via notre partenaire de paiement.
              </p>
            </div>
          </div>
        </div>
      </div>
      
      <div class="space-y-6">
        <div class="bg-white p-6 rounded-xl border border-gray-100 shadow-sm hover:shadow-md transition-shadow">
          <div class="flex items-start mb-3">
            <div class="w-10 h-10 bg-gradient-to-r from-purple-100 to-purple-50 rounded-lg flex items-center justify-center mr-4 flex-shrink-0">
              <svg class="w-5 h-5 text-purple-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M10 14l2-2m0 0l2-2m-2 2l-2-2m2 2l2 2m7-2a9 9 0 11-18 0 9 9 0 0118 0z" />
              </svg>
            </div>
            <div>
              <h4 class="font-semibold text-gray-900 mb-2">Puis-je annuler mon abonnement ?</h4>
              <p class="text-gray-600 text-sm">
                Oui, vous pouvez annuler à tout moment depuis votre espace compte. Votre accès aux fonctionnalités premium restera actif jusqu'à la fin de la période payée.
              </p>
            </div>
          </div>
        </div>
        
        <div class="bg-white p-6 rounded-xl border border-gray-100 shadow-sm hover:shadow-md transition-shadow">
          <div class="flex items-start mb-3">
            <div class="w-10 h-10 bg-gradient-to-r from-orange-100 to-orange-50 rounded-lg flex items-center justify-center mr-4 flex-shrink-0">
              <svg class="w-5 h-5 text-orange-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 15v2m-6 4h12a2 2 0 002-2v-6a2 2 0 00-2-2H6a2 2 0 00-2 2v6a2 2 0 002 2zm10-10V7a4 4 0 00-8 0v4h8z" />
              </svg>
            </div>
            <div>
              <h4 class="font-semibold text-gray-900 mb-2">Y a-t-il un essai gratuit premium ?</h4>
              <p class="text-gray-600 text-sm">
                Oui, certains plans premium incluent une période d'essai gratuit de 7 jours. Vous pouvez essayer toutes les fonctionnalités avant de vous engager. Le plan gratuit offre quant à lui un accès permanent aux fonctionnalités de base.
              </p>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>

  <!-- Section de comparaison des plans -->
  <div class="mt-12 bg-gradient-to-r from-blue-50 to-purple-50 rounded-2xl border border-blue-100 p-8">
    <div class="text-center mb-8">
      <h3 class="text-2xl font-bold text-gray-900 mb-3">Comparaison des Plans</h3>
      <p class="text-gray-600 max-w-2xl mx-auto">
        Découvrez ce que chaque plan vous offre pour optimiser votre préparation
      </p>
    </div>
    
    <div class="overflow-x-auto rounded-xl border border-gray-200 bg-white">
      <table class="min-w-full divide-y divide-gray-200">
        <thead>
          <tr class="bg-gray-50">
            <th class="px-6 py-4 text-left text-sm font-semibold text-gray-900 border-r border-gray-200">
              Fonctionnalités
            </th>
            <th class="px-6 py-4 text-center text-sm font-semibold text-gray-900 border-r border-gray-200">
              Gratuit
            </th>
            <th class="px-6 py-4 text-center text-sm font-semibold text-gray-900 border-r border-gray-200">
              Premium
            </th>
            <th class="px-6 py-4 text-center text-sm font-semibold text-gray-900">
              Premium+
            </th>
          </tr>
        </thead>
        <tbody class="divide-y divide-gray-100">
          <tr>
            <td class="px-6 py-4 text-sm text-gray-700 border-r border-gray-100">
              Examens démo illimités
            </td>
            <td class="px-6 py-4 text-center border-r border-gray-100">
              <svg class="w-5 h-5 text-green-500 inline-block" fill="currentColor" viewBox="0 0 20 20">
                <path fill-rule="evenodd" d="M16.707 5.293a1 1 0 010 1.414l-8 8a1 1 0 01-1.414 0l-4-4a1 1 0 011.414-1.414L8 12.586l7.293-7.293a1 1 0 011.414 0z" clip-rule="evenodd" />
              </svg>
            </td>
            <td class="px-6 py-4 text-center border-r border-gray-100">
              <svg class="w-5 h-5 text-green-500 inline-block" fill="currentColor" viewBox="0 0 20 20">
                <path fill-rule="evenodd" d="M16.707 5.293a1 1 0 010 1.414l-8 8a1 1 0 01-1.414 0l-4-4a1 1 0 011.414-1.414L8 12.586l7.293-7.293a1 1 0 011.414 0z" clip-rule="evenodd" />
              </svg>
            </td>
            <td class="px-6 py-4 text-center">
              <svg class="w-5 h-5 text-green-500 inline-block" fill="currentColor" viewBox="0 0 20 20">
                <path fill-rule="evenodd" d="M16.707 5.293a1 1 0 010 1.414l-8 8a1 1 0 01-1.414 0l-4-4a1 1 0 011.414-1.414L8 12.586l7.293-7.293a1 1 0 011.414 0z" clip-rule="evenodd" />
              </svg>
            </td>
          </tr>
          <tr class="bg-gray-50/50">
            <td class="px-6 py-4 text-sm text-gray-700 border-r border-gray-100">
              Examens simulation
            </td>
            <td class="px-6 py-4 text-center border-r border-gray-100">
              <svg class="w-5 h-5 text-red-500 inline-block" fill="currentColor" viewBox="0 0 20 20">
                <path fill-rule="evenodd" d="M4.293 4.293a1 1 0 011.414 0L10 8.586l4.293-4.293a1 1 0 111.414 1.414L11.414 10l4.293 4.293a1 1 0 01-1.414 1.414L10 11.414l-4.293 4.293a1 1 0 01-1.414-1.414L8.586 10 4.293 5.707a1 1 0 010-1.414z" clip-rule="evenodd" />
              </svg>
            </td>
            <td class="px-6 py-4 text-center border-r border-gray-100">
              <svg class="w-5 h-5 text-green-500 inline-block" fill="currentColor" viewBox="0 0 20 20">
                <path fill-rule="evenodd" d="M16.707 5.293a1 1 0 010 1.414l-8 8a1 1 0 01-1.414 0l-4-4a1 1 0 011.414-1.414L8 12.586l7.293-7.293a1 1 0 011.414 0z" clip-rule="evenodd" />
              </svg>
            </td>
            <td class="px-6 py-4 text-center">
              <svg class="w-5 h-5 text-green-500 inline-block" fill="currentColor" viewBox="0 0 20 20">
                <path fill-rule="evenodd" d="M16.707 5.293a1 1 0 010 1.414l-8 8a1 1 0 01-1.414 0l-4-4a1 1 0 011.414-1.414L8 12.586l7.293-7.293a1 1 0 011.414 0z" clip-rule="evenodd" />
              </svg>
            </td>
          </tr>
          <tr>
            <td class="px-6 py-4 text-sm text-gray-700 border-r border-gray-100">
              Statistiques avancées
            </td>
            <td class="px-6 py-4 text-center border-r border-gray-100">
              <span class="text-gray-400 text-sm">Basiques</span>
            </td>
            <td class="px-6 py-4 text-center border-r border-gray-100">
              <svg class="w-5 h-5 text-green-500 inline-block" fill="currentColor" viewBox="0 0 20 20">
                <path fill-rule="evenodd" d="M16.707 5.293a1 1 0 010 1.414l-8 8a1 1 0 01-1.414 0l-4-4a1 1 0 011.414-1.414L8 12.586l7.293-7.293a1 1 0 011.414 0z" clip-rule="evenodd" />
              </svg>
            </td>
            <td class="px-6 py-4 text-center">
              <svg class="w-5 h-5 text-green-500 inline-block" fill="currentColor" viewBox="0 0 20 20">
                <path fill-rule="evenodd" d="M16.707 5.293a1 1 0 010 1.414l-8 8a1 1 0 01-1.414 0l-4-4a1 1 0 011.414-1.414L8 12.586l7.293-7.293a1 1 0 011.414 0z" clip-rule="evenodd" />
              </svg>
            </td>
          </tr>
          <tr class="bg-gray-50/50">
            <td class="px-6 py-4 text-sm text-gray-700 border-r border-gray-100">
              Support prioritaire
            </td>
            <td class="px-6 py-4 text-center border-r border-gray-100">
              <svg class="w-5 h-5 text-red-500 inline-block" fill="currentColor" viewBox="0 0 20 20">
                <path fill-rule="evenodd" d="M4.293 4.293a1 1 0 011.414 0L10 8.586l4.293-4.293a1 1 0 111.414 1.414L11.414 10l4.293 4.293a1 1 0 01-1.414 1.414L10 11.414l-4.293 4.293a1 1 0 01-1.414-1.414L8.586 10 4.293 5.707a1 1 0 010-1.414z" clip-rule="evenodd" />
              </svg>
            </td>
            <td class="px-6 py-4 text-center border-r border-gray-100">
              <svg class="w-5 h-5 text-green-500 inline-block" fill="currentColor" viewBox="0 0 20 20">
                <path fill-rule="evenodd" d="M16.707 5.293a1 1 0 010 1.414l-8 8a1 1 0 01-1.414 0l-4-4a1 1 0 011.414-1.414L8 12.586l7.293-7.293a1 1 0 011.414 0z" clip-rule="evenodd" />
              </svg>
            </td>
            <td class="px-6 py-4 text-center">
              <svg class="w-5 h-5 text-green-500 inline-block" fill="currentColor" viewBox="0 0 20 20">
                <path fill-rule="evenodd" d="M16.707 5.293a1 1 0 010 1.414l-8 8a1 1 0 01-1.414 0l-4-4a1 1 0 011.414-1.414L8 12.586l7.293-7.293a1 1 0 011.414 0z" clip-rule="evenodd" />
              </svg>
            </td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</div>

<style>
  /* Styles pour le scrollbar de la table */
  .overflow-x-auto::-webkit-scrollbar {
    height: 8px;
  }
  
  .overflow-x-auto::-webkit-scrollbar-track {
    background: #f1f1f1;
    border-radius: 4px;
  }
  
  .overflow-x-auto::-webkit-scrollbar-thumb {
    background: #c1c1c1;
    border-radius: 4px;
  }
  
  .overflow-x-auto::-webkit-scrollbar-thumb:hover {
    background: #a1a1a1;
  }
  
  /* Animation pour les cartes */
  @keyframes fadeInUp {
    from {
      opacity: 0;
      transform: translateY(20px);
    }
    to {
      opacity: 1;
      transform: translateY(0);
    }
  }
  
  /* Transition pour les onglets */
  button {
    transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
  }
  
  /* Effet de profondeur pour les cartes */
  .shadow-lg {
    box-shadow: 0 10px 25px -5px rgba(0, 0, 0, 0.1), 0 10px 10px -5px rgba(0, 0, 0, 0.04);
  }
  
  .shadow-xl {
    box-shadow: 0 20px 25px -5px rgba(0, 0, 0, 0.1), 0 10px 10px -5px rgba(0, 0, 0, 0.04);
  }
</style>