<script lang="ts">
  import { onMount } from 'svelte';

  // Types
  interface NavItem {
    href: string;
    label: string;
    icon: string;
    color: string;
  }

  interface PageHeaderProps {
    title?: string;
    description?: string;
    icon?: string;
    iconGradient?: string;
    navItems?: NavItem[];
    showDecorations?: boolean;
    showDescription?: boolean;
    showNavigation?: boolean;
  }

  // Props avec valeurs par défaut (Svelte 5 runes mode)
  const {
    title = 'Progression',
    description = 'Suivez votre progression et vos réalisations',
    icon = '🎯',
    iconGradient = 'from-blue-500 to-purple-600',
    navItems = [
      { href: '/progression_index', label: 'Aperçu', icon: '📊', color: 'from-blue-500 to-cyan-500' },
      { href: '/cours_index', label: 'Mes cours', icon: '📚', color: 'from-blue-600 to-indigo-600' },
      { href: '/examen_index', label: 'Mes examens', icon: '📝', color: 'from-orange-500 to-purple-600' },
      { href: '/payment_index', label: 'Paiement', icon: '💳', color: 'from-green-500 to-emerald-500' }
    ],
    showDecorations = true,
    showDescription = true,
    showNavigation = true
  }: PageHeaderProps = $props();

  // Variables d'état
  let activeItemIndex = $state(0);
  let isInitialized = $state(false);
  // svelte-ignore non_reactive_update
  let navElement: HTMLElement | undefined; // Référence à l'élément <nav>

  // Initialiser
  onMount(() => {
    updateActiveItem();
    
    // Après le montage, faire défiler l'élément actif dans la vue
    setTimeout(() => {
      scrollActiveItemIntoView();
    }, 100);
  });

  // Fonction pour faire défiler l'élément actif dans la vue
  function scrollActiveItemIntoView() {
    if (!navElement) return;
    
    // Sélectionne l'élément actif par son index
    const navItemsElements = navElement.querySelectorAll('a');
    if (navItemsElements.length > activeItemIndex) {
      const activeElement = navItemsElements[activeItemIndex];
      
      // Obtenir la position de l'élément dans le conteneur de défilement
      const containerRect = navElement.getBoundingClientRect();
      const elementRect = activeElement.getBoundingClientRect();
      
      // Vérifier si l'élément est partiellement ou totalement hors de la vue
      // On vérifie avec une marge de 2px pour éviter les problèmes d'arrondi
      const margin = 2;
      const isVisible = 
        elementRect.left >= containerRect.left - margin && 
        elementRect.right <= containerRect.right + margin;
      
      if (!isVisible) {
        // Déterminer si c'est le dernier élément
        const isLastElement = activeItemIndex === navItems.length - 1;
        
        if (isLastElement) {
          // Pour le dernier élément, on utilise 'end' pour s'assurer qu'il est complètement visible
          activeElement.scrollIntoView({
            behavior: 'smooth',
            block: 'nearest',
            inline: 'end'
          });
        } else {
          // Pour les autres éléments, on utilise 'center'
          activeElement.scrollIntoView({
            behavior: 'smooth',
            block: 'nearest',
            inline: 'center'
          });
        }
      }
    }
  }

  // Fonction pour déterminer l'élément actif basé sur l'URL
  const updateActiveItem = () => {
    const currentPath = window.location.pathname;

    const index = navItems.findIndex(item =>
      currentPath === item.href || currentPath.startsWith(item.href.replace('_index', ''))
    );

    if (index !== -1 && (!isInitialized || index !== activeItemIndex)) {
      activeItemIndex = index;
      isInitialized = true;
      
      // Faire défiler l'élément actif dans la vue après un court délai
      setTimeout(() => {
        scrollActiveItemIntoView();
      }, 50);
    }
  };

  // Écouter les changements de route
  $effect(() => {
    updateActiveItem();
  });

  // Gestionnaire de clic amélioré
  const handleItemClick = (index: number, event: MouseEvent) => {
    activeItemIndex = index;
    isInitialized = true;
    
    // Empêcher le comportement par défaut uniquement pour les clics normaux
    if (!event.ctrlKey && !event.metaKey && !event.shiftKey && event.button === 0) {
      // Faire défiler l'élément dans la vue immédiatement
      setTimeout(() => {
        scrollActiveItemIntoView();
      }, 10);
    }
  };
</script>

<div class="relative bg-gradient-to-br from-slate-50 via-white to-blue-50 border-b border-gray-100 shadow-sm overflow-hidden">
  {#if showDecorations}
    <div class="absolute top-0 right-0 w-96 h-96 bg-gradient-to-br from-blue-100 to-purple-100 rounded-full blur-3xl opacity-20 -translate-y-1/2 translate-x-1/2"></div>
    <div class="absolute bottom-0 left-0 w-64 h-64 bg-gradient-to-tr from-cyan-100 to-blue-100 rounded-full blur-3xl opacity-20 translate-y-1/2 -translate-x-1/2"></div>
  {/if}
  
  <div class="container mx-auto px-4 relative z-10">
    <div class="py-8">
      <div class="flex items-center gap-3 mb-2">
        <div class="w-12 h-12 bg-gradient-to-br {iconGradient} rounded-xl flex items-center justify-center shadow-lg shadow-blue-500/30 transform hover:scale-105 transition-transform">
          <span class="text-2xl">{icon}</span>
        </div>
        <h1 class="text-3xl font-bold bg-gradient-to-r from-gray-800 via-gray-900 to-blue-900 bg-clip-text text-transparent">
          {title}
        </h1>
      </div>
      {#if showDescription && description}
        <p class="text-gray-600 ml-15 font-medium">{description}</p>
      {/if}
    </div>
    
    {#if showNavigation && navItems.length > 0}
      <!-- Conteneur de navigation avec référence à l'élément <nav> -->
      <div class="relative">
        <!-- svelte-ignore non_reactive_update -->
        <nav 
          bind:this={navElement}
          class="flex overflow-x-auto gap-2 pb-4 scrollbar-hide snap-x snap-mandatory scroll-pl-4 scroll-pr-8"
        >
          {#each navItems as item, index}
            <!-- svelte-ignore event_directive_deprecated -->
            <a
              href={item.href}
              data-sveltekit-prefetch
              on:click={(e) => handleItemClick(index, e)}
              class="group relative flex items-center gap-3 px-6 py-4 rounded-t-2xl font-semibold text-sm whitespace-nowrap transition-all duration-300 min-w-fit snap-start
                     {activeItemIndex === index 
                       ? 'bg-white text-gray-800 shadow-lg shadow-black/5 border border-gray-200 relative z-10' 
                       : 'bg-white/50 text-gray-600 hover:bg-white/80 hover:shadow-md border border-transparent'}"
            >
              {#if activeItemIndex === index}
                <div class="absolute bottom-0 left-0 right-0 h-1 bg-gradient-to-r {item.color} rounded-t-full"></div>
              {/if}
              
              <div class="relative flex items-center justify-center w-10 h-10 rounded-xl bg-gradient-to-br {item.color} shadow-md transform transition-transform group-hover:scale-110 group-hover:rotate-3">
                <span class="text-xl filter drop-shadow-sm">{item.icon}</span>
              </div>
              
              <span class="font-semibold tracking-wide">{item.label}</span>
              
              {#if activeItemIndex !== index}
                <div class="absolute inset-0 rounded-t-2xl bg-gradient-to-br {item.color} opacity-0 group-hover:opacity-5 transition-opacity duration-300"></div>
              {/if}
            </a>
          {/each}
        </nav>
        
        <!-- Indicateur de défilement (optionnel) -->
        <div class="absolute right-0 top-0 bottom-0 w-8 bg-gradient-to-l from-white to-transparent pointer-events-none"></div>
        <!-- Indicateur de défilement à gauche -->
        <div class="absolute left-0 top-0 bottom-0 w-8 bg-gradient-to-r from-white to-transparent pointer-events-none"></div>
      </div>
    {/if}
  </div>
</div>

<style>
  .scrollbar-hide::-webkit-scrollbar {
    display: none;
  }
  .scrollbar-hide {
    -ms-overflow-style: none;
    scrollbar-width: none;
  }
  
  .snap-start {
    scroll-snap-align: start;
  }
  
  .snap-x {
    scroll-snap-type: x mandatory;
  }
  
  .snap-mandatory {
    scroll-snap-stop: always;
  }
  
  /* Ajout de padding pour le défilement */
  .scroll-pl-4 {
    scroll-padding-left: 1rem;
  }
  
  .scroll-pr-8 {
    scroll-padding-right: 2rem;
  }
</style>