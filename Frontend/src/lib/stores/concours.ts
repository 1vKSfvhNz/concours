import { writable, derived } from 'svelte/store';
import { api } from '../services/api';
import type {
  ConcoursResponse,
  SessionConcoursResponse,
  ConcoursStats,
  ConcoursWithDetails,
  CycleResponse
} from '$lib/types/concours';
import type { TypeConcours } from '$lib/types/concours';

interface ConcoursState {
  concoursList: ConcoursResponse[];
  currentConcours: ConcoursResponse | null;
  currentConcoursDetails: ConcoursWithDetails | null;
  sessions: SessionConcoursResponse[];
  currentSession: SessionConcoursResponse | null;
  loading: boolean;
  error: string | null;
  pagination: {
    page: number;
    limit: number;
    total: number;
    hasMore: boolean;
  };
}

const initialState: ConcoursState = {
  concoursList: [],
  currentConcours: null,
  currentConcoursDetails: null,
  sessions: [],
  currentSession: null,
  loading: false,
  error: null,
  pagination: {
    page: 1,
    limit: 20,
    total: 0,
    hasMore: false
  }
};

function createConcoursStore() {
  const { subscribe, set, update } = writable<ConcoursState>(initialState);

  return {
    subscribe,
    
    fetchConcours: async (type_concours: string | null ) => {
      update(state => ({ ...state, loading: true, error: null }));
      
      try {        
        const params = new URLSearchParams();
        
        if (type_concours) params.append('type_concours', type_concours);
        
        const data = await api.get<ConcoursResponse[]>(`/concours?${params}`);
        
        update(state => ({
          ...state,
          concoursList: data,
          loading: false
        }));
        return data;
      } catch (error: any) {
        update(state => ({
          ...state,
          loading: false,
          error: error.message || 'Erreur lors du chargement des concours'
        }));
        throw error;
      }
    },

    // Récupérer un concours par ID (publique)
    fetchConcoursById: async (concoursId: number) => {
      update(state => ({ ...state, loading: true, error: null }));
      
      try {
        const data = await api.get<ConcoursResponse>(`/concours/${concoursId}`);
        
        update(state => ({
          ...state,
          currentConcours: data,
          loading: false
        }));
      } catch (error: any) {
        update(state => ({
          ...state,
          loading: false,
          error: error.message || `Erreur lors du chargement du concours ${concoursId}`
        }));
        throw error;
      }
    },

    // Récupérer les sessions d'un concours (publique)
    fetchSessionsByConcours: async (concoursId: number, skip = 0, limit = 100) => {
      update(state => ({ ...state, loading: true, error: null }));
      
      try {
        const params = new URLSearchParams();
        params.append('skip', skip.toString());
        params.append('limit', limit.toString());
        
        const data = await api.get<SessionConcoursResponse[]>(
          `/concours/${concoursId}/sessions?${params}`
        );
        
        update(state => ({
          ...state,
          sessions: data,
          loading: false
        }));
        return data;
      } catch (error: any) {
        update(state => ({
          ...state,
          loading: false,
          error: error.message || 'Erreur lors du chargement des sessions'
        }));
        throw error;
      }
    },

    // Récupérer une session par ID (requiert abonnement premium)
    fetchSessionById: async (sessionId: number) => {
      update(state => ({ ...state, loading: true, error: null }));
      
      try {
        const data = await api.get<SessionConcoursResponse>(`/concours/sessions/${sessionId}`);
        
        update(state => ({
          ...state,
          currentSession: data,
          loading: false
        }));
      } catch (error: any) {
        update(state => ({
          ...state,
          loading: false,
          error: error.message || `Erreur lors du chargement de la session ${sessionId}`
        }));
        throw error;
      }
    },

    // Récupérer les sessions d'un concours avec détails (requiert abonnement premium)
    fetchSessionsByConcoursDetailed: async (concoursId: number, skip = 0, limit = 100) => {
      update(state => ({ ...state, loading: true, error: null }));
      
      try {
        const params = new URLSearchParams();
        params.append('skip', skip.toString());
        params.append('limit', limit.toString());
        
        const data = await api.get<SessionConcoursResponse[]>(
          `/concours/${concoursId}/sessions/detailed?${params}`
        );
        
        update(state => ({
          ...state,
          sessions: data,
          loading: false
        }));
      } catch (error: any) {
        update(state => ({
          ...state,
          loading: false,
          error: error.message || 'Erreur lors du chargement des sessions détaillées'
        }));
        throw error;
      }
    },

    // Récupérer les sessions par type et cycle (requiert abonnement premium)
    fetchSessionsByTypeCycle: async (typeConcours: TypeConcours, cycleSession?: string, annee?: number) => {
      update(state => ({ ...state, loading: true, error: null }));
      
      try {
        const params = new URLSearchParams();
        params.append('type_concours', typeConcours);
        if (cycleSession) params.append('cycle_session', cycleSession);
        if (annee) params.append('annee', annee.toString());
        
        const data = await api.get<SessionConcoursResponse[]>(
          `/concours/sessions/by-type-cycle/?${params}`
        );
        
        update(state => ({
          ...state,
          sessions: data,
          loading: false
        }));
      } catch (error: any) {
        update(state => ({
          ...state,
          loading: false,
          error: error.message || 'Erreur lors du chargement des sessions'
        }));
        throw error;
      }
    },

    // Rechercher des concours (publique)
    searchConcours: async (searchTerm: string, skip = 0, limit = 50) => {
      update(state => ({ ...state, loading: true, error: null }));
      
      try {
        const params = new URLSearchParams();
        params.append('search_term', searchTerm);
        params.append('skip', skip.toString());
        params.append('limit', limit.toString());
        
        const data = await api.get<ConcoursResponse[]>(
          `/concours/search/?${params}`
        );
        
        update(state => ({
          ...state,
          concoursList: data,
          loading: false
        }));
        return data;
      } catch (error: any) {
        update(state => ({
          ...state,
          loading: false,
          error: error.message || 'Erreur lors de la recherche'
        }));
        throw error;
      }
    },

    // Récupérer les statistiques publiques
    fetchPublicStats: async () => {
      update(state => ({ ...state, loading: true, error: null }));
      
      try {
        const data = await api.get<any>('/concours/stats/public');
        
        update(state => ({
          ...state,
          loading: false
        }));
        return data;
      } catch (error: any) {
        update(state => ({
          ...state,
          loading: false,
          error: error.message || 'Erreur lors du chargement des statistiques'
        }));
        throw error;
      }
    },

    // Récupérer les statistiques détaillées (requiert authentification admin, mais gardé pour compatibilité)
    fetchDetailedStats: async () => {
      update(state => ({ ...state, loading: true, error: null }));
      
      try {
        const data = await api.get<ConcoursStats>('/concours/stats/detailed');
        
        update(state => ({
          ...state,
          loading: false
        }));
        return data;
      } catch (error: any) {
        update(state => ({
          ...state,
          loading: false,
          error: error.message || 'Erreur lors du chargement des statistiques détaillées'
        }));
        throw error;
      }
    },

    // Récupérer les détails d'un concours (requiert abonnement premium)
    fetchConcoursDetails: async (concoursId: number) => {
      update(state => ({ ...state, loading: true, error: null }));
      
      try {
        const data = await api.get<ConcoursWithDetails>(`/concours/${concoursId}/details`);
        
        update(state => ({
          ...state,
          currentConcoursDetails: data,
          loading: false
        }));
        return data;
      } catch (error: any) {
        update(state => ({
          ...state,
          loading: false,
          error: error.message || 'Erreur lors du chargement des détails du concours'
        }));
        throw error;
      }
    },

    // Vérifier le statut d'abonnement (authentification requise)
    checkSubscriptionStatus: async () => {
      update(state => ({ ...state, loading: true, error: null }));
      
      try {
        const response = await api.get<any>('/concours/user/subscription/status');
        
        update(state => ({
          ...state,
          loading: false
        }));
        
        return response;
      } catch (error: any) {
        update(state => ({
          ...state,
          loading: false,
          error: error.message || 'Erreur lors de la vérification de l\'abonnement'
        }));
        throw error;
      }
    },

    // Réinitialiser l'état
    reset: () => {
      set(initialState);
    },

    // Réinitialiser les erreurs
    clearError: () => {
      update(state => ({ ...state, error: null }));
    },

    // Nettoyer le concours courant
    clearCurrentConcours: () => {
      update(state => ({ ...state, currentConcours: null, currentConcoursDetails: null }));
    }
  };
}

export const concoursStore = createConcoursStore();

// Store dérivé pour les concours gratuits
export const concoursGratuits = derived(concoursStore, ($concoursStore) => {
  return $concoursStore.concoursList.filter(concours => concours.est_gratuit);
});

// Store dérivé pour les concours premium
export const concoursPremium = derived(concoursStore, ($concoursStore) => {
  return $concoursStore.concoursList.filter(concours => !concours.est_gratuit);
});

// Store dérivé pour les concours par type
export const concoursByType = (type: TypeConcours) => 
  derived(concoursStore, ($concoursStore) => {
    return $concoursStore.concoursList.filter(concours => concours.type_concours === type);
  });