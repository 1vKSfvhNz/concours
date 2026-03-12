import type { QuestionResponse } from "./question";

// types/cours.ts
export enum NiveauDifficulte {
  DEBUTANT = "débutant",
  INTERMEDIAIRE = "intermédiaire",
  AVANCE = "avancé",
  EXPERT = "expert"
}

export enum PlanMinimumEnum {
  FREE = "free",
  BASIC = "basic",
  PREMIUM = "premium",
  CUSTOM = "custom"
}

export interface MatiereResponse {
  value: string;
  label: string;
}

export interface CoursBase {
  matiere: string;
  titre: string;
  description?: string;
  duree_estimee_minutes?: number;
  niveau_difficulte: NiveauDifficulte;
  tags?: string[];
  plan_minimum: PlanMinimumEnum;
  prix_achat_unique: number;
  est_gratuit: boolean;
}

export interface CoursResponse extends CoursBase {
  id_cours: number;
  created_at: string;
  updated_at?: string;
  est_actif: boolean;
}

export interface CoursState {
  coursList: CoursResponse[];
  currentCours: CoursResponse | null;
  loading: boolean;
  error: string | null;
  pagination: {
    page: number;
    limit: number;
    total: number;
    total_pages: number;
    hasMore: boolean;
  };
}

export interface PaginatedCoursResponse {
  data: CoursResponse[];
  total: number;
  page: number;
  limit: number;
  total_pages: number;
}

export interface ReponseResponse {
  id_reponse: number;
  id_question: number;
  texte_reponse: string;
  est_correcte: boolean;
  ordre_affichage: number;
  annee: number;
  explication?: string;
  created_at: string;
}

export interface CoursWithQuestions {
  cours: CoursResponse;
  questions: QuestionResponse[];
  stats: {
    nombre_questions_total: number;
  };
}

export interface ParcoursBase {
  nom: string;
  type_concours?: string;
  niveau_concours?: string;
  duree_estimee_heures?: number;
  description?: string;
  plan_minimum: PlanMinimumEnum;
  prix_achat_unique: number;
  est_gratuit: boolean;
}

export interface ParcoursResponse extends ParcoursBase {
  id: number;
  created_at: string;
  updated_at?: string;
  est_actif: boolean;
}

export interface ParcoursDetailResponse extends ParcoursResponse {
  cours_associations: Array<{
    id: number;
    parcours_id: number;
    cours_id: number;
    ordre: number;
    created_at: string;
  }>;
  cours: CoursResponse[];
}

export interface CoursFilters {
  page?: number;
  limit?: number;
  matiere?: string;
  search?: string;
}