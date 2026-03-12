import type { ResultatExamenResponse } from "./examen";

// Progression complète retournée par le backend
export interface ProgressionCoursResponse {
  id: number;
  user_id: number;
  cours_id: number;
  pourcentage_completion: number;
  nb_questions_repondues: number;
  questions_repondues_ids: number[];   // ✅ nouveau
  total_questions: number;            // (optionnel, souvent présent dans la réponse)
  date_debut: string;                // ISO date
  date_fin: string | null;
  is_termine: boolean;
  statut: string;
  // éventuellement d'autres champs comme date_passage, statut si conservés
}

// Pour l'appel start, le cours peut être typé séparément
export interface CoursInfo {
  id: number;
  titre: string;
  duree_estimee: number;
  total_questions: number;
}

export interface StartCourseResponse {
  message: string;
  progression: ProgressionCoursResponse;
  cours: CoursInfo;
}

export interface UpdateProgressResponse {
  message: string;
  progression: ProgressionCoursResponse;   // ✅ l'API retourne maintenant l'objet complet
}

export interface MiseAJourProgression{
  cours_id: number
  est_complete: boolean
  temps_passe_minutes: number
  score_quiz: number
  tentative: number
}

export interface ActiviteCours {
  id: number;
  cours_id: number;
  cours_titre: string;
  pourcentage: number;
  date: string;
}

export interface ActiviteExamen {
  uuid: string;
  type_concours: string;
  score: number;
  total_questions: number;
  date: string;
}

export interface ActiviteRecente {
  cours: ActiviteCours[];
  examens: ActiviteExamen[];
}

export interface DashboardResponse {
  // ---- Période dashboard ----
  period: 'day' | 'week' | 'month';
  cours_completes: number;
  examens_passes: number;
  temps_etude_minutes: number;
  activite_recente: ActiviteRecente;
  recommandations: any[]; // à typer plus tard

  // ---- Statistiques globales utilisateur ----
  total_cours_commences: number;
  total_cours_termines: number;
  total_examens_passes: number;
  meilleur_score: number;
  score_moyen: number;
  pourcentage_reussite_global: number;
  temps_total_etude_minutes: number;
  jours_streak: number;
  badges_obtenus: string[];
  niveau_global: string;
  points_experience: number;
}
