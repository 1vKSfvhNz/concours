<script lang="ts">
  export let message: string;
  export let type: 'error' | 'warning' | 'success' | 'info' = 'error';
  export let dismissible = false;
  
  let isVisible = true;
  
  const typeConfig = {
    error: {
      bg: 'bg-red-50',
      border: 'border-red-200',
      text: 'text-red-800',
      icon: '❌'
    },
    warning: {
      bg: 'bg-yellow-50',
      border: 'border-yellow-200',
      text: 'text-yellow-800',
      icon: '⚠️'
    },
    success: {
      bg: 'bg-green-50',
      border: 'border-green-200',
      text: 'text-green-800',
      icon: '✅'
    },
    info: {
      bg: 'bg-blue-50',
      border: 'border-blue-200',
      text: 'text-blue-800',
      icon: 'ℹ️'
    }
  };
  
  const config = typeConfig[type];
  
  const dismiss = () => {
    isVisible = false;
  };
</script>

{#if isVisible}
  <div class="{config.bg} {config.border} border rounded-lg p-4 mb-4">
    <div class="flex items-start">
      <div class="flex-shrink-0 mr-3 text-xl">{config.icon}</div>
      <div class="flex-1">
        <p class="{config.text} text-sm font-medium">{message}</p>
      </div>
      {#if dismissible}
        <button
          on:click={dismiss}
          class="ml-3 flex-shrink-0 text-gray-400 hover:text-gray-600"
          aria-label="Fermer"
        >
          <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12" />
          </svg>
        </button>
      {/if}
    </div>
  </div>
{/if}