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
    const [concoursRes, modesRes, cyclesRes] = await Promise.all([
      concoursStore.fetchConcours(),
      examenStore.chargerModesExamen(),
      concoursStore.fetchCycles()
    ]);

    // Récupérer l'état actuel des stores
    const concoursList = concoursRes || [];
    const modesList = (modesRes || []).filter(mode => mode.value !== 'demo');
    const cyclesList = cyclesRes || [];

    return {
      concoursList,
      modesList,
      cyclesList,
    };
  } catch (error) {
    console.error('Error loading page data:', error);
    
    // Retourner des valeurs par défaut en cas d'erreur
    return {
      concoursList: [],
      modesList: [
        { value: 'examen', name: 'Mode Examen' },
        { value: 'simulation', name: 'Mode Simulation' }
      ],
      cyclesList: [
        { id_cycle: 1, label: 'A' },
        { id_cycle: 2, label: 'B' },
        { id_cycle: 3, label: 'C' }
      ]
    };
  }
};