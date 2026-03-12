<script lang="ts">
  import { onMount, createEventDispatcher } from 'svelte';
  
  export let isOpen = false;
  export let title = '';
  export let size: 'small' | 'medium' | 'large' = 'medium';
  
  const dispatch = createEventDispatcher();
  
  const sizeClasses = {
    small: 'max-w-md',
    medium: 'max-w-lg',
    large: 'max-w-2xl'
  };
  
  const close = () => {
    dispatch('close');
  };
  
  const handleKeydown = (e: KeyboardEvent) => {
    if (e.key === 'Escape') {
      close();
    }
  };
  
  onMount(() => {
    document.addEventListener('keydown', handleKeydown);
    return () => document.removeEventListener('keydown', handleKeydown);
  });
</script>

{#if isOpen}
  <div class="fixed inset-0 z-50 overflow-y-auto">
    <!-- Overlay -->
    <div class="fixed inset-0 bg-black bg-opacity-50" on:click={close} />
    
    <!-- Modal -->
    <div class="flex items-center justify-center min-h-screen p-4">
      <div class="{sizeClasses[size]} w-full bg-white rounded-xl shadow-xl z-10">
        <!-- Header -->
        {#if title}
          <div class="flex items-center justify-between p-6 border-b border-gray-200">
            <h3 class="text-xl font-bold text-gray-800">{title}</h3>
            <button
              on:click={close}
              class="text-gray-400 hover:text-gray-600"
              aria-label="Fermer"
            >
              <svg class="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12" />
              </svg>
            </button>
          </div>
        {/if}
        
        <!-- Content -->
        <div class="p-6">
          <slot />
        </div>
        
        <!-- Footer -->
        <div class="p-6 border-t border-gray-200 bg-gray-50 rounded-b-xl">
          <slot name="footer" />
        </div>
      </div>
    </div>
  </div>
{/if}