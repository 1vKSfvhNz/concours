<script lang="ts">
  import type { ResultatExamenResponse, DetailCorrection } from '$lib/types/examen';

  let { data } = $props<{
    data: {
      resultat: ResultatExamenResponse | null;
      meta: {
        title: string;
        description: string;
      };
    };
  }>();

  // États avec runes
  // svelte-ignore state_referenced_locally
  let resultat = $state<ResultatExamenResponse | null>(data?.resultat || null);
  let chargement = $state(false);
  let erreur = $state('');
  
  // Stats avec runes
  let pourcentageReussite = $state(0);
  let tempsMoyenParQuestion = $state('');
  let nombreCorrectes = $state(0);
  let nombreIncorrectes = $state(0);

  // États pour le filtrage
  let afficherUniquementIncorrectes = $state(false);
  let detailsFiltres = $state<DetailCorrection[]>([]);

  // Pagination
  let pageCourante = $state(1);
  const elementsParPage = 5;
  let totalPages = $state(1);

  // Calcul des statistiques et pagination lorsque resultat change
  $effect(() => {
    if (resultat) {
      calculerStats(resultat);
      filtrerDetails();
    }
  });

  // Effect pour recalculer la pagination lorsque les détails filtrés changent
  $effect(() => {
    calculerPagination();
  });

  function calculerStats(resultat: ResultatExamenResponse) {
    if (!resultat?.details_correction) return;

    // Calcul des statistiques
    const correctes = resultat.details_correction.filter(d => d.est_correcte).length;
    const total = resultat.details_correction.length;
    
    nombreCorrectes = correctes;
    nombreIncorrectes = total - correctes;
    pourcentageReussite = (correctes / total) * 100;

    // Temps moyen par question
    if (resultat.statistiques?.temps_moyen_question) {
      tempsMoyenParQuestion = `${resultat.statistiques.temps_moyen_question.toFixed(1)} s`;
    }
  }

  function filtrerDetails() {
    if (!resultat?.details_correction) {
      detailsFiltres = [];
      return;
    }
    
    if (afficherUniquementIncorrectes) {
      detailsFiltres = resultat.details_correction.filter(d => !d.est_correcte);
    } else {
      detailsFiltres = resultat.details_correction;
    }
    
    // Réinitialiser à la première page lors du changement de filtre
    pageCourante = 1;
  }

  function calculerPagination() {
    if (!detailsFiltres || detailsFiltres.length === 0) {
      totalPages = 1;
      return;
    }
    
    totalPages = Math.ceil(detailsFiltres.length / elementsParPage);
    
    // Réinitialiser à la première page si nécessaire
    if (pageCourante > totalPages) {
      pageCourante = 1;
    }
  }

  function getElementsDeLaPage() {
    if (!detailsFiltres || detailsFiltres.length === 0) return [];
    
    const startIndex = (pageCourante - 1) * elementsParPage;
    const endIndex = startIndex + elementsParPage;
    
    return detailsFiltres.slice(startIndex, endIndex);
  }

  function basculerFiltreIncorrectes() {
    afficherUniquementIncorrectes = !afficherUniquementIncorrectes;
    filtrerDetails();
    
    // Faire défiler vers la section des détails
    const element = document.querySelector('.details-corrections');
    if (element) {
      element.scrollIntoView({ behavior: 'smooth' });
    }
  }

  function allerPage(page: number) {
    if (page >= 1 && page <= totalPages) {
      pageCourante = page;
      // Faire défiler vers le haut de la section des détails
      const element = document.querySelector('.details-corrections');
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

  function formaterDate(dateStr: string): string {
    try {
      const date = new Date(dateStr);
      return date.toLocaleDateString('fr-FR', {
        day: '2-digit',
        month: '2-digit',
        year: 'numeric',
        hour: '2-digit',
        minute: '2-digit'
      });
    } catch {
      return dateStr;
    }
  }

  function retournerExamen() {
    if (localStorage.getItem('Path') === 'historique') {
      localStorage.removeItem('Path');
      window.history.back();
    } else if (localStorage.getItem('Path') === 'progression') {
      localStorage.removeItem('Path');
      window.location.href = '/progression_index';
    } else {
      // Sinon rediriger vers examen_index
      window.location.href = '/examen_index';
    }
  }
</script>

<svelte:head>
  <title>{data?.meta?.title || 'Résultats'}</title>
  <meta name="description" content={data?.meta?.description || ''} />
</svelte:head>

<div class="min-h-screen bg-gradient-to-br from-gray-50 to-blue-50 py-8">
  <div class="max-w-6xl mx-auto px-4">
    {#if chargement}
      <div class="text-center py-20">
        <div class="inline-block animate-spin rounded-full h-12 w-12 border-4 border-blue-500 border-t-transparent mb-4"></div>
        <p class="text-gray-600">Chargement des résultats...</p>
      </div>
    {:else if erreur}
      <div class="bg-red-50 border border-red-200 rounded-xl p-8 text-center">
        <svg class="w-16 h-16 text-red-500 mx-auto mb-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-2.5L13.732 4c-.77-.833-1.998-.833-2.732 0L4.732 16.5c-.77.833.192 2.5 1.732 2.5z" />
        </svg>
        <h2 class="text-2xl font-bold text-red-700 mb-2">Erreur</h2>
        <p class="text-red-600 mb-6">{erreur}</p>
        <!-- svelte-ignore event_directive_deprecated -->
        <button
          on:click={retournerExamen}
          class="px-6 py-3 bg-red-600 text-white rounded-lg hover:bg-red-700 transition-colors"
        >
          Retour
        </button>
      </div>
    {:else if resultat}
      <!-- En-tête -->
      <div class="mb-8">
        <div class="flex items-center justify-between mb-6">
          <div>
            <h1 class="text-3xl font-bold text-gray-800 mb-2">{data?.meta?.title}</h1>
            <p class="text-gray-600">
              Soumis le {formaterDate(resultat.date_soumission)}
            </p>
            
            <!-- Informations du concours -->
            <div class="flex flex-wrap gap-4 mt-3">
              <div class="flex items-center gap-2">
                <span class="text-sm font-medium text-gray-700">Type de concours:</span>
                <span class="inline-flex items-center px-3 py-1 rounded-full text-sm bg-blue-100 text-blue-800">
                  {resultat.type_concours}
                </span>
              </div>
                            
              {#if resultat.session}
                <div class="flex items-center gap-2">
                  <span class="text-sm font-medium text-gray-700">Année de composition:</span>
                    <span class="inline-flex items-center px-3 py-1 rounded-full text-sm bg-purple-100 text-purple-800">
                    {resultat.session}
                  </span>
                </div>
              {/if}
            </div>
          </div>
          <!-- svelte-ignore event_directive_deprecated -->
          <button
            on:click={retournerExamen}
            class="px-6 py-3 bg-white text-blue-700 rounded-lg hover:bg-gray-50 transition-colors border border-gray-300"
          >
            <svg class="w-5 h-5 inline-block mr-2 -ml-1" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M10 19l-7-7m0 0l7-7m-7 7h18" />
            </svg>
            Retour
          </button>
        </div>

        <!-- Note sur 20 -->
        {#if resultat.note_sur_20 !== undefined}
          <div class="bg-white rounded-xl shadow-md p-6 mb-8 text-center">
            <div class="inline-block bg-gradient-to-r from-green-500 to-emerald-500 text-white px-8 py-4 rounded-lg">
              <div class="text-3xl font-bold">{resultat.note_sur_20.toFixed(1)}/20</div>
              <div class="text-green-100">Note équivalente</div>
            </div>
          </div>
        {/if}
      </div>

      <!-- Statistiques -->
      <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
        <div class="bg-white rounded-xl shadow-md p-6">
          <div class="flex items-center justify-between">
            <div>
              <div class="text-2xl font-bold text-gray-800">{nombreCorrectes}</div>
              <div class="text-gray-600">Questions correctes</div>
            </div>
            <div class="text-green-500 bg-green-100 p-3 rounded-full">
              <svg class="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M5 13l4 4L19 7" />
              </svg>
            </div>
          </div>
        </div>

        <div class="bg-white rounded-xl shadow-md p-6">
          <div class="flex items-center justify-between">
            <div>
              <div class="text-2xl font-bold text-gray-800">{nombreIncorrectes}</div>
              <div class="text-gray-600">Questions incorrectes</div>
            </div>
            <div class="text-red-500 bg-red-100 p-3 rounded-full">
              <svg class="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12" />
              </svg>
            </div>
          </div>
        </div>

        <div class="bg-white rounded-xl shadow-md p-6">
          <div class="flex items-center justify-between">
            <div>
              <div class="text-2xl font-bold text-gray-800">{pourcentageReussite.toFixed(1)}%</div>
              <div class="text-gray-600">Taux de réussite</div>
            </div>
            <div class="text-blue-500 bg-blue-100 p-3 rounded-full">
              <svg class="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" />
              </svg>
            </div>
          </div>
        </div>

        <div class="bg-white rounded-xl shadow-md p-6">
          <div class="flex items-center justify-between">
            <div>
              <div class="text-2xl font-bold text-gray-800">{resultat.duree}</div>
              <div class="text-gray-600">Durée</div>
            </div>
            <div class="text-purple-500 bg-purple-100 p-3 rounded-full">
              <svg class="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z" />
              </svg>
            </div>
          </div>
        </div>

        <div class="bg-white rounded-xl shadow-md p-6">
          <div class="flex items-center justify-between">
            <div>
              <div class="text-2xl font-bold text-gray-800">{tempsMoyenParQuestion}</div>
              <div class="text-gray-600">Temps moyen par question</div>
            </div>
            <div class="text-purple-500 bg-purple-100 p-3 rounded-full">
              <svg class="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M11 3v18m4-14v14m4-10v10M3 17h18" />
              </svg>
            </div>
          </div>
        </div>
      </div>

      <!-- Détails question par question -->
      {#if resultat.details_correction && resultat.details_correction.length > 0}
        <div class="details-corrections bg-white rounded-xl shadow-md p-8 mb-8">
          <div class="flex flex-col sm:flex-row sm:items-center justify-between mb-6">
            <div>
              <h2 class="text-2xl font-bold text-gray-800 mb-2">Détail des corrections</h2>
              
              <!-- Bouton pour filtrer les questions incorrectes -->
              <div class="flex items-center gap-4">
                <!-- svelte-ignore event_directive_deprecated -->
                <button
                  on:click={basculerFiltreIncorrectes}
                  class={`px-4 py-2 rounded-lg text-sm font-medium transition-colors ${
                    afficherUniquementIncorrectes
                      ? 'bg-red-100 text-red-800 hover:bg-red-200'
                      : 'bg-gray-100 text-gray-800 hover:bg-gray-200'
                  }`}
                >
                  {#if afficherUniquementIncorrectes}
                    <svg class="w-4 h-4 inline-block mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 6h16M4 12h16M4 18h16" />
                    </svg>
                    Afficher toutes les questions
                  {:else}
                    <svg class="w-4 h-4 inline-block mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12" />
                    </svg>
                    Afficher uniquement les questions incorrectes
                  {/if}
                </button>
                
                <!-- Indicateur de filtrage -->
                {#if afficherUniquementIncorrectes}
                  <span class="text-sm text-gray-600">
                    ({detailsFiltres.length} question{#if detailsFiltres.length > 1}s{/if} incorrecte{#if detailsFiltres.length > 1}s{/if} sur {resultat.details_correction.length})
                  </span>
                {/if}
              </div>
            </div>
            
            <!-- Indicateur de pagination -->
            {#if detailsFiltres.length > 0}
              <div class="text-gray-600 mt-4 sm:mt-0">
                <span class="font-medium">
                  {((pageCourante - 1) * elementsParPage) + 1}-
                  {Math.min(pageCourante * elementsParPage, detailsFiltres.length)}
                </span>
                sur {detailsFiltres.length} question{#if detailsFiltres.length > 1}s{/if}
              </div>
            {/if}
          </div>
          
          {#if detailsFiltres.length === 0 && afficherUniquementIncorrectes}
            <div class="text-center py-12">
              <svg class="w-16 h-16 text-green-500 mx-auto mb-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
              </svg>
              <h3 class="text-xl font-semibold text-gray-700 mb-2">Excellent travail !</h3>
              <p class="text-gray-600">Vous n'avez aucune question incorrecte dans cet examen.</p>
              <!-- svelte-ignore event_directive_deprecated -->
              <button
                on:click={basculerFiltreIncorrectes}
                class="mt-4 px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors text-sm"
              >
                Afficher toutes les questions
              </button>
            </div>
          {:else if detailsFiltres.length > 0}
            <div class="space-y-8 mb-8">
              {#each getElementsDeLaPage() as detail, index}
                <!-- Calculer le numéro original de la question dans l'examen complet -->
                {@const indexOriginal = resultat?.details_correction?.findIndex(d => 
                  d.question_enonce === detail.question_enonce && 
                  d.reponse_texte_correcte === detail.reponse_texte_correcte
                )}
                
                <!-- Carte de correction avec énoncé sous le titre et badge -->
                <div class="border border-gray-200 rounded-xl p-6 hover:border-gray-300 transition-colors">
                  <!-- Ligne d'en-tête : numéro + titre + badge -->
                  <div class="flex items-start justify-between mb-4">
                    <div class="flex items-center space-x-3">
                      <div class={`flex-shrink-0 w-10 h-10 rounded-full flex items-center justify-center text-white font-bold ${
                        detail.est_correcte ? 'bg-green-500' : 'bg-red-500'
                      }`}>
                        {#if afficherUniquementIncorrectes && indexOriginal !== -1}
                          {indexOriginal + 1}
                        {:else}
                          {((pageCourante - 1) * elementsParPage) + index + 1}
                        {/if}
                      </div>
                      <h3 class="font-semibold text-gray-800 text-lg">
                        {#if afficherUniquementIncorrectes && indexOriginal !== -1}
                          Question {indexOriginal + 1} (dans l'examen original)
                        {:else}
                          Question {((pageCourante - 1) * elementsParPage) + index + 1}
                        {/if}
                      </h3>
                    </div>
                    <div class={`px-4 py-2 rounded-full text-sm font-medium whitespace-nowrap ${
                      detail.est_correcte 
                        ? 'bg-green-100 text-green-800' 
                        : 'bg-red-100 text-red-800'
                    }`}>
                      {detail.est_correcte ? '✓ Correct' : '✗ Incorrect'}
                    </div>
                  </div>

                  <!-- Énoncé sur toute la largeur -->
                  <div class="bg-gray-50 p-4 rounded-lg border border-gray-200 mb-4">
                    <p class="text-gray-800 text-lg">{detail.question_enonce}</p>
                  </div>

                  <!-- Niveau de difficulté (optionnel) -->
                  {#if detail.niveau_difficulte}
                    <div class="mb-4">
                      <span class="inline-block px-3 py-1 text-xs font-medium rounded-full bg-gray-100 text-gray-800">
                        {detail.niveau_difficulte}
                      </span>
                    </div>
                  {/if}

                  <!-- Grille des réponses (utilisateur / correcte) -->
                  <div class="grid grid-cols-1 md:grid-cols-2 gap-6 mt-4">
                    {#if detail.reponse_texte_utilisateur}
                      <div>
                        <div class="font-medium text-gray-700 mb-2">Votre réponse :</div>
                        <div class={`p-4 rounded-lg border ${
                          detail.est_correcte 
                            ? 'border-green-200 bg-green-50 text-green-800' 
                            : 'border-red-200 bg-red-50 text-red-800'
                        }`}>
                          {detail.reponse_texte_utilisateur}
                        </div>
                      </div>
                    {/if}
                    <div>
                      <div class="font-medium text-gray-700 mb-2">Réponse correcte :</div>
                      <div class="p-4 rounded-lg border border-green-200 bg-green-50 text-green-800">
                        {detail.reponse_texte_correcte}
                      </div>
                    </div>
                  </div>

                  <!-- Explication (optionnelle) -->
                  {#if detail.explication}
                    <div class="mt-4 p-4 bg-blue-50 border border-blue-200 rounded-lg">
                      <div class="flex items-center mb-2">
                        <svg class="w-5 h-5 text-blue-600 mr-2" fill="currentColor" viewBox="0 0 20 20">
                          <path fill-rule="evenodd" d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zm-7-4a1 1 0 11-2 0 1 1 0 012 0zM9 9a1 1 0 000 2v3a1 1 0 001 1h1a1 1 0 100-2v-3a1 1 0 00-1-1H9z" clip-rule="evenodd" />
                        </svg>
                        <span class="font-medium text-blue-700">Explication</span>
                      </div>
                      <p class="text-blue-600">{detail.explication}</p>
                    </div>
                  {/if}
                </div>
              {/each}
            </div>
          {/if}

          <!-- Contrôles de pagination -->
          {#if totalPages > 1 && detailsFiltres.length > 0}
            <div class="flex flex-col sm:flex-row items-center justify-between pt-6 border-t border-gray-200">
              <div class="mb-4 sm:mb-0">
                <span class="text-gray-600">
                  Page <span class="font-semibold">{pageCourante}</span> sur <span class="font-semibold">{totalPages}</span>
                </span>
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
                
                <!-- Numéros de page -->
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
                      <span class="text-gray-500">...</span>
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
        </div>
      {/if}

      <!-- Recommandations -->
      {#if resultat.recommendations && resultat.recommendations.length > 0}
        <div class="bg-gradient-to-r from-indigo-50 to-blue-50 rounded-xl shadow-md p-8 mb-8 border border-indigo-100">
          <h2 class="text-2xl font-bold text-gray-800 mb-6">Recommandations pour progresser</h2>
          <div class="space-y-4">
            {#each resultat.recommendations as recommandation}
              <div class="flex items-start">
                <svg class="w-6 h-6 text-indigo-500 mt-1 mr-3 flex-shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
                </svg>
                <p class="text-gray-700">{recommandation}</p>
              </div>
            {/each}
          </div>
        </div>
      {/if}

      <!-- Actions -->
      <div class="flex flex-col sm:flex-row justify-center gap-6">        
        <!-- svelte-ignore event_directive_deprecated -->
        <button
          on:click={retournerExamen}
          class="px-8 py-4 bg-white text-gray-700 font-semibold rounded-lg hover:bg-gray-50 transition-colors border border-gray-300"
        >
          Retour
        </button>
      </div>
    {:else}
      <div class="bg-yellow-50 border border-yellow-200 rounded-xl p-8 text-center">
        <svg class="w-16 h-16 text-yellow-500 mx-auto mb-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-2.5L13.732 4c-.77-.833-1.998-.833-2.732 0L4.732 16.5c-.77.833.192 2.5 1.732 2.5z" />
        </svg>
        <h2 class="text-2xl font-bold text-yellow-700 mb-2">Aucun résultat disponible</h2>
        <p class="text-yellow-600 mb-6">Vous n'avez pas encore passé d'examen.</p>
        <!-- svelte-ignore event_directive_deprecated -->
        <button
          on:click={retournerExamen}
          class="px-6 py-3 bg-yellow-600 text-white rounded-lg hover:bg-yellow-700 transition-colors"
        >
          Retour
        </button>
      </div>
    {/if}
  </div>
</div>