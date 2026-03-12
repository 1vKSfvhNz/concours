import { writable, derived } from 'svelte/store';
import { api } from '$lib/services/api';
import type {
  DashboardResponse,
  ProgressionCoursResponse,
  UpdateProgressResponse
} from '$lib/types/progression';
import type { CoursResponse } from '$lib/types/cours';
import type { ExamenHistorique, StatistiquesExamen } from '$lib/types/examen';

interface ProgressionState {
  progressionsCours: ProgressionCoursResponse[];
  coursWithProgression: Array<{
    cours: CoursResponse;
    progression: ProgressionCoursResponse | null;
    acces_autorise: boolean;
  }>;
  currentProgression: ProgressionCoursResponse | null;
  historiqueExamens: ExamenHistorique[];
  dashboardData: DashboardResponse | null;
  loading: boolean;
  error: string | null;
}

const initialState: ProgressionState = {
  progressionsCours: [],
  coursWithProgression: [],
  currentProgression: null,
  historiqueExamens: [],
  dashboardData: null,
  loading: false,
  error: null
};

function createProgressionStore() {
  const { subscribe, set, update } = writable<ProgressionState>(initialState);

  return {
    subscribe,

    setData: (data: {
      dashboardData?: DashboardResponse | null;
      historiqueExamens?: ExamenHistorique[];
      progressionsCours?: ProgressionCoursResponse[];
      coursWithProgression?: Array<{
        cours: CoursResponse;
        progression: ProgressionCoursResponse | null;
        acces_autorise: boolean;
      }>;
    }) => {
      update(state => {
        const updatedState = { ...state };
        
        if (data.dashboardData !== undefined) {
          updatedState.dashboardData = data.dashboardData;
        }
                
        if (data.historiqueExamens !== undefined) {
          updatedState.historiqueExamens = data.historiqueExamens;
        }
        
        if (data.progressionsCours !== undefined) {
          updatedState.progressionsCours = data.progressionsCours;
        }
        
        if (data.coursWithProgression !== undefined) {
          updatedState.coursWithProgression = data.coursWithProgression;
        }
        
        return updatedState;
      });
    },

    // Récupérer toutes les progressions de l'utilisateur
    fetchProgressions: async (coursId?: number, statut?: string) => {
      update(state => ({ ...state, loading: true, error: null }));
      
      try {
        const params = new URLSearchParams();
        if (coursId) params.append('cours_id', coursId.toString());
        if (statut) params.append('statut', statut);
        
        const queryString = params.toString() ? `?${params.toString()}` : '';
        const data = await api.get<ProgressionCoursResponse[]>(
          `/progression${queryString}`
        );
        
        update(state => ({
          ...state,
          progressionsCours: data,
          loading: false
        }));
        
        return data;
      } catch (error: any) {
        update(state => ({
          ...state,
          loading: false,
          error: error.message || 'Erreur lors du chargement des progressions'
        }));
        throw error;
      }
    },

    // Récupérer la progression d'un cours spécifique
    fetchProgressionByCoursId: async (coursId: number) => {
      update(state => ({ ...state, loading: true, error: null }));
      
      try {
        // NE PAS appeler progressionStore.fetchProgressions() ici
        // Appeler directement l'API ou utiliser la logique existante
        
        const params = new URLSearchParams();
        params.append('cours_id', coursId.toString());
        
        const data = await api.get<ProgressionCoursResponse[]>(
          `/progression?${params.toString()}`
        );
        
        update(state => ({
          ...state,
          currentProgression: data[0] || null,
          loading: false
        }));
        
        return data[0] || null;
      } catch (error: any) {
        update(state => ({
          ...state,
          loading: false,
          error: error.message || `Erreur lors du chargement de la progression du cours ${coursId}`
        }));
        throw error;
      }
    },

    // Récupérer tous les cours avec progression
    fetchCoursWithProgress: async (coursId?: number, statut?: string) => {
      update(state => ({ ...state, loading: true, error: null }));
      
      try {
        const params = new URLSearchParams();
        if (coursId) params.append('cours_id', coursId.toString());
        if (statut) params.append('statut', statut);
        
        const queryString = params.toString() ? `?${params.toString()}` : '';
        const data = await api.get<any[]>(`/progression/cours${queryString}`);
        
        update(state => ({
          ...state,
          coursWithProgression: data,
          loading: false
        }));
        
        return data;
      } catch (error: any) {
        update(state => ({
          ...state,
          loading: false,
          error: error.message || 'Erreur lors du chargement des cours avec progression'
        }));
        throw error;
      }
    },

    // Mettre à jour la progression d'un cours en envoyant les IDs des questions traitées
    updateCourseProgress: async (coursId: number, questionIds: number[] | []) => {
      update(state => ({ ...state, loading: true, error: null }));

      try {
        const data = await api.put<UpdateProgressResponse>(
          `/progression/avancement/${coursId}`,
          { question_ids: questionIds }   // ✅ body JSON
        );

        // Mettre à jour localement avec l'objet progression complet
        update(state => {
          const updatedProgressions = state.progressionsCours.map(p =>
            p.cours_id === coursId
              ? { ...data.progression }   // remplacement total
              : p
          );

          const updatedCurrent = state.currentProgression?.cours_id === coursId
            ? { ...data.progression }
            : state.currentProgression;

          return {
            ...state,
            progressionsCours: updatedProgressions,
            currentProgression: updatedCurrent,
            loading: false
          };
        });

        return data;
      } catch (error: any) {
        update(state => ({
          ...state,
          loading: false,
          error: error.message || 'Erreur lors de la mise à jour de la progression'
        }));
        throw error;
      }
    },

    // Récupérer l'historique des examens
    fetchHistoriqueExamens: async (filters?: {
      id_concours: number | null;
      date_passage: string | null;
      limit: number | null;
      offset: number | null;
    }) => {
      update(state => ({ ...state, loading: true, error: null }));
      
      try {
        const params = new URLSearchParams();
        if (filters?.id_concours) params.append('id_concours', String(filters.id_concours));
        if (filters?.date_passage) params.append('date_passage', filters.date_passage);
        if (filters?.limit) params.append('limit', filters.limit.toString());
        if (filters?.offset) params.append('offset', filters.offset.toString());
        
        const queryString = params.toString() ? `?${params.toString()}` : '';
        const examens = await api.get<ExamenHistorique[]>(`/progression/examens/historique${queryString}`);
        
        update(state => ({
          ...state,
          historiqueExamens: examens,
          loading: false
        }));
        
        return examens;
      } catch (error: any) {
        update(state => ({
          ...state,
          loading: false,
          error: error.message || 'Erreur lors du chargement de l\'historique des examens'
        }));
        throw error;
      }
    },

    // Récupérer les statistiques des examens
    fetchExamStatistics: async (idConcours: number | null, idCycle: number | null, period: string = 'all') => {
      update(state => ({ ...state, loading: true, error: null }));
      
      try {
        const params = new URLSearchParams();
        if (idConcours) params.append('id_concours', String(idConcours));
        if (idCycle) params.append('id_cycle', String(idCycle));
        params.append('period', period);
        
        const data = await api.get<StatistiquesExamen>(`/progression/examens/statistiques?${params}`);
        
        update(state => ({
          ...state,
          loading: false
        }));
        
        return data;
      } catch (error: any) {
        update(state => ({
          ...state,
          loading: false,
          error: error.message || 'Erreur lors du chargement des statistiques des examens'
        }));
        throw error;
      }
    },

    // Récupérer les données du dashboard
    fetchDashboardData: async (period: string = 'week') => {
      update(state => ({ ...state, loading: true, error: null }));
      
      try {
        const data = await api.get<DashboardResponse>(`/progression/dashboard?period=${period}`);
        
        update(state => ({
          ...state,
          dashboardData: data,
          loading: false
        }));
        
        return data;
      } catch (error: any) {
        update(state => ({
          ...state,
          loading: false,
          error: error.message || 'Erreur lors du chargement du dashboard'
        }));
        throw error;
      }
    },

    // Mettre à jour manuellement une progression
    updateProgression: (coursId: number, updates: Partial<ProgressionCoursResponse>) => {
      update(state => {
        const updatedProgressions = state.progressionsCours.map(p => 
          p.cours_id === coursId ? { ...p, ...updates } : p
        );
        
        const updatedCurrent = state.currentProgression?.cours_id === coursId 
          ? { ...state.currentProgression, ...updates }
          : state.currentProgression;
        
        return {
          ...state,
          progressionsCours: updatedProgressions,
          currentProgression: updatedCurrent
        };
      });
    },

    // Réinitialiser l'état
    reset: () => {
      set(initialState);
    },

    // Réinitialiser les erreurs
    clearError: () => {
      update(state => ({ ...state, error: null }));
    }
  };
}

export const progressionStore = createProgressionStore();

type RecentActivity =
  | {
      type: 'cours';
      id: number;
      titre: string;
      pourcentage: number;
      date: string;
      icon: string;
    }
  | {
      type: 'examen';
      uuid: string;
      titre: string;
      score: number;
      totalQuestions: number;
      date: string;
      icon: string;
    };

// Store dérivé pour l'activité récente
export const recentActivity = derived(progressionStore, ($progressionStore) => {
  const activities: RecentActivity[] = [];
  
  // Ajouter les progressions récentes
  $progressionStore.progressionsCours
    .sort((a, b) => new Date(b.date_debut || 0).getTime() - new Date(a.date_debut || 0).getTime())
    .slice(0, 5)
    .forEach(p => {
      activities.push({
        type: 'cours',
        id: p.cours_id,
        titre: `Progression du cours ${p.cours_id}`,
        pourcentage: p.pourcentage_completion,
        date: p.date_debut,
        icon: '📚'
      });
    });
  
  // Ajouter les examens récents
  $progressionStore.historiqueExamens
    .sort((a, b) => new Date(b.date_passage).getTime() - new Date(a.date_passage).getTime())
    .slice(0, 5)
    .forEach(e => {
      activities.push({
        type: 'examen',
        uuid: e.examen_uuid,
        titre: `${e.type_concours}`,
        score: e.score,
        totalQuestions: e.total_questions,
        date: e.date_passage,
        icon: '📝'
      });
    });
  
  // Trier par date
  return activities.sort((a, b) => new Date(b.date).getTime() - new Date(a.date).getTime()).slice(0, 10);
});

// Store dérivé pour les cours en cours
export const coursEnCours = derived(progressionStore, ($progressionStore) => {
  return $progressionStore.coursWithProgression
    .filter(item => item.progression && !item.progression.is_termine && item.progression.pourcentage_completion > 0)
    .map(item => ({
      cours: item.cours,
      progression: item.progression,
      acces_autorise: item.acces_autorise
    }));
});

// Store dérivé pour les cours terminés
export const coursTermines = derived(progressionStore, ($progressionStore) => {
  return $progressionStore.coursWithProgression
    .filter(item => item.progression && item.progression.is_termine)
    .map(item => ({
      cours: item.cours,
      progression: item.progression,
      acces_autorise: item.acces_autorise
    }));
});

// Store dérivé pour les cours non commencés
export const coursNonCommences = derived(progressionStore, ($progressionStore) => {
  return $progressionStore.coursWithProgression
    .filter(item => !item.progression || item.progression.pourcentage_completion === 0)
    .map(item => ({
      cours: item.cours,
      progression: item.progression,
      acces_autorise: item.acces_autorise
    }));
});
