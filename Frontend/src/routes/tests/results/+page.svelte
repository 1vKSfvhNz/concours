<script lang="ts">
  import { goto } from '$app/navigation';
  import type { DetailCorrection, ResultatExamenResponse } from '$lib/types/examen';
  
  // Données de la page
  const { data } = $props<{
    data: {
      resultat: ResultatExamenResponse & {
        id: string;
        saved_at: string;
      };
    };
  }>();

  // État local
  let showDetails: boolean = $state(false);
  
  // Calculer les statistiques par thème
  const statsByTheme = $derived((): Record<string, { correct: number; total: number; pourcentage: number }> => {
    const themes: Record<string, { correct: number; total: number; pourcentage: number }> = {};
    
    if (data.resultat.statistiques?.themes_performance) {
      return data.resultat.statistiques.themes_performance;
    }
    
    // Calculer à partir des détails
    data.resultat.details_correction.forEach((detail: DetailCorrection) => {
      detail.tags?.forEach(tag => {
        if (!themes[tag]) {
          themes[tag] = { correct: 0, total: 0, pourcentage: 0 };
        }
        themes[tag].total++;
        if (detail.est_correcte) {
          themes[tag].correct++;
        }
      });
    });
    
    // Calculer les pourcentages
    Object.keys(themes).forEach(theme => {
      const stats = themes[theme];
      stats.pourcentage = stats.total > 0 ? Math.round((stats.correct / stats.total) * 100) : 0;
    });
    
    return themes;
  });

  // Évaluation du score
  const evaluation = $derived(() => {
    const score = data.resultat.pourcentage;
    
    if (score >= 90) {
      return { 
        text: 'Excellent !', 
        color: 'text-green-600', 
        bg: 'bg-green-50',
        emoji: '🎉' 
      };
    } else if (score >= 70) {
      return { 
        text: 'Très bon travail', 
        color: 'text-green-500', 
        bg: 'bg-green-50',
        emoji: '👍' 
      };
    } else if (score >= 50) {
      return { 
        text: 'Passable, continuez à vous entraîner', 
        color: 'text-yellow-600', 
        bg: 'bg-yellow-50',
        emoji: '📚' 
      };
    } else {
      return { 
        text: 'À améliorer, révisez les bases', 
        color: 'text-red-600', 
        bg: 'bg-red-50',
        emoji: '💪' 
      };
    }
  });
  
  // svelte-ignore state_referenced_locally
  const evalResult = evaluation();
  
  // Formater la date
  function formatDate(dateString: string): string {
    return new Date(dateString).toLocaleDateString('fr-FR', {
      day: 'numeric',
      month: 'long',
      year: 'numeric',
      hour: '2-digit',
      minute: '2-digit'
    });
  }
  
  // Formater le type de question
  function formatTypeQuestion(type: string): string {
    if (type === 'checkbox') return 'Choix unique';
    if (type === 'multiple') return 'Choix multiple';
    return type;
  }
  
  // Formater la durée
  function formatDuration(duree: string): string {
    // Si la durée est déjà formatée, la retourner telle quelle
    if (duree.includes(':')) {
      return duree;
    }
    
    // Sinon, essayer de convertir des secondes en format lisible
    try {
      const seconds = parseInt(duree);
      if (isNaN(seconds)) return duree;
      
      const hours = Math.floor(seconds / 3600);
      const minutes = Math.floor((seconds % 3600) / 60);
      const secs = seconds % 60;
      
      if (hours > 0) {
        return `${hours}h ${minutes}m ${secs}s`;
      } else if (minutes > 0) {
        return `${minutes}m ${secs}s`;
      } else {
        return `${secs}s`;
      }
    } catch {
      return duree;
    }
  }
  
  // Commencer un nouveau test
  function startNewTest() {
    goto('/tests');
  }
  
  // Partager les résultats
  function shareResults() {
    const text = `J'ai obtenu ${data.resultat.score}/${data.resultat.total_questions} (${data.resultat.pourcentage}%) sur un test QCM !`;
    
    if (navigator.share) {
      navigator.share({
        title: 'Mes résultats de test QCM',
        text,
        url: window.location.href
      });
    } else {
      navigator.clipboard.writeText(text);
      alert('Résultats copiés dans le presse-papier !');
    }
  }
</script>

<svelte:head>
  <title>Résultats - {data.resultat.score}/{data.resultat.total_questions}</title>
</svelte:head>

<div class="min-h-screen bg-gradient-to-br from-gray-50 to-blue-50 py-12 px-4">
  <div class="max-w-4xl mx-auto">
    <!-- En-tête des résultats -->
    <div class="bg-white rounded-2xl shadow-xl p-8 mb-8 text-center">
      <div class="inline-flex items-center justify-center w-20 h-20 rounded-full bg-gradient-to-r from-blue-500 to-indigo-600 text-white text-4xl font-bold mb-6">
        {data.resultat.score}
      </div>
      
      <h1 class="text-3xl font-bold text-gray-900 mb-4">
        Test terminé !
      </h1>
      
      <div class={`inline-flex items-center px-6 py-3 rounded-full text-lg font-semibold mb-6 ${evalResult.bg} ${evalResult.color}`}>
        <span class="mr-2 text-2xl">{evalResult.emoji}</span>
        {evalResult.text}
      </div>
      
      <!-- Score principal -->
      <div class="grid grid-cols-1 md:grid-cols-4 gap-6 mb-8">
        <div class="bg-gradient-to-br from-blue-50 to-indigo-50 rounded-xl p-6">
          <div class="text-4xl font-bold text-gray-900 mb-2">
            {data.resultat.score}/{data.resultat.total_questions}
          </div>
          <div class="text-gray-600">Bonnes réponses</div>
        </div>
        
        <div class="bg-gradient-to-br from-green-50 to-emerald-50 rounded-xl p-6">
          <div class="text-4xl font-bold text-gray-900 mb-2">
            {data.resultat.pourcentage.toFixed(1)}%
          </div>
          <div class="text-gray-600">Score</div>
        </div>
        
        <div class="bg-gradient-to-br from-purple-50 to-pink-50 rounded-xl p-6">
          <div class="text-4xl font-bold text-gray-900 mb-2">
            {data.resultat.note_sur_20?.toFixed(1) || 'N/A'}/20
          </div>
          <div class="text-gray-600">Note sur 20</div>
        </div>
        
        <div class="bg-gradient-to-br from-amber-50 to-orange-50 rounded-xl p-6">
          <div class="text-4xl font-bold text-gray-900 mb-2">
            {formatDuration(data.resultat.duree)}
          </div>
          <div class="text-gray-600">Durée</div>
        </div>
      </div>
            
      <!-- Boutons d'action -->
      <div class="flex flex-col sm:flex-row gap-4 justify-center">
        <!-- svelte-ignore event_directive_deprecated -->
        <button
          on:click={startNewTest}
          class="px-8 py-3 bg-gradient-to-r from-indigo-600 to-blue-600 text-white font-semibold rounded-lg hover:from-indigo-700 hover:to-blue-700 transition flex items-center justify-center"
        >
          <svg class="w-5 h-5 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 6v6m0 0v6m0-6h6m-6 0H6" />
          </svg>
          Nouveau test
        </button>
        
        <!-- svelte-ignore event_directive_deprecated -->
        <button
          on:click={shareResults}
          class="px-8 py-3 border-2 border-gray-300 text-gray-700 font-semibold rounded-lg hover:bg-gray-50 transition flex items-center justify-center"
        >
          <svg class="w-5 h-5 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M8.684 13.342C8.886 12.938 9 12.482 9 12c0-.482-.114-.938-.316-1.342m0 2.684a3 3 0 110-2.684m0 2.684l6.632 3.316m-6.632-6l6.632-3.316m0 0a3 3 0 105.367-2.684 3 3 0 00-5.367 2.684zm0 9.316a3 3 0 105.368 2.684 3 3 0 00-5.368-2.684z" />
          </svg>
          Partager
        </button>
      </div>
      
      <p class="text-gray-500 text-sm mt-6">
        Test passé le {formatDate(data.resultat.date_soumission)}
      </p>
    </div>

    <!-- Statistiques par thème -->
    {#if Object.keys(statsByTheme).length > 0}
      <div class="bg-white rounded-2xl shadow-xl p-8 mb-8">
        <h2 class="text-2xl font-bold text-gray-800 mb-6">
          <span class="inline-flex items-center">
            <svg class="w-6 h-6 mr-2 text-blue-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" />
            </svg>
            Performance par thème
          </span>
        </h2>
        
        <div class="space-y-6">
          {#each Object.entries(statsByTheme) as [theme, stats]}
            <div>
              <div class="flex justify-between mb-2">
                <span class="font-medium text-gray-700">{theme}</span>
                <span class="font-semibold text-gray-900">
                  {stats.correct}/{stats.total} ({stats.pourcentage}%)
                </span>
              </div>

              <div class="h-3 bg-gray-200 rounded-full overflow-hidden">
                <!-- svelte-ignore element_invalid_self_closing_tag -->
                <div
                  class="h-full rounded-full transition-all duration-500
                    {stats.pourcentage >= 80
                      ? 'bg-green-500'
                      : stats.pourcentage >= 50
                        ? 'bg-yellow-500'
                        : 'bg-red-500'}"
                  style="width: {Math.min(stats.pourcentage, 100)}%"
                />
              </div>
            </div>
          {/each}
        </div>

        
        <!-- Recommandations -->
        {#if data.resultat.recommendations?.length}
          <div class="mt-8 pt-8 border-t border-gray-200">
            <h3 class="text-xl font-semibold text-gray-800 mb-4">
              <span class="inline-flex items-center">
                <svg class="w-5 h-5 mr-2 text-green-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13 10V3L4 14h7v7l9-11h-7z" />
                </svg>
                Recommandations
              </span>
            </h3>
            <ul class="space-y-3">
              {#each data.resultat.recommendations as recommendation}
                <li class="flex items-start">
                  <svg class="w-5 h-5 text-green-500 mt-0.5 mr-3 flex-shrink-0" fill="currentColor" viewBox="0 0 20 20">
                    <path fill-rule="evenodd" d="M16.707 5.293a1 1 0 010 1.414l-8 8a1 1 0 01-1.414 0l-4-4a1 1 0 011.414-1.414L8 12.586l7.293-7.293a1 1 0 011.414 0z" clip-rule="evenodd" />
                  </svg>
                  <span class="text-gray-700">{recommendation}</span>
                </li>
              {/each}
            </ul>
          </div>
        {/if}
      </div>
    {/if}

    <!-- Détails des corrections -->
    <div class="bg-white rounded-2xl shadow-xl p-8 mb-8">
      <div class="flex items-center justify-between mb-6">
        <h2 class="text-2xl font-bold text-gray-800">
          <span class="inline-flex items-center">
            <svg class="w-6 h-6 mr-2 text-indigo-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
            </svg>
            Correction détaillée
          </span>
        </h2>
        
        <!-- svelte-ignore event_directive_deprecated -->
        <button
          on:click={() => showDetails = !showDetails}
          class="text-indigo-600 hover:text-indigo-800 font-medium flex items-center"
        >
          {showDetails ? 'Masquer' : 'Afficher' } les détails
          <svg class="w-5 h-5 ml-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 9l-7 7-7-7" />
          </svg>
        </button>
      </div>
      
      {#if showDetails}
        <div class="space-y-6">
          {#each data.resultat.details_correction as detail, index}
            <div class={`border rounded-xl p-6 ${
              detail.est_correcte 
                ? 'border-green-200 bg-green-50' 
                : 'border-red-200 bg-red-50'
            }`}>
              <div class="flex items-start justify-between mb-4">
                <div class="flex items-center">
                  <div class={`w-10 h-10 flex items-center justify-center rounded-full mr-4 ${
                    detail.est_correcte
                      ? 'bg-green-100 text-green-800 border border-green-300' 
                      : 'bg-red-100 text-red-800 border border-red-300'
                  }`}>
                    {index + 1}
                  </div>
                  <div>
                    <h3 class="font-semibold text-gray-800 mb-2">
                      {detail.question_enonce}
                    </h3>
                    <div class="flex flex-wrap gap-2">
                      <div class={`inline-flex items-center px-3 py-1 rounded-full text-sm font-medium ${
                        detail.est_correcte 
                          ? 'bg-green-100 text-green-800' 
                          : 'bg-red-100 text-red-800'
                      }`}>
                        {detail.est_correcte ? '✓ Correcte' : '✗ Incorrecte'}
                      </div>
                      
                      {#if detail.type_question}
                        <div class="inline-flex items-center px-3 py-1 rounded-full text-sm font-medium bg-blue-100 text-blue-800">
                          {formatTypeQuestion(detail.type_question)}
                        </div>
                      {/if}
                      
                      {#if detail.niveau_difficulte}
                        <div class="inline-flex items-center px-3 py-1 rounded-full text-sm font-medium bg-purple-100 text-purple-800">
                          {detail.niveau_difficulte}
                        </div>
                      {/if}
                    </div>
                  </div>
                </div>
              </div>
              
              <!-- Réponses -->
              <div class="grid grid-cols-1 md:grid-cols-2 gap-4 mt-4">
                <!-- Réponses -->
                <!-- Version alternative avec classes conditionnelles -->
                {#if !detail.est_correcte && detail.reponse_texte_utilisateur}
                  <div class="bg-white p-4 rounded-lg border">
                    <h4 class="font-medium text-gray-700 mb-2">
                      Votre réponse
                    </h4>
                    <p class="p-3 rounded bg-red-50 text-red-800 border border-red-200">
                      {detail.reponse_texte_utilisateur}
                    </p>
                  </div>
                {/if}
                
                <!-- Réponse correcte -->
                <div class="bg-white p-4 rounded-lg border">
                  <h4 class="font-medium text-gray-700 mb-2">
                    Réponse correcte
                  </h4>
                  <p class="p-3 rounded bg-green-50 text-green-800 border border-green-200">
                    {detail.reponse_texte_correcte}
                  </p>
                </div>
              </div>
              
              {#if detail.explication}
                <div class="mt-4 p-4 bg-white rounded-lg border">
                  <h4 class="font-medium text-gray-700 mb-2">Explication :</h4>
                  <p class="text-gray-800">{detail.explication}</p>
                </div>
              {/if}
              
              <!-- Tags -->
              {#if detail.tags && detail.tags.length > 0}
                <div class="mt-4 flex flex-wrap gap-2">
                  {#each detail.tags as tag}
                    <span class="inline-flex items-center px-2 py-1 rounded text-xs font-medium bg-gray-100 text-gray-800">
                      {tag}
                    </span>
                  {/each}
                </div>
              {/if}
            </div>
          {/each}
        </div>
      {:else}
        <div class="text-center py-12">
          <svg class="w-16 h-16 text-gray-300 mx-auto mb-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
          </svg>
          <p class="text-gray-500">
            Cliquez sur "Afficher les détails" pour voir la correction question par question
          </p>
        </div>
      {/if}
    </div>

    <!-- Call to action -->
    <div class="bg-gradient-to-r from-indigo-500 to-blue-600 rounded-2xl shadow-xl p-8 text-center text-white">
      <h2 class="text-2xl font-bold mb-4">
        Prêt pour plus de défis ?
      </h2>
      <p class="mb-6 opacity-90">
        Créez un compte gratuit pour sauvegarder vos résultats, accéder à plus de questions
        et suivre votre progression.
      </p>
      <div class="flex flex-col sm:flex-row gap-4 justify-center">
        <a
          href="/register"
          class="px-8 py-3 bg-white text-indigo-600 font-semibold rounded-lg hover:bg-gray-100 transition"
        >
          Créer un compte gratuit
        </a>
        <a
          href="/tests"
          class="px-8 py-3 border-2 border-white text-white font-semibold rounded-lg hover:bg-white/10 transition"
        >
          Continuer en mode démo
        </a>
      </div>
    </div>
  </div>
</div>