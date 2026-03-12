<script lang="ts">
  import { onMount, onDestroy } from 'svelte';
  import { goto } from '$app/navigation';
  import { browser } from '$app/environment';
  import type { ExamenResponse, QuestionExamen, SoumissionExamen } from '$lib/types/examen';
  import { examenStore } from '$lib/stores/examen';
  
  // Données de la page
  const { data } = $props<{
    data: {
      examen: ExamenResponse;
      reponsesSauvegardees: Record<number, number | number[]>;
      duree: number;
    };
  }>();
  
  // État du test
  // svelte-ignore state_referenced_locally
  let examen: ExamenResponse = $state(data.examen);
  let currentQuestionIndex: number = $state(0);
  // svelte-ignore state_referenced_locally
  let reponses: Record<number, number | number[]> = $state(data.reponsesSauvegardees || {});
  // svelte-ignore state_referenced_locally
  let tempsEcoule: number = $state(data.duree || 0);
  let timerInterval: NodeJS.Timeout | null = null;
  let saveInterval: NodeJS.Timeout | null = null;
  let isSubmitting: boolean = $state(false);
  let errorMessage: string = $state('');
  let timeUpAlertShown: boolean = $state(false);
  
  // Questions dans l'ordre du serveur
  let questions: QuestionExamen[] = $state(examen.questions);
  
  onMount(() => {
    if (!browser) return;
        
    // Démarrer le timer (s'il n'est pas déjà en cours)
    if (tempsEcoule === 0 || !data.reponsesSauvegardees) {
      timerInterval = setInterval(() => {
        tempsEcoule++;
        
        // Vérifier si le temps est écoulé
        const tempsTotal = examen.duree_estimee_minutes * 60;
        if (tempsEcoule >= tempsTotal && !timeUpAlertShown) {
          timeUpAlertShown = true;
          handleTimeUp();
        }
      }, 1000);
    }
    
    // Sauvegarder automatiquement toutes les 30 secondes
    saveInterval = setInterval(() => {
      examenStore.enregistrerExamenEnCours(examen, reponses, tempsEcoule);
    }, 30000);
    
    // Sauvegarder également quand l'utilisateur quitte la page
    window.addEventListener('beforeunload', handleBeforeUnload);
    window.addEventListener('unload', handleUnload);
    
    return () => {
      if (timerInterval) clearInterval(timerInterval);
      if (saveInterval) clearInterval(saveInterval);
      window.removeEventListener('beforeunload', handleBeforeUnload);
      window.removeEventListener('unload', handleUnload);
    };
  });
  
  onDestroy(() => {
    if (timerInterval) clearInterval(timerInterval);
    if (saveInterval) clearInterval(saveInterval);
  });
  
  function handleBeforeUnload(e: BeforeUnloadEvent) {
    // Sauvegarder avant de quitter
    examenStore.enregistrerExamenEnCours(examen, reponses, tempsEcoule);
    // Message standard pour les navigateurs
    e.preventDefault();
    e.returnValue = '';
  }
  
  function handleUnload() {
    // Dernière sauvegarde
    examenStore.enregistrerExamenEnCours(examen, reponses, tempsEcoule);
  }
  
  function handleTimeUp() {
    // Arrêter le timer
    if (timerInterval) {
      clearInterval(timerInterval);
      timerInterval = null;
    }
    
    // Afficher une alerte
    if (!isSubmitting) {
      alert("Le temps est écoulé ! L'examen va être soumis automatiquement.");
      soumettreExamenAuto();
    }
  }
  
  // Gestion des réponses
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

      setTimeout(() => {
        if (currentQuestionIndex < questions.length - 1) {
          goToQuestion(++currentQuestionIndex);
        }
      }, 500); // 500 ms = 0,5 seconde
    }
    
    // Sauvegarder immédiatement après chaque réponse
    examenStore.enregistrerReponsesEnCours(reponses);
  }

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
      examenStore.allerAQuestion(index + 1);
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
  function getOrdreQuestions(): Record<number, number> {
    const ordreQuestions: Record<number, number> = {};
    questions.forEach((question, index) => {
      ordreQuestions[question.id_question] = index + 1;
    });
    return ordreQuestions;
  }
  // Obtenir l'ordre des questions (basé sur l'ordre du serveur)
  const ordreQuestions = getOrdreQuestions();
        
  // Soumettre l'examen manuellement
  async function submitExamen() {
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
      
      // Préparer la soumission
      const soumission: SoumissionExamen = {
        id_concours: examen.id_concours,
        id_session: examen.id_session,
        examen_uuid: examen.examen_uuid,
        mode: examen.mode,
        reponses: reponses as Record<number, number | number[]>,
        ordre_questions: ordreQuestions,
        duree_secondes: tempsEcoule
      };
      
      // Soumettre via le store
      const resultat = await examenStore.soumettreExamen(soumission);
      goto(`/examen/resultats/${resultat.examen_uuid}`);            
    } catch (err: any) {
      errorMessage = err.response?.data?.detail || 'Erreur lors de la soumission';
      isSubmitting = false;
    }
  }
  
  // Soumettre automatiquement quand le temps est écoulé
  async function soumettreExamenAuto() {
    if (isSubmitting) return;
    
    isSubmitting = true;
    errorMessage = '';

    try {
      // Préparer la soumission
      const soumission: SoumissionExamen = {
        id_concours: examen.id_concours,
        id_session: examen.id_session,
        examen_uuid: examen.examen_uuid,
        mode: examen.mode,
        reponses: reponses as Record<number, number | number[]>,
        ordre_questions: ordreQuestions,
        duree_secondes: tempsEcoule
      };
      
      // Soumettre via le store
      const resultat = await examenStore.soumettreExamen(soumission);
      
      // Sauvegarder le résultat
      examenStore.sauvegarderResultat(resultat);
      
      // Supprimer l'examen en cours du stockage local
      examenStore.supprimerExamenEnCours();
            
      goto(`/examen/resultats/${resultat.examen_uuid}`);            
    } catch (err: any) {
      errorMessage = err.response?.data?.detail || 'Erreur lors de la soumission';
      isSubmitting = false;
    }
  }
  
  // Quitter l'examen
  function quitExamen() {
    const confirmation = window.confirm(
      "Voulez-vous sauvegarder votre progression avant de quitter ?\n\nOui = Sauvegarder\nNon = Quitter sans sauvegarder"
    );

    if (confirmation) {
      examenStore.enregistrerExamenEnCours(examen, reponses, tempsEcoule);
    } else {
      examenStore.supprimerExamenEnCours();
    }

    goto("/examen_index");
  }
  
  // Formater le temps
  function formatTime(seconds: number): string {
    const mins = Math.floor(seconds / 60);
    const secs = seconds % 60;
    return `${mins.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`;
  }
  
  // Calculer le temps restant
  function tempsRestant(): number {
    const tempsTotal = examen.duree_estimee_minutes * 60;
    return Math.max(0, tempsTotal - tempsEcoule);
  }
  
  // Calculer la progression du temps
  const progressionTemps = () => {
    const tempsTotal = examen.duree_estimee_minutes * 60;
    if (tempsTotal === 0) return 0;
    const progression = (tempsEcoule / tempsTotal) * 100;
    return Math.min(100, progression);
  };
  
  // Calculer la progression des questions
  const progression = () => {
    if (questions.length === 0) return 0;
    const questionsRepondues = Object.keys(reponses).filter(
      questionId => isQuestionAnswered(parseInt(questionId))
    ).length;
    return Math.round((questionsRepondues / questions.length) * 100);
  };
  
  // Vérifier si on approche de la fin du temps
  const isTempsCritique = () => {
    return tempsRestant() <= 300; // 5 minutes restantes
  };
  
  // Question actuelle
  const currentQuestion = () => questions[currentQuestionIndex] || null;
</script>

<svelte:head>
  <title>Examen - {examen.type_concours}</title>
  <style global>
    * {
      max-width: 100vw;
    }
    
    img, video, iframe {
      max-width: 100%;
      height: auto;
    }
    
    table {
      display: block;
      overflow-x: auto;
      white-space: nowrap;
    }
  </style>
</svelte:head>

<div class="min-h-screen bg-gradient-to-br from-gray-50 to-blue-50">
  <!-- Barre de progression -->
  <div class="bg-white shadow-md top-0 z-10">
    <div class="max-w-6xl mx-auto px-4 py-4">
        <div class="relative bg-gradient-to-r from-white via-blue-50 to-gray-50 
                    rounded-xl shadow-sm border border-gray-200 p-5 mb-4 
                    transition-all duration-200 hover:shadow-md">

        <!-- Barre de couleur -->
        <div class="absolute left-0 top-0 h-full w-1 rounded-l-xl bg-blue-500"></div>

        <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
            <!-- Left side: Exam details -->
            <div class="flex items-start space-x-4">
            
            <!-- Icon -->
            <div class="hidden sm:block mt-1">
                <div class="w-10 h-10 rounded-lg bg-blue-100 flex items-center justify-center">
                <svg class="w-5 h-5 text-blue-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                    d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2
                        M9 5a2 2 0 002 2h2a2 2 0 002-2
                        M9 5a2 2 0 012-2h2a2 2 0 012 2" />
                </svg>
                </div>
            </div>

            <!-- Text -->
            <div>
              <div class="flex items-center justify-center gap-2 mb-1">
                <h1 class="text-xl font-bold text-blue-900">
                    Concours {examen.type_concours}
                </h1>
              </div>

              <div class="flex flex-wrap items-center justify-center text-center gap-4 text-sm w-full">
                <div class="w-px h-4 bg-gray-300"></div>
                <div class="flex items-center gap-1 text-gray-700">
                    <svg class="w-4 h-4 text-blue-500" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                        d="M10 20l4-16m4 4l4 4-4 4M6 16l-4-4 4-4" />
                    </svg>
                    <span>Mode {examen.mode}</span>
                </div>
              </div>
            </div>
            </div>
        </div>
        </div>
        <div class="mt-4 flex items-center justify-center gap-8">
            <!-- CERCLE TEMPS -->
            <div class="flex flex-col items-center gap-2">
                <div class="relative w-20 h-20">
                <svg class="w-full h-full -rotate-90" viewBox="0 0 100 100">
                    <!-- Fond -->
                    <circle
                    cx="50"
                    cy="50"
                    r="45"
                    stroke="#e5e7eb"
                    stroke-width="8"
                    fill="none"
                    />

                    <!-- Progression temps -->
                    <circle
                    cx="50"
                    cy="50"
                    r="45"
                    stroke="{isTempsCritique() ? '#ef4444' : '#3b82f6'}"
                    stroke-width="8"
                    fill="none"
                    stroke-linecap="round"
                    stroke-dasharray="282.6"
                    stroke-dashoffset="{282.6 - (282.6 * progressionTemps() / 100)}"
                    class="transition-all duration-300"
                    />
                </svg>

                <!-- Texte central -->
                <div class="absolute inset-0 flex flex-col items-center justify-center text-center">
                    <span class={`text-sm font-bold ${isTempsCritique() ? 'text-red-600' : 'text-blue-700'}`}>
                    {formatTime(tempsRestant())}
                    </span>
                    <span class="text-[10px] text-gray-500">restant</span>
                </div>
                </div>

                <div class="text-xs text-gray-600 text-center">
                Temps écoulé<br />
                {formatTime(tempsEcoule)} / {examen.duree_estimee_minutes} min
                </div>
            </div>

            <!-- CERCLE QUESTIONS -->
            <div class="flex flex-col items-center gap-2">
                <div class="relative w-20 h-20">
                <svg class="w-full h-full -rotate-90" viewBox="0 0 100 100">
                    <!-- Fond -->
                    <circle
                    cx="50"
                    cy="50"
                    r="45"
                    stroke="#e5e7eb"
                    stroke-width="8"
                    fill="none"
                    />

                    <!-- Progression questions -->
                    <circle
                    cx="50"
                    cy="50"
                    r="45"
                    stroke="#10b981"
                    stroke-width="8"
                    fill="none"
                    stroke-linecap="round"
                    stroke-dasharray="282.6"
                    stroke-dashoffset="{282.6 - (282.6 * progression() / 100)}"
                    class="transition-all duration-300"
                    />
                </svg>

                <!-- Texte central -->
                <div class="absolute inset-0 flex items-center justify-center">
                    <span class="text-sm font-bold text-green-700">
                    {progression()}%
                    </span>
                </div>
                </div>

                <div class="text-xs text-gray-600 text-center">
                Questions répondues<br />
                {Object.keys(reponses).filter(q => isQuestionAnswered(parseInt(q))).length}
                / {questions.length}
                </div>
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

    <!-- Avertissement temps critique -->
    {#if isTempsCritique()}
      <div class="mb-6 p-4 bg-red-50 border border-red-200 rounded-lg animate-pulse">
        <div class="flex items-center">
          <svg class="w-5 h-5 text-red-500 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-2.5L13.732 4c-.77-.833-1.998-.833-2.732 0L4.347 16.5c-.77.833.192 2.5 1.732 2.5z" />
          </svg>
          <span class="text-red-700 font-medium">
            Attention ! Il reste moins de temps. Pensez à vérifier vos réponses.
          </span>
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
            {#if currentQuestion()?.points}
              <div class="text-sm text-gray-500 mt-1">
                Points : {currentQuestion()?.points}
              </div>
            {/if}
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

      <!-- Réponses -->
      <div class="space-y-2">
        {#each currentQuestion()?.reponses || [] as reponse, repIndex}
          {@const isSelected = isReponseSelected(reponse.id_reponse)}
          
          <!-- svelte-ignore event_directive_deprecated -->
          <button
            on:click={() => selectReponse(reponse.id_reponse)}
            class={`w-full text-left p-3 border rounded-lg transition-all duration-200 flex items-start space-x-3 ${
              isSelected
                ? 'border-indigo-500 bg-indigo-50'
                : 'border-gray-200'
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
            {#if isSelected}
              <div class="flex-shrink-0">
                <svg class="w-5 h-5 text-indigo-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M5 13l4 4L19 7" />
                </svg>
              </div>
            {/if}
          </button>
        {/each}
      </div>

      <!-- Navigation -->
      <div class="flex flex-col sm:flex-row justify-between items-center gap-4 mt-8 pt-8 border-t border-gray-200">
        <!-- svelte-ignore event_directive_deprecated -->
        <button
          on:click={() => goToQuestion(currentQuestionIndex - 1)}
          disabled={currentQuestionIndex === 0}
          class="w-full sm:w-auto px-4 sm:px-6 py-3 border border-gray-300 text-gray-700 rounded-lg hover:bg-gray-50 disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center transition-colors"
        >
          <svg class="w-5 h-5 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 19l-7-7 7-7" />
          </svg>
          Précédent
        </button>

        <!-- Info centrale -->
        <div class="text-sm text-gray-500 text-center order-first sm:order-none">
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
            class="w-full sm:w-auto px-4 sm:px-6 py-3 bg-gray-800 text-white rounded-lg hover:bg-gray-900 flex items-center justify-center transition-colors"
          >
            Suivant
            <svg class="w-5 h-5 ml-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 5l7 7-7 7" />
            </svg>
          </button>
        {:else}
          <!-- svelte-ignore event_directive_deprecated -->
          <button
            on:click={submitExamen}
            disabled={isSubmitting}
            class="w-full sm:w-auto px-6 sm:px-8 py-3 bg-gradient-to-r from-green-600 to-emerald-600 text-white font-semibold rounded-lg hover:from-green-700 hover:to-emerald-700 disabled:opacity-50 flex items-center justify-center transition-all shadow-md hover:shadow-lg"
          >
            {#if isSubmitting}
              <svg class="animate-spin -ml-1 mr-3 h-5 w-5 text-white" fill="none" viewBox="0 0 24 24">
                <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
                <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
              </svg>
              Correction...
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
    
    <!-- Bouton Quitter -->
    <div class="p-6">
      <!-- svelte-ignore event_directive_deprecated -->
      <button
        on:click={quitExamen}
        class="w-full flex items-center justify-center px-4 py-3 bg-white/90 backdrop-blur-sm text-red-600 font-medium rounded-lg hover:bg-white hover:shadow-md transition-all duration-200 border-2 border-gray-200 hover:border-gray-300 group"
      >
        <svg class="w-5 h-5 mr-2 text-red-500" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M10 19l-7-7m0 0l7-7m-7 7h18" />
        </svg>
        Quitter l'examen
      </button>
    </div>

    <!-- Informations sur l'examen -->
    <div class="bg-blue-50 border border-blue-200 rounded-xl p-6">
      <div class="flex items-start">
        <svg class="w-6 h-6 text-blue-600 mt-1 mr-3" fill="currentColor" viewBox="0 0 20 20">
          <path fill-rule="evenodd" d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zm-7-4a1 1 0 11-2 0 1 1 0 012 0zM9 9a1 1 0 000 2v3a1 1 0 001 1h1a1 1 0 100-2v-3a1 1 0 00-1-1H9z" clip-rule="evenodd" />
        </svg>
        <div>
          <h3 class="font-semibold text-blue-800 mb-2">Instructions</h3>
          <ul class="text-blue-700 space-y-1">
            <li>• Cliquez sur une réponse pour la sélectionner</li>
            <li>• Pour les questions à choix multiple, vous pouvez sélectionner plusieurs réponses</li>
            <li>• Utilisez les boutons de navigation ou les miniatures pour changer de question</li>
            <li>• Votre progression est automatiquement sauvegardée</li>
            <li>• Le temps restant est affiché en haut à droite</li>
            <li>• L'examen se soumettra automatiquement quand le temps sera écoulé</li>
          </ul>
        </div>
      </div>
    </div>

  </div>
</div>