<script lang="ts">
  import { goto } from '$app/navigation';
  import type { PlanResponse, SubscriptionResponse } from '$lib/types/payment';
  import Button from '$lib/components/ui/Button.svelte';

  const {
    plan,
    currentSubscription = null
  } = $props<{
    plan: PlanResponse;
    currentSubscription?: SubscriptionResponse | null;
  }>();

  const handleSubscribe = async (planId: number) => {
    try {
      goto(`/payment/abonnement/${planId}`);
    } catch (err) {
      console.error('Erreur lors de la redirection:', err);
    }
  };

  const getPlanColor = (type: string) => {
    switch (type) {
      case 'free': return 'border-gray-300 bg-gray-50';
      case 'basic': return 'border-blue-300 bg-blue-50';
      case 'premium': return 'border-purple-300 bg-purple-50';
      case 'custom': return 'border-yellow-300 bg-yellow-50';
      default: return 'border-gray-300 bg-white';
    }
  };

  const getPlanBadgeColor = (type: string) => {
    switch (type) {
      case 'free': return 'bg-gray-100 text-gray-800';
      case 'basic': return 'bg-blue-100 text-blue-800';
      case 'premium': return 'bg-purple-100 text-purple-800';
      case 'custom': return 'bg-yellow-100 text-yellow-800';
      default: return 'bg-gray-100 text-gray-800';
    }
  };

  const isCurrentPlan = $derived(
    currentSubscription?.plan_id === plan.id
  );

  const isPopularPlan = $derived(
    plan.plan_type === 'premium' && plan.price > 0
  );

  const isInactive = $derived(!plan.is_active);
</script>

<div
  class={`rounded-lg border-2 p-6 flex flex-col h-full transition-all hover:shadow-lg ${
    isInactive ? 'opacity-60 grayscale' : ''
  } ${getPlanColor(plan.plan_type)}`}
>
  <!-- Badges : type + actuel + inactif -->
  <div class="flex justify-between items-start mb-4">
    <span class={`px-3 py-1 rounded-full text-xs font-medium ${getPlanBadgeColor(plan.plan_type)}`}>
      {plan.plan_type === 'free' ? 'Gratuit' :
       plan.plan_type === 'basic' ? 'Basique' :
       plan.plan_type === 'premium' ? 'Premium' :
       'Personnalisé'}
    </span>
    
    <div class="flex gap-2">
      {#if isCurrentPlan}
        <span class="px-2 py-1 bg-green-100 text-green-800 text-xs font-medium rounded-full">
          Actuel
        </span>
      {/if}
      {#if isInactive}
        <span class="px-2 py-1 bg-red-100 text-red-800 text-xs font-medium rounded-full">
          Inactif
        </span>
      {/if}
    </div>
  </div>

  <!-- Nom et prix du plan -->
  <div class="mb-4">
    <h3 class="text-xl font-bold text-gray-900 mb-2">{plan.name}</h3>
    <div class="flex items-baseline">
      <span class="text-3xl font-bold text-gray-900">
        {plan.price === 0 ? 'Gratuit' : `${plan.price.toLocaleString()} ${plan.currency}`}
      </span>
    </div>
    {#if plan.description}
      <p class="text-gray-600 text-sm mt-2">{plan.description}</p>
    {/if}
  </div>

  <!-- Liste des fonctionnalités textuelles -->
  <div class="mb-6 flex-grow">
    <h4 class="font-semibold text-gray-800 mb-3">Inclus :</h4>
    <ul class="space-y-2">
      {#each plan.features.slice(0, 4) as feature}
        <li class="flex items-start">
          <svg xmlns="http://www.w3.org/2000/svg" class="h-5 w-5 text-green-500 mr-2 mt-0.5 flex-shrink-0" viewBox="0 0 20 20" fill="currentColor">
            <path fill-rule="evenodd" d="M16.707 5.293a1 1 0 010 1.414l-8 8a1 1 0 01-1.414 0l-4-4a1 1 0 011.414-1.414L8 12.586l7.293-7.293a1 1 0 011.414 0z" clip-rule="evenodd" />
          </svg>
          <span class="text-gray-700 text-sm">{feature}</span>
        </li>
      {/each}
      {#if plan.features.length > 4}
        <li class="text-gray-500 text-sm">
          + {plan.features.length - 4} fonctionnalité(s) supplémentaire(s)
        </li>
      {/if}
    </ul>
  </div>

  <!-- Indicateurs clés : on remplace billing_cycle_days par max_devices -->
  <div class="grid grid-cols-3 gap-2 mb-6 text-sm">
    <!-- Appareils max (NOUVEAU) -->
    <div class="bg-white/50 rounded p-2 text-center">
      <div class="font-bold text-gray-900">{plan.max_devices}</div>
      <div class="text-gray-600 text-xs">Appareils max</div>
    </div>

    <!-- Questions max -->
    <div class="bg-white/50 rounded p-2 text-center">
      <div class="font-bold text-gray-900">{plan.max_questions}</div>
      <div class="text-gray-600 text-xs">Questions max par cours</div>
    </div>

    <!-- Tests simultanés max -->
    <div class="bg-white/50 rounded p-2 text-center">
      <div class="font-bold text-gray-900">{plan.max_concurrent_tests}</div>
      <div class="text-gray-600 text-xs">Examens</div>
    </div>

    <!-- Analytics -->
    <div class="bg-white/50 rounded p-2 text-center">
      <div class="font-bold text-gray-900">
        {#if plan.has_analytics}
          <span class="text-green-600">✓</span>
        {:else}
          <span class="text-red-400">✗</span>
        {/if}
      </div>
      <div class="text-gray-600 text-xs">Analyses</div>
    </div>

    <!-- Branding personnalisé -->
    <div class="bg-white/50 rounded p-2 text-center">
      <div class="font-bold text-gray-900">
        {#if plan.has_custom_branding}
          <span class="text-green-600">✓</span>
        {:else}
          <span class="text-red-400">✗</span>
        {/if}
      </div>
      <div class="text-gray-600 text-xs">Branding</div>
    </div>

    <!-- Support prioritaire -->
    <div class="bg-white/50 rounded p-2 text-center">
      <div class="font-bold text-gray-900">
        {#if plan.has_priority_support}
          <span class="text-green-600">✓</span>
        {:else}
          <span class="text-red-400">✗</span>
        {/if}
      </div>
      <div class="text-gray-600 text-xs">Support</div>
    </div>
  </div>

  <!-- Bouton d'action (caché si plan inactif ou gratuit ?) -->
  {#if plan.plan_type !== 'free' && !isInactive}
    <Button
      variant={isPopularPlan ? 'primary' : 'secondary'}
      size="large"
      onClick={() => handleSubscribe(plan.id)}
      disabled={isCurrentPlan}
    >
      {#if isCurrentPlan}
        <svg xmlns="http://www.w3.org/2000/svg" class="h-5 w-5 mr-2" viewBox="0 0 20 20" fill="currentColor">
          <path fill-rule="evenodd" d="M16.707 5.293a1 1 0 010 1.414l-8 8a1 1 0 01-1.414 0l-4-4a1 1 0 011.414-1.414L8 12.586l7.293-7.293a1 1 0 011.414 0z" clip-rule="evenodd" />
        </svg>
        Plan actuel
      {:else}
        Choisir cette offre
      {/if}
    </Button>
  {/if}
</div>