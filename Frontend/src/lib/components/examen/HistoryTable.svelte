<script lang="ts">
  import type { ExamenHistorique } from '$lib/types/examen';

  export let historique: ExamenHistorique[] = [];
  // ✅ Prop callback au lieu de createEventDispatcher
  export let onDetails: (examen: ExamenHistorique) => void = () => {};

  function formaterDate(dateString: string): string {
    const date = new Date(dateString);
    return date.toLocaleDateString('fr-FR', {
      day: '2-digit',
      month: '2-digit',
      year: 'numeric',
      hour: '2-digit',
      minute: '2-digit'
    });
  }

  function getScoreColor(pourcentage: number): string {
    if (pourcentage >= 80) return 'text-green-600';
    if (pourcentage >= 60) return 'text-yellow-600';
    return 'text-red-600';
  }
</script>

<div class="overflow-x-auto">
  <table class="min-w-full divide-y divide-gray-200">
    <thead class="bg-gray-50">
      <tr>
        <th scope="col" class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
          Concours
        </th>
        <th scope="col" class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
          Cycle
        </th>
        <th scope="col" class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
          Mode
        </th>
        <th scope="col" class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
          Date
        </th>
        <th scope="col" class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
          Score
        </th>
        <th scope="col" class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
          Durée
        </th>
        <th scope="col" class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
          Actions
        </th>
      </tr>
    </thead>
    <tbody class="bg-white divide-y divide-gray-200">
      {#each historique as examen}
        <tr class="hover:bg-gray-50">
          <td class="px-6 py-4 whitespace-nowrap text-sm font-medium text-gray-900">
            {examen.type_concours}
          </td>
          <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-700">
            {examen.cycle}
          </td>
          <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-700">
            {#if examen.mode === 'examen'}
              <span class="px-2 py-1 text-xs rounded-full bg-blue-100 text-blue-800">Examen</span>
            {:else}
              <span class="px-2 py-1 text-xs rounded-full bg-purple-100 text-purple-800">Simulation</span>
            {/if}
          </td>
          <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-700">
            {formaterDate(examen.date_passage)}
          </td>
          <td class="px-6 py-4 whitespace-nowrap text-sm">
            <span class="font-bold {getScoreColor(examen.pourcentage)}">
              {examen.score}/{examen.total_questions}
            </span>
            <span class="text-gray-500 ml-2">
              ({examen.pourcentage}%)
            </span>
          </td>
          <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-700">
            {examen.duree}
          </td>
          <td class="px-6 py-4 whitespace-nowrap text-sm font-medium">
            <button
              on:click={() => onDetails(examen)}
              class="text-blue-600 hover:text-blue-900"
            >
              Détails
            </button>
          </td>
        </tr>
      {/each}
    </tbody>
  </table>
</div>

{#if historique.length === 0}
  <div class="text-center py-8">
    <p class="text-gray-600">Aucun examen dans l'historique</p>
  </div>
{/if}