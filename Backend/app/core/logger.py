"""
Configuration du système de journalisation (logging) pour l'application.
Permet une gestion centralisée des logs avec différents niveaux et handlers.
"""

import logging
import sys
from logging.handlers import RotatingFileHandler
import os
from datetime import datetime
from pathlib import Path

# Créer le dossier logs s'il n'existe pas
LOG_DIR = Path("logs")
LOG_DIR.mkdir(exist_ok=True)

# Format des logs
LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
LOG_DATE_FORMAT = "%Y-%m-%d %H:%M:%S"

# Niveaux de log par environnement
LOG_LEVELS = {
    "development": logging.DEBUG,
    "testing": logging.INFO,
    "production": logging.WARNING,
    "default": logging.INFO
}

def setup_logging(
    env: str = "development",
    log_to_file: bool = True,
    log_to_console: bool = True,
    max_file_size_mb: int = 10,
    backup_count: int = 5
) -> logging.Logger:
    """
    Configure le système de journalisation.
    
    Args:
        env: Environnement d'exécution (development, testing, production)
        log_to_file: Si True, écrit les logs dans un fichier
        log_to_console: Si True, affiche les logs dans la console
        max_file_size_mb: Taille maximale des fichiers de log en MB
        backup_count: Nombre de fichiers de backup à conserver
    
    Returns:
        Le logger root configuré
    """
    # Nettoyer les handlers existants
    logging.getLogger().handlers.clear()
    
    # Créer le logger root
    logger = logging.getLogger()
    
    # Définir le niveau de log en fonction de l'environnement
    log_level = LOG_LEVELS.get(env.lower(), LOG_LEVELS["default"])
    logger.setLevel(log_level)
    
    # Formatter
    formatter = logging.Formatter(LOG_FORMAT, LOG_DATE_FORMAT)
    
    # Handler console
    if log_to_console:
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(log_level)
        console_handler.setFormatter(formatter)
        logger.addHandler(console_handler)
    
    # Handler fichier
    if log_to_file:
        # Nom du fichier avec date
        current_date = datetime.now().strftime("%Y-%m-%d")
        log_file = LOG_DIR / f"app_{current_date}.log"
        
        # Handler rotatif pour limiter la taille des fichiers
        file_handler = RotatingFileHandler(
            filename=log_file,
            maxBytes=max_file_size_mb * 1024 * 1024,  # Convertir en bytes
            backupCount=backup_count,
            encoding="utf-8"
        )
        
        file_handler.setLevel(log_level)
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)
    
    # Logger spécifique pour les requêtes SQL (si SQLAlchemy)
    sql_logger = logging.getLogger("sqlalchemy.engine")
    sql_logger.setLevel(logging.WARNING if env == "production" else logging.INFO)
    
    # Logger pour les requêtes HTTP (si utilisé)
    uvicorn_logger = logging.getLogger("uvicorn")
    uvicorn_logger.setLevel(logging.WARNING if env == "production" else logging.INFO)
    
    # Logger pour FastAPI
    fastapi_logger = logging.getLogger("fastapi")
    fastapi_logger.setLevel(logging.WARNING if env == "production" else logging.INFO)
    
    # Première entrée de log
    logger.info(f"Logging configuré pour l'environnement: {env}")
    logger.info(f"Niveau de log: {logging.getLevelName(log_level)}")
    if log_to_file:
        logger.info(f"Fichiers de log: {LOG_DIR.absolute()}/app_*.log")
    
    return logger

def get_logger(name: str = None) -> logging.Logger:
    """
    Récupère un logger avec un nom spécifique.
    Utile pour avoir des logs spécifiques par module.
    
    Args:
        name: Nom du logger (généralement __name__)
    
    Returns:
        Logger configuré
    """
    return logging.getLogger(name)

class RequestLogger:
    """Classe utilitaire pour logger les requêtes HTTP"""
    
    def __init__(self, logger_name: str = "request"):
        self.logger = get_logger(logger_name)
    
    def log_request(self, method: str, url: str, status_code: int = None, duration_ms: float = None):
        """Log une requête HTTP"""
        message = f"{method} {url}"
        if status_code:
            message += f" - {status_code}"
        if duration_ms:
            message += f" - {duration_ms:.2f}ms"
        
        # Différents niveaux selon le code de statut
        if status_code:
            if 200 <= status_code < 300:
                self.logger.info(message)
            elif 400 <= status_code < 500:
                self.logger.warning(message)
            elif status_code >= 500:
                self.logger.error(message)
            else:
                self.logger.info(message)
        else:
            self.logger.info(message)
    
    def log_error(self, method: str, url: str, error: Exception):
        """Log une erreur de requête"""
        self.logger.error(f"{method} {url} - ERROR: {str(error)}", exc_info=True)

class DatabaseLogger:
    """Classe utilitaire pour logger les opérations de base de données"""
    
    def __init__(self, logger_name: str = "database"):
        self.logger = get_logger(logger_name)
    
    def log_query(self, query: str, params: dict = None, duration_ms: float = None):
        """Log une requête SQL (sans les données sensibles en production)"""
        safe_query = self._sanitize_query(query, params)
        message = f"QUERY: {safe_query}"
        if duration_ms:
            message += f" - {duration_ms:.2f}ms"
        
        self.logger.debug(message)
    
    def log_transaction(self, operation: str, table: str = None, record_id: int = None):
        """Log une transaction de base de données"""
        message = f"TRANSACTION: {operation}"
        if table:
            message += f" on {table}"
        if record_id:
            message += f" (id: {record_id})"
        
        self.logger.info(message)
    
    def log_error(self, operation: str, error: Exception):
        """Log une erreur de base de données"""
        self.logger.error(f"DATABASE ERROR during {operation}: {str(error)}", exc_info=True)
    
    def _sanitize_query(self, query: str, params: dict) -> str:
        """Sanitize une requête pour enlever les données sensibles (comme les mots de passe)"""
        if not params:
            return query
        
        # Copie des paramètres pour modification
        safe_params = params.copy()
        
        # Masquer les valeurs sensibles
        sensitive_keys = ['password', 'token', 'secret', 'key', 'authorization']
        for key in safe_params:
            if any(sensitive in key.lower() for sensitive in sensitive_keys):
                safe_params[key] = '***MASKED***'
        
        # Remplacer les paramètres dans la requête (version simplifiée)
        # En production, vous voudrez peut-être utiliser une approche plus robuste
        try:
            safe_query = query
            for key, value in safe_params.items():
                # Remplacement simple pour l'affichage
                placeholder = f":{key}" if f":{key}" in query else f"%({key})s"
                if placeholder in safe_query:
                    safe_query = safe_query.replace(placeholder, repr(value))
            return safe_query
        except Exception:
            # En cas d'erreur, retourner la requête sans les paramètres
            return f"{query[:100]}... [params sanitized]"
