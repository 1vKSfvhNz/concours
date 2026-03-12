<script lang="ts">
  import { onMount } from 'svelte';
  import { goto } from '$app/navigation';
  import { progressionStore } from '$lib/stores';
  import type { StatistiquesExamen } from '$lib/types/examen';
  import type { ConcoursResponse } from '$lib/types/concours';
  import StatisticsSummary from '$lib/components/examen/StatisticsSummary.svelte';
  import HistoryTable from '$lib/components/examen/HistoryTable.svelte';

  // 📦 Données fournies par le serveur (load de +page.ts)
  let { data } = $props<{
    data: {
      concoursList: ConcoursResponse[];
      modesList: Array<{ name: string; value: string }>;
      cyclesList: Array<{ label: string; id_cycle: number }>;
    };
  }>();

  // Filtres pour l'historique (sans limit/offset, chargement complet)
  let filters = $state({
    id_concours: null as number | null,
    id_cycle: null as number | null,
    date_passage: null as string | null,
    limit: 15,
    offset: 0
  });

  // Récupération depuis localStorage avec conversion en nombre si nécessaire
  const idConcours = localStorage.getItem('historique/id_concours');
  // svelte-ignore state_referenced_locally
  filters.id_concours = idConcours !== null ? Number(idConcours) : null;

  const idCycle = localStorage.getItem('historique/id_cycle');
  // svelte-ignore state_referenced_locally
  filters.id_cycle = idCycle !== null ? Number(idCycle) : null;

  // La date reste une string ou null, mais on ignore "null" comme valeur
  const datePassageRaw = localStorage.getItem('historique/date_passage');
  // svelte-ignore state_referenced_locally
  filters.date_passage = datePassageRaw && datePassageRaw !== "null" ? datePassageRaw : null;

  // Statistiques spécifiques aux examens
  let statistiquesExamens = $state<StatistiquesExamen | null>(null);

  let chargement = $state(false);
  let erreur = $state<string | null>(null);

  // --- Pagination ---
  const elementsParPage = 10;
  let pageCourante = $state(1);
  let totalPages = $state(1);

  // Recalcul des pages à chaque modification de la liste des examens
  $effect(() => {
    const historique = $progressionStore.historiqueExamens;
    if (historique && historique.length > 0) {
      totalPages = Math.ceil(historique.length / elementsParPage);
    } else {
      totalPages = 1;
    }
    // Si la page courante devient hors limite, on la ramène à la dernière valide
    if (pageCourante > totalPages) {
      pageCourante = Math.max(1, totalPages);
    }
  });

  function getExamensPage() {
    const historique = $progressionStore.historiqueExamens;
    if (!historique || historique.length === 0) return [];
    const start = (pageCourante - 1) * elementsParPage;
    const end = start + elementsParPage;
    return historique.slice(start, end);
  }

  function allerPage(page: number) {
    if (page >= 1 && page <= totalPages) {
      pageCourante = page;
      // Optionnel : scroll vers le haut du tableau
      const element = document.querySelector('.historique-table');
      if (element) {
        element.scrollIntoView({ behavior: 'smooth' });
      }
    }
  }

  function pageSuivante() {
    allerPage(pageCourante + 1);
  }

  function pagePrecedente() {
    allerPage(pageCourante - 1);
  }
  // --------------------

  onMount(async () => {
    await chargerHistorique();
    await chargerStatistiquesExamens();
  });

  async function chargerHistorique() {
    chargement = true;
    erreur = null;
    try {
      // On charge TOUT l'historique (le store doit supporter l'absence de limit/offset)
      await progressionStore.fetchHistoriqueExamens(filters);
      // Réinitialiser à la première page après un nouveau chargement
      pageCourante = 1;
    } catch (e: any) {
      erreur = e.message || 'Erreur lors du chargement de l’historique';
    } finally {
      chargement = false;
    }
  }

  async function chargerStatistiquesExamens() {
    try {
      const stats = await progressionStore.fetchExamStatistics(filters.id_concours, filters.id_cycle, 'all');
      statistiquesExamens = stats;
    } catch (e: any) {
      console.error('Erreur chargement stats examens', e);
    }
  }

  async function appliquerFiltres() {
    // Recharge avec les nouveaux filtres
    await chargerHistorique();
    await chargerStatistiquesExamens();
  }

  async function resetFilters() {
    filters = {
      id_concours: null,
      id_cycle: null,
      date_passage: null,
      limit: 40,
      offset: 0
    };
    await chargerHistorique();
    await chargerStatistiquesExamens();
  }

  function voirDetails(uuid: string) {
    localStorage.setItem('Path', 'historique');
    if (filters.id_concours !== null)
      localStorage.setItem('historique/id_concours', String(filters.id_concours));
    if (filters.id_cycle !== null)
      localStorage.setItem('historique/id_cycle', String(filters.id_cycle));
    if (filters.date_passage !== null)
      localStorage.setItem('historique/date_passage', String(filters.date_passage));
    goto(`/examen/resultats/${uuid}`);
  }
  
  function retournerExamen() {
    localStorage.removeItem('historique/id_concours');
    localStorage.removeItem('historique/id_cycle');
    localStorage.removeItem('historique/date_passage');
    goto('/examen_index');
  }
</script>

<svelte:head>
  <title>Historique des examens</title>
</svelte:head>

<!-- En-tête avec gradient orange/violet -->
<div class="relative">
  <div class="absolute inset-0 bg-gradient-to-r from-orange-500 to-purple-600 opacity-95"></div>
  <div class="relative z-10 py-12 px-4 sm:px-6 lg:px-8">
    <div class="max-w-7xl mx-auto text-center">
      <!-- Titre -->
      <h1 class="text-3xl md:text-4xl font-bold text-white">Historique des examens</h1>
      <p class="text-lg text-blue-100 mt-2">Consultez vos résultats passés et suivez votre progression</p>
      
      <!-- Bouton retour centré, en dessous du titre -->
      <div class="mt-6">
        <!-- svelte-ignore event_directive_deprecated -->
        <button
          on:click={retournerExamen}
          class="inline-flex items-center gap-2 px-5 py-2.5 bg-white/20 backdrop-blur-sm border border-white/40 rounded-xl text-white font-medium hover:bg-white/30 transition-all focus:outline-none focus:ring-2 focus:ring-white/50"
        >
          <span>Retour</span>
        </button>
      </div>
    </div>
  </div>
</div>

<div class="space-y-8 mt-2">
  <!-- Filtres -->
  <div class="bg-white p-4 rounded-lg border shadow-sm">
    <div class="grid grid-cols-1 md:grid-cols-3 gap-4">
      <!-- Sélecteur de concours -->
      <!-- svelte-ignore event_directive_deprecated -->
      <select
        bind:value={filters.id_concours}
        on:change={appliquerFiltres}
        class="px-3 py-2 border border-gray-300 rounded-lg"
      >
        <option value={null}>Tous les concours</option>
        {#each data.concoursList as concours}
          <option value={concours.id_concours}>
            {concours.type_concours} – {concours.organisateur || 'Non spécifié'}
          </option>
        {/each}
      </select>

      <!-- Sélecteur de cycle -->
      <!-- svelte-ignore event_directive_deprecated -->
      <select
        bind:value={filters.id_cycle}
        on:change={appliquerFiltres}
        class="px-3 py-2 border border-gray-300 rounded-lg"
      >
        <option value={null}>Tous les cycles</option>
        {#each data.cyclesList as cycle}
          <option value={cycle.id_cycle}>
            {cycle.label}
          </option>
        {/each}
      </select>

      <!-- Filtre par date -->
      <!-- svelte-ignore event_directive_deprecated -->
      <input
        type="date"
        bind:value={filters.date_passage}
        on:change={appliquerFiltres}
        class="px-3 py-2 border border-gray-300 rounded-lg"
        placeholder="Date"
      />
    </div>
    <div class="mt-4 flex justify-end">
      <!-- svelte-ignore event_directive_deprecated -->
      <button
        on:click={resetFilters}
        class="px-4 py-2 text-sm text-gray-700 bg-gray-100 rounded-lg hover:bg-gray-200"
      >
        Réinitialiser
      </button>
    </div>
  </div>

  <!-- Statistiques des examens -->
  {#if statistiquesExamens}
    <StatisticsSummary stats={statistiquesExamens} />
  {/if}

  <!-- Historique -->
  {#if chargement && $progressionStore.historiqueExamens.length === 0}
    <div class="flex justify-center py-12">
      <div class="animate-spin rounded-full h-12 w-12 border-4 border-blue-500 border-t-transparent"></div>
    </div>
  {:else if erreur}
    <div class="bg-red-50 border border-red-200 rounded-lg p-6 text-center">
      <p class="text-red-700">{erreur}</p>
      <!-- svelte-ignore event_directive_deprecated -->
      <button on:click={chargerHistorique} class="mt-4 px-4 py-2 bg-red-600 text-white rounded-lg">
        Réessayer
      </button>
    </div>
  {:else}
    <div class="historique-table bg-white rounded-lg border shadow-sm overflow-hidden">
      <div class="p-4 border-b bg-gray-50 flex flex-col sm:flex-row sm:items-center justify-between gap-2">
        <h3 class="font-semibold text-gray-900">
          Résultats ({$progressionStore.historiqueExamens.length} au total)
        </h3>
        {#if $progressionStore.historiqueExamens.length > 0}
          <div class="text-sm text-gray-600">
            Affichage 
            <span class="font-medium">
              {(pageCourante - 1) * elementsParPage + 1}-
              {Math.min(pageCourante * elementsParPage, $progressionStore.historiqueExamens.length)}
            </span>
            sur <span class="font-medium">{$progressionStore.historiqueExamens.length}</span>
          </div>
        {/if}
      </div>

      {#if $progressionStore.historiqueExamens.length === 0}
        <div class="text-center py-12">
          <svg class="w-16 h-16 mx-auto text-gray-400 mb-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
          </svg>
          <h4 class="text-lg font-medium text-gray-900 mb-2">Aucun résultat trouvé</h4>
          <p class="text-gray-600 mb-4">
            {#if filters.id_concours || filters.id_cycle || filters.date_passage}
              Aucun examen ne correspond à vos critères.
            {:else}
              Vous n'avez encore passé aucun examen.
            {/if}
          </p>
          {#if filters.id_concours || filters.id_cycle || filters.date_passage}
            <!-- svelte-ignore event_directive_deprecated -->
            <button on:click={resetFilters} class="px-4 py-2 bg-blue-600 text-white rounded-lg">
              Réinitialiser les filtres
            </button>
          {:else}
            <a href="/examen_index" class="px-4 py-2 bg-blue-600 text-white rounded-lg inline-block">
              Passer votre premier examen
            </a>
          {/if}
        </div>
      {:else}
        <!-- Tableau avec les éléments de la page courante -->
        <HistoryTable
          historique={getExamensPage()}
          onDetails={(examen) => voirDetails(examen.examen_uuid)}
        />

        <!-- Contrôles de pagination -->
        {#if totalPages > 1}
          <div class="flex flex-col sm:flex-row items-center justify-between p-4 border-t border-gray-200">
            <div class="mb-4 sm:mb-0 text-sm text-gray-600">
              Page <span class="font-semibold">{pageCourante}</span> sur <span class="font-semibold">{totalPages}</span>
            </div>

            <div class="flex items-center space-x-2">
              <!-- Bouton précédent -->
              <!-- svelte-ignore event_directive_deprecated -->
              <button
                on:click={pagePrecedente}
                disabled={pageCourante === 1}
                class="px-4 py-2 text-sm font-medium text-gray-700 bg-white border border-gray-300 rounded-lg hover:bg-gray-50 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
              >
                <svg class="w-5 h-5 inline-block mr-1" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 19l-7-7 7-7" />
                </svg>
                Précédent
              </button>

              <!-- Numéros de page (desktop) -->
              <div class="hidden sm:flex items-center space-x-1">
                {#each Array.from({ length: totalPages }, (_, i) => i + 1) as page}
                  {#if (
                    page === 1 || 
                    page === totalPages || 
                    (page >= pageCourante - 1 && page <= pageCourante + 1) ||
                    (pageCourante <= 2 && page <= 4) ||
                    (pageCourante >= totalPages - 1 && page >= totalPages - 3)
                  )}
                    <!-- svelte-ignore event_directive_deprecated -->
                    <button
                      on:click={() => allerPage(page)}
                      class={`w-10 h-10 flex items-center justify-center rounded-lg text-sm font-medium transition-colors ${
                        pageCourante === page
                          ? 'bg-blue-600 text-white'
                          : 'text-gray-700 bg-white border border-gray-300 hover:bg-gray-50'
                      }`}
                    >
                      {page}
                    </button>
                  {:else if (
                    (page === pageCourante - 2 && pageCourante > 3) ||
                    (page === pageCourante + 2 && pageCourante < totalPages - 2)
                  )}
                    <span class="text-gray-500">…</span>
                  {/if}
                {/each}
              </div>

              <!-- Sélecteur de page pour mobile -->
              <div class="sm:hidden">
                <!-- svelte-ignore event_directive_deprecated -->
                <select
                  bind:value={pageCourante}
                  on:change={(e) => {
                    const target = e.currentTarget as HTMLSelectElement;
                    allerPage(parseInt(target.value));
                  }}
                  class="px-3 py-2 text-sm border border-gray-300 rounded-lg bg-white"
                >
                  {#each Array.from({ length: totalPages }, (_, i) => i + 1) as page}
                    <option value={page}>Page {page}</option>
                  {/each}
                </select>
              </div>

              <!-- Bouton suivant -->
              <!-- svelte-ignore event_directive_deprecated -->
              <button
                on:click={pageSuivante}
                disabled={pageCourante === totalPages}
                class="px-4 py-2 text-sm font-medium text-gray-700 bg-white border border-gray-300 rounded-lg hover:bg-gray-50 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
              >
                Suivant
                <svg class="w-5 h-5 inline-block ml-1" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 5l7 7-7 7" />
                </svg>
              </button>
            </div>
          </div>
        {/if}
      {/if}
    </div>
  {/if}
</div>