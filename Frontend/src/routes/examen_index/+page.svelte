<script lang="ts">
  import { authStore } from '$lib/stores/auth';
  import { concoursStore } from '$lib/stores/concours';
  import { examenStore } from '$lib/stores/examen';
  import { goto } from '$app/navigation';
  import type { ExamenRequest } from '$lib/types/examen';
  import type { ConcoursResponse, SessionConcoursResponse } from '$lib/types/concours';

  const {
    data = {
      concoursList: [],
      modesList: [],
      difficultesExamen: [],
      initialMode: '',
      initialDifficulte: ''
    }
  } = $props<{
    data?: {
      concoursList: ConcoursResponse[];
      modesList: Array<{ name: string; value: string }>;
      difficultesExamen: Array<{ name: string; value: string }>;
      initialMode: string;
      initialDifficulte: string;
    };
  }>();

  // Déclarer les variables réactives
  let chargement = $state(false);
  let erreur = $state<string | null>(null);
  
  // Données du formulaire
  // svelte-ignore state_referenced_locally
  let idConcours = $state(0);
  let sessionSelect = $state('');
  // svelte-ignore state_referenced_locally
  let mode = $state(data.initialMode || 'DEMO');
  // svelte-ignore state_referenced_locally
  let nombreQuestions = $state(10);
  // svelte-ignore state_referenced_locally
  let difficulte = $state(data.initialDifficulte);
  let respecter_duree_officielle = $state(false);
  let melanger_questions = $state(false);
  let melanger_reponses = $state(false);
    
  // Données disponibles
  let sessionsList = $state<SessionConcoursResponse[]>([]);

  // Calculer les valeurs dérivées
  const concoursList = $derived(data?.concoursList || []);
  const modesList = $derived(data?.modesList || []);
  const difficultesExamen = $derived(data?.difficultesExamen || []);
  const initialTypeConcours = $derived(data?.initialTypeConcours || null);
  const initialMode = $derived(data?.initialMode || 'DEMO');
  const initialDifficulte = $derived(data?.initialDifficulte || 'DEBUTANT');

  const MELANGE = $derived([
    { value: true, name: 'Oui' },
    { value: false, name: 'Non' }
  ]);
      
  // Effet réactif pour charger les sessions quand le type de concours change
  $effect(() => {
    if (idConcours && mode === 'SIMULATION') {
      console.log('Charging sessions for type:', idConcours);
      chargerSessions();
    } else {
      sessionsList = [];
    }
  });
  
  // Effet réactif pour gérer les changements de mode
  $effect(() => {
    console.log('Mode changed to:', mode);
    
    if (mode === 'SIMULATION') {
      // Pour le mode simulation, réinitialiser les champs qui ne sont pas pertinents
      difficulte = null;
    } else {  
      if (mode === 'DEMO') {
        nombreQuestions = 15;
      } else {
        nombreQuestions = 45;
      }    
      // Réinitialiser la difficulté si elle est 'aucun'
      if (difficulte === null) {
        difficulte = initialDifficulte;
      }
    }
  });
        
  // Charger les sessions pour le concours sélectionné
  async function chargerSessions() {
    if (!idConcours) {
      console.log('No idConcours selected, skipping session load');
      sessionsList = [];
      return;
    }
    
    try {
      console.log('Finding concours for type:', idConcours);
      // Trouver l'ID du concours sélectionné
      const concours = concoursList.find((c: ConcoursResponse) => c.id_concours === idConcours);
      if (concours) {
        console.log('Found concours, fetching sessions:', concours.id_concours);
        const sessions = await concoursStore.fetchSessionsByConcours(concours.id_concours);
        sessionsList = sessions || [];
        
        // Si on a une seule session, la sélectionner par défaut
        if (sessionsList.length === 1 && mode === 'SIMULATION') {
          sessionSelect = sessionsList[0].label_cycle || String(sessionsList[0].annee);
        }
      } else {
        console.log('No concours found for type:', idConcours);
        sessionsList = [];
        sessionSelect = '';
      }
    } catch (err) {
      console.error('Erreur lors du chargement des sessions:', err);
      sessionsList = [];
      sessionSelect = '';
    }
  }
    
  // Vérifier si le formulaire est valide
  const isFormValid = $derived(() => {
    if (!idConcours) return false;
    
    if (mode === 'SIMULATION') {
      return !!sessionSelect;
    } else {
      // if (!difficulte) return false;
      return true;
    }
  });
    
  // Générer l'examen
  async function genererExamen() {
    console.log('Generating exam with mode:', mode);
    
    // Vérifier l'authentification
    if (!authStore.isAuthenticated) {
      erreur = 'Vous devez être connecté pour créer un examen.';
      return;
    }
    
    // Validation
    if (!idConcours) {
      erreur = 'Veuillez sélectionner un type de concours.';
      return;
    }
    
    if (!isFormValid) {
      erreur = 'Veuillez remplir tous les champs requis.';
      return;
    }
    
    chargement = true;
    erreur = null;
    
    try {
      // Trouver l'ID de la session pour le mode SIMULATION
      const session = sessionsList.find(s => 
        (s.label_cycle) === sessionSelect
      );
                  
      // Préparer la requête avec cycle et difficulté
      const examenRequest: ExamenRequest = {
        id_concours: idConcours,
        nombre_questions: nombreQuestions,
        mode: mode,
        difficulte: !difficulte ? null : difficulte,

        id_session: session?.id_session ?? null,
        respecter_duree_officielle: respecter_duree_officielle,
        melanger_questions: melanger_questions,
        melanger_reponses: melanger_reponses
      };      
      examenStore.stockerExamenRequest(examenRequest);                 
      // Rediriger vers la page de passage d'examen
      goto('/examen/passer');
      
    } catch (err: any) {
      console.error('Error generating exam:', err);
      erreur = err.response?.data?.detail || err.message || 'Erreur lors de la génération de l\'examen. Veuillez réessayer.';
    } finally {
      chargement = false;
    }
  }
  
  // Réinitialiser le formulaire
  function reinitialiserFormulaire() {
    console.log('Resetting form');
    idConcours = initialTypeConcours || '';
    sessionSelect = '';
    nombreQuestions = mode === 'DEMO' ? 10 : 30;
    mode = initialMode;
    difficulte = initialDifficulte;
    respecter_duree_officielle = false;
    melanger_questions = false;
    melanger_reponses = false;
    erreur = null;
    
    if (idConcours && mode === 'SIMULATION') {
      chargerSessions();
    }
  }

</script>

<svelte:head>
  <title>Créer un examen | Concours Prépa</title>
  <meta name="description" content="Créez un examen personnalisé pour vous entraîner à vos concours." />
</svelte:head>

<!-- En-tête avec gradient bleu -->
<div class="relative">
  <div class="absolute inset-0 bg-gradient-to-r from-orange-500 to-purple-600 opacity-95"></div>
  <div class="relative z-10 pt-12 pb-16 px-4 sm:px-6 lg:px-8">
    <div class="max-w-7xl mx-auto">
      <div class="flex flex-col sm:flex-row justify-between items-center">
        <div class="text-center sm:text-left">
          <h1 class="text-4xl md:text-5xl font-bold text-white mb-4">Effectuez nos examens</h1>
          <p class="text-xl text-blue-100 max-w-3xl">
            Personnalisez votre examen en sélectionnant les options ci-dessous
          </p>
        </div>
        <div class="mt-4 sm:mt-0">
          <!-- svelte-ignore event_directive_deprecated -->
          <button
            on:click={() => goto('/examen/historique')}
            class="inline-flex items-center px-6 py-3 bg-white/20 backdrop-blur-sm border border-white/40 rounded-xl text-white font-medium hover:bg-white/30 transition-all"
          >
            <svg class="w-5 h-5 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z" />
            </svg>
            Historique
          </button>
        </div>
      </div>
    </div>
  </div>
</div>

<div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 -mt-8 relative z-20">
  <!-- Erreur -->
  {#if erreur}
    <div class="mb-6 p-4 bg-red-50 border-l-4 border-red-500 rounded-lg shadow-sm">
      <div class="flex items-start">
        <svg class="w-5 h-5 text-red-500 mr-3 mt-0.5 flex-shrink-0" fill="currentColor" viewBox="0 0 20 20">
          <path fill-rule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zM8.707 7.293a1 1 0 00-1.414 1.414L8.586 10l-1.293 1.293a1 1 0 101.414 1.414L10 11.414l1.293 1.293a1 1 0 001.414-1.414L11.414 10l1.293-1.293a1 1 0 00-1.414-1.414L10 8.586 8.707 7.293z" clip-rule="evenodd" />
        </svg>
        <div class="flex-1">
          <p class="text-red-800 font-medium mb-1">Erreur</p>
          <p class="text-red-600 text-sm">{erreur}</p>
        </div>
      </div>
    </div>
  {/if}

  <!-- Carte de formulaire -->
  <div class="bg-white rounded-2xl shadow-xl p-6 mb-8 border border-gray-100">
    <div class="flex flex-col md:flex-row gap-4 items-start md:items-center justify-between mb-6">
      <div>
        <h2 class="text-lg font-semibold text-gray-900 mb-1">Configuration de l'examen</h2>
        <p class="text-sm text-gray-500">Personnalisez tous les paramètres de votre examen</p>
      </div>
    </div>

    <!-- svelte-ignore event_directive_deprecated -->
    <form on:submit|preventDefault={genererExamen}>
      <div class="grid grid-cols-1 md:grid-cols-2 gap-6 mb-8">
        
        <!-- Mode d'examen -->
        <div>
          <label for="mode" class="block text-sm font-medium text-gray-700 mb-2">
            Mode d'examen
          </label>
          <div class="relative">
            <svg class="absolute left-3 top-1/2 transform -translate-y-1/2 w-5 h-5 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13 10V3L4 14h7v7l9-11h-7z" />
            </svg>
            <select 
              id="mode"
              bind:value={mode}
              class="w-full pl-10 pr-4 py-3 border border-gray-200 rounded-xl focus:ring-2 focus:ring-blue-500 focus:border-transparent transition-all bg-white appearance-none"
              disabled={chargement}
            >
              {#each modesList as modeOption}
                <option value={modeOption.value}>
                  {modeOption.name || modeOption.value}
                </option>
              {/each}
            </select>
          </div>
          <p class="mt-2 text-sm text-gray-500">
            {#if mode === 'DEMO'}
              Mode sans limite de temps, idéal pour l'apprentissage
            {:else if mode === 'EXAMEN'}
              Mode avec chronomètre, conditions réelles d'examen
            {:else if mode === 'SIMULATION'}
              Reproduction exacte d'une session de concours passée
            {/if}
          </p>
        </div>

        <!-- Type de concours -->
        <div>
          <label for="idConcours" class="block text-sm font-medium text-gray-700 mb-2">
            Type de concours *
          </label>
          <div class="relative">
            <svg class="absolute left-3 top-1/2 transform -translate-y-1/2 w-5 h-5 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
            </svg>
            <select 
              id="idConcours"
              bind:value={idConcours}
              class="w-full pl-10 pr-4 py-3 border border-gray-200 rounded-xl focus:ring-2 focus:ring-blue-500 focus:border-transparent transition-all bg-white appearance-none"
              required
              disabled={chargement}
            >
              {#if concoursList?.length === 0}
                <option value="">Chargement...</option>
              {:else}
                <option value="">Sélectionnez un concours</option>
                {#each concoursList as concours}
                  <option value={concours.id_concours}>
                    {concours.type_concours}
                  </option>
                {/each}
              {/if}
            </select>
          </div>
          <p class="mt-2 text-sm text-gray-500">
            Sélectionnez le concours pour lequel vous souhaitez vous entraîner
          </p>
        </div>
        
        <!-- Session (SEULEMENT si mode est SIMULATION) -->
        {#if mode === 'SIMULATION'}
          <div>
            <label for="sessionSelect" class="block text-sm font-medium text-gray-700 mb-2">
              Session *
            </label>
            <div class="relative">
              <svg class="absolute left-3 top-1/2 transform -translate-y-1/2 w-5 h-5 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M8 7V3m8 4V3m-9 8h10M5 21h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v12a2 2 0 002 2z" />
              </svg>
              <select 
                id="sessionSelect"
                bind:value={sessionSelect}
                class="w-full pl-10 pr-4 py-3 border border-gray-200 rounded-xl focus:ring-2 focus:ring-blue-500 focus:border-transparent transition-all bg-white appearance-none"
                required={mode === 'SIMULATION'}
                disabled={chargement || sessionsList?.length === 0}
              >
                {#if sessionsList?.length === 0}
                  <option value="">Aucune session disponible</option>
                {:else}
                  <option value="">Sélectionnez une session</option>
                  {#each sessionsList as session}
                    <option value={session.label_cycle || String(session.annee)}>
                      {session.label_cycle || 'Session'} - {session.annee}
                    </option>
                  {/each}
                {/if}
              </select>
            </div>
            <p class="mt-2 text-sm text-gray-500">
              Sélectionnez une session spécifique pour la simulation
            </p>
          </div>
        {/if}
        
        <!-- Cycle (SEULEMENT si mode n'est PAS SIMULATION) -->
        {#if mode !== 'SIMULATION'}
          <!-- Remplacer la section du nombre de questions (lignes 239-262) -->
          <div class="md:col-span-2">
            <label for="nombreQuestions" class="block text-sm font-medium text-gray-700 mb-4">
              Nombre de questions : <span class="ml-2 text-lg font-semibold text-blue-600">{nombreQuestions}</span>
            </label>
            <div class="relative pt-2">
              <input 
                type="range" 
                id="nombreQuestions"
                bind:value={nombreQuestions}
                min={mode === 'DEMO' ? 5 : 30} 
                max={mode === 'DEMO' ? 20 : 60}
                step="5"
                class="w-full h-2 bg-gradient-to-r from-blue-200 to-blue-400 rounded-lg appearance-none cursor-pointer [&::-webkit-slider-thumb]:appearance-none [&::-webkit-slider-thumb]:h-6 [&::-webkit-slider-thumb]:w-6 [&::-webkit-slider-thumb]:rounded-full [&::-webkit-slider-thumb]:bg-blue-600 [&::-webkit-slider-thumb]:border-4 [&::-webkit-slider-thumb]:border-white [&::-webkit-slider-thumb]:shadow-lg"
                disabled={chargement}
              />
              <div class="flex justify-between text-xs text-gray-500 mt-2">
                {#if mode === 'DEMO'}
                  <span>5</span>
                  <span>10</span>
                  <span>15</span>
                  <span>20</span>
                {:else}
                  <span>30</span>
                  <span>40</span>
                  <span>50</span>
                  <span>60</span>
                {/if}
              </div>
            </div>
            <p class="mt-2 text-sm text-gray-500">
              Choisissez le nombre de questions
              {#if mode === 'DEMO'}
                (Mode démo: 5-20 questions)
              {:else}
                (Mode examen: 20-60 questions)
              {/if}
            </p>
          </div>
        {/if}
        
        <!-- Options de simulation (SEULEMENT si mode est SIMULATION) -->
        {#if mode === 'SIMULATION'}
          <div class="space-y-2">
            <!-- svelte-ignore a11y_label_has_associated_control -->
            <label class="block text-sm font-medium text-gray-700">
              Mélanger les questions de l'examen
            </label>
            <select
              bind:value={melanger_questions}
              class="w-full rounded-lg border border-gray-300 bg-white px-3 py-2 text-sm
                    focus:border-indigo-500 focus:ring-2 focus:ring-indigo-200
                    transition"
            >
              {#each MELANGE as option}
                <option value={option.value}>
                  {option.name}
                </option>
              {/each}
            </select>
            <p class="text-xs text-gray-500">
              Si activé, l'ordre des questions sera différent à chaque tentative.
            </p>
          </div>

          <div class="space-y-2">
            <!-- svelte-ignore a11y_label_has_associated_control -->
            <label class="block text-sm font-medium text-gray-700">
              Mélanger les réponses des questions de l'examen
            </label>
            <select
              bind:value={melanger_reponses}
              class="w-full rounded-lg border border-gray-300 bg-white px-3 py-2 text-sm
                focus:border-indigo-500 focus:ring-2 focus:ring-indigo-200 transition"
            >
              {#each MELANGE as option}
                <option value={option.value}>
                  {option.name}
                </option>
              {/each}
            </select>
            <p class="text-xs text-gray-500">
              Si activé, l'ordre des réponses à chaque question sera différent à chaque tentative.
            </p>
          </div>

          <div class="space-y-2">
            <!-- svelte-ignore a11y_label_has_associated_control -->
            <label class="block text-sm font-medium text-gray-700">
              Respecter la durée officielle de l'examen
            </label>
            <select
              bind:value={respecter_duree_officielle}
              class="w-full rounded-lg border border-gray-300 bg-white px-3 py-2 text-sm
                    focus:border-indigo-500 focus:ring-2 focus:ring-indigo-200
                    transition"
            >
              {#each MELANGE as option}
                <option value={option.value}>
                  {option.name}
                </option>
              {/each}
            </select>
            <p class="text-xs text-gray-500">
              Si activé, le chronomètre sera limité à la durée officielle de la session.
            </p>
          </div>
        {/if}
        
        <!-- Difficulté (SEULEMENT si mode n'est PAS SIMULATION et aucun cycle n'est sélectionné) -->
        {#if mode !== 'SIMULATION'}
          <div>
            <label for="difficulte" class="block text-sm font-medium text-gray-700 mb-2">
              Niveau de difficulté *
            </label>
            <div class="relative">
              <svg class="absolute left-3 top-1/2 transform -translate-y-1/2 w-5 h-5 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M18.364 18.364A9 9 0 005.636 5.636m12.728 12.728A9 9 0 015.636 5.636m12.728 12.728L5.636 5.636" />
              </svg>
              <select 
                id="difficulte"
                bind:value={difficulte}
                class="w-full pl-10 pr-4 py-3 border border-gray-200 rounded-xl focus:ring-2 focus:ring-blue-500 focus:border-transparent transition-all bg-white appearance-none"
                disabled={chargement}
              >
                {#each difficultesExamen as diffOption}
                  <option value={diffOption.value}>
                    {diffOption.name || diffOption.value}
                  </option>
                {/each}
              </select>
            </div>
            <p class="mt-2 text-sm text-gray-500">
              Sélectionnez le niveau de difficulté de l'examen.
            </p>
          </div>
        {/if}
      </div>
      
      <!-- Boutons d'action -->
      <div class="flex justify-end gap-4 pt-8 border-t border-gray-200">
        <!-- svelte-ignore event_directive_deprecated -->
        <button
          type="button"
          on:click={reinitialiserFormulaire}
          class="px-6 py-3.5 border border-gray-300 text-gray-700 font-medium rounded-xl hover:bg-gray-50 transition-all disabled:opacity-50 disabled:cursor-not-allowed"
          disabled={chargement}
        >
          Réinitialiser
        </button>
        
        <button
          type="submit"
          class="px-6 py-3.5 bg-gradient-to-r from-blue-600 to-blue-700 hover:from-blue-700 hover:to-blue-800 text-white font-medium rounded-xl transition-all shadow-lg hover:shadow-xl disabled:opacity-50 disabled:cursor-not-allowed"
          disabled={chargement || !isFormValid}
        >
          {#if chargement}
            <div class="flex items-center gap-2">
              <div class="w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin"></div>
              <span>Génération...</span>
            </div>
          {:else}
            <div class="flex items-center gap-2">
              <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2" />
              </svg>
              <span>Commencer</span>
            </div>
          {/if}
        </button>
      </div>
    </form>
  </div>
  
  <!-- Informations supplémentaires -->
  <div class="mt-12">
    <h2 class="text-2xl font-bold text-gray-900 mb-6">Types d'examens disponibles</h2>
    <div class="grid grid-cols-1 md:grid-cols-3 gap-6">
      {#if modesList.some((mode: any) => mode.name.toLowerCase().includes('demo'))}
        <div class="bg-gradient-to-br from-blue-50 to-white p-6 rounded-2xl border border-blue-100">
          <div class="flex items-center mb-4">
            <div class="w-12 h-12 bg-gradient-to-r from-blue-100 to-blue-200 rounded-xl flex items-center justify-center mr-4">
              <svg class="w-6 h-6 text-blue-600" fill="currentColor" viewBox="0 0 20 20">
                <path d="M10 12a2 2 0 100-4 2 2 0 000 4z"/>
                <path fill-rule="evenodd" d="M.458 10C1.732 5.943 5.522 3 10 3s8.268 2.943 9.542 7c-1.274 4.057-5.064 7-9.542 7S1.732 14.057.458 10zM14 10a4 4 0 11-8 0 4 4 0 018 0z" clip-rule="evenodd"/>
              </svg>
            </div>
            <h3 class="text-lg font-semibold text-gray-900">Mode Démo</h3>
          </div>
          <p class="text-gray-600 mb-4">
            Répondez à votre rythme avec des corrections immédiates. Idéal pour apprendre et progresser sans pression.
          </p>
          <ul class="text-sm text-gray-500 space-y-1">
            <li class="flex items-center">
              <svg class="w-4 h-4 text-blue-500 mr-2" fill="currentColor" viewBox="0 0 20 20">
                <path fill-rule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clip-rule="evenodd"/>
              </svg>
              Pas de limite de temps
            </li>
            <li class="flex items-center">
              <svg class="w-4 h-4 text-blue-500 mr-2" fill="currentColor" viewBox="0 0 20 20">
                <path fill-rule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clip-rule="evenodd"/>
              </svg>
              Corrections immédiates
            </li>
            <li class="flex items-center">
              <svg class="w-4 h-4 text-blue-500 mr-2" fill="currentColor" viewBox="0 0 20 20">
                <path fill-rule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clip-rule="evenodd"/>
              </svg>
              20 questions maximum
            </li>
          </ul>
        </div>
      {/if}
            
      {#if modesList.some((mode: any) => mode.name.toLowerCase().includes('examen'))}
        <div class="bg-gradient-to-br from-green-50 to-white p-6 rounded-2xl border border-green-100">
          <div class="flex items-center mb-4">
            <div class="w-12 h-12 bg-gradient-to-r from-green-100 to-green-200 rounded-xl flex items-center justify-center mr-4">
              <svg class="w-6 h-6 text-green-600" fill="currentColor" viewBox="0 0 20 20">
                <path fill-rule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm1-12a1 1 0 10-2 0v4a1 1 0 00.293.707l2.828 2.829a1 1 0 101.415-1.415L11 9.586V6z" clip-rule="evenodd"/>
              </svg>
            </div>
            <h3 class="text-lg font-semibold text-gray-900">Mode Examen</h3>
          </div>
          <p class="text-gray-600 mb-4">
            Conditions réelles d'examen avec chronomètre. Parfait pour vous tester dans des conditions similaires au concours.
          </p>
          <ul class="text-sm text-gray-500 space-y-1">
            <li class="flex items-center">
              <svg class="w-4 h-4 text-green-500 mr-2" fill="currentColor" viewBox="0 0 20 20">
                <path fill-rule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clip-rule="evenodd"/>
              </svg>
              Chronomètre activé
            </li>
            <li class="flex items-center">
              <svg class="w-4 h-4 text-green-500 mr-2" fill="currentColor" viewBox="0 0 20 20">
                <path fill-rule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clip-rule="evenodd"/>
              </svg>
              Conditions réelles
            </li>
            <li class="flex items-center">
              <svg class="w-4 h-4 text-green-500 mr-2" fill="currentColor" viewBox="0 0 20 20">
                <path fill-rule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clip-rule="evenodd"/>
              </svg>
              Jusqu'à 60 questions
            </li>
          </ul>
        </div>
      {/if}
      
      {#if modesList.some((mode: any) => mode.name.toLowerCase().includes('simulation'))}
        <div class="bg-gradient-to-br from-purple-50 to-white p-6 rounded-2xl border border-purple-100">
          <div class="flex items-center mb-4">
            <div class="w-12 h-12 bg-gradient-to-r from-purple-100 to-purple-200 rounded-xl flex items-center justify-center mr-4">
              <svg class="w-6 h-6 text-purple-600" fill="currentColor" viewBox="0 0 20 20">
                <path fill-rule="evenodd" d="M12.395 2.553a1 1 0 00-1.45-.385c-.345.23-.614.558-.822.88-.214.33-.403.713-.57 1.116-.334.804-.614 1.768-.84 2.734a31.365 31.365 0 00-.613 3.58 2.64 2.64 0 01-.945-1.067c-.328-.68-.398-1.534-.398-2.654A1 1 0 005.05 6.05 6.981 6.981 0 003 11a7 7 0 1011.95-4.95c-.592-.591-.98-.985-1.348-1.467-.363-.476-.724-1.063-1.207-2.03zM12.12 15.12A3 3 0 017 13s.879.5 2.5.5c0-1 .5-4 1.25-4.5.5 1 .786 1.293 1.371 1.879A2.99 2.99 0 0113 13a2.99 2.99 0 01-.879 2.121z" clip-rule="evenodd"/>
              </svg>
            </div>
            <h3 class="text-lg font-semibold text-gray-900">Mode SIMULATION</h3>
          </div>
          <p class="text-gray-600 mb-4">
            Reproduction exacte d'une session de concours passée.
          </p>
          <ul class="text-sm text-gray-500 space-y-1">
            <li class="flex items-center">
              <svg class="w-4 h-4 text-purple-500 mr-2" fill="currentColor" viewBox="0 0 20 20">
                <path fill-rule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clip-rule="evenodd"/>
              </svg>
              Sessions réelles passées
            </li>
            <li class="flex items-center">
              <svg class="w-4 h-4 text-purple-500 mr-2" fill="currentColor" viewBox="0 0 20 20">
                <path fill-rule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clip-rule="evenodd"/>
              </svg>
              Options de personnalisation
            </li>
            <li class="flex items-center">
              <svg class="w-4 h-4 text-purple-500 mr-2" fill="currentColor" viewBox="0 0 20 20">
                <path fill-rule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clip-rule="evenodd"/>
              </svg>
              Configuration de la session
            </li>
          </ul>
        </div>
      {/if}
    </div>
  </div>
</div>

<style>
  /* Styles pour le range input */
  input[type="range"] {
    -webkit-appearance: none;
    appearance: none;
    height: 8px;
    border-radius: 4px;
    outline: none;
  }
  
  input[type="range"]::-webkit-slider-thumb {
    -webkit-appearance: none;
    appearance: none;
    width: 24px;
    height: 24px;
    border-radius: 50%;
    background: #2563eb;
    border: 4px solid #ffffff;
    box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
    cursor: pointer;
    transition: all 0.2s ease;
  }
  
  input[type="range"]::-webkit-slider-thumb:hover {
    transform: scale(1.1);
  }
  
  input[type="range"]::-moz-range-thumb {
    width: 24px;
    height: 24px;
    border-radius: 50%;
    background: #2563eb;
    border: 4px solid #ffffff;
    box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
    cursor: pointer;
    transition: all 0.2s ease;
  }
  
  input[type="range"]::-moz-range-thumb:hover {
    transform: scale(1.1);
  }
  
  /* Styles pour les selects */
  select {
    background-image: url("data:image/svg+xml,%3csvg xmlns='http://www.w3.org/2000/svg' fill='none' viewBox='0 0 20 20'%3e%3cpath stroke='%236b7280' stroke-linecap='round' stroke-linejoin='round' stroke-width='1.5' d='M6 8l4 4 4-4'/%3e%3c/svg%3e");
    background-position: right 0.75rem center;
    background-repeat: no-repeat;
    background-size: 1.5em 1.5em;
    padding-right: 2.5rem;
    -webkit-print-color-adjust: exact;
    print-color-adjust: exact;
  }
  
  /* Transition globale */
  * {
    transition: background-color 0.2s ease, border-color 0.2s ease;
  }
</style>