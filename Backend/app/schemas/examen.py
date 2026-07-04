# schemas/examen.py
from pydantic import BaseModel, Field, ConfigDict
from typing import List, Optional, Dict, Any, Union
from datetime import datetime
from enums import ModeExamen, NiveauDifficulte

# ========== ENUMS ==========

class CorrectionRequest(BaseModel):
    type_concours: str
    ordre_questions: Dict[int, int]
    reponses: Dict[str, Union[int, List[int]]]
    duree_secondes: int

# ========== REQUÊTES ==========
class ExamenRequest(BaseModel):
    """Requête pour générer un examen"""
    id_concours: int = Field(..., description="Type de concours (ex: 'fonction publique', 'medecine')")
    nombre_questions: Optional[int] = Field(..., ge=5, le=60, description="Nombre de questions à générer")
    mode: ModeExamen = Field(..., description="Mode d'examen")
    difficulte: Optional[NiveauDifficulte] = Field(None, description="Niveau de difficulté")
    themes: Optional[List[str]] = Field(None, description="Thèmes spécifiques à inclure")

    """Requête pour une simulation spécifique"""
    id_session: Optional[int] = Field(None, description="ID de session spécifique")
    respecter_duree_officielle: Optional[bool] = Field(True, description="Respecter la durée officielle de la session")
    melanger_questions: Optional[bool] = Field(True, description="Mélanger l'ordre des questions")
    melanger_reponses: Optional[bool] = Field(True, description="Mélanger l'ordre des réponse")


    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "type_concours": "fonction publique",
                "cycle_session": "A",
                "nombre_questions": 20,
                "mode": "entrainement",
                "difficulte": "moyen",
                "themes": ["mathématiques", "culture générale"]
            }
        }
    )

class SoumissionExamen(BaseModel):
    """Soumission des réponses d'un examen"""
    id_concours: int
    id_session: Optional[int] = Field(None, description="ID de session si simulation spécifique")
    examen_uuid: str = Field(...)
    mode: ModeExamen
    reponses: Dict[int, Union[int, List[int]]] = Field(..., description="Mapping {id_question: id_reponse}")
    ordre_questions: Dict[int, int]
    duree_secondes: int = Field(..., ge=1, description="Temps passé en secondes")

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "type_concours": "fonction publique",
                "id_cycle": "A",
                "mode": "entrainement",
                "reponses": {1: 5, 2: 8, 3: 12},
                "duree_secondes": 1800,
                "questions_ids": [1, 2, 3, 4, 5]
            }
        }
    )

# ========== RÉPONSES ==========
class QuestionExamen(BaseModel):
    """Format de question pour un examen (réponses mélangées)"""
    id_question: int
    enonce: str
    type_question: str
    reponses: List["ReponseExamen"]
    points: int = Field(1, description="Points pour cette question")
    temps_suggere_secondes: Optional[int] = Field(60, description="Temps suggéré en secondes")
    
    model_config = ConfigDict(from_attributes=True)

class ReponseExamen(BaseModel):
    """Format de réponse pour un examen (sans indication de correction)"""
    id_reponse: int
    texte_reponse: str
    ordre_affichage: int
    
    model_config = ConfigDict(from_attributes=True)

class ExamenResponse(BaseModel):
    """Réponse avec l'examen généré"""
    examen_uuid: str = Field(None, description="Identifiant unique de l'examen")
    id_concours: int
    type_concours: str
    id_session: Optional[int] = None
    session: Optional[str] = None
    questions: List[QuestionExamen]
    mode: ModeExamen
    nombre_questions: int
    duree_estimee_minutes: int = Field(..., description="Durée estimée en minutes")
    timestamp_generation: datetime
    instructions: Optional[Dict[str, Any]] = Field(None, description="Instructions spécifiques")
    
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "type_concours": "fonction publique",
                "cycle_session": "A",
                "mode": "entrainement",
                "nombre_questions": 20,
                "duree_estimee_minutes": 30,
                "timestamp_generation": "2024-01-15T10:30:00"
            }
        }
    )

class DetailCorrection(BaseModel):
    """Détail de correction pour une question"""
    question_enonce: str
    type_question: str
    reponse_texte_utilisateur: Optional[str]
    reponse_texte_correcte: str
    est_correcte: bool
    explication: Optional[str] = Field(None, description="Explication de la réponse")
    niveau_difficulte: Optional[str] = Field(None)
    tags: Optional[List[str]] = None

class ResultatExamenResponse(BaseModel):
    """Résultat d'un examen soumis"""
    examen_uuid: str = Field(..., description="uuid")
    type_concours: str = Field(..., description="Mode")
    session: Optional[str] = Field(None, description="Mode")
    mode: str = Field(..., description="Mode")
    score: int = Field(..., description="Nombre de bonnes réponses")
    total_questions: int = Field(..., description="Nombre total de questions")
    pourcentage: float = Field(..., description="Pourcentage de réussite")
    duree: str = Field(..., description="Temps total passé")
    note_sur_20: Optional[float] = Field(None, description="Note sur 20")
    details_correction: List[DetailCorrection]
    statistiques: Dict[str, Any] = Field(default_factory=dict, description="Statistiques supplémentaires")
    recommendations: Optional[List[str]] = Field(None, description="Recommandations d'amélioration")
    date_soumission: datetime
    
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "score": 15,
                "total_questions": 20,
                "pourcentage": 75.0,
                "duree_secondes": 1500,
                "classement": "15/20",
                "note_sur_20": 15.0,
                "statistiques": {
                    "temps_moyen_question": 75,
                    "themes_a_ameliorer": ["mathématiques", "droit"]
                }
            }
        }
    )

# ========== STATISTIQUES ==========
class StatistiquesExamen(BaseModel):
    """Statistiques d'examen pour l'utilisateur"""
    total_examens_passes: int
    meilleur_score: float
    score_moyen: float
    temps_moyen_secondes: int
    themes_maitrises: List[str]
    themes_a_travailler: List[str]
    evolution_scores: List[Dict[str, Any]] = Field(default_factory=list, description="Évolution dans le temps")
    dernier_examen: Optional[Dict[str, Any]] = Field(None, description="Dernier examen passé")

class RequeteHistorique(BaseModel):
    """Requête pour récupérer l'historique des examens"""
    type_concours: Optional[str] = None
    cycle_session: Optional[str] = None
    date_debut: Optional[datetime] = None
    date_fin: Optional[datetime] = None
    limit: int = Field(50, le=100)
    offset: int = 0

class ExamenHistorique(BaseModel):
    """Entrée d'historique d'examen"""
    examen_uuid: str
    type_concours: str
    mode: str
    score: int
    total_questions: int
    pourcentage: float
    duree: str
    date_passage: datetime
    
    model_config = ConfigDict(from_attributes=True)

# ========== SIMULATION ==========
class SimulationRequest(ExamenRequest):
    """Requête pour une simulation spécifique"""
    id_session: Optional[int] = Field(None, description="ID de session spécifique")
    respecter_duree_officielle: Optional[bool] = Field(True, description="Respecter la durée officielle de la session")
    melanger_questions: Optional[bool] = Field(True, description="Mélanger l'ordre des questions")
    melanger_reponses: Optional[bool] = Field(True, description="Mélanger l'ordre des réponse")

class SimulationInfo(BaseModel):
    """Informations sur une simulation"""
    session_id: int
    nom_session: str
    annee: int
    duree_officielle_minutes: int
    nombre_questions_original: int
    description: Optional[str] = None

# ========== PROGRESSION ==========
class ProgressionExamen(BaseModel):
    """Progression dans un examen"""
    question_actuelle: int = Field(..., ge=1, description="Numéro de la question actuelle")
    questions_repondues: Dict[int, int] = Field(default_factory=dict, description="Questions déjà répondues")
    temps_ecoule_secondes: int = Field(0, description="Temps écoulé depuis le début")
    examen_sauvegarde: Optional[ExamenResponse] = Field(None, description="Examen en cours")

class SauvegardeExamen(BaseModel):
    """Sauvegarde d'un examen en cours"""
    id_examen: str
    progression: ProgressionExamen
    date_sauvegarde: datetime
    expire_le: datetime = Field(..., description="Date d'expiration de la sauvegarde")

# Mise à jour des références circulaires
QuestionExamen.model_rebuild()
ReponseExamen.model_rebuild()