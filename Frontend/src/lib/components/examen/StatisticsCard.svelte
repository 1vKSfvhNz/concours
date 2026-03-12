<script lang="ts">
    import type { StatistiquesExamen } from "$lib/types";

  interface Props {
    titre: string;
    valeur: string | number;
    variation?: number;
    icon?: string;
    couleur?: 'blue' | 'green' | 'red' | 'yellow' | 'purple';
    description?: string;
  }

  // svelte-ignore export_let_unused
  export let stat: StatistiquesExamen;
  
  export let titre: Props['titre'];
  export let valeur: Props['valeur'];
  export let variation: Props['variation'];
  export let icon: Props['icon'];
  export let couleur: Props['couleur'] = 'blue';
  export let description: Props['description'];

  const colorClasses = {
    blue: {
      bg: 'bg-blue-100',
      text: 'text-blue-600',
      border: 'border-blue-200'
    },
    green: {
      bg: 'bg-green-100',
      text: 'text-green-600',
      border: 'border-green-200'
    },
    red: {
      bg: 'bg-red-100',
      text: 'text-red-600',
      border: 'border-red-200'
    },
    yellow: {
      bg: 'bg-yellow-100',
      text: 'text-yellow-600',
      border: 'border-yellow-200'
    },
    purple: {
      bg: 'bg-purple-100',
      text: 'text-purple-600',
      border: 'border-purple-200'
    }
  };
  
  const safeColor: keyof typeof colorClasses = couleur ?? 'blue';
  const colors = colorClasses[safeColor];
</script>

<div class="bg-white rounded-xl shadow p-6 border {colors.border}">
  <div class="flex items-start justify-between mb-4">
    <div>
      <p class="text-gray-600 text-sm mb-1">{titre}</p>
      <p class="text-2xl font-bold text-gray-800">{valeur}</p>
    </div>
    
    {#if icon}
      <div class="{colors.bg} p-3 rounded-lg">
        <span class="text-xl">{icon}</span>
      </div>
    {/if}
  </div>
  
  {#if variation !== undefined}
    <div class="flex items-center gap-2">
      {#if variation > 0}
        <svg class="w-4 h-4 text-green-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M5 10l7-7m0 0l7 7m-7-7v18" />
        </svg>
        <span class="text-green-600 font-medium">+{variation}%</span>
      {:else if variation < 0}
        <svg class="w-4 h-4 text-red-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 14l-7 7m0 0l-7-7m7 7V3" />
        </svg>
        <span class="text-red-600 font-medium">{variation}%</span>
      {:else}
        <span class="text-gray-600 font-medium">Stable</span>
      {/if}
      
      {#if description}
        <span class="text-gray-500 text-sm ml-2">{description}</span>
      {/if}
    </div>
  {:else if description}
    <p class="text-gray-500 text-sm mt-2">{description}</p>
  {/if}
</div>