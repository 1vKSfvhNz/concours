<!-- src/routes/tests/+page.svelte -->
<script lang="ts">
  import { goto } from '$app/navigation';
  import type { ExamenResponse } from '$lib/types/examen';
  import { ExamenPublicAPI } from '$lib/stores/examen_public';
  import type { ConcoursDemoResponse, DemoStats } from '$lib/stores/examen_public';
  
  // Données de la page
  export let data: {
    concoursDemo: ConcoursDemoResponse;
    stats: DemoStats | null;
    error?: string;
  };
  
  // État local
  let selectedConcours: string = '';
  let nombreQuestions: number = 10;
  let isLoading: boolean = false;
  let errorMessage: string = '';
  
  // Fonction pour démarrer un test
  async function startTest() {
    if (!selectedConcours) {
      errorMessage = 'Veuillez sélectionner un concours';
      return;
    }
    isLoading = true;
    errorMessage = '';
    
    try {
      // Trouver le concours sélectionné
      const concours = data.concoursDemo.concours.find(c => c.type_concours === selectedConcours);
      
      if (!concours) {
        errorMessage = 'Concours non trouvé';
        return;
      }
      
      // Limiter le nombre de questions au maximum disponible
      const questionsCount = Math.min(nombreQuestions, data.concoursDemo.limitations.max_questions);
      
      const examen = await ExamenPublicAPI.genererExamenDemo({
        type_concours: selectedConcours,
        nombre_questions: questionsCount
      });
      
      // Sauvegarder l'examen dans le localStorage
      ExamenPublicAPI.sauvegarderExamenLocal(examen);
      
      // Rediriger vers la page du test
      goto(`/tests/${examen.examen_uuid}`);
    } catch (err) {
      errorMessage = err instanceof Error ? err.message : 'Une erreur est survenue';
    } finally {
      isLoading = false;
    }
  }  
</script>

<svelte:head>
  <title>Tests QCM Gratuits - Entraînez-vous sans inscription</title>
  <meta name="description" content="Pratiquez avec des tests QCM gratuits pour vos concours. Pas besoin de compte, testez immédiatement !" />
</svelte:head>

<div class="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-50 py-12 px-4">
  <div class="max-w-7xl mx-auto">
    <!-- En-tête -->
    <div class="text-center mb-12">
      <h1 class="text-4xl font-bold text-gray-900 mb-4">
        Tests QCM Gratuits
      </h1>
      <p class="text-lg text-gray-600 max-w-3xl mx-auto">
        Entraînez-vous avec nos tests de démonstration. Aucune inscription requise !
        Testez vos connaissances immédiatement.
      </p>
      <div class="mt-6 inline-flex items-center space-x-2 bg-yellow-50 border border-yellow-200 rounded-full px-4 py-2">
        <svg class="w-5 h-5 text-yellow-600" fill="currentColor" viewBox="0 0 20 20">
          <path fill-rule="evenodd" d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zm-7-4a1 1 0 11-2 0 1 1 0 012 0zM9 9a1 1 0 000 2v3a1 1 0 001 1h1a1 1 0 100-2v-3a1 1 0 00-1-1H9z" clip-rule="evenodd" />
        </svg>
        <span class="text-sm text-yellow-800 font-medium">
          Les résultats ne sont pas sauvegardés - Mode démonstration
        </span>
      </div>
    </div>

    <!-- Statistiques -->
    {#if data.stats}
      <div class="bg-white rounded-xl shadow-lg p-6 mb-8">
        <h2 class="text-2xl font-bold text-gray-800 mb-6">
          <span class="inline-flex items-center">
            <svg class="w-6 h-6 mr-2 text-blue-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" />
            </svg>
            Statistiques de la plateforme
          </span>
        </h2>
        <div class="grid grid-cols-1 md:grid-cols-4 gap-6">
          <div class="bg-blue-50 rounded-lg p-4 text-center">
            <div class="text-3xl font-bold text-blue-700">{data.stats.statistiques.total_concours_disponibles}</div>
            <div class="text-sm text-blue-600 font-medium mt-1">Concours disponibles</div>
          </div>
          <div class="bg-green-50 rounded-lg p-4 text-center">
            <div class="text-3xl font-bold text-green-700">{data.stats.statistiques.total_questions_publiques}</div>
            <div class="text-sm text-green-600 font-medium mt-1">Questions gratuites</div>
          </div>
          <div class="bg-purple-50 rounded-lg p-4 text-center">
            <div class="text-3xl font-bold text-purple-700">{data.stats.statistiques.moyenne_questions_par_concours.toFixed(1)}</div>
            <div class="text-sm text-purple-600 font-medium mt-1">Questions par concours</div>
          </div>
          <div class="bg-amber-50 rounded-lg p-4 text-center">
            <div class="text-3xl font-bold text-amber-700">{data.stats.limitations.max_questions_par_examen}</div>
            <div class="text-sm text-amber-600 font-medium mt-1">Max par test</div>
          </div>
        </div>
      </div>
    {/if}

    <!-- Formulaire de sélection -->
    <div class="bg-white rounded-xl shadow-lg p-8 mb-8">
      <h2 class="text-2xl font-bold text-gray-800 mb-6">
        <span class="inline-flex items-center">
          <svg class="w-6 h-6 mr-2 text-indigo-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 6.253v13m0-13C10.832 5.477 9.246 5 7.5 5S4.168 5.477 3 6.253v13C4.168 18.477 5.754 18 7.5 18s3.332.477 4.5 1.253m0-13C13.168 5.477 14.754 5 16.5 5c1.747 0 3.332.477 4.5 1.253v13C19.832 18.477 18.247 18 16.5 18c-1.746 0-3.332.477-4.5 1.253" />
          </svg>
          Commencer un test
        </span>
      </h2>
      
      {#if errorMessage}
        <div class="mb-6 p-4 bg-red-50 border border-red-200 rounded-lg">
          <div class="flex items-center">
            <svg class="w-5 h-5 text-red-500 mr-2" fill="currentColor" viewBox="0 0 20 20">
              <path fill-rule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zM8.707 7.293a1 1 0 00-1.414 1.414L8.586 10l-1.293 1.293a1 1 0 101.414 1.414L10 11.414l1.293 1.293a1 1 0 001.414-1.414L11.414 10l1.293-1.293a1 1 0 00-1.414-1.414L10 8.586 8.707 7.293z" clip-rule="evenodd" />
            </svg>
            <span class="text-red-700 font-medium">{errorMessage}</span>
          </div>
        </div>
      {/if}

      <div class="space-y-6">
        <!-- Sélection du concours -->
        <div>
          <label for="concours" class="block text-sm font-medium text-gray-700 mb-2">
            Sélectionnez un concours *
          </label>
          <select
            id="concours"
            bind:value={selectedConcours}
            class="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500 transition"
            disabled={isLoading}
          >
            <option value="">Choisissez un concours</option>
            {#each data.concoursDemo.concours as concours}
              <option value={concours.type_concours}>
                {concours.type_concours} ({concours.questions_gratuites} questions gratuites)
              </option>
            {/each}
          </select>
          <p class="text-xs text-gray-500 mt-2">
            {data.concoursDemo.total} concours disponibles • {data.concoursDemo.limitations.max_questions} questions maximum par test
          </p>
        </div>

        <!-- Nombre de questions -->
        <div>
          <label for="questions" class="block text-sm font-medium text-gray-700 mb-2">
            Nombre de questions
          </label>
          <div class="flex items-center space-x-4">
            <input
              type="range"
              id="questions"
              min="5"
              max={data.concoursDemo.limitations.max_questions}
              bind:value={nombreQuestions}
              disabled={isLoading}
              class="flex-1"
            />
            <span class="text-lg font-semibold text-gray-800 min-w-[3rem]">{nombreQuestions}</span>
          </div>
          <p class="text-sm text-gray-500 mt-2">
            Maximum : {data.concoursDemo.limitations.max_questions} questions (limitation du mode démo)
          </p>
        </div>

        <!-- Bouton de démarrage -->
        <div class="pt-4">
          <button
            on:click={startTest}
            disabled={isLoading || !selectedConcours}
            class="w-full bg-gradient-to-r from-indigo-600 to-blue-600 text-white font-semibold py-4 px-6 rounded-lg hover:from-indigo-700 hover:to-blue-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-indigo-500 disabled:opacity-50 disabled:cursor-not-allowed transition flex items-center justify-center"
          >
            {#if isLoading}
              <svg class="animate-spin -ml-1 mr-3 h-5 w-5 text-white" fill="none" viewBox="0 0 24 24">
                <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
                <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
              </svg>
              Génération du test...
            {:else}
              <svg class="w-5 h-5 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M14.752 11.168l-3.197-2.132A1 1 0 0010 9.87v4.263a1 1 0 001.555.832l3.197-2.132a1 1 0 000-1.664z" />
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
              </svg>
              Démarrer le test maintenant
            {/if}
          </button>
          <div class="text-center mt-4">
            <a href="/" 
              class="inline-flex items-center justify-center px-8 py-3 border-2 border-indigo-600 text-indigo-600 font-semibold rounded-lg hover:bg-indigo-50 transition"
            >
              <svg class="w-5 h-5 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M3 12l2-2m0 0l7-7 7 7M5 10v10a1 1 0 001 1h3m10-11l2 2m-2-2v10a1 1 0 01-1 1h-3m-6 0a1 1 0 001-1v-4a1 1 0 011-1h2a1 1 0 011 1v4a1 1 0 001 1m-6 0h6" />
              </svg>
              Retour à l'Accueil
            </a>
          </div>
        </div>
      </div>
    </div>

    <!-- Informations -->
    <div class="grid grid-cols-1 md:grid-cols-3 gap-6">
      <div class="bg-gradient-to-br from-indigo-50 to-blue-50 rounded-xl p-6 border border-indigo-100">
        <div class="flex items-start">
          <div class="flex-shrink-0">
            <svg class="w-8 h-8 text-indigo-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 15v2m-6 4h12a2 2 0 002-2v-6a2 2 0 00-2-2H6a2 2 0 00-2 2v6a2 2 0 002 2zm10-10V7a4 4 0 00-8 0v4h8z" />
            </svg>
          </div>
          <div class="ml-4">
            <h3 class="text-lg font-semibold text-gray-800">Aucun compte requis</h3>
            <p class="mt-2 text-gray-600">
              Testez immédiatement sans créer de compte ni vous connecter.
            </p>
          </div>
        </div>
      </div>
      
      <div class="bg-gradient-to-br from-green-50 to-emerald-50 rounded-xl p-6 border border-green-100">
        <div class="flex items-start">
          <div class="flex-shrink-0">
            <svg class="w-8 h-8 text-green-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
            </svg>
          </div>
          <div class="ml-4">
            <h3 class="text-lg font-semibold text-gray-800">Correction immédiate</h3>
            <p class="mt-2 text-gray-600">
              Obtenez vos résultats et des explications détaillées instantanément.
            </p>
          </div>
        </div>
      </div>
      
      <div class="bg-gradient-to-br from-purple-50 to-pink-50 rounded-xl p-6 border border-purple-100">
        <div class="flex items-start">
          <div class="flex-shrink-0">
            <svg class="w-8 h-8 text-purple-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13 16h-1v-4h-1m1-4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
            </svg>
          </div>
          <div class="ml-4">
            <h3 class="text-lg font-semibold text-gray-800">Mode démonstration</h3>
            <p class="mt-2 text-gray-600">
              Découvrez notre plateforme gratuitement avant de créer un compte.
            </p>
          </div>
        </div>
      </div>
    </div>
  </div>
</div>