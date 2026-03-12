<script lang="ts">
  export let size: 'small' | 'medium' | 'large' = 'medium';
  export let color = 'blue';
  export let showText = false;
  export let text = 'Chargement...';
  
  const sizeMap = {
    small: 'w-4 h-4',
    medium: 'w-8 h-8',
    large: 'w-12 h-12'
  };
  
  const colorMap = {
    blue: 'border-blue-500',
    white: 'border-white',
    gray: 'border-gray-300',
    green: 'border-green-500',
    red: 'border-red-500',
    yellow: 'border-yellow-500',
    purple: 'border-purple-500'
  };
</script>

<div class="flex flex-col items-center justify-center">
  <div
    class="animate-spin rounded-full border-2 border-t-transparent {sizeMap[size]} {colorMap[color]}"
    aria-label="Chargement"
  ></div>
  
  {#if showText}
    <span class="mt-2 text-sm text-gray-600">{text}</span>
  {/if}
</div>