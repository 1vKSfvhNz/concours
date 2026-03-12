// types/concours.ts
export type TypeConcours = string; // À remplacer par vos types réels depuis enums.ts

export enum PlanMinimumEnum {
  FREE = "free",
  BASIC = "basic",
  PREMIUM = "premium",
  CUSTOM = "custom"
}

export interface CycleResponse{
  id_cycle: number
  label: string
}

export interface ConcoursBase {
  type_concours: string;
  description?: string;
  proportions_matiere: Record<string, number>;
  proportions_niveau: Record<string, number>;
  plan_minimum: PlanMinimumEnum;
  est_gratuit: boolean;
  prix_participation: number;
}

export interface ConcoursCreate extends ConcoursBase {}

export interface ConcoursUpdate {
  description?: string;
  proportions_matiere?: Record<string, number>;
  plan_minimum?: PlanMinimumEnum;
  est_gratuit?: boolean;
  prix_participation?: number;
}

export interface ConcoursResponse extends ConcoursBase {
  id_concours: number;
  created_at: string;
  updated_at: string;
  
  est_accessible(plan_utilisateur: string): boolean;
}

export interface SessionConcoursBase {
  id_concours: number;
  id_cycle: number | null;
  annee: number;
  plan_minimum: PlanMinimumEnum;
  est_gratuit: boolean;
  prix_inscription: number;
  duree_minutes: number | null;
}

export interface SessionConcoursCreate extends SessionConcoursBase {}

export interface SessionConcoursUpdate {
  id_cycle?: number;
  duree_minutes?: number;
  plan_minimum?: PlanMinimumEnum;
  est_gratuit?: boolean;
  prix_inscription?: number;
}

export interface SessionConcoursResponse extends SessionConcoursBase {
  id_session: number;
  label_cycle?: string;
  created_at: string;  
}

export interface ConcoursWithDetails extends ConcoursResponse {
  sessions: SessionConcoursResponse[];
}

export interface ConcoursStats {
  total_concours: number;
  total_sessions: number;
  concours_par_type: Record<TypeConcours, number>;
  sessions_par_annee: Record<number, number>;
  taux_utilisation: number;
}

export interface PaginatedConcoursResponse {
  data: ConcoursResponse[];
  total: number;
  page: number;
  per_page: number;
  total_pages: number;
}
