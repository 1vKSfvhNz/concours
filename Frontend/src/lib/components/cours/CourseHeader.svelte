<script lang="ts">
  import type { CoursResponse } from '$lib/types/cours';
  import { coursStore } from '$lib/stores/cours';
  import { progressionStore } from '$lib/stores/progression';
  
  export let cours: CoursResponse;
  
  const getDifficultyIcon = (level: string) => {
    switch (level) {
      case 'debutant': return '🟢';
      case 'intermediaire': return '🟡';
      case 'avance': return '🔴';
      default: return '⚪';
    }
  };
</script>

<div class="rounded-xl bg-gradient-to-br from-blue-900 via-indigo-800 to-purple-900 text-white">
  <div class="container mx-auto px-4 py-12">
    <!-- Breadcrumb -->
    <nav class="flex items-center text-sm text-blue-100 mb-6">
      <a href="/cours_index" class="hover:text-white transition-colors duration-200">Cours</a>
      <span class="mx-2">›</span>
      <span class="text-white font-semibold truncate max-w-xs md:max-w-md">{cours.titre}</span>
    </nav>
    
    <!-- Course Info -->
    <div class="flex flex-col lg:flex-row lg:items-start justify-between gap-8">
      <div class="flex-1">
        <h1 class="text-4xl md:text-5xl font-bold mb-4 tracking-tight">{cours.titre}</h1>
        
        {#if cours.description}
          <p class="text-blue-50 text-lg md:text-xl mb-8 max-w-3xl leading-relaxed opacity-90">
            {cours.description}
          </p>
        {/if}
        
        <div class="flex flex-wrap gap-4 md:gap-6">
          <div class="flex items-center gap-3 bg-white/10 backdrop-blur-sm px-4 py-3 rounded-xl">
            <svg class="w-6 h-6 text-blue-200" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z" />
            </svg>
            <span class="font-medium">{cours.duree_estimee_minutes} min</span>
          </div>
          
          <div class="flex items-center gap-3 bg-white/10 backdrop-blur-sm px-4 py-3 rounded-xl">
            <span class="text-xl">{getDifficultyIcon(cours.niveau_difficulte)}</span>
            <span class="font-medium capitalize">{cours.niveau_difficulte}</span>
          </div>
        </div>
      </div>
    </div>
  </div>
</div>