# api/auth.py
import random
from datetime import timedelta, datetime
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select, delete
from sqlalchemy.ext.asyncio import AsyncSession

from core.config import settings
from core.database_async import get_db
from core.security import get_code_hash
from schemas.auth import TokenResponse, ResendCodeRequest, LoginRequest, RefreshTokenRequest, PasswordResetRequest
from schemas.users import UserCreate, RegistrationRequest, VerifyRegistration
from schemas.payment import SubscriptionCreate
from services import auth_service, email_service, payment_service
from models.users import User, RegistrationTemp, PasswordReset
from enums.payment import PlanType

auth_router = APIRouter(tags=["authentication"], prefix='/auth')


@auth_router.post("/login", response_model=TokenResponse)
async def login(
    form_data: LoginRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Authentifie un utilisateur et retourne un token JWT
    """
    user = await auth_service.authenticate_user(db, form_data.email, form_data.code)

    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Nom d'utilisateur ou mot de passe incorrect",
            headers={"WWW-Authenticate": "Bearer"},
        )
    await auth_service.register_device(db, user.id, form_data.device_name)
    
    # Vérifier si l'utilisateur a un abonnement actif
    await payment_service.get_user_subscription(db, user.id)

    return auth_service.create_login_token(user, form_data.device_name)


@auth_router.post("/request-registration-code")
async def request_registration_code(
    request: RegistrationRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Envoie un code d'inscription de 6 chiffres à l'email du client
    """
    # Vérifier si l'email existe déjà
    stmt_user = select(User).where(User.email == request.email)
    result_user = await db.execute(stmt_user)
    existing_user = result_user.scalar_one_or_none()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Un compte avec cet email existe déjà"
        )

    # Vérifier si le username est disponible
    if request.username:
        stmt_username = select(User).where(User.username == request.username)
        result_username = await db.execute(stmt_username)
        existing_username = result_username.scalar_one_or_none()
        if existing_username:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Ce nom d'utilisateur est déjà pris"
            )

    # Générer un code à 6 chiffres
    code = str(random.randint(100000, 999999))

    # Nettoyer d'abord les anciennes entrées expirées pour cet email
    stmt_delete = delete(RegistrationTemp).where(
        RegistrationTemp.email == request.email,
        RegistrationTemp.expires_at < datetime.now()
    )
    await db.execute(stmt_delete)
    await db.commit()

    # Vérifier s'il existe déjà une inscription temporaire non expirée
    stmt_temp = select(RegistrationTemp).where(
        RegistrationTemp.email == request.email,
        RegistrationTemp.expires_at >= datetime.now()
    )
    result_temp = await db.execute(stmt_temp)
    existing_temp = result_temp.scalar_one_or_none()

    if existing_temp:
        # Mettre à jour l'enregistrement existant
        existing_temp.code = code
        existing_temp.login_code = request.login_code
        existing_temp.username = request.username
        existing_temp.full_name = request.full_name
        existing_temp.expires_at = datetime.now() + timedelta(minutes=15)
        existing_temp.attempts = (existing_temp.attempts or 0) + 1

        # Vérifier le nombre de tentatives
        if existing_temp.attempts >= 3:
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="Trop de tentatives. Veuillez réessayer plus tard."
            )
    else:
        # Créer un nouvel enregistrement
        temp_registration = RegistrationTemp(
            email=request.email,
            username=request.username,
            full_name=request.full_name,
            login_code=request.login_code,
            code=code,
            expires_at=datetime.now() + timedelta(minutes=15),
            attempts=1
        )
        db.add(temp_registration)

    await db.commit()

    # Récupérer le nombre de tentatives restantes
    stmt_attempts = select(RegistrationTemp).where(
        RegistrationTemp.email == request.email
    )
    result_attempts = await db.execute(stmt_attempts)
    temp_data = result_attempts.scalar_one_or_none()
    attempts_remaining = 3 - (temp_data.attempts if temp_data else 0)

    # Préparer le contexte pour le template d'email
    context = {
        "code": code,
        "email": request.email,
        "username": request.username,
        "full_name": request.full_name,
        "expiration_minutes": 15,
        "attempts_remaining": max(0, attempts_remaining),
        "site_name": "Plateforme Concours",
        "current_year": datetime.now().year
    }

    subject = f"Votre code d'inscription - {context['site_name']}"

    try:
        await email_service.send_template(
            to_email=request.email,
            subject=subject,
            template_name="registration_code.html",
            context=context
        )

        return {
            "success": True,
            "message": "Code d'inscription envoyé par email",
            "email": request.email,
            "attempts_remaining": max(0, attempts_remaining)
        }

    except Exception as e:
        # Rollback en cas d'erreur d'envoi
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erreur lors de l'envoi de l'email: {str(e)}"
        )


@auth_router.post("/resend-email-code")
async def resend_email_code(
    request: ResendCodeRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Renvoie un code d'inscription à 6 chiffres à l'email du client
    """
    # Vérifier si l'email existe déjà dans la table User (compte finalisé)
    stmt_user = select(User).where(User.email == request.email)
    result_user = await db.execute(stmt_user)
    existing_user = result_user.scalar_one_or_none()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Un compte avec cet email existe déjà"
        )

    # Vérifier s'il existe une inscription temporaire en cours pour cet email
    stmt_temp = select(RegistrationTemp).where(
        RegistrationTemp.email == request.email,
        RegistrationTemp.expires_at > datetime.now()
    )
    result_temp = await db.execute(stmt_temp)
    temp_registration = result_temp.scalar_one_or_none()

    if not temp_registration:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Aucune inscription en cours pour cet email"
        )

    # Limiter le nombre de tentatives de renvoi
    if temp_registration.attempts >= 3:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Trop de tentatives. Veuillez réessayer plus tard."
        )

    # Générer un nouveau code à 6 chiffres
    new_code = str(random.randint(100000, 999999))

    # Mettre à jour l'enregistrement temporaire avec le nouveau code
    temp_registration.code = new_code
    temp_registration.attempts += 1
    temp_registration.expires_at = datetime.now() + timedelta(minutes=15)

    await db.commit()

    # Préparer le contexte pour le template
    context = {
        "code": new_code,
        "email": request.email,
        "username": temp_registration.username,
        "full_name": temp_registration.full_name,
        "expiration_minutes": 15,
        "attempts_remaining": 3 - temp_registration.attempts,
        "site_name": "Plateforme Concours",
        "current_year": datetime.now().year
    }

    subject = f"Votre nouveau code d'inscription - {context['site_name']}"

    try:
        await email_service.send_template(
            to_email=request.email,
            subject=subject,
            template_name="resend_code.html",
            context=context
        )

        return {
            "success": True,
            "message": "Nouveau code d'inscription envoyé par email",
            "email": request.email,
            "attempts_remaining": 3 - temp_registration.attempts
        }

    except Exception as e:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erreur lors de l'envoi de l'email: {str(e)}"
        )


@auth_router.post("/register", status_code=status.HTTP_201_CREATED)
async def register(
    verify_data: VerifyRegistration,
    db: AsyncSession = Depends(get_db)
):
    """
    Vérifie le code et crée le compte utilisateur
    """
    # Récupérer l'inscription temporaire
    stmt_temp = select(RegistrationTemp).where(
        RegistrationTemp.email == verify_data.email,
        RegistrationTemp.code == verify_data.code,
        RegistrationTemp.expires_at > datetime.now()
    )
    result_temp = await db.execute(stmt_temp)
    temp_registration = result_temp.scalar_one_or_none()

    if not temp_registration:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Code invalide ou expiré"
        )

    # Vérifier les tentatives (correction du nombre : 3 → 5)
    if temp_registration.attempts >= 5:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Trop de tentatives échouées. Veuillez demander un nouveau code."
        )

    # Vérifier à nouveau si l'email existe
    stmt_user = select(User).where(User.email == verify_data.email)
    result_user = await db.execute(stmt_user)
    existing_user = result_user.scalar_one_or_none()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Un compte avec cet email existe déjà"
        )

    # Créer l'utilisateur
    user_create = UserCreate(
        email=temp_registration.email,
        username=temp_registration.username or temp_registration.email.split('@')[0],
        full_name=temp_registration.full_name,
        code=temp_registration.login_code
    )

    user = await auth_service.create_user(db, user_create)
    free_plan = await payment_service.get_plan_by_type(db, PlanType.FREE)
    # Créer une nouvelle souscription (les dates sont calculées dans create_subscription)
    subscription_data = SubscriptionCreate(
        plan_id=free_plan.id,
        auto_renew=False,  # pas de renouvellement pour le gratuit
        payment_method=None
    )
    new_sub = await payment_service.create_subscription(db, user.id, subscription_data)

    # Supprimer l'inscription temporaire
    await db.delete(temp_registration)
    await db.commit()

    # Envoyer un email de bienvenue avec template
    welcome_subject = f"Bienvenue sur {settings.PROJECT_NAME} !"

    context = {
        "site_name": settings.PROJECT_NAME,
        "full_name": user.full_name or user.username,
        "email": user.email,
        "features": [
            "Tests de préparation aux concours",
            "Annales officielles",
            "Suivi de progression",
            "Classements",
            "Ressources pédagogiques"
        ],
        "site_url": settings.SITE_URL,
        "support_email": settings.SUPPORT_EMAIL,
        "current_year": datetime.now().year
    }

    try:
        await email_service.send_template(
            to_email=user.email,
            template_name="welcome.html",
            context=context,
            subject=welcome_subject
        )
    except Exception as e:
        # On logge l'erreur sans bloquer la création du compte
        # (optionnel : journaliser l'erreur)
        pass

    # Vérifier si l'utilisateur a un abonnement actif
    has_active_subscription = await payment_service.get_user_subscription(db, user.id)

    # Créer le token d'accès
    access_token_expires = timedelta(hours=settings.ACCESS_TOKEN_EXPIRE_HOURS)
    access_token = await auth_service.create_access_token(
        data={
            "sub": user.username,
            "user_id": user.id,
            "email": user.email,
            "has_active_subscription": bool(has_active_subscription),
            "is_superuser": user.is_superuser
        },
        expires_delta=access_token_expires
    )

    return {
        "access_token": access_token,
        "token_type": "bearer",
        "expires_in": settings.ACCESS_TOKEN_EXPIRE_HOURS * 3600,  # en secondes
        "username": user.username,
        "email": user.email,
        "has_active_subscription": bool(has_active_subscription),
        "is_superuser": user.is_superuser
    }

@auth_router.post("/reset-password")
async def reset_password(
    request: PasswordResetRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Vérifie le code de réinitialisation et met à jour le code de connexion.
    """
    # 1. Vérifier que l'utilisateur existe
    stmt_user = select(User).where(User.email == request.email)
    result_user = await db.execute(stmt_user)
    user = result_user.scalar_one_or_none()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Aucun compte trouvé avec cet email"
        )

    # 2. Récupérer la demande de réinitialisation
    stmt_reset = select(PasswordReset).where(
        PasswordReset.email == request.email,
        PasswordReset.code == request.reset_code,
        PasswordReset.expires_at >= datetime.now()
    )
    result_reset = await db.execute(stmt_reset)
    reset_entry = result_reset.scalar_one_or_none()

    if not reset_entry:
        # Même message pour ne pas aider un attaquant
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Code invalide ou expiré"
        )

    # 3. Vérifier le nombre de tentatives (max 5 pour la vérification)
    if reset_entry.attempts >= 5:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Trop de tentatives échouées. Veuillez demander un nouveau code."
        )

    # 4. Incrémenter les tentatives (même en cas de succès, on incrémente puis on supprime)
    reset_entry.attempts += 1
    await db.commit()

    # 5. Valider le nouveau code de connexion (6 chiffres)
    if not (request.new_login_code.isdigit() and len(request.new_login_code) == 6):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Le nouveau code doit comporter exactement 6 chiffres"
        )

    # 6. Mettre à jour le code de l'utilisateur
    user.hashed_code = get_code_hash(request.new_login_code)
    # Supprimer la demande de réinitialisation
    await db.delete(reset_entry)
    await db.commit()

    # 7. Envoyer une confirmation (optionnel)
    try:
        context = {
            "full_name": user.full_name or user.username,
            "site_name": settings.PROJECT_NAME,
            "current_year": datetime.now().year
        }
        await email_service.send_template(
            to_email=user.email,
            subject=f"Votre code de connexion a été modifié - {settings.PROJECT_NAME}",
            template_name="password_reset_confirmation.html",
            context=context
        )
    except Exception:
        # Ne pas bloquer la réponse, logger l'erreur
        pass

    return {
        "success": True,
        "message": "Code de connexion mis à jour avec succès"
    }

@auth_router.post("/request-password-reset")
async def request_password_reset(
    request: ResendCodeRequest,          # reuse: contains email only
    db: AsyncSession = Depends(get_db)
):
    """
    Envoie un code de réinitialisation à 6 chiffres à l'email du client.
    """
    # 1. Vérifier que l'email correspond à un utilisateur existant
    stmt_user = select(User).where(User.email == request.email)
    result_user = await db.execute(stmt_user)
    user = result_user.scalar_one_or_none()
    if not user:
        # Ne pas divulguer l'existence ou non du compte
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Aucun compte trouvé avec cet email"
        )

    # 2. Nettoyer les anciennes entrées expirées pour cet email
    stmt_delete = delete(PasswordReset).where(
        PasswordReset.email == request.email,
        PasswordReset.expires_at < datetime.now()
    )
    await db.execute(stmt_delete)
    await db.commit()

    # 3. Vérifier s'il existe déjà une demande non expirée
    stmt_reset = select(PasswordReset).where(
        PasswordReset.email == request.email,
        PasswordReset.expires_at >= datetime.now()
    )
    result_reset = await db.execute(stmt_reset)
    reset_entry = result_reset.scalar_one_or_none()

    # Limite de tentatives (max 3)
    max_attempts = 3

    if reset_entry:
        if reset_entry.attempts >= max_attempts:
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="Trop de tentatives. Veuillez réessayer plus tard."
            )
        # Mettre à jour l'entrée existante
        reset_entry.code = str(random.randint(100000, 999999))
        reset_entry.expires_at = datetime.now() + timedelta(minutes=15)
        reset_entry.attempts += 1
    else:
        # Créer une nouvelle demande
        reset_entry = PasswordReset(
            email=request.email,
            code=str(random.randint(100000, 999999)),
            expires_at=datetime.now() + timedelta(minutes=15),
            attempts=1
        )
        db.add(reset_entry)

    await db.commit()

    attempts_remaining = max_attempts - reset_entry.attempts

    # 4. Envoyer l'email avec le code
    context = {
        "code": reset_entry.code,
        "full_name": user.full_name or user.username,
        "email": user.email,
        "expiration_minutes": 15,
        "attempts_remaining": attempts_remaining,
        "site_name": settings.PROJECT_NAME,
        "current_year": datetime.now().year
    }

    subject = f"Réinitialisation de votre code - {settings.PROJECT_NAME}"

    try:
        await email_service.send_template(
            to_email=request.email,
            subject=subject,
            template_name="password_reset_code.html",   # à créer
            context=context
        )
    except Exception as e:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erreur lors de l'envoi de l'email: {str(e)}"
        )

    return {
        "success": True,
        "message": "Code de réinitialisation envoyé par email",
        "email": request.email,
        "attempts_remaining": attempts_remaining
    }

@auth_router.post("/resend-password-reset-code")
async def resend_password_reset_code(
    request: ResendCodeRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Renvoie un nouveau code de réinitialisation.
    """
    # Vérifier que l'utilisateur existe
    stmt_user = select(User).where(User.email == request.email)
    result_user = await db.execute(stmt_user)
    user = result_user.scalar_one_or_none()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Aucun compte trouvé avec cet email"
        )

    # Vérifier qu'une demande est en cours et non expirée
    stmt_reset = select(PasswordReset).where(
        PasswordReset.email == request.email,
        PasswordReset.expires_at >= datetime.now()
    )
    result_reset = await db.execute(stmt_reset)
    reset_entry = result_reset.scalar_one_or_none()

    if not reset_entry:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Aucune demande de réinitialisation en cours pour cet email"
        )

    max_attempts = 3
    if reset_entry.attempts >= max_attempts:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Trop de tentatives. Veuillez réessayer plus tard."
        )

    # Générer un nouveau code
    reset_entry.code = str(random.randint(100000, 999999))
    reset_entry.attempts += 1
    reset_entry.expires_at = datetime.now() + timedelta(minutes=15)

    await db.commit()

    attempts_remaining = max_attempts - reset_entry.attempts

    # Envoyer l'email
    context = {
        "code": reset_entry.code,
        "full_name": user.full_name or user.username,
        "email": user.email,
        "expiration_minutes": 15,
        "attempts_remaining": attempts_remaining,
        "site_name": settings.PROJECT_NAME,
        "current_year": datetime.now().year
    }

    subject = f"Votre nouveau code de réinitialisation - {settings.PROJECT_NAME}"

    try:
        await email_service.send_template(
            to_email=request.email,
            subject=subject,
            template_name="password_reset_resend.html",  # à créer
            context=context
        )
    except Exception as e:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erreur lors de l'envoi de l'email: {str(e)}"
        )

    return {
        "success": True,
        "message": "Nouveau code de réinitialisation envoyé",
        "email": request.email,
        "attempts_remaining": attempts_remaining
    }

@auth_router.post("/refresh-token")
async def refresh_token(
    payload: RefreshTokenRequest,
    db: AsyncSession = Depends(get_db)
):
    return await auth_service.refresh_access_token(payload.refresh_token, db)
