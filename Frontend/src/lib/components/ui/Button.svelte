<script lang="ts">
  // Définition des types
  type ButtonType = 'button' | 'submit' | 'reset';
  type ButtonVariant = 'primary' | 'secondary' | 'danger' | 'success' | 'outline';
  type ButtonSize = 'small' | 'medium' | 'large';
  type LinkTarget = '_blank' | '_self' | '_parent' | '_top';

  const props = $props<{
    type?: ButtonType;
    variant?: ButtonVariant;
    size?: ButtonSize;
    disabled?: boolean;
    loading?: boolean;
    href?: string;
    target?: LinkTarget;
    rel?: string;
    onClick?: (event: MouseEvent) => void;
  }>();
  
  // Valeurs par défaut avec typage explicite
  const type: ButtonType = props.type ?? 'button';
  const variant: ButtonVariant = props.variant ?? 'primary';
  const size: ButtonSize = props.size ?? 'medium';
  const disabled = props.disabled ?? false;
  const loading = props.loading ?? false;
  const href = props.href;
  const target: LinkTarget = props.target ?? '_self';
  const rel = props.rel ?? 'noopener noreferrer';
  const onClick = props.onClick;
  
  // Objets avec indexation typée
  const variantClasses: Record<ButtonVariant, string> = {
    primary: 'bg-blue-600 hover:bg-blue-700 text-white',
    secondary: 'bg-gray-600 hover:bg-gray-700 text-white',
    danger: 'bg-red-600 hover:bg-red-700 text-white',
    success: 'bg-green-600 hover:bg-green-700 text-white',
    outline: 'bg-transparent border border-gray-300 text-gray-700 hover:bg-gray-50'
  };
  
  const sizeClasses: Record<ButtonSize, string> = {
    small: 'px-3 py-1.5 text-sm',
    medium: 'px-4 py-2 text-base',
    large: 'px-6 py-3 text-lg'
  };
  
  function handleClick(event: MouseEvent) {
    if (disabled || loading || !onClick) return;
    onClick(event);
  }
  
  // Déterminer si c'est un lien ou un bouton
  const isLink = $derived(!!href);
</script>

{#if isLink}
  <!-- svelte-ignore event_directive_deprecated -->
  <!-- svelte-ignore slot_element_deprecated -->
  <a
    href={disabled || loading ? undefined : href}
    {target}
    {rel}
    class="{variantClasses[variant]} {sizeClasses[size]} font-medium rounded-lg transition-colors disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center gap-2"
    class:pointer-events-none={disabled || loading}
    class:opacity-50={disabled || loading}
    aria-disabled={disabled || loading}
    on:click={handleClick}
  >
    {#if loading}
      <div class="animate-spin rounded-full w-4 h-4 border-2 border-current border-t-transparent"></div>
    {/if}
    <slot />
  </a>
{:else}
  <!-- svelte-ignore event_directive_deprecated -->
  <!-- svelte-ignore slot_element_deprecated -->
  <button
    {type}
    class="{variantClasses[variant]} {sizeClasses[size]} font-medium rounded-lg transition-colors disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center gap-2"
    disabled={disabled || loading}
    on:click={handleClick}
  >
    {#if loading}
      <div class="animate-spin rounded-full w-4 h-4 border-2 border-current border-t-transparent"></div>
    {/if}
    <slot />
  </button>
{/if}