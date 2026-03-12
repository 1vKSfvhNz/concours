# services/auth_service.py - VERSION ASYNCHRONE
from datetime import datetime, timedelta, timezone
from typing import Optional, Dict, Any
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import HTTPException, status, Depends
from fastapi.security import OAuth2PasswordBearer
import jwt

from core.config import settings
from core.database_async import get_db
from core.security import verify_code, get_code_hash
from core.logger import get_logger
from models.users import User, UserDevice
from models.cours import Cours
from schemas.users import UserCreate
from schemas.auth import TokenData

from .payment_service import PaymentService
from .cours_service import CoursService

logger = get_logger(__name__)
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")

class AuthService:

    @staticmethod
    def create_access_token(
        data: Dict[str, Any],
        expires_delta: Optional[timedelta] = None
    ) -> str:
        """Crée un token JWT d'accès (synchrone)"""
        try:
            to_encode = data.copy()
            if expires_delta:
                expire = datetime.now(timezone.utc) + expires_delta
            else:
                expire = datetime.now(timezone.utc) + timedelta(
                    minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES
                )
            to_encode.update({"exp": expire})
            if "iat" not in to_encode:
                to_encode.update({"iat": datetime.now(timezone.utc)})
            if "type" not in to_encode:
                to_encode.update({"type": "access"})

            encoded_jwt = jwt.encode(
                to_encode,
                settings.SECRET_KEY,
                algorithm=settings.ALGORITHM
            )
            logger.debug(f"Token créé pour l'utilisateur: {data.get('sub', 'Unknown')}")
            return encoded_jwt
        except Exception as e:
            logger.error(f"Erreur lors de la création du token: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Erreur lors de la création du token d'accès"
            )

    @staticmethod
    def create_login_token(user: User, device_name: str) -> Dict[str, Any]:
        """Crée un token JWT pour la connexion (synchrone)"""
        try:
            access_token_expires = timedelta(minutes=1)
            access_token = AuthService.create_access_token(
                data={
                    "sub": user.email,
                    "user_id": user.id,
                    "username": user.username,
                    "email": user.email,
                    "device_name": device_name,          # ← harmonisé
                    "is_superuser": user.is_superuser,
                    "full_name": user.full_name,
                    "is_active": user.is_active
                },
                expires_delta=access_token_expires
            )

            refresh_token_expires = timedelta(weeks=settings.REFRESH_TOKEN_EXPIRE_WEEKS)
            refresh_token = AuthService.create_access_token(
                data={
                    "sub": user.email,
                    "user_id": user.id,
                    "device_name": device_name,          # ← harmonisé
                    "type": "refresh"
                },
                expires_delta=refresh_token_expires
            )

            expires_at = datetime.now(timezone.utc) + access_token_expires

            return {
                "access_token": access_token,
                "refresh_token": refresh_token,
                "token_type": "bearer",
                "expires_in": int(access_token_expires.total_seconds()),
                "expires_at": expires_at.isoformat(),
                "user_id": user.id,
                "username": user.username,
                "email": user.email
            }
        except Exception as e:
            logger.error(f"Erreur lors de la création du token de connexion: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Erreur lors de la création des tokens d'authentification"
            )
    
    @staticmethod
    async def refresh_access_token(refresh_token: str, db: AsyncSession) -> Dict[str, Any]:
        """Rafraîchit un token d'accès (asynchrone) avec vérification du device actif"""
        try:
            payload: dict = jwt.decode(
                refresh_token,
                settings.SECRET_KEY,
                algorithms=[settings.ALGORITHM]
            )

            if payload.get("type") != "refresh":
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Token invalide: type incorrect"
                )

            user_email = payload.get("sub")
            user_id = payload.get("user_id")
            device_name = payload.get("device_name")          # ← lecture du device

            if not user_email or not user_id or not device_name:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Token invalide: informations manquantes"
                )

            # Récupérer l'utilisateur avec ses devices
            stmt = (
                select(User)
                .options(selectinload(User.devices))
                .where(
                    User.email == user_email,
                    User.id == user_id,
                    User.is_active == True
                )
            )
            result = await db.execute(stmt)
            user = result.scalar_one_or_none()

            if not user:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Utilisateur non trouvé ou compte désactivé"
                )

            # --- Vérification du device ---
            # Chercher le device correspondant
            device = next((d for d in user.devices if d.name == device_name), None)

            if not device:
                logger.warning(f"Tentative de rafraîchissement depuis un device inconnu: {device_name} (user {user_id})")
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Device non reconnu. Veuillez vous reconnecter."
                )

            if not device.active:
                logger.warning(f"Tentative de rafraîchissement depuis un device désactivé: {device_name} (user {user_id})")
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Ce device a été désactivé. Veuillez vous reconnecter depuis un appareil autorisé."
                )

            # Mettre à jour last_seen
            device.last_seen = datetime.now(timezone.utc)
            await db.commit()
            # ---------------------------------

            # Logique métier pour l'abonnement (à adapter)
            has_active_subscription = False

            # Créer un nouveau token d'accès (en incluant le device_name)
            access_token_expires = timedelta(hours=settings.ACCESS_TOKEN_EXPIRE_HOURS)
            access_token = AuthService.create_access_token(
                data={
                    "sub": user.email,
                    "user_id": user.id,
                    "username": user.username,
                    "email": user.email,
                    "device_name": device_name,          # ← important pour les prochains appels
                    "has_active_subscription": has_active_subscription,
                    "is_superuser": user.is_superuser,
                    "full_name": user.full_name,
                    "is_active": user.is_active
                },
                expires_delta=access_token_expires
            )

            expires_at = datetime.now(timezone.utc) + access_token_expires

            return {
                "access_token": access_token,
                "token_type": "bearer",
                "expires_in": int(access_token_expires.total_seconds()),
                "expires_at": expires_at.isoformat(),
                "user_id": user_id
            }

        except jwt.ExpiredSignatureError:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Token de rafraîchissement expiré",
                headers={"WWW-Authenticate": "Bearer"}
            )
        except jwt.PyJWTError as e:
            logger.warning(f"Token de rafraîchissement invalide: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Token de rafraîchissement invalide",
                headers={"WWW-Authenticate": "Bearer"}
            )        

    @staticmethod
    async def authenticate_user(db: AsyncSession, username: str, code: str) -> Optional[User]:
        """Authentifie un utilisateur (asynchrone)"""
        stmt = select(User).where(
            (User.username == username) | (User.email == username)
        )
        result = await db.execute(stmt)
        user = result.scalar_one_or_none()

        if not user:
            logger.warning(f"Tentative de connexion échouée: utilisateur {username} non trouvé")
            return None

        if not verify_code(code, user.hashed_code):
            logger.warning(f"Tentative de connexion échouée: code incorrect pour {username}")
            return None

        if not user.is_active:
            logger.warning(f"Tentative de connexion échouée: compte {username} désactivé")
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Compte désactivé"
            )

        logger.info(f"Connexion réussie pour l'utilisateur: {username}")
        return user


    @staticmethod
    async def create_user(db: AsyncSession, user_create: UserCreate) -> User:
        """Crée un nouvel utilisateur (asynchrone)"""
        try:
            stmt = select(User).where(
                (User.email == user_create.email) | (User.username == user_create.username)
            )
            result = await db.execute(stmt)
            existing_user = result.scalar_one_or_none()

            if existing_user:
                if existing_user.email == user_create.email:
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail="Email déjà utilisé"
                    )
                if existing_user.username == user_create.username:
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail="Nom d'utilisateur déjà utilisé"
                    )

            hashed_code = get_code_hash(user_create.code)

            db_user = User(
                email=user_create.email,
                username=user_create.username,
                full_name=user_create.full_name,
                hashed_code=hashed_code,
                is_active=True,
                is_superuser=False
            )

            db.add(db_user)
            await db.commit()
            await db.refresh(db_user)

            logger.info(f"Nouvel utilisateur créé: {user_create.username}")
            return db_user

        except HTTPException:
            raise
        except Exception as e:
            await db.rollback()
            logger.error(f"Erreur lors de la création de l'utilisateur: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Erreur lors de la création du compte"
            )

    @staticmethod
    def verify_token(token: str = Depends(oauth2_scheme)) -> TokenData:
        """Vérifie et décode un token JWT (synchrone)"""
        credentials_exception = HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token invalide ou expiré",
            headers={"WWW-Authenticate": "Bearer"},
        )

        try:
            payload: dict = jwt.decode(
                token,
                settings.SECRET_KEY,
                algorithms=[settings.ALGORITHM]
            )
            email: str = payload.get("email")
            user_id: int = payload.get("user_id")
            device_name = payload.get("device_name")

            if email is None or user_id is None:
                raise credentials_exception

            return TokenData(
                email=email,
                user_id=user_id,
                username=payload.get("username"),
                device_name=device_name
            )

        except jwt.ExpiredSignatureError:
            logger.warning("Token JWT expiré")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Token expiré",
                headers={"WWW-Authenticate": "Bearer"},
            )
        except jwt.PyJWTError:
            logger.warning("Token JWT invalide")
            raise credentials_exception

    @staticmethod
    async def get_current_user(
        token_data: TokenData = Depends(verify_token),
        db: AsyncSession = Depends(get_db)
    ) -> User:
        stmt = (
            select(User)
            .options(selectinload(User.devices))
            .where(
                User.email == token_data.email,
                User.id == token_data.user_id
            )
        )
        result = await db.execute(stmt)
        user = result.scalar_one_or_none()
        if not user: 
            raise HTTPException(status_code=404, detail="Utilisateur non trouvé")
        if not user.is_active:
            raise HTTPException(status_code=403, detail="Compte désactivé")

        # --- Vérification du device ---
        device_name = token_data.device_name
        if device_name:
            # Chercher le device parmi ceux chargés
            device: UserDevice = next((d for d in user.devices if d.name == device_name), None)
            if not device or not device.active:
                raise HTTPException(
                    status_code=403,
                    detail="Cet appareil a été désactivé. Veuillez vous reconnecter."
                )
            # Mettre à jour last_seen
            device.last_seen = datetime.now(timezone.utc)
            await db.commit()
        return user

    @staticmethod
    async def get_cours_by_user(db: AsyncSession, user_id: int, cours_id: int) -> Cours:
        """Récupère un cours après vérification des droits (asynchrone)"""
        user_plan = await PaymentService.get_plan_utilisateur(db, user_id)
        access = await CoursService.check_access(
            db=db,
            cours_id=cours_id,
            plan_utilisateur=user_plan
        )

        if access.get("cours") is None and access.get("raison") == "Cours non trouvé":
            raise HTTPException(
                status_code=404,
                detail="Cours non trouvé"
            )

        if not access.get("est_accessible", False):
            raise HTTPException(
                status_code=403,
                detail={
                    "message": "Accès refusé",
                    "raison": access["raison"],
                    "plan_requis": access["plan_requis"]
                }
            )

        return access['cours']

    @staticmethod
    async def get_current_active_user(
        current_user: User = Depends(get_current_user)
    ) -> User:
        """Vérifie que l'utilisateur est actif (asynchrone)"""
        if not current_user.is_active:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Compte désactivé"
            )
        return current_user

    @staticmethod
    async def get_current_admin_user(
        current_user: User = Depends(get_current_user)
    ) -> User:
        """Vérifie que l'utilisateur est admin (asynchrone)"""
        if not current_user.is_superuser:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Permissions insuffisantes"
            )
        return current_user

    @staticmethod
    async def update_user_code(
        db: AsyncSession,
        user_id: int,
        current_code: str,
        new_code: str
    ) -> User:
        """Met à jour le code d'un utilisateur (asynchrone)"""
        stmt = select(User).where(User.id == user_id)
        result = await db.execute(stmt)
        user = result.scalar_one_or_none()

        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Utilisateur non trouvé"
            )

        if not verify_code(current_code, user.hashed_code):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Code actuel incorrect"
            )

        user.hashed_code = get_code_hash(new_code)
        await db.commit()
        await db.refresh(user)

        logger.info(f"Code mis à jour pour l'utilisateur: {user.username}")
        return user

    @staticmethod
    async def reset_code_request(db: AsyncSession, email: str) -> Dict[str, Any]:
        """Démarre le processus de réinitialisation de code (asynchrone)"""
        stmt = select(User).where(User.email == email)
        result = await db.execute(stmt)
        user = result.scalar_one_or_none()

        if not user:
            logger.info(f"Demande de réinitialisation pour un email non existant: {email}")
            return {"message": "Si l'email existe, un lien de réinitialisation a été envoyé"}

        if not user.is_active:
            logger.warning(f"Demande de réinitialisation pour un compte désactivé: {email}")
            return {"message": "Si l'email existe, un lien de réinitialisation a été envoyé"}

        reset_token = AuthService.create_access_token(
            data={
                "sub": user.email,
                "user_id": user.id,
                "type": "password_reset"
            },
            expires_delta=timedelta(hours=1)
        )

        logger.info(f"Token de réinitialisation généré pour {email}")

        return {
            "message": "Si l'email existe, un lien de réinitialisation a été envoyé",
            "reset_token": reset_token  # À enlever en production
        }

    @staticmethod
    async def reset_code_confirm(db: AsyncSession, token: str, new_code: str) -> Dict[str, Any]:
        """Confirme la réinitialisation du code (asynchrone)"""
        try:
            payload = jwt.decode(
                token,
                settings.SECRET_KEY,
                algorithms=[settings.ALGORITHM]
            )

            if payload.get("type") != "password_reset":
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Token invalide"
                )

            email = payload.get("sub")
            stmt = select(User).where(User.email == email)
            result = await db.execute(stmt)
            user = result.scalar_one_or_none()

            if not user:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Utilisateur non trouvé"
                )

            if not user.is_active:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Compte désactivé"
                )

            user.hashed_code = get_code_hash(new_code)
            await db.commit()

            logger.info(f"Code réinitialisé pour l'utilisateur: {user.username}")
            return {"message": "Code réinitialisé avec succès"}

        except jwt.PyJWTError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Token invalide ou expiré"
            )

    @staticmethod
    async def register_device(
        db: AsyncSession,
        user_id: int,
        device_name: str
    ):
        # Récupérer l'abonnement
        subscription = await PaymentService.get_user_subscription(db, user_id)

        if not subscription or not subscription.plan:
            raise HTTPException(status_code=403, detail="Aucun abonnement actif")

        max_devices = subscription.plan.max_devices

        # Récupérer les devices triés par updated_at (plus ancien en premier)
        devices = (await db.execute(
            select(UserDevice)
            .where(UserDevice.user_id == user_id)
            .order_by(UserDevice.updated_at.asc())
        )).scalars().all()

        # Vérifier si le device existe déjà
        existing = next((d for d in devices if d.name == device_name), None)

        active_devices = [d for d in devices if d.active]

        # Si la limite est atteinte
        if len(active_devices) >= max_devices:

            # chercher le plus ancien device actif
            oldest_device = next((d for d in devices if d.active), None)

            if oldest_device and (not existing or oldest_device.id != existing.id):
                oldest_device.active = False
                oldest_device.updated_at = datetime.now(timezone.utc)

        # Si le device existe → on l'active / met à jour
        if existing:
            existing.active = True
            existing.last_seen = datetime.now(timezone.utc)
            existing.updated_at = datetime.now(timezone.utc)

            await db.commit()
            await db.refresh(existing)
            return existing

        # Sinon créer un nouveau device
        new_device = UserDevice(
            user_id=user_id,
            name=device_name,
            active=True,
            last_seen=datetime.now(timezone.utc)
        )

        db.add(new_device)
        await db.commit()
        await db.refresh(new_device)

        return new_device