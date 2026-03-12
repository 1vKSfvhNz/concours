<script lang="ts">
  import { onMount } from 'svelte';
  import { authStore } from '$lib/stores/auth';
  import { progressionStore } from '$lib/stores/progression';
  import { goto } from '$app/navigation';
  import LoadingSpinner from '$lib/components/ui/LoadingSpinner.svelte';

  // Variables d'état réactives
  let period = $state<'day' | 'week' | 'month'>('week');
  let isLoading = $state(false);

  // Variable dérivée pour un accès plus simple (Svelte 5)
  let dashboard = $derived($progressionStore.dashboardData);

  localStorage.removeItem('historique/id_concours');
  localStorage.removeItem('historique/id_cycle');
  localStorage.removeItem('historique/date_passage');
  
  onMount(async () => {
    if (!authStore.isAuthenticated) {
      goto('/auth/login');
      return;
    }
    
    isLoading = true;
    try {
      await progressionStore.fetchDashboardData(period);
      await Promise.all([
        progressionStore.fetchProgressions(),
        progressionStore.fetchHistoriqueExamens()
      ]);
    } catch (error) {
      console.error('Erreur chargement dashboard:', error);
    } finally {
      isLoading = false;
    }
  });
  
  const handlePeriodChange = async (newPeriod: 'day' | 'week' | 'month') => {
    period = newPeriod;
    isLoading = true;
    try {
      await progressionStore.fetchDashboardData(period);
    } catch (error) {
      console.error('Erreur changement période:', error);
    } finally {
      isLoading = false;
    }
  };
  
  const formatDate = (dateString: string) => {
    return new Date(dateString).toLocaleDateString('fr-FR', {
      day: 'numeric',
      month: 'short'
    });
  };

  const getActivityLink = (activity: any) => {
    if (activity.type === 'cours') {
      return activity.cours_id ? `/cours/parcours/${activity.cours_id}/contenu` : '#';
    } else if (activity.type === 'examen') {
      localStorage.setItem('Path', 'progression');
      return `/examen/resultats/${activity.examen_uuid}`;
    }
    return '#';
  };
</script>

<svelte:head>
  <title>Tableau de bord - Plateforme d'apprentissage</title>
  <meta name="description" content="Suivez votre progression, statistiques et activités récentes." />
</svelte:head>

<div class="progression-dashboard">
  <!-- En-tête -->
  <div class="relative">
    <div class="absolute inset-0 bg-gradient-to-r from-blue-500 via-cyan-500 to-teal-500 opacity-95"></div>
    <div class="relative z-10 pt-12 pb-20 px-4 sm:px-6 lg:px-8">
      <div class="max-w-7xl mx-auto">
        <div class="flex flex-col lg:flex-row items-center justify-between gap-8">
          <div class="text-center lg:text-left">
            <h1 class="text-4xl md:text-5xl font-bold text-white mb-4">Tableau de bord</h1>
            <p class="text-xl text-blue-100 max-w-2xl">Suivez votre progression en temps réel</p>
          </div>

          <!-- Sélecteur de période -->
          <div class="inline-flex bg-gradient-to-br from-gray-50 to-white p-2 rounded-2xl shadow-lg border border-gray-100">
            <!-- svelte-ignore event_directive_deprecated -->
            <button
              class={`px-6 py-3 rounded-xl font-medium transition-all ${
                period === 'day' 
                  ? 'bg-gradient-to-r from-blue-600 to-blue-700 text-white shadow-lg' 
                  : 'text-gray-600 hover:text-gray-900 hover:bg-gray-100'
              }`}
              on:click={() => handlePeriodChange('day')}
            >
              <span class="mr-2">☀️</span> Jour
            </button>
            <!-- svelte-ignore event_directive_deprecated -->
            <button
              class={`px-6 py-3 rounded-xl font-medium transition-all ${
                period === 'week' 
                  ? 'bg-gradient-to-r from-blue-600 to-blue-700 text-white shadow-lg' 
                  : 'text-gray-600 hover:text-gray-900 hover:bg-gray-100'
              }`}
              on:click={() => handlePeriodChange('week')}
            >
              <span class="mr-2">📅</span> Semaine
            </button>
            <!-- svelte-ignore event_directive_deprecated -->
            <button
              class={`px-6 py-3 rounded-xl font-medium transition-all ${
                period === 'month' 
                  ? 'bg-gradient-to-r from-blue-600 to-blue-700 text-white shadow-lg' 
                  : 'text-gray-600 hover:text-gray-900 hover:bg-gray-100'
              }`}
              on:click={() => handlePeriodChange('month')}
            >
              <span class="mr-2">📆</span> Mois
            </button>
          </div>
        </div>
      </div>
    </div>
  </div>

  <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 -mt-8 relative z-20">
    {#if isLoading}
      <div class="flex justify-center items-center h-96">
        <LoadingSpinner size="large" />
        <span class="ml-3 text-gray-600">Chargement de vos données...</span>
      </div>
    {:else}
      <!-- Cartes de statistiques -->
      <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
        <!-- Cours terminés -->
        <div class="bg-gradient-to-br from-white to-blue-50 rounded-2xl border border-blue-100 p-6 shadow-lg hover:shadow-xl">
          <div class="flex items-center mb-4">
            <div class="w-12 h-12 bg-gradient-to-r from-blue-100 to-blue-200 rounded-xl flex items-center justify-center mr-4">
              <span class="text-2xl">📚</span>
            </div>
            <div>
              <h3 class="text-sm font-semibold text-gray-600 uppercase tracking-wide">Cours terminés</h3>
              <p class="text-3xl font-bold text-gray-900 mt-1">{dashboard?.total_cours_termines ?? 0}</p>
            </div>
          </div>
          <div class="text-sm text-blue-600 font-medium">
            Sur {dashboard?.total_cours_commences ?? 0} commencés
          </div>
        </div>

        <!-- Examens passés -->
        <div class="bg-gradient-to-br from-white to-purple-50 rounded-2xl border border-purple-100 p-6 shadow-lg hover:shadow-xl">
          <div class="flex items-center mb-4">
            <div class="w-12 h-12 bg-gradient-to-r from-purple-100 to-purple-200 rounded-xl flex items-center justify-center mr-4">
              <span class="text-2xl">📝</span>
            </div>
            <div>
              <h3 class="text-sm font-semibold text-gray-600 uppercase tracking-wide">Examens passés</h3>
              <p class="text-3xl font-bold text-gray-900 mt-1">{dashboard?.total_examens_passes ?? 0}</p>
            </div>
          </div>
          <div class="text-sm text-purple-600 font-medium">
            {dashboard?.pourcentage_reussite_global?.toFixed(1) ?? '0'}% de réussite
          </div>
        </div>

        <!-- Score moyen -->
        <div class="bg-gradient-to-br from-white to-green-50 rounded-2xl border border-green-100 p-6 shadow-lg hover:shadow-xl">
          <div class="flex items-center mb-4">
            <div class="w-12 h-12 bg-gradient-to-r from-green-100 to-green-200 rounded-xl flex items-center justify-center mr-4">
              <span class="text-2xl">📊</span>
            </div>
            <div>
              <h3 class="text-sm font-semibold text-gray-600 uppercase tracking-wide">Score moyen</h3>
              <p class="text-3xl font-bold text-gray-900 mt-1">
                {(dashboard?.score_moyen ?? 0).toFixed(1)}<span class="text-lg text-gray-600">%</span>
              </p>
            </div>
          </div>
          <div class="text-sm text-green-600 font-medium">
            Meilleur score : {dashboard?.meilleur_score ?? 0}%
          </div>
        </div>
      </div>

      <!-- Activité récente -->
      {#if dashboard?.activite_recente.cours?.length || dashboard?.activite_recente.examens?.length}
        <div class="mb-12">
          <h2 class="text-2xl font-bold text-gray-900 mb-6">Activité récente</h2>
          <div class="grid grid-cols-1 lg:grid-cols-2 gap-6">
            {#if dashboard.activite_recente.cours?.length}
              <div class="bg-white rounded-2xl border border-gray-200 shadow-lg overflow-hidden">
                <div class="bg-gradient-to-r from-blue-50 to-indigo-50 px-6 py-4 border-b border-blue-100">
                  <h3 class="text-lg font-semibold text-blue-900">Cours récents</h3>
                </div>
                <div class="divide-y divide-gray-100">
                  {#each dashboard.activite_recente.cours.slice(0, 5) as coursActivite}
                    <a href={getActivityLink({ type: 'cours', id: coursActivite.id, cours_id: coursActivite.cours_id })} class="block px-6 py-4 hover:bg-blue-50">
                      <div class="flex items-center justify-between">
                        <div>
                          <p class="font-medium text-gray-900">{coursActivite.cours_titre}</p>
                          <p class="text-sm text-gray-500 mt-1">Progression : {coursActivite.pourcentage}%</p>
                        </div>
                        <div class="text-right text-sm text-gray-400">{formatDate(coursActivite.date)}</div>
                      </div>
                      <div class="w-full bg-gray-200 rounded-full h-1.5 mt-2">
                        <div class="bg-blue-600 h-1.5 rounded-full" style="width: {coursActivite.pourcentage}%"></div>
                      </div>
                    </a>
                  {/each}
                </div>
              </div>
            {/if}

            {#if dashboard.activite_recente.examens?.length}
              <div class="bg-white rounded-2xl border border-gray-200 shadow-lg overflow-hidden">
                <div class="bg-gradient-to-r from-purple-50 to-pink-50 px-6 py-4 border-b border-purple-100">
                  <h3 class="text-lg font-semibold text-purple-900">Examens récents</h3>
                </div>
                <div class="divide-y divide-gray-100">
                  {#each dashboard.activite_recente.examens.slice(0, 5) as examenActivite}
                    <a href={getActivityLink({ type: 'examen', examen_uuid: examenActivite.uuid })} class="block px-6 py-4 hover:bg-purple-50">
                      <div class="flex items-center justify-between">
                        <div>
                          <p class="font-medium text-gray-900">{examenActivite.type_concours}</p>
                          <p class="text-sm text-gray-500 mt-1">Score : {examenActivite.score} / {examenActivite.total_questions}</p>
                        </div>
                        <div class="text-right">
                          <span class="inline-block px-2 py-1 text-xs font-medium rounded-full bg-purple-100 text-purple-800">
                            {((examenActivite.score / examenActivite.total_questions) * 100).toFixed(0)}%
                          </span>
                          <div class="text-sm text-gray-400 mt-1">{formatDate(examenActivite.date)}</div>
                        </div>
                      </div>
                    </a>
                  {/each}
                </div>
              </div>
            {/if}
          </div>
        </div>
      {/if}

      <!-- Recommandations -->
      {#if dashboard?.recommandations?.length}
        <div class="mb-12">
          <h2 class="text-2xl font-bold text-gray-900 mb-6">Recommandations pour vous</h2>
          <div class="grid grid-cols-1 md:grid-cols-3 gap-6">
            {#each dashboard.recommandations.slice(0, 3) as rec}
              <div class="bg-gradient-to-br from-white to-amber-50 rounded-2xl border border-amber-100 p-6 shadow-lg hover:shadow-xl">
                <div class="flex items-center mb-4">
                  <div class="w-10 h-10 bg-amber-100 rounded-lg flex items-center justify-center mr-3">
                    <span class="text-xl">📌</span>
                  </div>
                  <h3 class="font-semibold text-gray-900">{rec.titre || 'Recommandation'}</h3>
                </div>
                <p class="text-gray-600 text-sm mb-4">{rec.description || 'Continuez sur votre lancée !'}</p>
                <a href={rec.lien || '#'} class="inline-flex items-center text-amber-600 font-medium hover:text-amber-700">
                  Voir le cours
                  <svg class="w-4 h-4 ml-1" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 5l7 7-7 7" />
                  </svg>
                </a>
              </div>
            {/each}
          </div>
        </div>
      {/if}
    {/if}
  </div>
</div>

<style>
  .progression-dashboard {
    min-height: 100vh;
    background: linear-gradient(to bottom, #f8fafc 0%, #ffffff 100%);
    padding-bottom: 4rem;
  }
  @keyframes fadeInUp {
    from { opacity: 0; transform: translateY(20px); }
    to { opacity: 1; transform: translateY(0); }
  }
  .bg-gradient-to-br {
    animation: fadeInUp 0.6s ease-out;
  }
  button, a {
    transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
  }
  .shadow-lg { box-shadow: 0 10px 25px -5px rgba(0,0,0,0.1), 0 10px 10px -5px rgba(0,0,0,0.04); }
  .shadow-xl { box-shadow: 0 20px 25px -5px rgba(0,0,0,0.1), 0 10px 10px -5px rgba(0,0,0,0.04); }
  @media (max-width: 768px) {
    .grid { grid-template-columns: 1fr; }
    .flex { flex-direction: column; gap: 1rem; }
  }
</style>