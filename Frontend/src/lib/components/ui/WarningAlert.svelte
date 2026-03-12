<script lang="ts">
  export let message: string;
  export let title = 'Attention';
  export let dismissible = false;
  
  let isVisible = true;
  
  const dismiss = () => {
    isVisible = false;
  };
</script>

{#if isVisible}
  <div class="bg-yellow-50 border border-yellow-200 rounded-lg p-4 mb-4">
    <div class="flex items-start">
      <div class="flex-shrink-0 mr-3">
        <svg class="w-5 h-5 text-yellow-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-2.5L13.732 4c-.77-.833-1.998-.833-2.732 0L4.347 16.5c-.77.833.192 2.5 1.732 2.5z" />
        </svg>
      </div>
      <div class="flex-1">
        <h4 class="text-sm font-medium text-yellow-800 mb-1">{title}</h4>
        <p class="text-sm text-yellow-700">{message}</p>
      </div>
      {#if dismissible}
        <button
          on:click={dismiss}
          class="ml-3 flex-shrink-0 text-yellow-400 hover:text-yellow-600"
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