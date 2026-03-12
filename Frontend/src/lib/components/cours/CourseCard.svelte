<script lang="ts">
  import type { CoursResponse } from '$lib/types/cours';
  
  export let cours: CoursResponse;
  
  const getDifficultyColor = (level: string) => {
    switch (level) {
      case 'debutant': return 'bg-gradient-to-r from-green-50 to-emerald-50 border border-green-200 text-green-700';
      case 'intermediaire': return 'bg-gradient-to-r from-amber-50 to-orange-50 border border-amber-200 text-amber-700';
      case 'avance': return 'bg-gradient-to-r from-rose-50 to-pink-50 border border-rose-200 text-rose-700';
      default: return 'bg-gradient-to-r from-gray-50 to-slate-50 border border-gray-200 text-gray-700';
    }
  };
  
  const getDurationText = (minutes: number) => {
    if (minutes < 60) return `${minutes} min`;
    const hours = Math.floor(minutes / 60);
    const remainingMinutes = minutes % 60;
    return remainingMinutes > 0 
      ? `${hours}h ${remainingMinutes}min` 
      : `${hours}h`;
  };
</script>

<style>
  .line-clamp-1 {
    overflow: hidden;
    display: -webkit-box;
    -webkit-box-orient: vertical;
    -webkit-line-clamp: 1;
  }
  
  .line-clamp-2 {
    overflow: hidden;
    display: -webkit-box;
    -webkit-box-orient: vertical;
    -webkit-line-clamp: 2;
  }
  
  /* Smooth card entrance animation */
  @keyframes fadeInUp {
    from {
      opacity: 0;
      transform: translateY(10px);
    }
    to {
      opacity: 1;
      transform: translateY(0);
    }
  }
  
  div {
    animation: fadeInUp 0.3s ease-out;
  }
</style>

<div class="group p-6 bg-white rounded-2xl shadow-lg hover:shadow-2xl transition-all duration-300 overflow-hidden border border-gray-100 hover:border-blue-200 transform hover:-translate-y-1">
  <!-- Card Header with subtle gradient -->
  <!-- Title and Description -->
  <div class="mb-5">
    <div class="flex items-start justify-between gap-3 mb-3">
      <div class="flex-1 min-w-0">
        <h3 class="font-bold text-gray-900 text-xl mb-2 line-clamp-1 group-hover:text-blue-600 transition-colors">
          {cours.titre}
        </h3>
        {#if cours.description}
          <p class="text-gray-600 text-sm leading-relaxed line-clamp-2">
            {cours.description}
          </p>
        {/if}
      </div>        
    </div>
    
    <!-- Stats Row -->
    <div class="flex items-center gap-4 text-sm text-gray-500 mb-4">
      {#if cours.duree_estimee_minutes}
        <div class="flex items-center gap-1.5">
          <svg class="w-4 h-4 text-blue-500" fill="currentColor" viewBox="0 0 20 20">
            <path fill-rule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm1-12a1 1 0 10-2 0v4a1 1 0 00.293.707l2.828 2.829a1 1 0 101.415-1.415L11 9.586V6z" clip-rule="evenodd" />
          </svg>
          <span>{getDurationText(cours.duree_estimee_minutes)}</span>
        </div>
      {/if}        
    </div>
  </div>
  
  <!-- Tags and Badges -->
  <div class="mb-6">
    <div class="flex flex-wrap gap-2 mb-3">
      <!-- Difficulty Badge -->
      <span class="px-3 py-1.5 text-xs font-medium rounded-lg {getDifficultyColor(cours.niveau_difficulte)}">
        {cours.niveau_difficulte.charAt(0).toUpperCase() + cours.niveau_difficulte.slice(1)}
      </span>
      
      <!-- Matière Badge -->
      {#if cours.matiere}
        <span class="px-3 py-1.5 text-xs font-medium rounded-lg bg-gradient-to-r from-purple-50 to-violet-50 border border-purple-200 text-purple-700">
          {cours.matiere}
        </span>
      {/if}
    </div>
    
    <!-- Tags -->
    {#if cours.tags && Object.keys(cours.tags).length > 0}
      <div class="flex flex-wrap gap-1.5">
        {#each cours.tags as tag}
          <span class="px-2.5 py-1 text-xs rounded-lg bg-gradient-to-r from-blue-50 to-sky-50 border border-blue-200 text-blue-600">
            #{tag}
          </span>
        {/each}
        {#if Object.keys(cours.tags).length > 3}
          <span class="px-2.5 py-1 text-xs rounded-lg bg-gradient-to-r from-gray-50 to-slate-50 border border-gray-200 text-gray-500">
            +{Object.keys(cours.tags).length - 3}
          </span>
        {/if}
      </div>
    {/if}
  </div>
      
  <!-- Actions -->
  <div class="flex gap-3">
    <a
      href="/cours/{cours.id_cours}"
      class="flex-1 px-4 py-3 bg-gradient-to-r from-blue-600 to-blue-700 hover:from-blue-700 hover:to-blue-800 text-white text-sm font-semibold rounded-xl text-center transition-all duration-300 shadow-md hover:shadow-lg transform hover:-translate-y-0.5 flex items-center justify-center gap-2"
    >
      <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M14.752 11.168l-3.197-2.132A1 1 0 0010 9.87v4.263a1 1 0 001.555.832l3.197-2.132a1 1 0 000-1.664z" />
        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
      </svg>
      Voir le cours
    </a>
  </div>
</div>
