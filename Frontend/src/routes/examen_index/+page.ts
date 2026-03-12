// +page.ts
import type { PageLoad } from './$types';
import { concoursStore } from '$lib/stores/concours';
import { examenStore } from '$lib/stores/examen';
import type {
  ConcoursResponse,
  TypeConcours
} from '$lib/types/concours';

interface PageData {
  concoursList: ConcoursResponse[];
  modesList: Array<{  name: string, value: string }>;
  cyclesList: Array<{ label: string; id_cycle: number }>;
  difficultesExamen: Array<{  name: string, value: string }>;
  initialIdConcours: TypeConcours | null;
  initialMode: string;
  initialDifficulte: string;
}

export const load: PageLoad = async () => {
  try {
    // Charger les données initiales en parallèle via les stores
    const [concoursRes, modesRes, difficultesRes] = await Promise.all([
      concoursStore.fetchConcours(null),
      examenStore.chargerModesExamen(),
      examenStore.chargerDifficultesExamen()
    ]);

    // Récupérer l'état actuel des stores
    const concoursList = concoursRes || [];
    const modesList = modesRes || [];
    const difficultesExamen = difficultesRes || [];

    // Valeurs par défaut
    const initialMode = 'DEMO';
    const initialDifficulte = 'debutant';

    return {
      concoursList,
      modesList,
      difficultesExamen,
      initialMode,
      initialDifficulte
    };
  } catch (error) {
    console.error('Error loading page data:', error);
    
    // Retourner des valeurs par défaut en cas d'erreur
    return {
      concoursList: [],
      modesList: [
        { value: 'demo', name: 'Mode Démo' },
        { value: 'examen', name: 'Mode Examen' },
        { value: 'simulation', name: 'Mode Simulation' }
      ],
      difficultesExamen: [
        { value: 'debutant', name: 'Débutant' },
        { value: 'intermediaire', name: 'Intermediaire' },
        { value: 'avance', name: 'Avance' }
      ],
      initialMode: 'demo',
      initialDifficulte: 'debutant'
    };
  }
};