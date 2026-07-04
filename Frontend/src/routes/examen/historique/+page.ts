// +page.ts
import { concoursStore } from '$lib/stores/concours';
import { examenStore } from '$lib/stores/examen';
import type { ConcoursResponse } from '$lib/types/concours';
import type { Load } from '@sveltejs/kit';

interface PageData {
  concoursList: ConcoursResponse[];
  modesList: Array<{  name: string, value: string }>;
  cyclesList: Array<{ label: string; id_cycle: number }>;
}

export const load: Load = async () => {
  try {
    // Charger les données initiales en parallèle via les stores
    const [concoursRes, modesRes] = await Promise.all([
      concoursStore.fetchConcours(null),
      examenStore.chargerModesExamen()
    ]);

    // Récupérer l'état actuel des stores
    const concoursList = concoursRes || [];
    const modesList = (modesRes || []).filter(mode => mode.value !== 'demo');

    return {
      concoursList,
      modesList
    };
  } catch (error) {
    console.error('Error loading page data:', error);
    
    // Retourner des valeurs par défaut en cas d'erreur
    return {
      concoursList: [],
      modesList: [
        { value: 'examen', name: 'Mode Examen' },
        { value: 'simulation', name: 'Mode Simulation' }
      ]
    };
  }
};