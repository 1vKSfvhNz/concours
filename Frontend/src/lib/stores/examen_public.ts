import type {
  ExamenResponse,
  ResultatExamenResponse,
} from '$lib/types/examen';
import { api } from '$lib/services/api';

export interface DemoExamRequest {
  type_concours: string;
  nombre_questions?: number;
  cycle_session?: string;
}

export interface CorrectionRequest {
  examen_uuid: string;
  type_concours: string;
  reponses: Record<string, number | number[]>;
  ordre_questions: Record<string, number>;
  duree_secondes: number
}

export interface ConcoursDisponible {
  id_concours: number;
  type_concours: string;
  questions_gratuites: number;
}

export interface LimitationsDemo {
  max_questions: number;
  expiration: string;
  access: string;
}

export interface ConcoursDemoResponse {
  total: number;
  concours: ConcoursDisponible[];
  message: string;
  limitations: LimitationsDemo;
}

export interface SessionDemoInfo {
  session_id: number;
  nom_session: string;
  annee: number;
  cycle_session: string;
  questions_gratuites: number;
  max_questions_demo: number;
  duree_officielle: number;
  nombre_questions_original: number;
  statistiques?: {
    niveaux_difficulte: Record<string, number>;
    niveau_acces: string;
  };
  instructions?: {
    type?: string;
    description?: string;
    limitations?: string;
  };
}

export interface DemoStats {
  statistiques: {
    total_concours_disponibles: number;
    total_questions_publiques: number;
    moyenne_questions_par_concours: number;
    questions_par_type: Record<string, number>;
  };
  top_concours: Array<{
    type: string;
    nom?: string;
    questions: number;
  }>;
  limitations: {
    max_questions_par_examen: number;
    types_questions: string;
    niveaux: string;
    sauvegarde: string;
  };
  message?: string;
}

export interface SessionSimulationRequest {
  nombre_questions: number;
  melanger_questions?: boolean;
}

export class ExamenPublicAPI {
  private static basePath = '/examen/demo';

  /**
   * Récupère la liste des concours disponibles pour les tests démo
   */
  static async getConcoursDisponibles(): Promise<ConcoursDemoResponse> {
    try {
      const response = await api.get<ConcoursDemoResponse>(
        `${this.basePath}/concours-disponibles`
      );
      return response;
    } catch (error: any) {
      const errorMessage = error.response?.data?.detail || 
                          error.message || 
                          'Impossible de récupérer les concours disponibles';
      throw new Error(errorMessage);
    }
  }

  /**
   * Génère un examen démo sauvegarderExamenLocal
   */
  static async genererExamenDemo(request: DemoExamRequest): Promise<ExamenResponse> {
    try {
      const params = {
        type_concours: request.type_concours,
        nombre_questions: request.nombre_questions || 10,
        ...(request.cycle_session && { cycle_session: request.cycle_session })
      };

      const response = await api.post<ExamenResponse>(
        `${this.basePath}/generer`,
        null, // Pas de body dans la requête POST
        { params }
      );
      return response;
    } catch (error: any) {
      const errorMessage = error.response?.data?.detail || 
                          error.message || 
                          'Erreur lors de la génération de l\'examen';
      throw new Error(errorMessage);
    }
  }

  /**
   * Soumet un examen démo pour correction
   */
  static async corrigerExamenDemo(request: CorrectionRequest): Promise<ResultatExamenResponse> {
    try {
      const response = await api.post<ResultatExamenResponse>(
        `${this.basePath}/${encodeURIComponent(request.examen_uuid)}/corriger`,
        {
          type_concours: request.type_concours,
          reponses: request.reponses,
          ordre_questions: request.ordre_questions,
          duree_secondes: request.duree_secondes
        }
      );
      return response;
    } catch (error: any) {
      const errorMessage = error.response?.data?.detail || 
                          error.message || 
                          'Erreur lors de la correction de l\'examen';
      throw new Error(errorMessage);
    }
  }

  /**
   * Récupère les informations d'une session pour la démo
   */
  static async getSessionDemoInfo(sessionId: number): Promise<SessionDemoInfo> {
    try {
      const response = await api.get<SessionDemoInfo>(
        `${this.basePath}/session/${sessionId}/info`
      );
      return response;
    } catch (error: any) {
      const errorMessage = error.response?.data?.detail || 
                          error.message || 
                          'Session non disponible';
      throw new Error(errorMessage);
    }
  }

  /**
   * Crée une simulation basée sur une session réelle
   */
  static async creerSimulationDemo(
    sessionId: number,
    request: SessionSimulationRequest = { nombre_questions: 10 }
  ): Promise<ExamenResponse> {
    try {
      const response = await api.post<ExamenResponse>(
        `${this.basePath}/session/${sessionId}/generer`,
        null,
        { params: request }
      );
      return response;
    } catch (error: any) {
      const errorMessage = error.response?.data?.detail || 
                          error.message || 
                          'Erreur lors de la création de la simulation';
      throw new Error(errorMessage);
    }
  }

  /**
   * Récupère les statistiques des tests démo
   */
  static async getDemoStats(): Promise<DemoStats> {
    try {
      const response = await api.get<DemoStats>(`${this.basePath}/stats`);
      return response;
    } catch (error: any) {
      const errorMessage = error.response?.data?.detail || 
                          error.message || 
                          'Impossible de récupérer les statistiques';
      throw new Error(errorMessage);
    }
  }

  // Méthodes de gestion du localStorage (côté client uniquement)

  /**
   * Sauvegarde l'examen en cours dans le localStorage
   */
  static sauvegarderExamenLocal(examen: ExamenResponse, reponses: Record<string, number | number[]> = {}, ordre_reponses: Record<string, number> = {}): void {
    if (typeof window === 'undefined') return;
    
    if (!examen.examen_uuid) {
      console.error('Impossible de sauvegarder l\'examen sans ID');
      return;
    }
    
    const sauvegarde = {
      examen,
      reponses,
      ordre_reponses,
      timestamp: new Date().toISOString(),
      expire: new Date(Date.now() + 15 * 60 * 1000).toISOString() // 24h
    };
    
    localStorage.setItem(`examen_demo_${examen.examen_uuid}`, JSON.stringify(sauvegarde));
  }

  /**
   * Récupère un examen sauvegardé depuis le localStorage
   */
  static recupererExamenLocal(examenId: string): {
    examen: ExamenResponse;
    reponses: Record<number, number>;
    timestamp: string;
  } | null {
    if (typeof window === 'undefined') return null;
    
    const data = localStorage.getItem(`examen_demo_${examenId}`);
    
    if (!data) return null;
    
    try {
      const sauvegarde = JSON.parse(data);
      
      // Vérifier si la sauvegarde a expiré
      if (new Date(sauvegarde.expire) < new Date()) {
        localStorage.removeItem(`examen_demo_${examenId}`);
        return null;
      }
      
      return sauvegarde;
    } catch {
      return null;
    }
  }

  /**
   * Sauvegarde le résultat dans le localStorage
   */
  static sauvegarderResultat(resultat: ResultatExamenResponse & { examen_id?: string }): string {
    if (typeof window === 'undefined') return '';
    
    const resultats = this.recupererResultats();
    
    // Générer un ID unique pour le résultat
    const resultatId = crypto.randomUUID();
    
    resultats.push({
      ...resultat,
      id: resultatId,
      saved_at: new Date().toISOString()
    });
    
    // Garder seulement les 10 derniers résultats
    if (resultats.length > 10) {
      resultats.splice(0, resultats.length - 10);
    }
    
    localStorage.setItem('examen_demo_resultats', JSON.stringify(resultats));
    
    return resultatId;
  }

  /**
   * Récupère tous les résultats sauvegardés
   */
  static recupererResultats(): Array<ResultatExamenResponse & { id: string; saved_at: string }> {
    if (typeof window === 'undefined') return [];
    
    const data = localStorage.getItem('examen_demo_resultats');
    if (!data) return [];
    
    try {
      return JSON.parse(data);
    } catch {
      return [];
    }
  }

  /**
   * Efface un examen sauvegardé
   */
  static effacerExamenLocal(examenId: string): void {
    if (typeof window === 'undefined') return;
    localStorage.removeItem(`examen_demo_${examenId}`);
  }

  /**
   * Efface tous les résultats sauvegardés
   */
  static effacerTousResultats(): void {
    if (typeof window === 'undefined') return;
    localStorage.removeItem('examen_demo_resultats');
  }

  /**
   * Vérifie si un examen existe dans le localStorage
   */
  static examenExisteLocal(examenId: string): boolean {
    if (typeof window === 'undefined') return false;
    
    const data = localStorage.getItem(`examen_demo_${examenId}`);
    if (!data) return false;
    
    try {
      const sauvegarde = JSON.parse(data);
      // Vérifier si la sauvegarde a expiré
      if (new Date(sauvegarde.expire) < new Date()) {
        localStorage.removeItem(`examen_demo_${examenId}`);
        return false;
      }
      return true;
    } catch {
      return false;
    }
  }

  /**
   * Récupère un résultat par son ID depuis localStorage
   */
  static recupererResultatParId(resultatId: string): (ResultatExamenResponse & { id: string; saved_at: string }) | null {
    if (typeof window === 'undefined') return null;
    
    const resultats = this.recupererResultats();
    return resultats.find(r => r.id === resultatId) || null;
  }
}