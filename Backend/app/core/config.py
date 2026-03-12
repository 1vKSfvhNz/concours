from pydantic_settings import BaseSettings, SettingsConfigDict
import re

class Settings(BaseSettings):
    # Application
    PROJECT_NAME: str = "CONCOURS+"
    VERSION: str = "1.0.0"
    API_V1_STR: str = "/api/v1"
    
    # Security
    SECRET_KEY: str
    ORANGE_MONEY_API_KEY: str
    MOOV_MONEY_API_KEY: str
    ALGORITHM: str
    ACCESS_TOKEN_EXPIRE_MINUTES: int
    ACCESS_TOKEN_EXPIRE_HOURS: int
    REFRESH_TOKEN_EXPIRE_DAYS: int
    REFRESH_TOKEN_EXPIRE_WEEKS: int

    # Méthode d'envoi
    SMTP_SERVER: str
    SMTP_PORT: int
    SMTP_USERNAME: str
    SMTP_PASSWORD: str
    EMAIL_FROM: str
    EMAIL_FROM_NAME: str

    CURRENCY: str
    FRONTEND_URL: str
    SUPPORT_EMAIL: str
    SITE_URL: str
           
    ENVIRONMENT: str
    DEBUG: bool

    # Database
    DATABASE_URL: str
    DATABASE_ASYNC_URL: str
        
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8"
    )

def format_duree(seconds: int) -> str:
    if seconds < 60:
        return f"{seconds} s"
    elif seconds < 3600:
        return f"{seconds // 60} min"
    else:
        h = seconds // 3600
        m = (seconds % 3600) // 60
        return f"{h} h {m} min"

def parse_duree(duree: str) -> int:
    """
    Convertit une durée texte en secondes.
    Exemples :
    - "45 s"        -> 45
    - "2 min"       -> 120
    - "1 h 30 min"  -> 5400
    - "1 h"         -> 3600
    """

    if not duree:
        return 0

    duree = duree.lower().strip()
    total_seconds = 0

    # heures
    match_h = re.search(r"(\d+)\s*h", duree)
    if match_h:
        total_seconds += int(match_h.group(1)) * 3600

    # minutes
    match_min = re.search(r"(\d+)\s*min", duree)
    if match_min:
        total_seconds += int(match_min.group(1)) * 60

    # secondes
    match_s = re.search(r"(\d+)\s*s", duree)
    if match_s:
        total_seconds += int(match_s.group(1))

    return total_seconds

settings = Settings()