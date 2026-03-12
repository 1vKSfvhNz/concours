from sqlalchemy import Column, Integer, String, Float, Text, TIMESTAMP, Boolean, ForeignKey, UniqueConstraint, Enum, JSON
from sqlalchemy.dialects.postgresql import ARRAY
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from core.database_async import Base
from enums import Matiere, NiveauDifficulte, TypeQuestion

class Question(Base):
    __tablename__ = "questions"
    
    id_question = Column(Integer, primary_key=True, index=True)
    enonce = Column(Text, nullable=False)
    matiere = Column(Enum(Matiere))
    type_question = Column(Enum(TypeQuestion), default=TypeQuestion.CHECKBOX, nullable=False)
    tags = Column(ARRAY(String))  # Pour PostgreSQL
    niveau_difficulte = Column(Enum(NiveauDifficulte), default=NiveauDifficulte.DEBUTANT)
    temps_estime_secondes = Column(Integer, default=60)
    explication = Column(Text)
    
    # Champs de niveau d'accès basés sur les plans
    plan_minimum = Column(String(16), default="free")  # Plan minimum requis: free, basic, basic+, premium, premium+
    est_gratuit = Column(Boolean, default=True, server_default='true')
    
    # Champs pour statistiques
    nombre_utilisations = Column(Integer, default=0)
    taux_reussite = Column(Float, default=0.0)
    
    created_at = Column(TIMESTAMP, server_default=func.now())
    updated_at = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())
    
    # Relations
    reponses = relationship("Reponse", back_populates="question", cascade="all, delete-orphan")
    cours = relationship("CoursQuestion", back_populates="question", cascade="all, delete-orphan")    
    sessions = relationship("SessionQuestion", back_populates="question")
        
    def est_accessible(self, plan_utilisateur: str) -> bool:
        """
        Vérifie si la question est accessible pour un niveau d'abonnement donné
        """
        niveaux_plans = {
            "free": 1,
            "basic": 2,
            "premium": 3,
            "custom": 4
        }
        
        # Si la question est gratuite
        if self.est_gratuit:
            return True
            
        # Vérifier le plan minimum requis
        niveau_requis = niveaux_plans.get(self.plan_minimum.lower(), 0)
        niveau_utilisateur = niveaux_plans.get(plan_utilisateur.lower(), 0)
        
        return niveau_utilisateur >= niveau_requis
    
    def get_plan_requis(self) -> str:
        """Retourne le plan minimum requis pour cette question"""
        return self.plan_minimum

class Reponse(Base):
    __tablename__ = "reponses"
    
    id_reponse = Column(Integer, primary_key=True, index=True)
    id_question = Column(Integer, ForeignKey("questions.id_question", ondelete="CASCADE"), nullable=False)
    texte_reponse = Column(Text, nullable=False)
    est_correcte = Column(Boolean, default=False)
    ordre_affichage = Column(Integer, default=0)
    annee = Column(Integer, nullable=False)

    created_at = Column(TIMESTAMP, server_default=func.now())
    updated_at = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())
    
    # Relation
    question = relationship("Question", back_populates="reponses")

class CoursQuestion(Base):
    __tablename__ = "cours_questions"
    
    id = Column(Integer, primary_key=True, index=True)
    cours_id = Column(Integer, ForeignKey("cours.id_cours", ondelete="CASCADE"), nullable=False)
    question_id = Column(Integer, ForeignKey("questions.id_question", ondelete="CASCADE"), nullable=False)
    ordre = Column(Integer, nullable=False, default=0)          # Ordre d'apparition dans le cours
    points = Column(Float, default=1.0)                         # Poids pour le calcul du score
    
    # Relations
    cours = relationship("Cours", back_populates="questions")
    question = relationship("Question", back_populates="cours")

    __table_args__ = (
        UniqueConstraint("cours_id", "question_id", name="unique_cours_question"),
    )

class SessionQuestion(Base):
    __tablename__ = "session_question"
    
    id_session_question = Column(Integer, primary_key=True, index=True)
    id_session = Column(Integer, ForeignKey("session_concours.id_session", ondelete="CASCADE"), nullable=False)
    id_question = Column(Integer, ForeignKey("questions.id_question", ondelete="CASCADE"), nullable=False)
    ordre_dans_session = Column(Integer, nullable=False)
    points_question = Column(Integer, default=1)
    theme_specifique = Column(String(32))

    created_at = Column(TIMESTAMP, server_default=func.now())
    updated_at = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())
    
    # Relations
    session = relationship("SessionConcours", back_populates="questions")
    question = relationship("Question", back_populates="sessions")
    
    # Contrainte d'unicité pour éviter les doublons dans une session
    __table_args__ = (
        UniqueConstraint("id_session", "id_question", name="uq_session_question"),
    )