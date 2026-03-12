import { writable, derived } from 'svelte/store';
import { api } from '../services/api';
import type {
  ExamenRequest,
  SoumissionExamen,
  ExamenResponse,
  ResultatExamenResponse,
  ExamenHistorique,
  StatistiquesExamen,
  ProgressionExamen,
  ExamenEnCours
} from '$lib/types/examen';
import { progressionStore } from './progression';

interface ExamenState {
  examenEnCours: ExamenResponse | null;
  resultatExamen: ResultatExamenResponse | null;
  historique: ExamenHistorique[];
  statistiques: StatistiquesExamen | null;
  sauvegardes: any[];
  progression: ProgressionExamen | null;
  chargement: boolean;
  erreur: string | null;
  modesExamen: Array<{ name: string, value: string}>;
  difficultesExamen: Array<{  name: string, value: string}>;
  derniereExamenRequest: ExamenRequest | null;
}

function createExamenStore() {
  const initialState: ExamenState = {
    examenEnCours: null,
    resultatExamen: null,
    historique: [],
    statistiques: null,
    sauvegardes: [],
    progression: null,
    chargement: false,
    erreur: null,
    modesExamen: [],
    difficultesExamen: [],
    derniereExamenRequest: null
  };

  const { subscribe, set, update } = writable<ExamenState>(initialState);

  // Actions
  const examenActions = {
    // Générer un nouvel examen
    async genererExamen(request: ExamenRequest): Promise<ExamenResponse> {
      update(state => ({ ...state, chargement: true, erreur: null }));
      
      try {
        const examen = await api.post<ExamenResponse>('/examen/generer', request);
        
        update(state => ({ 
          ...state, 
          examenEnCours: examen,
          progression: {
            question_actuelle: 1,
            questions_repondues: {},
            temps_ecoule_secondes: 0,
            examen_sauvegarde: examen
          },
          chargement: false 
        }));
        
        return examen;
      } catch (error: any) {
        update(state => ({ 
          ...state, 
          chargement: false, 
          erreur: error.response?.data?.detail || 'Erreur lors de la génération de l\'examen' 
        }));
        throw error;
      }
    },

    // Stocker une requête d'examen standard
    stockerExamenRequest(request: ExamenRequest) {
      update(state => ({ 
        ...state, 
        derniereExamenRequest: request
      }));
    },

    async genererExamenDepuisStockage(): Promise<ExamenResponse> {
      let derniereExamenRequest: ExamenRequest | null = null;

      update(state => {
        derniereExamenRequest = state.derniereExamenRequest;
        return { ...state, chargement: true, erreur: null };
      });

      if (derniereExamenRequest) {
        return await this.genererExamen(derniereExamenRequest);
      } else {
        update(state => ({ ...state, chargement: false }));
        throw new Error('Aucune requête d\'examen stockée');
      }
    },

    // Récupérer la dernière requête d'examen stockée
    getDerniereExamenRequest(): ExamenRequest | null {
      let derniereRequest: ExamenRequest | null = null;
      
      // Cette fonction utilise le mécanisme d'abonnement pour récupérer la valeur actuelle
      update(state => {
        derniereRequest = state.derniereExamenRequest;
        return state;
      });
      
      return derniereRequest;
    },

    // Effacer toutes les requêtes stockées
    effacerRequetesStockees() {
      update(state => ({ 
        ...state, 
        derniereExamenRequest: null,
        derniereSimulationRequest: null,
        derniereAnneeSession: null
      }));
    },

    // Soumettre un examen
    async soumettreExamen(soumission: SoumissionExamen): Promise<ResultatExamenResponse> {
      update(state => ({ ...state, chargement: true, erreur: null }));
      
      try {
        const resultat = await api.post<ResultatExamenResponse>('/examen/soumettre', soumission);
        
        update(state => ({ 
          ...state, 
          resultatExamen: resultat,
          examenEnCours: null,
          progression: null,
          chargement: false 
        }));
        // Sauvegarder le résultat
        this.sauvegarderResultat(resultat);
        
        // Supprimer l'examen en cours du stockage local
        this.supprimerExamenEnCours();

        return resultat;
      } catch (error: any) {
        update(state => ({ 
          ...state, 
          chargement: false, 
          erreur: error.response?.data?.detail || 'Erreur lors de la soumission de l\'examen' 
        }));
        throw error;
      }
    },

    /**
     * Récupère tous les résultats sauvegardés
     */
    recupererResultats(): Array<ResultatExamenResponse> {
      if (typeof window === 'undefined') return [];
      
      const data = localStorage.getItem('examen_resultats');
      if (!data) return [];
      
      try {
        return JSON.parse(data);
      } catch {
        return [];
      }
    },

    async recupererResultat(uuid: string): Promise<ResultatExamenResponse | null> {
      if (typeof window === 'undefined') return null;

      const data = localStorage.getItem('examen_resultats');

      try {
        if (data) {
          const resultats: ResultatExamenResponse[] = JSON.parse(data);
          const resultatLocal = resultats.find(r => r.examen_uuid === uuid);

          if (resultatLocal) {
            return resultatLocal;
          }
        }

        // 🔥 Si non trouvé en local → appel API
        const response = await api.get<ResultatExamenResponse>(`/examen/resultat/${uuid}`);
        return response;

      } catch (error) {
        console.error(error);
        return null;
      }
    },

    /**
   * Sauvegarde le résultat dans le localStorage
   */
    sauvegarderResultat(resultat: ResultatExamenResponse): string {
      if (typeof window === 'undefined') return '';
      
      const resultats = this.recupererResultats();
            
      resultats.push({...resultat});
      
      // Garder seulement les 10 derniers résultats
      if (resultats.length > 10) {
        resultats.splice(0, resultats.length - 10);
      }
      
      localStorage.setItem('examen_resultats', JSON.stringify(resultats));
      
      return resultat.examen_uuid;
    },

    // Sauvegarder l'examen en cours
    enregistrerExamenEnCours(
      examen: ExamenResponse,
      reponses: Record<string, number | number[]>,
      duree: number
    ) {
      localStorage.setItem("examen_en_cours", JSON.stringify(examen));
      localStorage.setItem("reponses_examen_en_cours", JSON.stringify(reponses));
      localStorage.setItem("temps_examen_en_cours", JSON.stringify(duree));
    },
 
    // Sauvegarder l'examen en cours
    enregistrerReponsesEnCours(
      reponses: Record<string, number | number[]>
    ) {
      localStorage.setItem("reponses_examen_en_cours", JSON.stringify(reponses));
    },

    // Récupérer l'examen en cours + réponses + durée
    recupererExamenEnCours(): ExamenEnCours | null {
      try {
        const dataExamen = localStorage.getItem("examen_en_cours");
        if (!dataExamen) return null;

        const dataReponses = localStorage.getItem("reponses_examen_en_cours");
        const dataTemps = localStorage.getItem("temps_examen_en_cours");

        return {
          examen: JSON.parse(dataExamen) as ExamenResponse,
          reponses: dataReponses
            ? (JSON.parse(dataReponses) as Record<string, number | number[]>)
            : {},
          duree: dataTemps ? Number(JSON.parse(dataTemps)) : 0
        };
      } catch (error) {
        console.error("Erreur lors de la récupération de l'examen en cours", error);
        return null;
      }
    },

    // Supprimer l'examen en cours
    supprimerExamenEnCours() {
      localStorage.removeItem("examen_en_cours");
      localStorage.removeItem("reponses_examen_en_cours");
      localStorage.removeItem("temps_examen_en_cours");
    },


    // Retourner à une question précédente
    allerAQuestion(index: number) {
      update(state => {
        if (!state.progression || !state.examenEnCours) return state;
        
        if (index >= 1 && index <= state.examenEnCours.questions.length) {
          return {
            ...state,
            progression: {
              ...state.progression,
              question_actuelle: index
            }
          };
        }
        return state;
      });
    },

    // Mettre à jour le temps écoulé
    mettreAJourTemps(tempsSecondes: number) {
      update(state => {
        if (!state.progression) return state;
        
        return {
          ...state,
          progression: {
            ...state.progression,
            temps_ecoule_secondes: tempsSecondes
          }
        };
      });
    },

    // Charger les sauvegardes
    async chargerSauvegardes() {
      update(state => ({ ...state, chargement: true, erreur: null }));
      
      try {
        const response = await api.get<any>('/examen/sauvegardes');
        
        update(state => ({ 
          ...state, 
          sauvegardes: response.sauvegardes || [],
          chargement: false 
        }));
        
        return response.sauvegardes;
      } catch (error: any) {
        update(state => ({ 
          ...state, 
          chargement: false, 
          erreur: error.response?.data?.detail || 'Erreur lors du chargement des sauvegardes' 
        }));
        return [];
      }
    },

    // Reprendre une sauvegarde
    async reprendreSauvegarde(tentativeId: number) {
      update(state => ({ ...state, chargement: true, erreur: null }));
      
      try {
        const sauvegarde = await api.get<any>(`/examen/sauvegardes/${tentativeId}/reprendre`);
        
        update(state => ({ 
          ...state, 
          progression: sauvegarde.progression,
          chargement: false 
        }));
        
        return sauvegarde;
      } catch (error: any) {
        update(state => ({ 
          ...state, 
          chargement: false, 
          erreur: error.response?.data?.detail || 'Erreur lors de la reprise de la sauvegarde' 
        }));
        throw error;
      }
    },

    // Supprimer une sauvegarde
    async supprimerSauvegarde(tentativeId: number) {
      update(state => ({ ...state, chargement: true, erreur: null }));
      
      try {
        await api.delete(`/examen/sauvegardes/${tentativeId}`);
        
        // Recharger la liste des sauvegardes
        await examenActions.chargerSauvegardes();
        
        update(state => ({ ...state, chargement: false }));
        
        return true;
      } catch (error: any) {
        update(state => ({ 
          ...state, 
          chargement: false, 
          erreur: error.response?.data?.detail || 'Erreur lors de la suppression de la sauvegarde' 
        }));
        throw error;
      }
    },

    // Charger les modes d'examen
    async chargerModesExamen() {
      try {
        const response = await api.get<{modes: Array<{ name: string, value: string}>}>('/examen/modes');
        
        update(state => ({ 
          ...state, 
          modesExamen: response.modes
        }));
        
        return response.modes;
      } catch (error) {
        console.error('Erreur lors du chargement des modes d\'examen:', error);
        return [];
      }
    },

    // Charger les difficultés d'examen
    async chargerDifficultesExamen() {
      try {
        const response = await api.get<{difficultes: Array<{ name: string, value: string}>}>('/examen/difficultes');
        
        update(state => ({ 
          ...state, 
          difficultesExamen: response.difficultes
        }));
        
        return response.difficultes;
      } catch (error) {
        console.error('Erreur lors du chargement des difficultés d\'examen:', error);
        return [];
      }
    },

    // Réinitialiser l'examen en cours
    reinitialiserExamen() {
      update(state => ({ 
        ...state, 
        examenEnCours: null,
        resultatExamen: null,
        progression: null
      }));
    },

    // Réinitialiser les erreurs
    reinitialiserErreur() {
      update(state => ({ ...state, erreur: null }));
    },

    // Nettoyer tout le store
    nettoyer() {
      set(initialState);
    }
  };

  // Dérivés
  const derivees = {
    // Vérifier si un examen est en cours
    examenEstEnCours: derived({ subscribe }, ($state) => $state.examenEnCours !== null),
    
    // Pourcentage de progression
    pourcentageProgression: derived({ subscribe }, ($state) => {
      if (!$state.progression || !$state.examenEnCours) return 0;
      
      const totalQuestions = $state.examenEnCours.questions.length;
      const questionsRepondues = Object.keys($state.progression.questions_repondues).length;
      
      return Math.round((questionsRepondues / totalQuestions) * 100);
    }),
    
    // Temps restant estimé
    tempsRestantEstime: derived({ subscribe }, ($state) => {
      if (!$state.examenEnCours || !$state.progression) return 0;
      
      const dureeTotale = $state.examenEnCours.duree_estimee_minutes * 60;
      const tempsEcoule = $state.progression.temps_ecoule_secondes;
      
      return Math.max(0, dureeTotale - tempsEcoule);
    }),
    
    // Question actuelle
    questionActuelle: derived({ subscribe }, ($state) => {
      if (!$state.examenEnCours || !$state.progression) return null;
      
      const index = $state.progression.question_actuelle - 1;
      if (index >= 0 && index < $state.examenEnCours.questions.length) {
        return $state.examenEnCours.questions[index];
      }
      return null;
    }),
    
    // Nombre total de questions
    nombreTotalQuestions: derived({ subscribe }, ($state) => {
      return $state.examenEnCours?.questions.length || 0;
    }),
    
    // Vérifier si l'utilisateur a répondu à la question actuelle
    questionEstRepondue: derived({ subscribe }, ($state) => {
      if (!$state.progression || !$state.examenEnCours) return false;
      
      const questionId = $state.examenEnCours.questions[$state.progression.question_actuelle - 1]?.id_question;
      return questionId ? $state.progression.questions_repondues[questionId] !== undefined : false;
    }),
    
    // Temps par question moyenne
    tempsMoyenParQuestion: derived({ subscribe }, ($state) => {
      if (!$state.progression || !$state.examenEnCours) return 0;
      
      const questionsRepondues = Object.keys($state.progression.questions_repondues).length;
      if (questionsRepondues === 0) return 0;
      
      return Math.round($state.progression.temps_ecoule_secondes / questionsRepondues);
    })
  };

  return {
    subscribe,
    ...examenActions,
    ...derivees
  };
}

export const examenStore = createExamenStore();