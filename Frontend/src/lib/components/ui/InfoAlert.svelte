<script lang="ts">
  export let message: string;
  export let title = 'Information';
  export let dismissible = false;
  
  let isVisible = true;
  
  const dismiss = () => {
    isVisible = false;
  };
</script>

{#if isVisible}
  <div class="bg-blue-50 border border-blue-200 rounded-lg p-4 mb-4">
    <div class="flex items-start">
      <div class="flex-shrink-0 mr-3">
        <svg class="w-5 h-5 text-blue-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13 16h-1v-4h-1m1-4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
        </svg>
      </div>
      <div class="flex-1">
        <h4 class="text-sm font-medium text-blue-800 mb-1">{title}</h4>
        <p class="text-sm text-blue-700">{message}</p>
      </div>
      {#if dismissible}
        <button
          on:click={dismiss}
          class="ml-3 flex-shrink-0 text-blue-400 hover:text-blue-600"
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