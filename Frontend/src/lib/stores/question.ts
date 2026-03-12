import { writable, derived } from 'svelte/store';
import { api } from '../services/api';
import type {
  QuestionResponse,
  ReponseResponse,
  QuestionWithReponses,
  QuestionInSession,
  SessionQuestionsWithConcours,
  PaginatedQuestionsResponse,
  QuestionSearchParams
} from '$lib/types/question';

interface QuestionState {
  questionsList: QuestionResponse[];
  currentQuestion: QuestionResponse | null;
  questionWithReponses: QuestionWithReponses | null;
  sessionQuestions: QuestionInSession[];
  sessionQuestionsWithConcours: SessionQuestionsWithConcours | null;
  loading: boolean;
  error: string | null;
  pagination: {
    page: number;
    limit: number;
    total: number;
    hasMore: boolean;
  };
  searchParams: QuestionSearchParams;
}

const initialState: QuestionState = {
  questionsList: [],
  currentQuestion: null,
  questionWithReponses: null,
  sessionQuestions: [],
  sessionQuestionsWithConcours: null,
  loading: false,
  error: null,
  pagination: {
    page: 1,
    limit: 20,
    total: 0,
    hasMore: false
  },
  searchParams: {}
};

function createQuestionStore() {
  const { subscribe, set, update } = writable<QuestionState>(initialState);

  return {
    subscribe,
  
    // Récupérer une question avec tous ses détails
    fetchQuestionWithDetails: async (questionId: number) => {
      update(state => ({ ...state, loading: true, error: null }));
      
      try {
        const data = await api.get<any>(`/questions/${questionId}/with-details`);
        
        update(state => ({
          ...state,
          questionWithReponses: data,
          loading: false
        }));
        
        return data;
      } catch (error: any) {
        update(state => ({
          ...state,
          loading: false,
          error: error.message || `Erreur lors du chargement des détails de la question ${questionId}`
        }));
        throw error;
      }
    },

    // Récupérer les questions avec statistiques
    fetchQuestionsWithStats: async (skip: number = 0, limit: number = 20) => {
      update(state => ({ ...state, loading: true, error: null }));
      
      try {
        const data = await api.get<any[]>(`/questions/with-stats?skip=${skip}&limit=${limit}`);
        
        update(state => ({
          ...state,
          questionsList: data,
          loading: false
        }));
        
        return data;
      } catch (error: any) {
        update(state => ({
          ...state,
          loading: false,
          error: error.message || 'Erreur lors du chargement des questions avec statistiques'
        }));
        throw error;
      }
    },

    // Rechercher des questions
    searchQuestions: async (searchTerm: string, skip: number = 0, limit: number = 50) => {
      update(state => ({ ...state, loading: true, error: null }));
      
      try {
        const data = await api.get<QuestionResponse[]>(
          `/questions/search/?search_term=${encodeURIComponent(searchTerm)}&skip=${skip}&limit=${limit}`
        );
        
        update(state => ({
          ...state,
          questionsList: data,
          loading: false
        }));
        
        return data;
      } catch (error: any) {
        update(state => ({
          ...state,
          loading: false,
          error: error.message || 'Erreur lors de la recherche de questions'
        }));
        throw error;
      }
    },

    // Récupérer les questions par tags
    fetchQuestionsByTags: async (tags: string[]) => {
      update(state => ({ ...state, loading: true, error: null }));
      
      try {
        const tagsParam = tags.join(',');
        const data = await api.get<QuestionResponse[]>(`/questions/by-tags/?tags=${tagsParam}`);
        
        update(state => ({
          ...state,
          questionsList: data,
          loading: false
        }));
        
        return data;
      } catch (error: any) {
        update(state => ({
          ...state,
          loading: false,
          error: error.message || 'Erreur lors du chargement des questions par tags'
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

    // Mettre à jour les paramètres de recherche
    setSearchParams: (params: Partial<QuestionSearchParams>) => {
      update(state => ({
        ...state,
        searchParams: { ...state.searchParams, ...params }
      }));
    }
  };
}

export const questionStore = createQuestionStore();

// Store dérivé pour les questions difficiles
export const difficultQuestions = derived(questionStore, ($questionStore) => {
  return $questionStore.questionsList
    .filter(question => question.niveau_difficulte === 'difficile')
    .slice(0, 10);
});

// Store dérivé pour les questions par type
export const questionsByType = derived(questionStore, ($questionStore) => {
  const grouped: Record<string, QuestionResponse[]> = {};
  
  $questionStore.questionsList.forEach(question => {
    const type = question.type_question || 'Non spécifié';
    if (!grouped[type]) {
      grouped[type] = [];
    }
    grouped[type].push(question);
  });
  
  return grouped;
});

// Store dérivé pour les tags populaires
export const popularTags = derived(questionStore, ($questionStore) => {
  const tagCounts: Record<string, number> = {};
  
  $questionStore.questionsList.forEach(question => {
    question.tags?.forEach(tag => {
      tagCounts[tag] = (tagCounts[tag] || 0) + 1;
    });
  });
  
  return Object.entries(tagCounts)
    .sort(([, countA], [, countB]) => countB - countA)
    .slice(0, 20)
    .map(([tag, count]) => ({ tag, count }));
});

// Store dérivé pour les questions d'une session spécifique
export const sessionQuestionsSummary = derived(questionStore, ($questionStore) => {
  if (!$questionStore.sessionQuestionsWithConcours) return null;
  
  const { session, concours, questions, total_questions } = $questionStore.sessionQuestionsWithConcours;
  
  return {
    session,
    concours,
    totalQuestions: total_questions,
    questionsByType: questions.reduce((acc, q) => {
      const type = q.question.type_question || 'Non spécifié';
      acc[type] = (acc[type] || 0) + 1;
      return acc;
    }, {} as Record<string, number>),
    totalPoints: questions.reduce((sum, q) => sum + (q.session_question.points_question || 0), 0)
  };
});