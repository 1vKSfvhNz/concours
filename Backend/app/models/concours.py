from sqlalchemy import Column, Integer, String, Text, TIMESTAMP, ForeignKey, JSON, Enum, Float, Boolean, UniqueConstraint
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from core.database_async import Base
from enums import NiveauConcours

class Concours(Base):
    __tablename__ = "concours"
    __table_args__ = (
        UniqueConstraint('type_concours', name='uix_concours_type_niveau'),
    )
    
    id_concours = Column(Integer, primary_key=True, index=True)
    type_concours = Column(String(128), nullable=False, unique=True)
    description = Column(Text)
    
    # Colonnes pour le système d'abonnement
    plan_minimum = Column(String(12), default="free")  # Plan minimum requis
    est_gratuit = Column(Boolean, default=False)
    prix_participation = Column(Float, default=0.0)  # Prix pour participer au concours
    
    # Proportion des questions par matière (en pourcentage)
    proportions_matiere = Column(JSON, nullable=True)
    proportions_niveau = Column(JSON, nullable=True)
        
    created_at = Column(TIMESTAMP, server_default=func.now())
    updated_at = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())
    
    # Relations
    sessions = relationship("SessionConcours", back_populates="concours", cascade="all, delete-orphan")
    examens = relationship("ResultatExamen", back_populates="concours", cascade="all, delete-orphan")
        
    def est_accessible(self, plan_utilisateur: str) -> bool:
        """Vérifie si le concours est accessible avec le plan de l'utilisateur"""
        niveaux_plans = {
            "free": 1,
            "basic": 2,
            "premium": 3,
            "custom": 4
        }
        
        if self.est_gratuit:
            return True
            
        niveau_requis = niveaux_plans.get(self.plan_minimum.lower(), 0)
        niveau_utilisateur = niveaux_plans.get(plan_utilisateur.lower(), 0)
        
        return niveau_utilisateur >= niveau_requis
    
class SessionConcours(Base):
    __tablename__ = "session_concours"
    
    id_session = Column(Integer, primary_key=True, index=True)
    id_concours = Column(Integer, ForeignKey("concours.id_concours", ondelete="CASCADE"), nullable=False)
    annee = Column(Integer, nullable=False)
    
    # Colonnes pour le système d'abonnement
    plan_minimum = Column(String(8), default="free")
    est_gratuit = Column(Boolean, default=False)
    prix_inscription = Column(Float, default=0.0)
    
    duree_minutes = Column(Integer)

    created_at = Column(TIMESTAMP, server_default=func.now())
    updated_at = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())
    
    # Relations
    concours = relationship("Concours", back_populates="sessions")
    questions = relationship("SessionQuestion", back_populates="session", cascade="all, delete-orphan")
    examens = relationship("ResultatExamen", back_populates="session", cascade="all, delete-orphan")
    
    def est_accessible(self, plan_utilisateur: str) -> bool:
        """Vérifie si la session est accessible avec le plan de l'utilisateur"""
        if self.est_gratuit:
            return True
            
        niveaux_plans = {
            "free": 1,
            "basic": 2,
            "premium": 3,
            "custom": 4
        }
        
        niveau_requis = niveaux_plans.get(self.plan_minimum.lower(), 0)
        niveau_utilisateur = niveaux_plans.get(plan_utilisateur.lower(), 0)
        
        return niveau_utilisateur >= niveau_requis
