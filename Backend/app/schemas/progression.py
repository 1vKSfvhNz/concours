# schemas/progression.py
from pydantic import BaseModel, Field, ConfigDict, model_validator
from typing import Optional, List, Dict
from datetime import datetime
from enums import StatutProgression

# ========== PROGRESSION COURS ==========
class ProgressUpdateRequest(BaseModel):
    pourcentage: Optional[float] = None
    is_termine: Optional[bool] = False
    question_ids: Optional[List[int]] = None
    
class ProgressionCoursResponse(BaseModel):
    id: int
    user_id: int
    cours_id: int
    pourcentage_completion: float = Field(0.0, ge=0.0, le=100.0)
    date_debut: datetime
    date_fin: Optional[datetime] = None
    nb_questions_repondues: int   # ✅ ajouté
    questions_repondues_ids: List[int] = []   # ✅ ajouté
    total_questions: Optional[int] = None     # ✅ optionnel
    is_termine: bool = False
    statut: StatutProgression = StatutProgression.NON_COMMENCE

    @model_validator(mode="before")
    @classmethod
    def compute_statut(cls, data):
        """
        Calcule le statut à partir de pourcentage_completion
        Fonctionne pour dict ET ORM
        """
        # --- CAS ORM SQLAlchemy ---
        if not isinstance(data, dict):
            pct = getattr(data, "pourcentage_completion", 0.0)

            if pct >= 100:
                data.statut = StatutProgression.TERMINE
                data.is_termine = True
            elif pct > 0:
                data.statut = StatutProgression.EN_COURS
                data.is_termine = False
            else:
                data.statut = StatutProgression.NON_COMMENCE
                data.is_termine = False

            # S'assurer que questions_repondues_ids existe
            if not hasattr(data, "questions_repondues_ids"):
                data.questions_repondues_ids = []

            # S'assurer que total_questions existe
            if not hasattr(data, "total_questions"):
                data.total_questions = None

            return data

        # --- CAS dict ---
        # Calcul du statut directement sur le dict
        pct = data.get("pourcentage_completion", 0.0)
        if pct >= 100:
            data["statut"] = StatutProgression.TERMINE
            data["is_termine"] = True
        elif pct > 0:
            data["statut"] = StatutProgression.EN_COURS
            data["is_termine"] = False
        else:
            data["statut"] = StatutProgression.NON_COMMENCE
            data["is_termine"] = False

        # S'assurer que questions_repondues_ids existe
        data.setdefault("questions_repondues_ids", [])
        # S'assurer que total_questions existe
        data.setdefault("total_questions", None)

        return data  # ✅ ne jamais oublier de retourner


    model_config = ConfigDict(from_attributes=True)

class CoursProgressionDetail(BaseModel):
    id_cours: int
    titre: str
    matiere: str
    niveau_difficulte: Optional[str]
    ordre: int
    progression_pourcentage: float
    nb_questions_total: int
    nb_questions_repondues: int

    class Config:
        orm_mode = True
        
# ========== RÉSULTATS EXAMENS ==========
class ResultatExamenBase(BaseModel):
    session_id: Optional[int] = None
    type_concours: str
    cycle_session: str
    score: int
    total_questions: int
    pourcentage: float
    duree_secondes: int
    reponses_donnees: Dict[int, int]  # {question_id: reponse_id}


class ResultatExamenCreate(ResultatExamenBase):
    pass


class ResultatExamenResponse(ResultatExamenBase):
    id: int
    user_id: int
    date_passage: datetime
    note_sur_20: Optional[float] = None
    classement: Optional[str] = None
    rang_percentile: Optional[float] = None  # Ex: 85 = top 15%
    temps_moyen_question: float
    questions_correctes: List[int] = []
    questions_incorrectes: List[int] = []
    recommendations: List[str] = []
    
    model_config = ConfigDict(from_attributes=True)


class EvolutionProgression(BaseModel):
    """Évolution de la progression dans le temps"""
    date: datetime
    pourcentage_completion: float
    cours_id: int
    cours_titre: str


class ResumeJournee(BaseModel):
    """Résumé des activités d'une journée"""
    date: datetime
    cours_completes: int
    examens_passes: int
    temps_etude_minutes: int
    points_gagnes: int
    nouvelles_competences: List[str] = []


class ObjectifApprentissage(BaseModel):
    """Objectif d'apprentissage de l'utilisateur"""
    id: int
    titre: str
    description: str
    type_concours: str
    date_limite: Optional[datetime] = None
    est_termine: bool = False
    progression: float = Field(0.0, ge=0.0, le=100.0)
    priorite: str = "moyenne"  # haute, moyenne, basse
    cours_associes: List[int] = []


# ========== COURS AVEC PROGRESSION ==========
class CoursAvecProgression(BaseModel):
    """Cours avec la progression de l'utilisateur"""
    cours_id: int
    titre: str
    description: str
    type_concours: str
    progression: ProgressionCoursResponse
    est_premium: bool
    acces_autorise: bool
    prochaine_etape: Optional[str] = None
    estimation_fin: Optional[datetime] = None


# ========== REQUÊTES ==========
class RequeteProgression(BaseModel):
    """Requête pour récupérer la progression"""
    cours_id: Optional[int] = None
    type_concours: Optional[str] = None
    date_debut: Optional[datetime] = None
    date_fin: Optional[datetime] = None
    statut: Optional[StatutProgression] = None


from pydantic import BaseModel
from typing import List


class ActiviteCours(BaseModel):
    id: int
    cours_id: int
    cours_titre: str
    pourcentage: float
    date: str  # isoformat


class ActiviteExamen(BaseModel):
    uuid: str
    type_concours: str
    score: float
    total_questions: int
    date: str  # isoformat


class ActiviteRecente(BaseModel):
    cours: List[ActiviteCours]
    examens: List[ActiviteExamen]

class DashboardResponse(BaseModel):
    # ---- Période dashboard ----
    period: str
    cours_completes: int
    examens_passes: int
    temps_etude_minutes: float
    activite_recente: ActiviteRecente
    recommandations: List[Dict]  # à typer plus tard si besoin

    # ---- Statistiques globales utilisateur ----
    total_cours_commences: int
    total_cours_termines: int
    total_examens_passes: int
    meilleur_score: float
    score_moyen: float
    pourcentage_reussite_global: float
    jours_streak: int
    badges_obtenus: List[str] = []
    niveau_global: str = "Débutant"
    points_experience: int = 0
