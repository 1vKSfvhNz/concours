<script lang="ts">
  import { onMount, onDestroy } from 'svelte';
  import { coursStore } from '$lib/stores/cours';
  import CourseCard from '$lib/components/cours/CourseCard.svelte';
    
  const { data } = $props();

  let storeState = $state({
    // svelte-ignore state_referenced_locally
    coursList: data.cours,
    pagination: {
      // svelte-ignore state_referenced_locally
      page: data.pagination.page,
      // svelte-ignore state_referenced_locally
      limit: data.pagination.limit,
      // svelte-ignore state_referenced_locally
      total: data.pagination.total,
      // svelte-ignore state_referenced_locally
      total_pages: data.pagination.total_pages,
      // svelte-ignore state_referenced_locally
      hasMore: data.pagination.page < data.pagination.total_pages
    }
  });
  
  // svelte-ignore state_referenced_locally
    let matieres = $state(data.matieres);
  let selectedMatiere = $state('');
  let localLoading = $state(false);
  let localError = $state<string | null>(null);
  
  let unsubscribe: () => void;

  onMount(() => {
    coursStore.setCoursList(data.cours);
    coursStore.setPagination({
      page: data.pagination.page,
      limit: data.pagination.limit,
      total: data.pagination.total,
      total_pages: data.pagination.total_pages,
      hasMore: data.pagination.page < data.pagination.total_pages
    });
    
    unsubscribe = coursStore.subscribe((state) => {
      storeState = {
        coursList: state.coursList,
        pagination: state.pagination
      };
    });
  });
  
  onDestroy(() => {
    if (unsubscribe) unsubscribe();
  });

  const handleMatiereFilter = async (matiere: string) => {
    selectedMatiere = matiere;
    await fetchCours(1, 12); // Réinitialise à la page 1 quand on change de filtre
  };

  const handlePageChange = async (page: number) => {
    await fetchCours(page, 12);
  };

  const handleResetFilters = async () => {
    selectedMatiere = '';
    await fetchCours(1, 12);
  };

  const fetchCours = async (page: number, limit: number) => {
    localLoading = true;
    localError = null;
    
    try {
      let response;
      if (selectedMatiere) {
        response = await coursStore.fetchCoursesByMatiere(
          selectedMatiere,
          page, 
          limit
        );
      } else {
        response = await coursStore.fetchAllCourses();
      }
      
      // Mettre à jour le store avec la nouvelle réponse
      coursStore.setCoursList(response.data);
      coursStore.setPagination({
        page: response.page,
        limit: response.limit,
        total: response.total,
        total_pages: response.total_pages,
        hasMore: response.page < response.total_pages
      });
      
      updateURL(page, limit);
      
    } catch (error: any) {
      localError = error.message || 'Erreur lors du chargement des cours';
      console.error('Erreur:', error);
    } finally {
      localLoading = false;
    }
  };

  const updateURL = (page: number, limit: number) => {
    const params = new URLSearchParams();
    params.append('page', page.toString());
    params.append('limit', limit.toString());
    if (selectedMatiere) params.append('matiere', selectedMatiere);
    
    const newUrl = `/cours?${params.toString()}`;
    window.history.pushState({}, '', newUrl);
  };

  const formatCourseCount = (count: number) => {
    if (count === 0) return 'Aucun cours';
    if (count === 1) return '1 cours';
    return `${count} cours`;
  };

  // Fonction pour générer les pages à afficher dans la pagination
  const getPagesToShow = () => {
    const currentPage = storeState.pagination.page;
    const total_pages = storeState.pagination.total_pages;
    
    if (total_pages <= 5) {
      return Array.from({ length: total_pages }, (_, i) => i + 1);
    }
    
    let pages = [];
    if (currentPage <= 3) {
      pages = [1, 2, 3, 4, 5];
    } else if (currentPage >= total_pages - 2) {
      pages = [total_pages - 4, total_pages - 3, total_pages - 2, total_pages - 1, total_pages];
    } else {
      pages = [currentPage - 2, currentPage - 1, currentPage, currentPage + 1, currentPage + 2];
    }
    
    return pages.filter(page => page >= 1 && page <= total_pages);
  };
</script>

<svelte:head>
  <title>Cours et formations | Concours Prépa</title>
  <meta name="description" content="Découvrez tous nos cours publics pour préparer vos concours." />
  <style>
    /* Custom scrollbar for select */
    select::-webkit-scrollbar {
      width: 8px;
    }
    
    select::-webkit-scrollbar-track {
      background: #f1f1f1;
      border-radius: 4px;
    }
    
    select::-webkit-scrollbar-thumb {
      background: #667eea;
      border-radius: 4px;
    }
    
    select::-webkit-scrollbar-thumb:hover {
      background: #764ba2;
    }
    
    /* Smooth transitions */
    * {
      scroll-behavior: smooth;
    }
  </style>
</svelte:head>

<!-- En-tête avec gradient bleu -->
<div class="relative">
  <div class="absolute inset-0 bg-gradient-to-r from-blue-500 to-indigo-600 opacity-95"></div>
  <div class="relative z-10 pt-12 pb-16 px-4 sm:px-6 lg:px-8">
    <div class="max-w-7xl mx-auto">
      <div class="text-center">
        <h1 class="text-4xl md:text-5xl font-bold text-white mb-4">Explorez nos cours</h1>
        <p class="text-xl text-blue-100 max-w-3xl mx-auto mb-6">
          Découvrez notre collection de cours spécialisés pour exceller dans vos concours
        </p>
        {#if storeState.pagination.total > 0}
          <div class="inline-flex items-center px-4 py-2 bg-white/10 backdrop-blur-sm rounded-full">
            <svg class="w-5 h-5 text-white mr-2" fill="currentColor" viewBox="0 0 20 20">
              <path d="M10 12a2 2 0 100-4 2 2 0 000 4z" />
              <path fill-rule="evenodd" d="M.458 10C1.732 5.943 5.522 3 10 3s8.268 2.943 9.542 7c-1.274 4.057-5.064 7-9.542 7S1.732 14.057.458 10zM14 10a4 4 0 11-8 0 4 4 0 018 0z" clip-rule="evenodd" />
            </svg>
            <span class="text-white font-medium">
              {formatCourseCount(storeState.pagination.total)}
            </span>
          </div>
        {/if}
      </div>
    </div>
  </div>
</div>

<div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 -mt-8 relative z-20">
  <!-- Carte de filtres flottante -->
  <div class="bg-white rounded-2xl shadow-xl p-6 mb-8 border border-gray-100">
    <div class="flex flex-col md:flex-row gap-4 items-start md:items-center justify-between">
      <div>
        <h2 class="text-lg font-semibold text-gray-900 mb-1">Affinez votre recherche</h2>
        <p class="text-sm text-gray-500">Filtrez par matière pour trouver le cours idéal</p>
      </div>
      
      <div class="flex flex-col sm:flex-row gap-3 w-full md:w-auto">
        <div class="relative flex-1 md:flex-none">
          <svg class="absolute left-3 top-1/2 transform -translate-y-1/2 w-5 h-5 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
          </svg>
          <!-- svelte-ignore event_directive_deprecated -->
          <select
            bind:value={selectedMatiere}
            on:change={() => handleMatiereFilter(selectedMatiere)}
            class="w-full pl-10 pr-4 py-3 border border-gray-200 rounded-xl focus:ring-2 focus:ring-blue-500 focus:border-transparent transition-all bg-white appearance-none"
            disabled={localLoading}
          >
            <option value="" class="text-gray-500">Toutes les matières</option>
            {#each matieres as matiere}
              <option value={matiere.value} class="text-gray-900">{matiere.label}</option>
            {/each}
          </select>
        </div>
        
        {#if selectedMatiere}
          <!-- svelte-ignore event_directive_deprecated -->
          <button
            on:click={handleResetFilters}
            class="px-5 py-3 bg-gray-100 hover:bg-gray-200 text-gray-700 font-medium rounded-xl transition-colors flex items-center justify-center gap-2"
            disabled={localLoading}
          >
            <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12" />
            </svg>
            Réinitialiser
          </button>
        {/if}
      </div>
    </div>    
  </div>

  <!-- Erreur -->
  {#if localError}
    <div class="mb-6 p-4 bg-red-50 border-l-4 border-red-500 rounded-lg shadow-sm">
      <div class="flex items-start">
        <svg class="w-5 h-5 text-red-500 mr-3 mt-0.5 flex-shrink-0" fill="currentColor" viewBox="0 0 20 20">
          <path fill-rule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zM8.707 7.293a1 1 0 00-1.414 1.414L8.586 10l-1.293 1.293a1 1 0 101.414 1.414L10 11.414l1.293 1.293a1 1 0 001.414-1.414L11.414 10l1.293-1.293a1 1 0 00-1.414-1.414L10 8.586 8.707 7.293z" clip-rule="evenodd" />
        </svg>
        <div class="flex-1">
          <p class="text-red-800 font-medium mb-1">Erreur de chargement</p>
          <p class="text-red-600 text-sm">{localError}</p>
        </div>
      </div>
    </div>
  {/if}

  <!-- Contenu principal -->
  <div class="mb-12">
    <!-- En-tête de section -->
    <div class="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4 mb-8">
      <div>
        <h2 class="text-2xl font-bold text-gray-900">
          {#if selectedMatiere}
            Cours de {matieres.find(m => m.value === selectedMatiere)?.label || selectedMatiere}
          {:else}
            Tous les cours disponibles
          {/if}
        </h2>
        {#if storeState.coursList.length > 0}
          <p class="text-gray-600 mt-1">
            Affichage {(storeState.pagination.page - 1) * storeState.pagination.limit + 1}-
            {Math.min(storeState.pagination.page * storeState.pagination.limit, storeState.pagination.total)}
            sur {storeState.pagination.total} cours
          </p>
        {/if}
      </div>
    </div>

    <!-- Loading State -->
    {#if localLoading}
      <div class="py-16">
        <div class="flex flex-col items-center justify-center">
          <div class="relative">
            <div class="w-20 h-20 border-4 border-blue-100 rounded-full"></div>
            <div class="w-20 h-20 border-4 border-blue-600 border-t-transparent rounded-full absolute top-0 animate-spin"></div>
          </div>
          <p class="mt-4 text-gray-600 font-medium">Chargement des cours...</p>
        </div>
      </div>
    {:else}
      <!-- Liste des cours -->
      {#if storeState.coursList.length === 0}
        <div class="text-center py-16 bg-gradient-to-b from-gray-50 to-white rounded-2xl border border-gray-100">
          <div class="inline-flex items-center justify-center w-20 h-20 bg-blue-100 rounded-full mb-6">
            <svg class="w-10 h-10 text-blue-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 6.253v13m0-13C10.832 5.477 9.246 5 7.5 5S4.168 5.477 3 6.253v13C4.168 18.477 5.754 18 7.5 18s3.332.477 4.5 1.253m0-13C13.168 5.477 14.754 5 16.5 5c1.746 0 3.332.477 4.5 1.253v13C19.832 18.477 18.246 18 16.5 18c-1.746 0-3.332.477-4.5 1.253" />
            </svg>
          </div>
          <h3 class="text-xl font-semibold text-gray-900 mb-2">
            {#if selectedMatiere}
              Aucun cours trouvé pour cette matière
            {:else}
              Aucun cours disponible pour le moment
            {/if}
          </h3>
          <p class="text-gray-600 mb-6 max-w-md mx-auto">
            {#if selectedMatiere}
              Essayez de sélectionner une autre matière ou de réinitialiser les filtres
            {:else}
              De nouveaux cours seront bientôt disponibles
            {/if}
          </p>
          {#if selectedMatiere}
            <!-- svelte-ignore event_directive_deprecated -->
            <button
              on:click={handleResetFilters}
              class="px-6 py-3 bg-gradient-to-r from-blue-600 to-blue-700 hover:from-blue-700 hover:to-blue-800 text-white font-medium rounded-xl transition-all shadow-lg hover:shadow-xl transform hover:-translate-y-0.5"
            >
              Voir tous les cours
            </button>
          {/if}
        </div>
      {:else}
        <!-- Grille des cours -->
        <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-6">
          {#each storeState.coursList as cours}
            <CourseCard {cours} />
          {/each}
        </div>
        
        <!-- Pagination -->
        {#if storeState.pagination.total_pages > 1}
          <div class="mt-12 flex flex-col sm:flex-row justify-center items-center gap-4">
            <!-- svelte-ignore event_directive_deprecated -->
            <button
              class="px-5 py-3 border border-gray-300 rounded-xl hover:bg-gray-50 disabled:opacity-50 disabled:cursor-not-allowed transition-colors flex items-center gap-2"
              disabled={storeState.pagination.page <= 1 || localLoading}
              on:click={() => handlePageChange(storeState.pagination.page - 1)}
            >
              <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 19l-7-7 7-7" />
              </svg>
              Précédent
            </button>
            
            <div class="flex items-center gap-2">
              {#if storeState.pagination.page > 3 && storeState.pagination.total_pages > 5}
                <!-- svelte-ignore event_directive_deprecated -->
                <button
                  class="w-10 h-10 flex items-center justify-center border border-gray-300 rounded-xl hover:bg-gray-50 transition-colors"
                  on:click={() => handlePageChange(1)}
                  disabled={localLoading}
                >
                  1
                </button>
                <span class="text-gray-400">...</span>
              {/if}
              
              {#each getPagesToShow() as pageNum}
                {#if pageNum === storeState.pagination.page}
                  <span class="w-10 h-10 flex items-center justify-center bg-blue-600 text-white font-semibold rounded-xl">
                    {pageNum}
                  </span>
                {:else}
                  <!-- svelte-ignore event_directive_deprecated -->
                  <button
                    class="w-10 h-10 flex items-center justify-center border border-gray-300 rounded-xl hover:bg-gray-50 transition-colors"
                    on:click={() => handlePageChange(pageNum)}
                    disabled={localLoading}
                  >
                    {pageNum}
                  </button>
                {/if}
              {/each}
              
              {#if storeState.pagination.page < storeState.pagination.total_pages - 2 && storeState.pagination.total_pages > 5}
                <span class="text-gray-400">...</span>
                <!-- svelte-ignore event_directive_deprecated -->
                <button
                  class="w-10 h-10 flex items-center justify-center border border-gray-300 rounded-xl hover:bg-gray-50 transition-colors"
                  on:click={() => handlePageChange(storeState.pagination.total_pages)}
                  disabled={localLoading}
                >
                  {storeState.pagination.total_pages}
                </button>
              {/if}
            </div>
            
            <!-- svelte-ignore event_directive_deprecated -->
            <button
              class="px-5 py-3 border border-gray-300 rounded-xl hover:bg-gray-50 disabled:opacity-50 disabled:cursor-not-allowed transition-colors flex items-center gap-2"
              disabled={!storeState.pagination.hasMore || localLoading}
              on:click={() => handlePageChange(storeState.pagination.page + 1)}
            >
              Suivant
              <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 5l7 7-7 7" />
              </svg>
            </button>
          </div>
        {/if}
      {/if}
    {/if}
  </div>
</div>
