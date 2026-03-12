<script lang="ts">
  import { goto } from '$app/navigation';
  import { coursStore, progressionStore } from '$lib/stores';
  import { onMount } from 'svelte';
  import type { PageData } from './$types';
  
  const { data }: { data: PageData } = $props();
  
  // On transforme les variables nécessaires en runes réactives
  // svelte-ignore state_referenced_locally
  let page = $state(data.page);
  // svelte-ignore state_referenced_locally
  let limit = $state(data.limit);
  // svelte-ignore state_referenced_locally
  let questions = $state(data.questions);
  // svelte-ignore state_referenced_locally
  let stats = $state(data.stats);
  // svelte-ignore state_referenced_locally
  let progression = $state(data.progression);
  
  // Ces valeurs ne changent pas, on peut les laisser telles quelles
  // svelte-ignore state_referenced_locally
  const coursId = data.coursId;
  // svelte-ignore state_referenced_locally
  const totalPages = data.totalPages;
  // svelte-ignore state_referenced_locally
  const cours = data.cours;

  let isLoading = $state(false);
  let selectedAnswers = $state<Record<number, number | number[]>>({});
  let revealedAnswers = $state<Record<number, boolean>>({});

  // ------------------------------------------------------------
  // Initialise les états à partir de la progression (questions déjà répondues)
  // ------------------------------------------------------------
  function initAnswersFromProgression() {
    const answeredIds = new Set(progression?.questions_repondues_ids ?? []);
    const newRevealed: Record<number, boolean> = {};
    const newSelected: Record<number, number | number[]> = {};

    questions.forEach(q => {
      if (answeredIds.has(q.id_question)) {
        newRevealed[q.id_question] = true;
        const correctAnswers = q.reponses.filter(r => r.est_correcte);
        if (q.type_question === 'checkbox') {
          newSelected[q.id_question] = correctAnswers.map(r => r.id_reponse);
        } else {
          newSelected[q.id_question] = correctAnswers[0]?.id_reponse;
        }
      }
    });

    revealedAnswers = newRevealed;
    selectedAnswers = newSelected;
  }

  onMount(() => {
    initAnswersFromProgression();
  });

  function isQuestionAnswered(questionId: number) {
    if (revealedAnswers[questionId]) return true;
    
    const selected = selectedAnswers[questionId];
    const question = questions.find(q => q.id_question === questionId);
    if (!question) return false;
    
    if (question.type_question === 'checkbox') {
      return Array.isArray(selected) && selected.length > 0;
    } else {
      return selected !== undefined;
    }
  }

  // ------------------------------------------------------------
  // Dérivées utiles
  // ------------------------------------------------------------
  const currentQuestionNumber = $derived(page * limit + 1);
  const maxQuestionNumber = $derived(
    Math.min((page + 1) * limit, stats?.nombre_questions_total ?? 0)
  );

  const answeredQuestions = $derived(
    questions.filter(q => isQuestionAnswered(q.id_question)).length
  );

  const completionRateOnPage = $derived(
    questions.length > 0 ? (answeredQuestions / questions.length) * 100 : 0
  );

  // ------------------------------------------------------------
  // Gestion des réponses et révélation
  // ------------------------------------------------------------
  function toggleRevealAnswer(questionId: number) {
    const newRevealedState = !revealedAnswers[questionId];
    revealedAnswers = { ...revealedAnswers, [questionId]: newRevealedState };

    if (newRevealedState) {
      const question = questions.find(q => q.id_question === questionId);
      if (question) {
        const correctAnswers = question.reponses.filter(r => r.est_correcte);
        if (question.type_question === 'checkbox') {
          selectedAnswers = {
            ...selectedAnswers,
            [questionId]: correctAnswers.map(r => r.id_reponse)
          };
        } else {
          selectedAnswers = {
            ...selectedAnswers,
            [questionId]: correctAnswers[0]?.id_reponse
          };
        }
      }
    }
  }

  function selectAnswer(questionId: number, reponseId: number) {
    const question = questions.find(q => q.id_question === questionId);
    if (!question) return;
    if (revealedAnswers[questionId]) return;

    if (question.type_question === 'checkbox') {
      const current = (selectedAnswers[questionId] as number[]) || [];
      if (current.includes(reponseId)) {
        selectedAnswers = {
          ...selectedAnswers,
          [questionId]: current.filter(id => id !== reponseId)
        };
      } else {
        selectedAnswers = {
          ...selectedAnswers,
          [questionId]: [...current, reponseId]
        };
      }
    } else {
      const current = selectedAnswers[questionId] as number | undefined;
      if (current === reponseId) {
        const { [questionId]: _, ...rest } = selectedAnswers;
        selectedAnswers = rest;
      } else {
        selectedAnswers = { ...selectedAnswers, [questionId]: reponseId };
      }
    }
  }

  function isAnswerSelected(questionId: number, reponseId: number) {
    const selected = selectedAnswers[questionId];
    const question = questions.find(q => q.id_question === questionId);
    if (!question) return false;
    if (question.type_question === 'checkbox') {
      return (selected as number[])?.includes(reponseId) ?? false;
    } else {
      return (selected as number) === reponseId;
    }
  }

  // ------------------------------------------------------------
  // Sauvegarde de la progression
  // ------------------------------------------------------------
  async function saveAnswers() {
    const answeredOnPage = questions
      .filter(q => {
        const alreadyAnswered =
          progression?.questions_repondues_ids?.includes(q.id_question) ?? false;
        if (alreadyAnswered) return false;

        const selected = selectedAnswers[q.id_question];
        if (revealedAnswers[q.id_question]) return true;
        if (selected === undefined) return false;
        if (Array.isArray(selected)) return selected.length > 0;
        return true;
      })
      .map(q => q.id_question);

    if (answeredOnPage.length === 0) return;

    isLoading = true;
    try {
      const data = await progressionStore.updateCourseProgress(coursId, answeredOnPage);
      progression = data.progression; // mise à jour réactive

      // Marquer comme révélées les questions sauvegardées
      for (const qId of answeredOnPage) {
        revealedAnswers = { ...revealedAnswers, [qId]: true };
      }
    } catch (error) {
      console.error('Erreur lors de la mise à jour de la progression:', error);
    } finally {
      isLoading = false;
    }
  }

  // ------------------------------------------------------------
  // Navigation et changement de limite
  // ------------------------------------------------------------
  async function navigateToPage(newPage: number) {
    if (newPage < 0 || newPage >= totalPages) return;
    await saveAnswers();
    page = newPage; // mise à jour réactive
    isLoading = true;
    try {
      const dt = await coursStore.fetchCoursWithQuestions(coursId, page, limit);
      questions = dt.questions; // mise à jour réactive
      stats = dt.stats;         // mise à jour réactive
      initAnswersFromProgression();
    } finally {
      isLoading = false;
    }
  }

  async function changeLimit(newLimit: number) {
    await saveAnswers();
    limit = newLimit; // mise à jour réactive
    const dt = await coursStore.fetchCoursWithQuestions(coursId, page, limit);
    questions = dt.questions;
    stats = dt.stats;
    initAnswersFromProgression();
  }

  function goBack() {
    window.history.length > 1 ? window.history.back() : goto('/cours');
  }
</script>

<svelte:head>
  <title>{cours?.titre || 'Cours'} - Contenu</title>
</svelte:head>

<div class="min-h-screen bg-gray-50">
  <!-- En-tête avec bouton retour -->
  <div class="bg-white shadow">
    <div class="container mx-auto px-4 py-4">
      <div class="flex items-center justify-between">        
        <div class="text-center">
          <h1 class="text-xl font-bold text-gray-900">{cours?.titre}</h1>
          <p class="text-sm text-gray-600">
            Questions {currentQuestionNumber}-{maxQuestionNumber} sur {stats?.nombre_questions_total}
          </p>
        </div>
        <div class="w-20"></div> <!-- Pour l'alignement -->
      </div>
    </div>
  </div>

  <!-- Barre de progression -->
  <div class="bg-white border-b shadow-sm">
    <div class="container mx-auto px-4 py-3">
      <div class="mb-2">
        <div class="flex justify-between text-sm text-gray-600 mb-1">
          <span>Progression globale</span>
          <span>
            {progression?.nb_questions_repondues ?? 0} / {progression?.total_questions ?? stats?.nombre_questions_total ?? 0}
            ({Math.round(progression?.pourcentage_completion ?? 0)}%)
          </span>
        </div>
        <div class="w-full bg-gray-200 rounded-full h-3">
          <div 
            class="bg-blue-600 h-3 rounded-full transition-all duration-300" 
            style="width: {progression?.pourcentage_completion ?? 0}%"
          ></div>
        </div>
      </div>
      
      <div class="mb-2">
        <div class="flex justify-between text-sm text-gray-600 mb-1">
          <span>Progression sur cette page</span>
          <span>{Math.round(completionRateOnPage)}%</span>
        </div>
        <div class="w-full bg-gray-200 rounded-full h-2">
          <div 
            class="bg-green-500 h-2 rounded-full transition-all duration-300" 
            style="width: {completionRateOnPage}%"
          ></div>
        </div>
      </div>
      
      {#if progression?.is_termine}
        <div class="mt-2 p-2 bg-green-50 border border-green-200 rounded-lg">
          <div class="flex items-center justify-center space-x-2">
            <svg class="w-5 h-5 text-green-600" fill="currentColor" viewBox="0 0 20 20">
              <path fill-rule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clip-rule="evenodd" />
            </svg>
            <span class="text-green-700 font-medium">Cours terminé !</span>
          </div>
        </div>
      {/if}
    </div>
  </div>

  <!-- Contenu principal -->
  <div class="container mx-auto px-4 py-8">
    <div class="grid grid-cols-1 lg:grid-cols-3 gap-8">
      <!-- Questions -->
      <div class="lg:col-span-2">
        <!-- Statistiques de la page -->
        <div class="bg-white rounded-xl shadow-sm border border-gray-100 p-6 mb-6">
          <div class="flex flex-col md:flex-row justify-between items-start md:items-center gap-6">
            
            <!-- Statistiques avec barre de progression -->
            <div class="flex-1 w-full">
              <div class="flex justify-between items-center mb-3">
                <div class="flex items-center gap-6">
                  <div class="text-center">
                    <div class="text-3xl font-bold text-blue-600">{answeredQuestions}</div>
                    <div class="text-xs text-gray-500 font-medium uppercase tracking-wider">Répondues</div>
                  </div>
                  <div class="h-8 w-px bg-gray-200"></div>
                  <div class="text-center">
                    <div class="text-3xl font-bold text-amber-500">{questions.length - answeredQuestions}</div>
                    <div class="text-xs text-gray-500 font-medium uppercase tracking-wider">Restantes</div>
                  </div>
                  <div class="h-8 w-px bg-gray-200"></div>
                  <div class="text-center">
                    <div class="text-3xl font-bold text-gray-800">{questions.length}</div>
                    <div class="text-xs text-gray-500 font-medium uppercase tracking-wider">Total</div>
                  </div>
                </div>
                
                <!-- Pourcentage -->
                <div class="hidden md:block text-right">
                  <div class="text-2xl font-bold text-gray-800">{Math.round((answeredQuestions / questions.length) * 100)}%</div>
                  <div class="text-xs text-gray-500 font-medium">Terminé</div>
                </div>
              </div>
              
              <!-- Barre de progression -->
              <div class="w-full bg-gray-100 rounded-full h-2.5 overflow-hidden">
                <div 
                  class="bg-gradient-to-r from-blue-500 to-blue-600 h-2.5 rounded-full transition-all duration-500 ease-out"
                  style="width: {(answeredQuestions / questions.length) * 100}%"
                ></div>
              </div>
            </div>
            
            <!-- Boutons alignés côte à côte à droite -->
            <div class="flex gap-4 mt-4 md:mt-0">
              <!-- Bouton Retour -->
              <!-- svelte-ignore event_directive_deprecated -->
              <button
                type="button"
                on:click={goBack}
                class="inline-flex items-center gap-2 px-8 py-3 border-2 border-indigo-600 text-indigo-600 font-semibold rounded-lg
                      hover:bg-indigo-50 hover:shadow-sm transition-all duration-200"
              >
                <svg
                  class="w-4 h-4"
                  fill="none"
                  stroke="currentColor"
                  viewBox="0 0 24 24"
                >
                  <path
                    stroke-linecap="round"
                    stroke-linejoin="round"
                    stroke-width="2"
                    d="M15 19l-7-7 7-7"
                  />
                </svg>
                <span>Retour</span>
              </button>

              <!-- Bouton Sauvegarder -->
              <!-- svelte-ignore event_directive_deprecated -->
              <button
                on:click={saveAnswers}
                disabled={isLoading || answeredQuestions === 0}
                class="px-6 py-3 bg-gradient-to-r from-blue-600 to-blue-700 text-white font-medium rounded-lg hover:shadow-md hover:scale-[1.02] disabled:opacity-50 disabled:cursor-not-allowed disabled:hover:scale-100 transition-all duration-200 flex items-center gap-2 whitespace-nowrap"
              >
                {#if isLoading}
                  <svg class="animate-spin h-4 w-4 text-white" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
                    <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
                    <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
                  </svg>
                  <span>Sauvegarde...</span>
                {:else}
                  <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M5 13l4 4L19 7"></path>
                  </svg>
                  <span>Sauvegarder</span>
                {/if}
              </button>
            </div>
          </div>
        </div>

        <!-- Liste des questions -->
        <div class="space-y-6">
          {#if questions.length === 0}
            <div class="bg-white rounded-lg shadow p-8 text-center">
              <div class="text-4xl mb-4">📚</div>
              <h3 class="text-xl font-medium text-gray-900 mb-2">Aucune question disponible</h3>
              <p class="text-gray-600">Ce cours ne contient pas encore de questions.</p>
            </div>
          {:else}
            {#each questions as question, index}
              <div 
                class="bg-white rounded-lg shadow p-6 transition-all"
                class:border-2={isQuestionAnswered(question.id_question)}
                class:border-green-300={isQuestionAnswered(question.id_question)}
              >
                <div class="flex justify-between items-start mb-4">
                  <div class="flex items-center space-x-3">
                    <span class="bg-blue-100 text-blue-800 font-bold px-3 py-1 rounded">
                      {index + 1 + (page * limit)}
                    </span>
                  </div>
                  
                  <div class="flex items-center space-x-3">
                    {#if question.temps_estime_secondes}
                      <span class="text-sm text-gray-500 flex items-center">
                        <svg class="w-4 h-4 mr-1" fill="currentColor" viewBox="0 0 20 20">
                          <path fill-rule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm1-12a1 1 0 10-2 0v4a1 1 0 00.293.707l2.828 2.829a1 1 0 101.415-1.415L11 9.586V6z" clip-rule="evenodd" />
                        </svg>
                        {Math.ceil(question.temps_estime_secondes / 60)} min
                      </span>
                    {/if}
                    
                    <!-- Bouton Voir/Masquer la réponse -->
                    <!-- svelte-ignore event_directive_deprecated -->
                    <button
                      on:click={() => toggleRevealAnswer(question.id_question)}
                      class="text-sm px-3 py-1 border border-gray-300 rounded-md hover:bg-gray-50 transition-colors flex items-center space-x-1"
                    >
                      {#if revealedAnswers[question.id_question]}
                        <svg class="w-4 h-4 text-gray-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13.875 18.825A10.05 10.05 0 0112 19c-4.478 0-8.268-2.943-9.543-7a9.97 9.97 0 011.563-3.029m5.858.908a3 3 0 114.243 4.243M9.878 9.878l4.242 4.242M9.878 9.878L6.59 6.59m7.532 7.532l3.29 3.29M3 3l3.59 3.59m0 0A9.953 9.953 0 0112 5c4.478 0 8.268 2.943 9.543 7a10.025 10.025 0 01-4.132 5.411m0 0L21 21" />
                        </svg>
                        <span>Masquer la réponse</span>
                      {:else}
                        <svg class="w-4 h-4 text-gray-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 12a3 3 0 11-6 0 3 3 0 016 0z" />
                          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M2.458 12C3.732 7.943 7.523 5 12 5c4.478 0 8.268 2.943 9.542 7-1.274 4.057-5.064 7-9.542 7-4.477 0-8.268-2.943-9.542-7z" />
                        </svg>
                        <span>Voir la réponse</span>
                      {/if}
                    </button>
                  </div>
                </div>
                
                <div class="prose max-w-none mb-6">
                  <p class="text-lg font-medium text-gray-900">{question.enonce}</p>
                </div>
                
                <!-- Réponses -->
                <div class="space-y-2">
                  {#each question.reponses as reponse, repIndex}
                    {@const isSelected = isAnswerSelected(question.id_question, reponse.id_reponse)}
                    {@const isCorrect = reponse.est_correcte}
                    {@const isRevealed = revealedAnswers[question.id_question]}
                    {@const isWrong = isSelected && !isCorrect && isRevealed}
                    
                    <!-- svelte-ignore event_directive_deprecated -->
                    <button
                      on:click={() => selectAnswer(question.id_question, reponse.id_reponse)}
                      disabled={isRevealed}
                      class={`w-full text-left p-3 border rounded-lg transition-all duration-200 flex items-start space-x-3 ${
                        // Cas 1: Réponse sélectionnée et non révélée
                        isSelected && !isRevealed
                          ? 'border-indigo-500 bg-indigo-50'
                        // Cas 2: Réponse révélée et correcte
                        : isRevealed && isCorrect
                          ? 'border-green-500 bg-green-50'
                        // Cas 3: Réponse révélée, sélectionnée mais incorrecte
                        : isWrong
                          ? 'border-red-500 bg-red-50'
                        // Cas 4: Réponse non sélectionnée, non révélée
                        : 'border-gray-200 hover:border-indigo-300 hover:bg-indigo-50'
                      } ${isRevealed ? 'cursor-default' : ''}`}
                    >
                      <div class={`flex-shrink-0 w-6 h-6 rounded-full border flex items-center justify-center ${
                        isSelected && !isRevealed
                          ? 'border-indigo-500 bg-indigo-500 text-white'
                          : isRevealed && isCorrect
                          ? 'border-green-500 bg-green-500 text-white'
                          : isWrong
                          ? 'border-red-500 bg-red-500 text-white'
                          : 'border-gray-300'
                      }`}>
                        {#if isRevealed}
                          {#if isCorrect}
                            <!-- Icône check pour réponse correcte -->
                            <svg class="w-4 h-4" fill="currentColor" viewBox="0 0 20 20">
                              <path fill-rule="evenodd" d="M16.707 5.293a1 1 0 010 1.414l-8 8a1 1 0 01-1.414 0l-4-4a1 1 0 011.414-1.414L8 12.586l7.293-7.293a1 1 0 011.414 0z" clip-rule="evenodd" />
                            </svg>
                          {:else if isSelected && !isCorrect}
                            <!-- Icône croix pour mauvaise réponse sélectionnée -->
                            <svg class="w-4 h-4" fill="currentColor" viewBox="0 0 20 20">
                              <path fill-rule="evenodd" d="M4.293 4.293a1 1 0 011.414 0L10 8.586l4.293-4.293a1 1 0 111.414 1.414L11.414 10l4.293 4.293a1 1 0 01-1.414 1.414L10 11.414l-4.293 4.293a1 1 0 01-1.414-1.414L8.586 10 4.293 5.707a1 1 0 010-1.414z" clip-rule="evenodd" />
                            </svg>
                          {:else}
                            <!-- Juste la lettre pour les réponses non sélectionnées -->
                            {String.fromCharCode(65 + repIndex)}
                          {/if}
                        {:else}
                          {String.fromCharCode(65 + repIndex)}
                        {/if}
                      </div>
                      <div class="flex-1">
                        <div class="font-medium text-gray-900">{reponse.texte_reponse}</div>
                        {#if isRevealed}
                          {#if isCorrect}
                            <p class="mt-1 text-sm text-green-600 font-medium">
                              ✓ Réponse correcte
                            </p>
                          {:else if isWrong}
                            <p class="mt-1 text-sm text-red-600 font-medium">
                              ✗ Mauvaise réponse
                            </p>
                          {/if}
                        {/if}
                      </div>
                    </button>
                  {/each}
                </div>
                
                {#if revealedAnswers[question.id_question] && question.explication}
                  <div class="mt-6 rounded-lg border border-yellow-200 bg-yellow-50 p-4 border-t-4 border-t-yellow-300">
                    <div class="flex items-center gap-2 mb-2">
                      <span class="text-yellow-600 text-lg">💡</span>
                      <h4 class="font-semibold text-gray-900">
                        Explication
                      </h4>
                    </div>

                    <p class="text-gray-700 leading-relaxed text-sm">
                      {question.explication}
                    </p>
                  </div>
                {/if}
              </div>
            {/each}
          {/if}
        </div>

        <!-- Pagination -->
        {#if totalPages > 1}
          <div class="mt-8 bg-white rounded-lg shadow p-6">
            <div class="flex flex-col sm:flex-row justify-between items-center space-y-4 sm:space-y-0">
              <div class="flex items-center space-x-2">
                <!-- svelte-ignore event_directive_deprecated -->
                <button
                  on:click={() => navigateToPage(--page)}
                  disabled={page <= 0 || isLoading}
                  class="px-4 py-2 border border-gray-300 rounded-md text-sm font-medium text-gray-700 hover:bg-gray-50 disabled:opacity-50 disabled:cursor-not-allowed transition-colors flex items-center"
                >
                  <svg class="w-4 h-4 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 19l-7-7 7-7" />
                  </svg>
                  Précédent
                </button>
                
                <div class="text-sm text-gray-700">
                  Page <span class="font-bold">{page + 1}</span> sur {totalPages}
                </div>
                
                <!-- svelte-ignore event_directive_deprecated -->
                <button
                  on:click={() => navigateToPage(++page)}
                  disabled={page >= totalPages - 1 || isLoading}
                  class="px-4 py-2 border border-gray-300 rounded-md text-sm font-medium text-gray-700 hover:bg-gray-50 disabled:opacity-50 disabled:cursor-not-allowed transition-colors flex items-center"
                >
                  Suivant
                  <svg class="w-4 h-4 ml-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 5l7 7-7 7" />
                  </svg>
                </button>
              </div>
              
              <div class="flex items-center space-x-2">
                <span class="text-sm text-gray-700">Questions par page:</span>
                <!-- svelte-ignore event_directive_deprecated -->
                <select
                  bind:value={limit}
                  on:change={() => changeLimit(limit)}
                  class="border border-gray-300 rounded-md px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
                >
                  <option value={5}>5</option>
                  <option value={10}>10</option>
                </select>
              </div>
            </div>
            
            <!-- Indicateurs de page rapide -->
            <div class="mt-4 flex flex-wrap justify-center gap-2">
              {#each { length: Math.min(totalPages, 7) } as _, i}
                {#if i < totalPages}
                  <!-- svelte-ignore event_directive_deprecated -->
                  <button
                    on:click={() => navigateToPage(i)}
                    class={`w-8 h-8 rounded-md text-sm font-medium ${
                      page === i
                        ? 'bg-blue-600 text-white'
                        : 'border border-gray-300 text-gray-700 hover:bg-gray-50'
                    }`}
                  >
                    {i + 1}
                  </button>
                {/if}
              {/each}
              
              {#if totalPages > 7}
                <span class="px-2 text-gray-500">...</span>
                <!-- svelte-ignore event_directive_deprecated -->
                <button
                  on:click={() => navigateToPage(totalPages - 1)}
                  class={`w-8 h-8 rounded-md text-sm font-medium ${
                    page === totalPages - 1
                      ? 'bg-blue-600 text-white'
                      : 'border border-gray-300 text-gray-700 hover:bg-gray-50'
                  }`}
                >
                  {totalPages}
                </button>
              {/if}
            </div>
          </div>
        {/if}
      </div>
      
      <!-- Sidebar -->
      <div class="lg:col-span-1">
        <div class="sticky top-8 space-y-6">
          <!-- Informations du cours -->
          <div class="bg-white rounded-lg shadow p-6">
            <h3 class="text-lg font-bold text-gray-900 mb-4">Informations du cours</h3>
            <div class="space-y-3">
              <div class="flex justify-between">
                <span class="text-gray-600">Matière:</span>
                <span class="font-medium">{cours?.matiere}</span>
              </div>
              <div class="flex justify-between">
                <span class="text-gray-600">Durée estimée:</span>
                <span class="font-medium">{cours?.duree_estimee_minutes || 0} min</span>
              </div>
              <div class="flex justify-between">
                <span class="text-gray-600">Questions totales:</span>
                <span class="font-medium">{stats?.nombre_questions_total || 0}</span>
              </div>
              <div class="flex justify-between">
                <span class="text-gray-600">Difficulté:</span>
                <span class="font-medium capitalize">{cours?.niveau_difficulte}</span>
              </div>
            </div>
          </div>
          
          <!-- Tags -->
          {#if cours?.tags && cours.tags.length > 0}
            <div class="bg-white rounded-lg shadow p-6">
              <h3 class="text-lg font-bold text-gray-900 mb-4">Tags</h3>
              <div class="flex flex-wrap gap-2">
                {#each cours.tags as tag}
                  <span class="px-3 py-1 bg-gray-100 text-gray-800 rounded-full text-sm">
                    {tag}
                  </span>
                {/each}
              </div>
            </div>
          {/if}
        </div>
      </div>
    </div>
  </div>
</div>

<style>
  .prose {
    line-height: 1.75;
  }
  .prose p {
    margin-bottom: 1rem;
  }
</style>