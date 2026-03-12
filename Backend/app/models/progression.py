# models/progression.py
from sqlalchemy import Column, Integer, ForeignKey, Float, DateTime, Boolean, JSON, String
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from core.database_async import Base

class ProgressionCours(Base):
    __tablename__ = "progression_cours"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    cours_id = Column(Integer, ForeignKey("cours.id_cours"), nullable=False)
    
    pourcentage_completion = Column(Float, default=0.0)
    nb_questions_repondues = Column(Integer, default=0)  # incrémenté à chaque réponse
    questions_repondues_ids = Column(JSON, default=list)
    
    date_debut = Column(DateTime(timezone=True), server_default=func.now())
    date_fin = Column(DateTime(timezone=True), nullable=True)
    is_termine = Column(Boolean, default=False)

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    user = relationship("User")
    cours = relationship("Cours")

class ResultatExamen(Base):
    __tablename__ = "resultat_examen"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    id_session = Column(Integer, ForeignKey("session_concours.id_session"), nullable=True)
    id_concours = Column(Integer, ForeignKey("concours.id_concours", ondelete="CASCADE"), nullable=False)
    examen_uuid = Column(String(36), nullable=False, unique=True)
    mode = Column(String(8), nullable=False)  # ajout du mode
    score = Column(Integer, nullable=False)
    total_questions = Column(Integer, nullable=True)
    pourcentage = Column(Float, nullable=False)
    duree = Column(String(8), nullable=False)  # temps passé au format HH:MM:SS (conservé pour compatibilité)
    reponses_donnees = Column(JSON, nullable=False)  # stockage des réponses (correspond à 'reponses')
    ordre_questions = Column(JSON, nullable=False)  # ajout de l'ordre des questions
    date_passage = Column(DateTime(timezone=True), server_default=func.now())

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    user = relationship("User", back_populates="examens")
    session = relationship("SessionConcours", back_populates="examens")
    concours = relationship("Concours", back_populates="examens")

    def __repr__(self):
        return (
            f"<ResultatExamen(id={self.id}, user_id={self.user_id}, id_concours={self.id_concours}, "
            f"score={self.score}/{self.total_questions}, pourcentage={self.pourcentage}%, "
            f"duree='{self.duree}', date_passage={self.date_passage})>"
        )
