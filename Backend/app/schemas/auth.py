from pydantic import BaseModel, Field, EmailStr
from typing import Optional, List
from datetime import datetime
from . import SixDigitCode

class ResendCodeRequest(BaseModel):
    email: EmailStr
    
    class Config:
        schema_extra = {
            "example": {
                "email": "user@example.com"
            }
        }

class PasswordResetRequest(BaseModel):
    email: EmailStr
    reset_code: str
    new_login_code: str
            
class Token(BaseModel):
    """Schéma de base pour un token d'accès JWT"""
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int
    expires_at: str

class TokenResponse(Token):
    """Réponse complète du token avec informations utilisateur"""
    user_id: int
    username: str
    email: str

class TokenData(BaseModel):
    """Données décodées depuis le token JWT"""
    username: str
    device_name: str
    user_id: int
    email: str
    scopes: List[str] = []

class TokenPayload(BaseModel):
    """Structure du payload JWT"""
    sub: str  # Subject (username ou user_id)
    exp: int  # Expiration timestamp
    iat: int  # Issued at timestamp
    user_id: Optional[int] = None
    email: Optional[str] = None
    scopes: Optional[List[str]] = []
    type: Optional[str] = "access"  # access, refresh, code_reset

class RefreshTokenRequest(BaseModel):
    """Requête pour rafraîchir un token"""
    refresh_token: str = Field(..., description="Refresh token valide")

class RefreshTokenResponse(Token):
    """Réponse du rafraîchissement de token"""
    refresh_token: Optional[str] = None

class CodeResetConfirm(BaseModel):
    """Confirmation de réinitialisation de mot de passe"""
    token: str = Field(..., description="Token de réinitialisation")
    new_code: str = Field(
        ...,
        pattern=r"^\d{6}$",
        description="Mot de passe composé exactement de 6 chiffres"
    )

class CodeChange(BaseModel):
    """Changement de mot de passe pour utilisateur connecté"""
    current_code: str = Field(
        ...,
        description="Mot de passe actuel"
    )
    new_code: str = Field(
        ...,
        pattern=r"^\d{6}$",
        description="Mot de passe composé exactement de 6 chiffres"
    )

class TokenValidation(BaseModel):
    """Validation d'un token"""
    token: str = Field(..., description="Token à valider")

class TokenValidationResponse(BaseModel):
    """Réponse de validation de token"""
    valid: bool
    username: Optional[str] = None
    user_id: Optional[int] = None
    expires_at: Optional[datetime] = None
    issued_at: Optional[datetime] = None
    scopes: Optional[List[str]] = None
    error: Optional[str] = None

class OAuth2TokenRequest(BaseModel):
    """Requête pour l'authentification OAuth2"""
    grant_type: str = Field("Code", description="Type de grant")
    username: str = Field(..., description="Nom d'utilisateur ou email")
    code: str = Field(..., description="Mot de passe")
    scope: Optional[str] = Field("", description="Scopes demandés")
    client_id: Optional[str] = None
    client_secret: Optional[str] = None

class LoginRequest(BaseModel):
    email: EmailStr
    code: SixDigitCode # type: ignore
    device_name: str
    

class RefreshTokenRequest(BaseModel):
    refresh_token: str

class LogoutRequest(BaseModel):
    """Requête de déconnexion"""
    token: str = Field(..., description="Token à révoquer")

class LogoutResponse(BaseModel):
    """Réponse de déconnexion"""
    message: str
    revoked: bool

class APITokenCreate(BaseModel):
    """Création d'un token API pour applications tierces"""
    name: str = Field(..., description="Nom du token pour identification")
    scopes: List[str] = Field(
        default=["read:user"],
        description="Permissions accordées",
        example=["read:user", "write:user"]
    )
    expires_in_days: Optional[int] = Field(
        30,
        ge=1,
        le=365,
        description="Durée de validité en jours (1-365)"
    )

class APITokenResponse(Token):
    """Réponse de création d'un token API"""
    token_id: int
    name: str
    scopes: List[str]
    created_at: datetime
    expires_at: datetime
    last_used: Optional[datetime] = None

class TwoFactorRequest(BaseModel):
    """Requête pour la vérification 2FA"""
    code: str = Field(..., min_length=6, max_length=6, description="Code à 6 chiffres")
    backup_code: Optional[str] = Field(None, description="Code de secours")

class TwoFactorSetup(BaseModel):
    """Configuration de l'authentification à deux facteurs"""
    enable: bool = Field(..., description="Activer ou désactiver la 2FA")
    Code: str = Field(..., description="Mot de passe pour confirmation")

class TwoFactorSetupResponse(BaseModel):
    """Réponse de configuration 2FA"""
    secret: Optional[str] = None
    qr_code_url: Optional[str] = None
    backup_codes: Optional[List[str]] = None
    message: str