import { writable, derived } from 'svelte/store';
import { api } from '../services/api';
import type {
  CoursResponse,
  CoursState,
  CoursWithQuestions,
  MatiereResponse,
  PaginatedCoursResponse,
  CoursFilters
} from '$lib/types/cours';

const initialState: CoursState = {
  coursList: [],
  currentCours: null,
  loading: false,
  error: null,
  pagination: {
    page: 1,
    limit: 12,
    total: 0,
    total_pages: 0,
    hasMore: false
  }
};

function createCoursStore() {
  const { subscribe, set, update } = writable<CoursState>(initialState);
  
  const storeMethods = {
    subscribe,

    // Récupérer les matières (authentification requise)
    fetchMatiere: async (): Promise<MatiereResponse[]> => {
      try {
        const response = await api.get<MatiereResponse[]>('/cours/matiere');
        return response;
      } catch (error: any) {
        console.error('Erreur lors du chargement des matières:', error);
        throw error;
      }
    },

    // Récupérer tous les cours avec pagination et filtres (requiert abonnement basic)
    fetchAllCourses: async (filters: CoursFilters = {}) => {
      update(state => ({ ...state, loading: true, error: null }));
      
      try {
        const params = new URLSearchParams();
        
        // Conversion page/skip pour le backend
        const page = filters.page || 1;
        const limit = filters.limit || 12;
        const skip = (page - 1) * limit;
        
        params.append('skip', skip.toString());
        params.append('limit', limit.toString());
        
        if (filters.matiere) params.append('matiere', filters.matiere);
        if (filters.search) params.append('search', filters.search);
        
        const response = await api.get<PaginatedCoursResponse>(`/cours?${params}`);
        
        update(state => ({
          ...state,
          coursList: response.data,
          loading: false,
          pagination: {
            page: page,
            limit: limit,
            total: response.total,
            total_pages: response.total_pages,
            hasMore: page < response.total_pages
          }
        }));
        
        return response;
      } catch (error: any) {
        update(state => ({
          ...state,
          loading: false,
          error: error.message || 'Erreur lors du chargement des cours'
        }));
        throw error;
      }
    },

    // Récupérer un cours avec ses questions (requiert abonnement premium)
    fetchCoursWithQuestions: async (coursId: number, page: number = 0, limit: number = 20) => {
      update(state => ({ ...state, loading: true, error: null }));
      
      try {
        const params = new URLSearchParams();
        params.append('page', page.toString());
        params.append('limit', limit.toString());
        
        const response = await api.get<CoursWithQuestions>(
          `/cours/${coursId}/with-questions?${params}`
        );
        
        update(state => ({
          ...state,
          currentCours: response.cours,
          loading: false
        }));
        
        return response;
      } catch (error: any) {
        update(state => ({
          ...state,
          loading: false,
          error: error.detail || `Erreur lors du chargement du cours ${coursId}`
        }));
        throw error;
      }
    },

    // Démarrer un cours (marquer comme commencé dans la progression)
    startCours: async (coursId: number) => {
      update(state => ({ ...state, loading: true, error: null }));
      
      try {
        // Appeler l'API pour marquer le cours comme commencé
        const response = await api.post(`/progression/start/${coursId}`);
        
        // Puis charger le cours avec ses questions
        await storeMethods.fetchCoursWithQuestions(coursId);
        
        update(state => ({ ...state, loading: false }));
        return response;
      } catch (error: any) {
        update(state => ({
          ...state,
          loading: false,
          error: error.detail || `Erreur lors du démarrage du cours ${coursId}`
        }));
        throw error;
      }
    },

    // Récupérer un cours avec ses questions (requiert abonnement premium)
    fetchCoursById: async (coursId: number) => {
      update(state => ({ ...state, loading: true, error: null }));
      
      try {
        const response = await api.get<CoursResponse>(
          `/cours/${coursId}`
        );
        
        update(state => ({
          ...state,
          currentCours: response,
          loading: false
        }));
        
        return response;
      } catch (error: any) {
        update(state => ({
          ...state,
          loading: false,
          error: error.detail || `Erreur lors du chargement du cours ${coursId}`
        }));
        throw error;
      }
    },

    // Récupérer les cours recommandés (requiert abonnement premium)
    fetchRecommendedCourses: async (
      matiere?: string,
      type_concours?: string,
      niveau_concours?: string,
      limit: number = 10
    ) => {
      update(state => ({ ...state, loading: true, error: null }));
      
      try {
        const params = new URLSearchParams();
        if (matiere) params.append('matiere', matiere);
        if (type_concours) params.append('type_concours', type_concours);
        if (niveau_concours) params.append('niveau_concours', niveau_concours);
        params.append('limit', limit.toString());
        
        const response = await api.get<any>('/cours/recommandations', { params });
        
        update(state => ({
          ...state,
          loading: false
        }));
        
        return response;
      } catch (error: any) {
        update(state => ({
          ...state,
          loading: false,
          error: error.message || 'Erreur lors du chargement des recommandations'
        }));
        throw error;
      }
    },

    // Rechercher des cours (requiert abonnement premium)
    searchCourses: async (
      q: string,
      concours_id?: number,
      matiere?: string,
      skip: number = 0,
      limit: number = 50
    ) => {
      update(state => ({ ...state, loading: true, error: null }));
      
      try {
        const params = new URLSearchParams();
        params.append('q', q);
        if (concours_id) params.append('concours_id', concours_id.toString());
        if (matiere) params.append('matiere', matiere);
        params.append('skip', skip.toString());
        params.append('limit', limit.toString());
        
        const response = await api.get<any>(`/cours/search/?${params}`);
        
        update(state => ({
          ...state,
          loading: false
        }));
        
        return response;
      } catch (error: any) {
        update(state => ({
          ...state,
          loading: false,
          error: error.message || 'Erreur lors de la recherche'
        }));
        throw error;
      }
    },

    // Récupérer les cours par matière (requiert abonnement premium)
    fetchCoursesByMatiere: async (
      matiere: string,
      page: number = 1,
      limit: number = 4
    ): Promise<PaginatedCoursResponse> => {
      update(state => ({ ...state, loading: true, error: null }));
      
      try {
        const skip = (page - 1) * limit;
        const params = new URLSearchParams();
        params.append('skip', skip.toString());
        params.append('limit', limit.toString());
        
        const response = await api.get<PaginatedCoursResponse>(
          `/cours?matiere=${matiere}&${params}`
        );
        
        update(state => ({
          ...state,
          coursList: response.data,
          loading: false,
          pagination: {
            page: page,
            limit: limit,
            total: response.total,
            total_pages: response.total_pages,
            hasMore: page < response.total_pages
          }
        }));
        
        return response;
      } catch (error: any) {
        update(state => ({
          ...state,
          loading: false,
          error: error.message || `Erreur lors du chargement des cours pour ${matiere}`
        }));
        throw error;
      }
    },

    // Réinitialiser la liste des cours
    resetCoursList: () => {
      update(state => ({
        ...state,
        coursList: []
      }));
    },

    // Réinitialiser l'état
    reset: () => {
      set(initialState);
    },

    // Réinitialiser les erreurs
    clearError: () => {
      update(state => ({ ...state, error: null }));
    },

    // Nettoyer le cours courant
    clearCurrentCours: () => {
      update(state => ({ ...state, currentCours: null }));
    },

    // Mettre à jour manuellement la liste des cours (utile pour le SSR)
    setCoursList: (cours: CoursResponse[]) => {
      update(state => ({ ...state, coursList: cours }));
    },

    // Mettre à jour la pagination
    setPagination: (pagination: Partial<CoursState['pagination']>) => {
      update(state => ({
        ...state,
        pagination: {
          ...state.pagination,
          ...pagination
        }
      }));
    }
  };

  return storeMethods;
}

export const coursStore = createCoursStore();

// Store dérivé pour les cours en cours
export const coursEnCours = derived(coursStore, ($coursStore) => {
  // TODO: Remplacer par la logique réelle basée sur les données de progression
  return $coursStore.coursList.slice(0, 3);
});

// Store dérivé pour les cours terminés
export const coursTermines = derived(coursStore, ($coursStore) => {
  // TODO: Remplacer par la logique réelle basée sur les données de progression
  return $coursStore.coursList.slice(0, 3);
});

// Store dérivé pour les cours par matière
export const coursByMatiere = (matiere: string) => 
  derived(coursStore, ($coursStore) => {
    return $coursStore.coursList.filter(cours => cours.matiere === matiere);
  });

// Store dérivé pour les cours gratuits
export const coursGratuits = derived(coursStore, ($coursStore) => {
  return $coursStore.coursList.filter(cours => cours.est_gratuit);
});

// Store dérivé pour les cours premium
export const coursPremium = derived(coursStore, ($coursStore) => {
  return $coursStore.coursList.filter(cours => !cours.est_gratuit);
});