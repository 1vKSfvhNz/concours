<script lang="ts">
  import { onMount, onDestroy } from 'svelte';
  import { goto } from '$app/navigation';
  import { browser } from '$app/environment';
  import type { ExamenResponse, QuestionExamen, ReponseExamen } from '$lib/types/examen';
  import { ExamenPublicAPI } from '$lib/stores/examen_public';
  
  // Données de la page
  const { data } = $props<{
    data: {
      examen: ExamenResponse;
      reponsesSauvegardees?: Record<number, number | number[]>;
    };
  }>();
  
  // État du test
  // svelte-ignore state_referenced_locally
  let examen: ExamenResponse = $state(data.examen);
  let currentQuestionIndex: number = $state(0);
  // svelte-ignore state_referenced_locally
  let reponses: Record<string, number | number[]> = $state(data.reponsesSauvegardees || {});
  let tempsEcoule: number = $state(0);
  let timerInterval: NodeJS.Timeout | null = null;
  let saveInterval: NodeJS.Timeout | null = null;
  let isSubmitting: boolean = $state(false);
  let errorMessage: string = $state('');
  
  // Questions dans l'ordre du serveur
  let questions: QuestionExamen[] = $state([]);
  
  onMount(() => {
    if (!browser) return;
    
    // Initialiser les questions dans l'ordre du serveur
    questions = examen.questions;
    
    // Démarrer le timer
    timerInterval = setInterval(() => {
      tempsEcoule++;
    }, 1000);
    
    // Sauvegarder automatiquement toutes les 30 secondes
    saveInterval = setInterval(() => {
      ExamenPublicAPI.sauvegarderExamenLocal(examen, reponses, {});
    }, 30000);
    
    return () => {
      if (timerInterval) clearInterval(timerInterval);
      if (saveInterval) clearInterval(saveInterval);
    };
  });
  
  onDestroy(() => {
    if (timerInterval) clearInterval(timerInterval);
    if (saveInterval) clearInterval(saveInterval);
  });
  
  // Gestion des réponses - MODIFIÉ pour correspondre au style demandé
  function selectReponse(reponseId: number) {
    const question = currentQuestion();
    if (!question) return;
    
    const questionId = question.id_question;
    
    if (question.type_question === 'checkbox') {
      // Pour les questions de type checkbox, on gère un tableau de réponses
      const current = reponses[questionId] as number[] || [];
      
      if (current.includes(reponseId)) {
        // Retirer la réponse du tableau
        const newReponses = { ...reponses };
        newReponses[questionId] = current.filter(id => id !== reponseId);
        reponses = newReponses;
      } else {
        // Ajouter la réponse au tableau
        reponses = {
          ...reponses,
          [questionId]: [...current, reponseId]
        };
      }
    } else {
      // Pour les questions de type radio, on gère une seule réponse
      const current = reponses[questionId] as number | undefined;
      
      if (current === reponseId) {
        // Désélectionner la réponse
        const newReponses = { ...reponses };
        delete newReponses[questionId];
        reponses = newReponses;
      } else {
        // Sélectionner la nouvelle réponse
        reponses = {
          ...reponses,
          [questionId]: reponseId
        };
      }
    }
    
    // Sauvegarder immédiatement
    ExamenPublicAPI.sauvegarderExamenLocal(examen, reponses, {});
  }

  // MODIFIÉ pour correspondre au style demandé
  function isReponseSelected(reponseId: number) {
    const question = currentQuestion();
    if (!question) return false;
    
    const selected = reponses[question.id_question];
    
    if (question.type_question === 'checkbox') {
      const selectedArray = selected as number[] | undefined;
      return selectedArray && selectedArray.includes(reponseId);
    } else {
      const selectedNumber = selected as number | undefined;
      return selectedNumber === reponseId;
    }
  }
  
  // Navigation entre questions
  function goToQuestion(index: number) {
    if (index >= 0 && index < questions.length) {
      currentQuestionIndex = index;
    }
  }
  
  // Vérifier si une question a été répondue
  function isQuestionAnswered(questionId: number): boolean {
    const reponse = reponses[questionId];
    if (!reponse) return false;
    
    if (Array.isArray(reponse)) {
      return reponse.length > 0;
    } else {
      return true;
    }
  }
  
  // Préparer l'ordre des questions pour l'API
  function getOrdreQuestions(): Record<string, number> {
    const ordreQuestions: Record<string, number> = {};
    questions.forEach((question, index) => {
      ordreQuestions[question.id_question.toString()] = index + 1;
    });
    return ordreQuestions;
  }
  
  // Soumettre le test
  async function submitTest() {
    if (isSubmitting) return;
    
    isSubmitting = true;
    errorMessage = '';

    try {
      // Compter les questions répondues
      const questionsRepondues = Object.keys(reponses).filter(
        questionId => isQuestionAnswered(parseInt(questionId))
      ).length;
      
      const totalQuestions = questions.length;
      
      // Vérifier si toutes les questions sont répondues
      if (questionsRepondues < totalQuestions) {
        if (!confirm(`Vous avez répondu à ${questionsRepondues}/${totalQuestions} questions. Voulez-vous soumettre quand même ?`)) {
          isSubmitting = false;
          return;
        }
      }
      
      // Obtenir l'ordre des questions (basé sur l'ordre du serveur)
      const ordreQuestions = getOrdreQuestions();
      
      // Soumettre pour correction
      const resultat = await ExamenPublicAPI.corrigerExamenDemo({
        examen_id: examen.examen_uuid!,
        reponses: reponses,
        ordre_reponses: ordreQuestions,
        duree_secondes: tempsEcoule
      });

      
      // Sauvegarder le résultat
      ExamenPublicAPI.sauvegarderResultat(resultat);
      
      // Effacer la sauvegarde de l'examen
      ExamenPublicAPI.effacerExamenLocal(examen.examen_uuid!);

      // Récupérer l'ID du résultat sauvegardé
      const resultats = ExamenPublicAPI.recupererResultats();
      const dernierResultat = resultats[resultats.length - 1];
            
      // Rediriger vers la page des résultats
      goto(`/tests/results?testId=${dernierResultat.id}`);            
    } catch (err) {
      errorMessage = err instanceof Error ? err.message : 'Erreur lors de la soumission';
      isSubmitting = false;
    }
  }
  
  // Quitter la demo
  function quitTest() {
    goto('/tests');
  }
  
  // Formater le temps
  function formatTime(seconds: number): string {
    const mins = Math.floor(seconds / 60);
    const secs = seconds % 60;
    return `${mins.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`;
  }
  
  // Calculer la progression
  const progression = () => {
    if (questions.length === 0) return 0;
    const questionsRepondues = Object.keys(reponses).filter(
      questionId => isQuestionAnswered(parseInt(questionId))
    ).length;
    return Math.round((questionsRepondues / questions.length) * 100);
  };
  
  // Question actuelle
  const currentQuestion = () => questions[currentQuestionIndex] || null;
</script>

<svelte:head>
  <title>Test QCM - {examen.type_concours}</title>
  <style global>
    /* Force tous les éléments à respecter les limites */
    * {
      max-width: 100vw;
    }
    
    /* Prévenir les débordements d'images et médias */
    img, video, iframe {
      max-width: 100%;
      height: auto;
    }
    
    /* Empêche les tableaux de causer des débordements */
    table {
      display: block;
      overflow-x: auto;
      white-space: nowrap;
    }
  </style>
</svelte:head>

<div class="min-h-screen bg-gradient-to-br from-gray-50 to-blue-50">
  <!-- Barre de progression -->
  <div class="bg-white shadow-md sticky top-0 z-10">
    <div class="max-w-6xl mx-auto px-4 py-4">
      <div class="flex items-center justify-between mb-2">
        <div class="flex items-center space-x-4">
          <!-- svelte-ignore event_directive_deprecated -->
          <button
            on:click={quitTest}
            class="inline-flex items-center px-4 py-3 bg-white/80 backdrop-blur-sm text-blue-700 font-medium rounded-lg hover:bg-white hover:shadow-md transition-all duration-200 border border-gray-200 hover:border-gray-300 group"
          >
            <svg class="w-5 h-5 mr-1" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M10 19l-7-7m0 0l7-7m-7 7h18" />
            </svg>
            Quitter
          </button>
          <div>
            <h1 class="text-lg font-semibold text-gray-800">
              Test : {examen.type_concours}
            </h1>
            <p class="text-sm text-gray-500">
              Mode {examen.mode} • {examen.nombre_questions} questions
            </p>
          </div>
        </div>
        
        <div class="text-right">
          <div class="text-lg font-semibold text-gray-800">
            {formatTime(tempsEcoule)}
          </div>
          <div class="text-sm text-gray-500">
            Temps écoulé
          </div>
        </div>
      </div>
      
      <!-- Barre de progression -->
      <div class="mt-2">
        <div class="flex justify-between text-sm text-gray-600 mb-1">
          <span>Progression : {progression()}%</span>
          <span>
            {Object.keys(reponses).filter(q => isQuestionAnswered(parseInt(q))).length}/{questions.length} répondues
          </span>
        </div>
        <div class="h-2 bg-gray-200 rounded-full overflow-hidden">
          <!-- svelte-ignore element_invalid_self_closing_tag -->
          <div
            class="h-full bg-green-500 transition-all duration-300"
            style={`width: ${progression()}%`}
          />
        </div>
      </div>
    </div>
  </div>

  <!-- Contenu principal -->
  <div class="max-w-6xl mx-auto px-4 py-8">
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

    <!-- Navigation des questions (miniatures) -->
    <div class="mb-8">
      <div class="flex flex-wrap gap-2">
        {#each questions as question, index}
          <!-- svelte-ignore event_directive_deprecated -->
          <button
            on:click={() => goToQuestion(index)}
            class={`w-12 h-12 rounded-lg flex flex-col items-center justify-center text-sm font-medium transition relative ${
              index === currentQuestionIndex
                ? 'bg-indigo-600 text-white shadow-md'
                : isQuestionAnswered(question.id_question)
                ? 'bg-green-100 text-green-800 border border-green-300 hover:bg-green-200'
                : 'bg-white text-gray-700 border border-gray-300 hover:bg-gray-50 hover:border-gray-400'
            }`}
            title={`Question ${index + 1}`}
          >
            <div class="text-base font-semibold">{index + 1}</div>
          </button>
        {/each}
      </div>
    </div>

    <!-- Question actuelle -->
    <div class="bg-white rounded-xl shadow-lg p-8 mb-8">
      <div class="mb-6">
        <div class="flex items-center justify-between mb-2">
          <div>
            <h2 class="text-xl font-bold text-gray-800">
              Question {currentQuestionIndex + 1} sur {questions.length}
            </h2>
          </div>
          <div class="flex items-center space-x-2">
            <span class="text-sm text-gray-500 bg-gray-100 px-3 py-1 rounded-full">
              {currentQuestion()?.temps_suggere_secondes || 60}s suggérées
            </span>
          </div>
        </div>
        <div class="prose max-w-none">
          <p class="text-lg text-gray-800 leading-relaxed">
            {currentQuestion()?.enonce}
          </p>
        </div>
      </div>

      <!-- Réponses - MODIFIÉ pour correspondre au style demandé -->
      <div class="space-y-2">
        {#each currentQuestion()?.reponses || [] as reponse, repIndex}
          {@const isSelected = isReponseSelected(reponse.id_reponse)}
          
          <!-- svelte-ignore event_directive_deprecated -->
          <button
            on:click={() => selectReponse(reponse.id_reponse)}
            class={`w-full text-left p-3 border rounded-lg transition-all duration-200 flex items-start space-x-3 ${
              isSelected
                ? 'border-indigo-500 bg-indigo-50'
                : 'border-gray-200 hover:border-indigo-300 hover:bg-indigo-50'
            }`}
          >
            <div class={`flex-shrink-0 w-6 h-6 rounded-full border flex items-center justify-center ${
              isSelected
                ? 'border-indigo-500 bg-indigo-500 text-white'
                : 'border-gray-300'
            }`}>
              {String.fromCharCode(65 + repIndex)}
            </div>
            <div class="flex-1">
              <div class="font-medium text-gray-900">{reponse.texte_reponse}</div>
            </div>
          </button>
        {/each}
      </div>

      <!-- Navigation -->
      <div class="flex justify-between items-center mt-8 pt-8 border-t border-gray-200">
        <!-- svelte-ignore event_directive_deprecated -->
        <button
          on:click={() => goToQuestion(currentQuestionIndex - 1)}
          disabled={currentQuestionIndex === 0}
          class="px-6 py-3 border border-gray-300 text-gray-700 rounded-lg hover:bg-gray-50 disabled:opacity-50 disabled:cursor-not-allowed flex items-center transition-colors"
        >
          <svg class="w-5 h-5 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 19l-7-7 7-7" />
          </svg>
          Précédent
        </button>
        
        <div class="text-sm text-gray-500 text-center">
          <div>Question {currentQuestionIndex + 1} / {questions.length}</div>
          {#if isQuestionAnswered(currentQuestion()?.id_question)}
            <div class="text-green-600 font-medium">
              ✓ Répondu
            </div>
          {/if}
        </div>
        
        {#if currentQuestionIndex < questions.length - 1}
          <!-- svelte-ignore event_directive_deprecated -->
          <button
            on:click={() => goToQuestion(currentQuestionIndex + 1)}
            class="px-6 py-3 bg-gray-800 text-white rounded-lg hover:bg-gray-900 flex items-center transition-colors"
          >
            Suivant
            <svg class="w-5 h-5 ml-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 5l7 7-7 7" />
            </svg>
          </button>
        {:else}
          <!-- svelte-ignore event_directive_deprecated -->
          <button
            on:click={submitTest}
            disabled={isSubmitting}
            class="px-8 py-3 bg-gradient-to-r from-green-600 to-emerald-600 text-white font-semibold rounded-lg hover:from-green-700 hover:to-emerald-700 disabled:opacity-50 flex items-center transition-all shadow-md hover:shadow-lg"
          >
            {#if isSubmitting}
              <svg class="animate-spin -ml-1 mr-3 h-5 w-5 text-white" fill="none" viewBox="0 0 24 24">
                <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
                <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
              </svg>
              Correction en cours...
            {:else}
              <svg class="w-5 h-5 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M5 13l4 4L19 7" />
              </svg>
              Terminer
            {/if}
          </button>
        {/if}
      </div>
    </div>

    <!-- Note d'information -->
    <div class="bg-amber-50 border border-amber-200 rounded-xl p-6">
      <div class="flex items-start">
        <svg class="w-6 h-6 text-amber-600 mt-1 mr-3" fill="currentColor" viewBox="0 0 20 20">
          <path fill-rule="evenodd" d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zm-7-4a1 1 0 11-2 0 1 1 0 012 0zM9 9a1 1 0 000 2v3a1 1 0 001 1h1a1 1 0 100-2v-3a1 1 0 00-1-1H9z" clip-rule="evenodd" />
        </svg>
        <div>
          <h3 class="font-semibold text-amber-800 mb-2">Mode démonstration</h3>
          <p class="text-amber-700">
            Ce test fonctionne sans compte. Votre progression est sauvegardée temporairement sur votre appareil et sera perdue après 24h.
            Pour sauvegarder vos résultats et accéder à plus de questions, 
            <a href="/register" class="font-semibold text-amber-900 hover:text-amber-950 underline">
              créez un compte gratuit
            </a>.
          </p>
        </div>
      </div>
    </div>
  </div>
</div>