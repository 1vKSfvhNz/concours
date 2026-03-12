<script lang="ts">
  export let padding = true;
  export let hover = false;
</script>

<div class="bg-white rounded-xl shadow {padding ? 'p-6' : ''} {hover ? 'hover:shadow-md transition-shadow' : ''}">
  <slot />
</div>