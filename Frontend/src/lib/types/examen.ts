// types/examen.ts
// ========== REQUÊTES ==========
export interface ExamenRequest {
  id_concours: number;
  nombre_questions: number | null;
  mode: string;
  difficulte: string | null;
  themes?: string[];

  id_session: number | null;
  respecter_duree_officielle: boolean | null;
  melanger_questions: boolean | null;
  melanger_reponses: boolean | null;
}

export interface SoumissionExamen {
  id_concours: number;
  id_session: number | null;
  examen_uuid: string;
  mode: string;
  reponses: Record<number, number | number[]>;
  ordre_questions: Record<number, number>;
  duree_secondes: number;
}

export interface SoumissionReponse {
  question_id: number;
  reponse_id: number;
  temps_question_secondes?: number;
}

// ========== RÉPONSES ==========
export interface ReponseExamen {
  id_reponse: number;
  texte_reponse: string;
  ordre_affichage: number;
}

export interface QuestionExamen {
  id_question: number;
  enonce: string;
  type_question: string;
  reponses: ReponseExamen[];
  points?: number;
  temps_suggere_secondes: number;
}

export interface ExamenResponse {
  examen_uuid: string;
  id_concours: number;
  type_concours: string;
  id_session: number | null;
  session?: string;
  questions: QuestionExamen[];
  mode: string;
  nombre_questions: number;
  duree_estimee_minutes: number;
  timestamp_generation: string;
  instructions?: Record<string, any>;
}

export interface DetailCorrection {
  question_enonce: string;
  type_question: string;
  reponse_texte_utilisateur: string | null;
  reponse_texte_correcte: string;   
  est_correcte: boolean;
  explication: string | null;
  niveau_difficulte: string | null;
  tags: string[] | null;
}

export interface ResultatExamenResponse {
  examen_uuid: string;
  type_concours: string;
  session: string | null;
  mode: string;
  score: number;
  total_questions: number;
  pourcentage: number;
  duree: string;
  note_sur_20?: number;
  details_correction: DetailCorrection[];
  statistiques?: Record<string, any>;
  recommendations?: string[];
  date_soumission: string;
}

export type ExamenEnCours = {
  examen: ExamenResponse;
  reponses: Record<string, number | number[]>;
  duree: number;
};

// ========== STATISTIQUES ==========
export interface StatistiquesExamen {
  total_examens_passes: number;
  meilleur_score: number;
  score_moyen: number;
  temps_moyen_secondes: number;
  themes_maitrises: string[];
  themes_a_travailler: string[];
  evolution_scores?: Array<Record<string, any>>;
  dernier_examen?: Record<string, any>;
}

export interface ExamenHistorique {
  examen_uuid: string;
  type_concours: string;
  mode: string;
  score: number;
  total_questions: number;
  pourcentage: number;
  duree: string;
  date_passage: string;
}

// ========== SIMULATION ==========
export interface SimulationInfo {
  session_id: number;
  nom_session: string;
  annee: number;
  duree_officielle_minutes: number;
  nombre_questions_original: number;
  description?: string;
}

// ========== PROGRESSION ==========
export interface ProgressionExamen {
  question_actuelle: number;
  questions_repondues: Record<number, number>;
  temps_ecoule_secondes: number;
  examen_sauvegarde?: ExamenResponse;
}

export interface SauvegardeExamen {
  id_examen: string;
  progression: ProgressionExamen;
  date_sauvegarde: string;
  expire_le: string;
}

// ========== COURS ==========
export interface CoursRequest {
  type_concours: string;
  cycle_session?: string;
  theme?: string;
  niveau?: string;
}

export interface CoursResponse {
  id_cours: number;
  titre: string;
  id_concours: number;
  type_concours: string;
  description: string;
  contenu: Record<string, any>;
  niveau_difficulte: string;
  duree_estimee_minutes: number;
  tags: string[];
  is_premium: boolean;
  prix?: number;
  ordre_affichage: number;
  questions_pratique?: QuestionExamen[];
  prerequis?: string[];
  objectifs: string[];
}