# enums.py
from enum import Enum

class StatutProgression(str, Enum):
    """Statut de progression d'un cours"""
    NON_COMMENCE = "non_commence"
    EN_COURS = "en_cours"
    TERMINE = "termine"

class NiveauConcours(Enum):
    """Niveaux de concours"""
    DIRECT = "direct"
    PROFESSIONNEL = "professionnel"

class ModeExamen(Enum):
    DEMO = "demo"
    EXAMEN = "examen"
    SIMULATION = "simulation"

    @classmethod
    def _missing_(cls, value):
        if isinstance(value, str):
            value = value.lower()
            return cls.__members__.get(value.upper())

class TypeQuestion(Enum):
    RADIOBOX = 'radiobox'
    CHECKBOX = 'checkbox'

class Matiere(Enum):
    """Matières disponibles"""
    MATH = "math"
    SVT = "svt"
    DROIT = "droit"
    ECONOMIE = "economie"
    PSYCHOTECHNIQUE = "psychotechnique"
    CULTURE_GENERALE = "culture_generale"
    FRANCAIS = "francais"
    ANGLAIS = "anglais"
    HISTOIRE = "histoire"
    GEOGRAPHIE = "geographie"

    @classmethod
    def _missing_(cls, value):
        if isinstance(value, str):
            value = value.lower()
            return cls.__members__.get(value.upper())

class NiveauDifficulte(Enum):
    """Niveaux de difficulté"""
    DEBUTANT = "debutant"
    INTERMEDIAIRE = "intermediaire"
    AVANCE = "avance"

class TypeConcours(Enum):
    """Types de concours basés sur les intitulés de la session 2025"""
    ENAREF = "enaref"                # Concours de l'École Nationale des Régies Financières
    ENA = "ena"                       # École Nationale d'Administration (administrateurs civils, etc.)
    SANTE = "sante"                    # Santé (médecins, pharmaciens, infirmiers, techniciens de santé, etc.)
    EDUCATION = "education"             # Éducation (professeurs, éducateurs, conseillers d'orientation, etc.)
    ENVIRONNEMENT = "environnement"       # Environnement (agents, inspecteurs, techniciens)
    AGRICULTURE = "agriculture"           # Agriculture et élevage (agents, ingénieurs, techniciens)
    ECONOMIE = "economie"                 # Affaires économiques, développement (adjoints, assistants, conseillers)
    TRAVAIL = "travail"                   # Inspection et contrôle du travail
    CULTURE = "culture"                    # Affaires culturelles, patrimoine
    TOURISME = "tourisme"                  # Services touristiques et hôteliers
    COMMUNICATION = "communication"         # Journalisme, sciences de l'information et de la communication
    INFRASTRUCTURES = "infrastructures"     # Génie civil, transport, géomètres
    DATA = "data"                           # Statistique, informatique
    DOCUMENTATION = "documentation"          # Archivistique, bibliothéconomie, documentation
    ADMINISTRATION = "administration"        # Gestion RH, secrétariat, affaires étrangères, etc.
    SOCIAL = "social"                        # Droits humains, promotion du genre, jeunesse, éducation sociale
    