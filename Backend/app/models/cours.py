# models/cours.py
from sqlalchemy import Column, Integer, String, Text, ForeignKey, JSON, Float, Boolean, Enum, TIMESTAMP
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from core.database_async import Base
from enums import Matiere, NiveauConcours, NiveauDifficulte

class Cours(Base):
    __tablename__ = "cours"
    
    id_cours = Column(Integer, primary_key=True, index=True)
    matiere = Column(Enum(Matiere), nullable=False)
    titre = Column(String(200), nullable=False)
    description = Column(Text)
    duree_estimee_minutes = Column(Integer)
    niveau_difficulte = Column(Enum(NiveauDifficulte), default=NiveauDifficulte.DEBUTANT)
    tags = Column(JSON)  # pour le filtrage
    
    # Colonnes pour le système d'abonnement
    plan_minimum = Column(String(16), default="free")  # Plan minimum requis: free, basic, premium
    prix_achat_unique = Column(Float, default=0.0)  # Prix si achat à l'unité
    est_gratuit = Column(Boolean, default=True)  # Le cours est-il gratuit ?
    est_actif = Column(Boolean, default=True)
    
    # Métadonnées
    created_at = Column(TIMESTAMP, server_default=func.now())
    updated_at = Column(TIMESTAMP, onupdate=func.now())
    
    # Relations
    questions = relationship("CoursQuestion", back_populates="cours", cascade="all, delete-orphan")
    
    def est_accessible(self, plan_utilisateur: str) -> bool:
        """
        Vérifie si le cours est accessible avec le plan de l'utilisateur
        """
        niveaux_plans = {
            "free": 1,
            "basic": 2, 
            "premium": 3,
            "custom": 4
        }
        
        # Si le cours est gratuit
        if self.est_gratuit:
            return True
            
        # Vérifier si l'utilisateur a le plan minimum requis
        niveau_requis = niveaux_plans.get(self.plan_minimum.lower(), 0)
        niveau_utilisateur = niveaux_plans.get(plan_utilisateur.lower(), 0)
        
        return niveau_utilisateur >= niveau_requis
    
