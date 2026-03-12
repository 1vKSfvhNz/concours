// Enumérateurs correspondants

import type { NiveauDifficulte, PlanMinimumEnum } from "./cours";

// Base pour une réponse
export interface ReponseBase {
  texte_reponse: string;
  est_correcte?: boolean;        // par défaut False
  ordre_affichage?: number;      // par défaut 0
  annee: number;
}

// Réponse complète envoyée côté front
export interface ReponseResponse extends ReponseBase {
  id_reponse: number;
  id_question: number;
  created_at: string; // datetime en ISO string
}

// Base pour une question
export interface QuestionBase {
  enonce: string;
  matiere: string;
  type_question: string;
  tags?: string[];
  niveau_difficulte?: NiveauDifficulte;
  temps_estime_secondes?: number;
  explication: string;
  plan_minimum?: PlanMinimumEnum;
  est_gratuit?: boolean;
  nombre_utilisations?: number;
  taux_reussite?: number;
}

// Question complète envoyée côté front
export interface QuestionResponse extends QuestionBase {
  id_question: number;
  reponses: ReponseResponse[];
  created_at: string; 
  updated_at?: string;
}

export interface PaginatedQuestionsResponse {
  data: QuestionResponse[];
  total: number;
  page: number;
  limit: number;
  hasMore: boolean;
}

export interface QuestionSearchParams {
  search_term?: string;
  type_filter?: string;
  tags_filter?: string[];
  niveau_difficulte?: string;
  page?: number;
  limit?: number;
}
