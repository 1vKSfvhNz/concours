<script lang="ts">
  import { onMount } from 'svelte';
  import { goto } from '$app/navigation';
  import { progressionStore } from '$lib/stores/progression';
  import type { ProgressionCoursResponse } from '$lib/types/progression';
  
  export let courseId: number;
  
  let progress = 0;
  let isStarted = false;
  let isLoading = true;
  let progressionData: ProgressionCoursResponse | null = null;
  let badge: { text: string; class: string } | null = null;
  
  // Fonction pour mettre à jour le badge
  function updateBadge() {
    if (progress === 100) {
      badge = {
        text: 'Terminé',
        class: 'bg-green-100 text-green-800'
      };
    } else if (progress > 0) {
      badge = {
        text: 'En cours',
        class: 'bg-blue-100 text-blue-800'
      };
    } else {
      badge = null;
    }
  }
  
  function getStatusIcon(isTermine: boolean, statut: string) {
    if (isTermine) {
      return { color: 'bg-green-500', text: 'Cours terminé' };
    } else if (statut === 'en_cours') {
      return { color: 'bg-blue-500', text: 'Cours en cours' };
    } else {
      return { color: 'bg-gray-300', text: 'Non commencé' };
    }
  }
  
  // Fonction unique pour naviguer vers le contenu du cours
  function navigateToContent() {
    goto(`/cours/parcours/${courseId}/contenu?page=0&limit=5`);
  }
  
  onMount(async () => {
    try {
      console.log('Début du chargement de la progression pour le cours:', courseId);
      // Récupérer la progression réelle depuis l'API
      progressionData = await progressionStore.fetchProgressionByCoursId(courseId);
      console.log('Données de progression récupérées:', progressionData);
      
      if (progressionData) {
        progress = progressionData.pourcentage_completion || 0;
        isStarted = progressionData.statut ? progressionData.statut.toLowerCase() !== 'non_commence' : false;
        console.log('Progression mise à jour:', { progress, isStarted, statut: progressionData.statut });
      }
      updateBadge();
    } catch (error: any) {
      // En cas d'erreur (cours non commencé ou autre erreur)
      console.log('Cours non commencé ou erreur de chargement:', error.message);
      progress = 0;
      isStarted = false;
      updateBadge();
    } finally {
      isLoading = false;
      console.log('Chargement terminé, isLoading =', isLoading);
    }
  });
</script>

<div class="bg-white rounded-xl shadow p-6">
  <h3 class="text-lg font-bold text-gray-800 mb-4">Votre progression</h3>
  
  {#if isLoading}
    <div class="flex justify-center py-4">
      <div class="animate-spin rounded-full h-6 w-6 border-b-2 border-blue-500"></div>
    </div>
  {:else}
    <!-- Progress Bar -->
    <div class="mb-6">
      <div class="flex justify-between items-center mb-2">
        <span class="text-sm font-medium text-gray-700">Progression</span>
        <span class="text-sm font-bold text-blue-600">{progress}%</span>
      </div>
      <div class="w-full bg-gray-200 rounded-full h-3">
        <div
          class="bg-blue-600 h-3 rounded-full transition-all duration-500"
          style="width: {progress}%"
        ></div>
      </div>
    </div>
    
    <!-- Status -->
    <div class="space-y-4">
      <div class="flex items-center justify-between">
        <div class="flex items-center gap-2">
          <div class="w-3 h-3 {getStatusIcon(progressionData?.is_termine || false, progressionData?.statut || '').color} rounded-full"></div>
          <span class="text-sm text-gray-700"> Cours </span>
        </div>

        {#if badge}
          <span class="px-3 py-1 {badge.class} text-xs font-medium rounded-full">
            {badge.text}
          </span>
        {/if}
      </div>
      
      <!-- Additional Stats (if available) -->
      {#if progressionData?.date_debut}
        <div class="flex items-center justify-between text-sm text-gray-600">
          <span>Date de début:</span>
          <span class="font-medium">
            {new Date(progressionData.date_debut).toLocaleDateString('fr-FR')}
          </span>
        </div>
      {/if}
      
      {#if progressionData?.date_fin}
        <div class="flex items-center justify-between text-sm text-gray-600">
          <span>Date de fin:</span>
          <span class="font-medium">
            {new Date(progressionData.date_fin).toLocaleDateString('fr-FR')}
          </span>
        </div>
      {/if}
      
      <!-- Actions -->
      <div class="space-y-2">
        <button
          class="w-full px-4 py-3 bg-blue-600 text-white font-medium rounded-lg hover:bg-blue-700 transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
          on:click={navigateToContent}
          disabled={isLoading}
        >
          {#if !progressionData}
            {isLoading ? 'Démarrage en cours...' : 'Commencer le cours'}
          {:else if progress < 100}
            Continuer le cours
          {:else}
            Voir le cours
          {/if}
        </button>
        
        {#if progress === 100 && progressionData?.date_fin}
          <div class="text-center p-3 bg-green-50 border border-green-200 rounded-lg">
            <p class="text-green-800 font-medium mb-2">🎉 Cours terminé !</p>
            <p class="text-sm text-green-600">
              Terminé le {new Date(progressionData.date_fin).toLocaleDateString('fr-FR')}
            </p>
          </div>
        {/if}
      </div>
    </div>
  {/if}
</div>