<script lang="ts">
  import type { StatistiquesExamen } from '$lib/types/examen';

  export let stats: StatistiquesExamen;
</script>

<div class="bg-white rounded-xl shadow p-6">
  <div class="mb-6">
    <h3 class="text-xl font-bold text-gray-800 mb-2">Résumé des stats</h3>
    <p class="text-gray-600">Vos performances aux examens et simulations</p>
  </div>

  <!-- Cartes de stats -->
  <div class="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-4">
    <!-- Total examens passés -->
    <div class="text-center p-4 bg-blue-50 rounded-lg">
      <div class="text-2xl font-bold text-blue-600 mb-1">
        {stats.total_examens_passes}
      </div>
      <div class="text-sm text-blue-800">Examens passés</div>
    </div>

    <!-- Score moyen (supposé sur 20, sinon ajustez le suffixe) -->
    <div class="text-center p-4 bg-green-50 rounded-lg">
      <div class="text-2xl font-bold text-green-600 mb-1">
        {stats.score_moyen.toFixed(1)}/20
      </div>
      <div class="text-sm text-green-800">Moyenne générale</div>
    </div>

    <!-- Meilleur score -->
    <div class="text-center p-4 bg-purple-50 rounded-lg">
      <div class="text-2xl font-bold text-purple-600 mb-1">
        {(stats.meilleur_score / 5).toFixed(1)}/20
      </div>
      <div class="text-sm text-purple-800">Meilleur score</div>
    </div>

    <!-- Temps moyen (secondes → minutes) -->
    <div class="text-center p-4 bg-yellow-50 rounded-lg">
      <div class="text-2xl font-bold text-yellow-600 mb-1">
        {Math.round(stats.temps_moyen_secondes / 60)} min
      </div>
      <div class="text-sm text-yellow-800">Temps moyen</div>
    </div>

    <!-- Nombre de thèmes maîtrisés -->
    <div class="text-center p-4 bg-emerald-50 rounded-lg">
      <div class="text-2xl font-bold text-emerald-600 mb-1">
        {stats.themes_maitrises.length}
      </div>
      <div class="text-sm text-emerald-800">Thèmes maîtrisés</div>
    </div>

    <!-- Nombre de thèmes à travailler -->
    <div class="text-center p-4 bg-amber-50 rounded-lg">
      <div class="text-2xl font-bold text-amber-600 mb-1">
        {stats.themes_a_travailler.length}
      </div>
      <div class="text-sm text-amber-800">Points à améliorer</div>
    </div>
  </div>

  <!-- Détail des thèmes -->
  <div class="mt-8 grid grid-cols-1 md:grid-cols-2 gap-6">
    <!-- Thèmes maîtrisés -->
    <div>
      <h4 class="font-bold text-gray-800 mb-4 flex items-center gap-2">
        <span class="w-2 h-2 bg-green-500 rounded-full"></span>
        Thèmes maîtrisés
      </h4>
      {#if stats.themes_maitrises.length > 0}
        <ul class="space-y-2">
          {#each stats.themes_maitrises as theme}
            <li class="flex items-center gap-2 text-gray-700">
              <svg class="w-4 h-4 text-green-600 flex-shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M5 13l4 4L19 7" />
              </svg>
              {theme}
            </li>
          {/each}
        </ul>
      {:else}
        <p class="text-gray-500 italic">Aucun thème maîtrisé pour le moment</p>
      {/if}
    </div>

    <!-- Thèmes à travailler -->
    <div>
      <h4 class="font-bold text-gray-800 mb-4 flex items-center gap-2">
        <span class="w-2 h-2 bg-red-500 rounded-full"></span>
        Points à améliorer
      </h4>
      {#if stats.themes_a_travailler.length > 0}
        <ul class="space-y-2">
          {#each stats.themes_a_travailler as theme}
            <li class="flex items-center gap-2 text-gray-700">
              <svg class="w-4 h-4 text-red-600 flex-shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-2.5L13.732 4c-.77-.833-1.998-.833-2.732 0L4.732 16.5c-.77.833.192 2.5 1.732 2.5z" />
              </svg>
              {theme}
            </li>
          {/each}
        </ul>
      {:else}
        <p class="text-gray-500 italic">Aucun point critique, continuez ainsi !</p>
      {/if}
    </div>
  </div>
</div>