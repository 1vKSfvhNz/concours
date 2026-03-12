"""
Module de sécurité avec support de multiples algorithmes de hachage
"""
import hashlib
import logging
from typing import Union
from passlib.context import CryptContext
from passlib.exc import PasswordSizeError

logger = logging.getLogger(__name__)

# Context avec multiples algorithmes, ordre de préférence
pwd_context = CryptContext(
    schemes=[
        "argon2",      # Premier choix: Argon2 (le plus sécurisé)
        "bcrypt",      # Second choix: bcrypt
        "pbkdf2_sha256"  # Fallback: PBKDF2 (inclus dans passlib)
    ],
    deprecated="auto",
    # Configuration Argon2
    argon2__time_cost=2,
    argon2__memory_cost=102400,  # 100MB
    argon2__parallelism=2,
    # Configuration bcrypt
    bcrypt__rounds=12,
    # Configuration PBKDF2
    pbkdf2_sha256__default_rounds=30000,
)

def validate_code_format(code: str) -> bool:
    """
    Valide qu'un code est bien une chaîne de 6 chiffres
    """
    if not code:
        return False
    if len(code) != 6:
        return False
    if not code.isdigit():
        return False
    return True

def get_code_hash(code: str) -> str:
    """
    Hache un code de connexion avec gestion robuste des erreurs
    
    Args:
        code: Chaîne de 6 chiffres
    
    Returns:
        Hash sécurisé du code
    
    Raises:
        ValueError: Si le code n'est pas valide
    """
    try:
        # Validation stricte
        if not validate_code_format(code):
            raise ValueError("Le code doit contenir exactement 6 chiffres")
        
        # Convertir en bytes pour vérifier la taille (ne devrait jamais dépasser 72 pour 6 chiffres)
        code_bytes = code.encode('utf-8')
        
        # Vérifier la taille (sécurité pour bcrypt)
        if len(code_bytes) > 72:
            logger.warning(f"Code trop long ({len(code_bytes)} bytes), troncature")
            code_bytes = code_bytes[:72]
            code = code_bytes.decode('utf-8', errors='ignore')
        
        # Essayer de hacher avec le contexte
        try:
            return pwd_context.hash(code)
        except Exception as e:
            logger.warning(f"Erreur avec le contexte de hachage: {e}, fallback PBKDF2")
            # Fallback direct avec PBKDF2
            import hashlib
            import secrets
            import base64
            
            salt = secrets.token_hex(16)
            iterations = 260000
            
            # PBKDF2 manuel
            key = hashlib.pbkdf2_hmac(
                'sha256',
                code.encode('utf-8'),
                salt.encode('utf-8'),
                iterations
            )
            key_b64 = base64.b64encode(key).decode('ascii').strip()
            
            return f"pbkdf2_sha256${iterations}${salt}${key_b64}"
            
    except PasswordSizeError as e:
        logger.error(f"Erreur de taille: {e}")
        raise ValueError("Le code est trop long pour être haché")
    except Exception as e:
        logger.error(f"Erreur inattendue lors du hachage: {e}")
        raise

def verify_code(plain_code: str, hashed_code: str) -> bool:
    """
    Vérifie un code en clair contre son hash
    
    Args:
        plain_code: Code en clair (6 chiffres)
        hashed_code: Hash stocké
    
    Returns:
        True si le code correspond, False sinon
    """
    try:
        # Validation du code en clair
        if not validate_code_format(plain_code):
            return False
        
        # Vérifier si c'est notre format de fallback PBKDF2
        if hashed_code.startswith("pbkdf2_sha256$"):
            try:
                import base64
                # Extraire les composants
                parts = hashed_code.split('$')
                if len(parts) != 4:
                    return False
                
                algorithm, iterations_str, salt, stored_hash = parts
                
                if algorithm != "pbkdf2_sha256":
                    return False
                
                iterations = int(iterations_str)
                
                # Recalculer
                key = hashlib.pbkdf2_hmac(
                    'sha256',
                    plain_code.encode('utf-8'),
                    salt.encode('utf-8'),
                    iterations
                )
                computed_hash = base64.b64encode(key).decode('ascii').strip()
                
                return computed_hash == stored_hash
            except Exception:
                return False
        
        # Sinon, utiliser le contexte normal
        return pwd_context.verify(plain_code, hashed_code)
        
    except Exception as e:
        logger.error(f"Erreur lors de la vérification du code: {e}")
        return False

# Fonctions utilitaires supplémentaires
def hash_fallback_pbkdf2(code: str) -> str:
    """
    Hachage de secours avec PBKDF2-SHA256 (sans dépendance passlib)
    """
    import secrets
    import base64
    
    salt = secrets.token_hex(16)
    iterations = 260000
    
    key = hashlib.pbkdf2_hmac(
        'sha256',
        code.encode('utf-8'),
        salt.encode('utf-8'),
        iterations
    )
    key_b64 = base64.b64encode(key).decode('ascii').strip()
    
    return f"pbkdf2_sha256${iterations}${salt}${key_b64}"

def verify_fallback_pbkdf2(plain_code: str, hashed_code: str) -> bool:
    """
    Vérification de secours pour PBKDF2
    """
    try:
        parts = hashed_code.split('$')
        if len(parts) != 4:
            return False
        
        algorithm, iterations_str, salt, stored_hash = parts
        
        if algorithm != "pbkdf2_sha256":
            return False
        
        iterations = int(iterations_str)
        
        key = hashlib.pbkdf2_hmac(
            'sha256',
            plain_code.encode('utf-8'),
            salt.encode('utf-8'),
            iterations
        )
        computed_hash = base64.b64encode(key).decode('ascii').strip()
        
        return computed_hash == stored_hash
    except Exception:
        return False