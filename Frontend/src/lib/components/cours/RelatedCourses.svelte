<!-- src/lib/components/cours/RelatedCourses.svelte -->
<script lang="ts">
  import CourseCard from './CourseCard.svelte';
  import type { CoursResponse } from '$lib/types/cours';
  
  export let courses: CoursResponse[] = [];
  export let loading = false;
</script>

<div>
  <h3 class="text-xl font-bold text-gray-800 mb-6">Cours similaires</h3>
  
  {#if loading}
    <div class="space-y-4">
      {#each [1, 2, 3] as i}
        <div class="bg-gray-100 rounded-xl h-24 animate-pulse"></div>
      {/each}
    </div>
  {:else if courses.length === 0}
    <div class="text-center py-8 bg-gray-50 rounded-xl">
      <p class="text-gray-600">Aucun cours similaire trouvé.</p>
    </div>
  {:else}
    <div class="space-y-4">
      {#each courses as course}
        <a 
          href={`/cours/${course.id_cours}`}
          class="block p-4 bg-white rounded-lg border border-gray-200 hover:shadow-md transition-shadow"
        >
          <div class="flex items-start space-x-3">
            <div class="flex-1 min-w-0">
              <h4 class="font-medium text-gray-900 truncate">{course.titre}</h4>
              <div class="mt-1 flex items-center space-x-2">
                <span class="inline-flex items-center px-2 py-0.5 rounded text-xs font-medium bg-blue-100 text-blue-800">
                  {course.matiere}
                </span>
                <span class="inline-flex items-center px-2 py-0.5 rounded text-xs font-medium bg-gray-100 text-gray-800">
                  {course.niveau_difficulte}
                </span>
              </div>
              {#if course.description}
                <p class="mt-2 text-sm text-gray-600 line-clamp-2">
                  {course.description}
                </p>
              {/if}
            </div>
          </div>
        </a>
      {/each}
    </div>
  {/if}
</div>