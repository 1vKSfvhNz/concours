<!-- src/routes/cours/[id]/+page.svelte -->
<script lang="ts">
  import { onMount } from 'svelte';
  import { coursStore } from '$lib/stores/cours';
  import CourseHeader from '$lib/components/cours/CourseHeader.svelte';
  import CourseProgress from '$lib/components/cours/CourseProgress.svelte';
  import RelatedCourses from '$lib/components/cours/RelatedCourses.svelte';
  import LoadingSpinner from '$lib/components/ui/LoadingSpinner.svelte';
  import Alert from '$lib/components/ui/Alert.svelte';

  export let data;

  let coursId: number = data.coursId;
  let isLoading = false;
  let similarCoursesLoading = false;
  let similarCourses: any[] = [];

  // Charger le cours au montage
  onMount(() => {
    if (coursId) {
      loadCours();
    }
  });

  // Réagir aux changements de coursId
  $: {
    if (coursId && coursId !== data.coursId) {
      coursId = data.coursId;
      loadCours();
    }
  }

  async function loadCours() {
    if (!coursId) return;
    
    isLoading = true;
    try {
      await coursStore.fetchCoursById(coursId);
      
      // Charger les cours similaires uniquement si le cours a été chargé avec succès
      if ($coursStore.currentCours) {
        await loadSimilarCourses();
      }
    } catch (error) {
      console.error('Erreur lors du chargement du cours:', error);
    } finally {
      isLoading = false;
    }
  }

  async function loadSimilarCourses() {
    if (!$coursStore.currentCours?.matiere) return;
    
    similarCoursesLoading = true;
    try {
      // Utiliser la méthode du store pour charger les cours par matière
      const response = await coursStore.fetchCoursesByMatiere(
        $coursStore.currentCours.matiere,
        1,
        4 // Limite à 4 cours similaires
      );
      
      // Filtrer pour exclure le cours actuel
      if (response && response.data) {
        similarCourses = response.data.filter((cours: any) => cours.id_cours !== coursId);
      } else {
        similarCourses = [];
      }
    } catch (error) {
      console.error('Erreur lors du chargement des cours similaires:', error);
      similarCourses = [];
    } finally {
      similarCoursesLoading = false;
    }
  }
</script>

<div class="min-h-screen w-full bg-gradient-to-b from-gray-50 to-sky-200">
  <div class="text-center mt-4 mb-6">
    <a
      href="/cours_index"
      class="inline-flex items-center justify-center gap-2 px-8 py-3 border-2 border-gray-600 text-gray-600 font-semibold rounded-lg hover:bg-gray-50 transition"
    >
      <span aria-hidden="true">📚</span>
      <span>Retour aux cours</span>
    </a>
  </div>

  <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
    {#if $coursStore.loading || isLoading}
      <div class="flex justify-center items-center min-h-[60vh]">
        <div class="text-center space-y-4">
          <LoadingSpinner size="large" />
          <p class="text-gray-600 font-medium">Chargement du cours...</p>
        </div>
      </div>
    {:else if $coursStore.error}
      <div class="flex justify-center items-center min-h-[60vh]">
        <div class="max-w-md w-full">
          <Alert 
            type="error" 
            message="Impossible de charger le cours. Veuillez réessayer."
          />
        </div>
      </div>
    {:else if $coursStore.currentCours}
      <div class="space-y-10">
        <!-- En-tête du cours -->
        <div class="bg-gradient-to-r from-blue-600 to-indigo-700 rounded-2xl shadow-xl overflow-hidden">
          <CourseHeader cours={$coursStore.currentCours} />
        </div>

        <!-- Progression -->
        <div class="bg-white rounded-2xl shadow-lg p-6 border border-gray-100">
          <CourseProgress courseId={coursId} />
        </div>

        <!-- Cours similaires -->
        {#if similarCourses.length > 0 && !similarCoursesLoading}
          <div class="bg-white rounded-2xl shadow-lg p-8 border border-gray-100">
            <h2 class="text-2xl font-bold text-gray-900 mb-6 pb-4 border-b border-gray-200">
              <span class="text-blue-600">📚</span> Cours similaires
            </h2>
            <RelatedCourses courses={similarCourses} />
          </div>
        {:else if similarCoursesLoading}
          <div class="bg-white rounded-2xl shadow-lg p-8 border border-gray-100">
            <div class="flex items-center space-x-3">
              <LoadingSpinner size="medium" />
              <p class="text-gray-600">Chargement des cours similaires...</p>
            </div>
          </div>
        {/if}
      </div>
    {/if}
  </div>
</div>