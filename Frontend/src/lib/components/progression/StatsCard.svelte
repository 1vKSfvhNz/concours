<script lang="ts">
  import type { SvelteComponent } from 'svelte';
  
  export let title: string;
  export let value: string | number;
  export let subtitle: string;
  export let icon: typeof SvelteComponent;
  export let color: 'blue' | 'green' | 'red' | 'yellow' | 'purple' | 'indigo' | 'pink' = 'blue';
  export let trend: 'up' | 'down' | 'neutral' = 'neutral';
  export let trendValue: string | number;
  
  const colorClasses = {
    bg: {
      blue: 'bg-blue-50',
      green: 'bg-green-50',
      red: 'bg-red-50',
      yellow: 'bg-yellow-50',
      purple: 'bg-purple-50',
      indigo: 'bg-indigo-50',
      pink: 'bg-pink-50'
    },
    text: {
      blue: 'text-blue-600',
      green: 'text-green-600',
      red: 'text-red-600',
      yellow: 'text-yellow-600',
      purple: 'text-purple-600',
      indigo: 'text-indigo-600',
      pink: 'text-pink-600'
    },
    iconBg: {
      blue: 'bg-blue-100',
      green: 'bg-green-100',
      red: 'bg-red-100',
      yellow: 'bg-yellow-100',
      purple: 'bg-purple-100',
      indigo: 'bg-indigo-100',
      pink: 'bg-pink-100'
    }
  };
  
  const trendClasses = {
    up: 'text-green-600',
    down: 'text-red-600',
    neutral: 'text-gray-600'
  };
</script>

<div class="bg-white rounded-lg shadow p-6">
  <div class="flex items-center justify-between">
    <div>
      <p class="text-sm font-medium text-gray-600 mb-1">{title}</p>
      <p class="text-3xl font-bold text-gray-900">{value}</p>
      {#if subtitle}
        <p class="text-sm text-gray-500 mt-1">{subtitle}</p>
      {/if}
      
      {#if trend !== 'neutral' && trendValue}
        <div class="flex items-center mt-2">
          <span class="text-sm font-medium {trendClasses[trend]}">
            {trend === 'up' ? '↗' : '↘'} {trendValue}
          </span>
          <span class="text-sm text-gray-500 ml-1">depuis le mois dernier</span>
        </div>
      {/if}
    </div>
    
    {#if icon}
      <div class="{colorClasses.iconBg[color]} p-3 rounded-full">
        <svelte:component
          this={icon}
          size={24}
          class={colorClasses.text[color]}
        />
      </div>
    {/if}
  </div>
</div>