# routes/users.py
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import timedelta, datetime, timezone

from core.config import settings
from services import auth_service, payment_service
from core.database_async import get_db
from models.users import User
from schemas.users import UserMeResponse, Device

users_router = APIRouter(tags=["users"], prefix='/users')


@users_router.get("/me", response_model=UserMeResponse)
async def get_current_user_info(
    current_user: User = Depends(auth_service.get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Retourne les informations de l'utilisateur connecté avec le statut d'abonnement
    """
    subscription = await payment_service.get_user_subscription(db, current_user.id)

    has_active_subscription = subscription is not None
    subscription_end_date = subscription.end_date if subscription else None

    days_remaining = None
    if subscription_end_date:
        days_remaining = max(
            (subscription_end_date - datetime.now(timezone.utc)).days,
            0
        )

    return UserMeResponse(
        id=current_user.id,
        email=current_user.email,
        username=current_user.username,
        full_name=current_user.full_name,
        is_active=current_user.is_active,
        is_superuser=current_user.is_superuser,
        current_subscription_id=current_user.current_subscription_id,
        stripe_customer_id=current_user.stripe_customer_id,
        orange_money_number=current_user.orange_money_number,
        moov_money_number=current_user.moov_money_number,
        payment_preferences=current_user.payment_preferences,
        billing_address=current_user.billing_address,
        credits=current_user.credits or 0.0,
        has_active_subscription=has_active_subscription,
        subscription_end_date=subscription_end_date,
        days_remaining_subscription=days_remaining,
        created_at=current_user.created_at,
        updated_at=current_user.updated_at
    )


@users_router.post("/refresh-subscription-status")
async def refresh_subscription_status(
    current_user: User = Depends(auth_service.get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Rafraîchit le statut d'abonnement et génère un nouveau token
    """
    subscription = await payment_service.get_user_subscription(db, current_user.id)

    if subscription and not current_user.current_plan_id:
        current_user.current_plan_id = subscription.plan_id
        current_user.current_subscription_id = subscription.id
        await db.commit()

    access_token_expires = timedelta(hours=settings.ACCESS_TOKEN_EXPIRE_HOURS)
    access_token = auth_service.create_access_token(
        data={
            "sub": current_user.username,
            "user_id": current_user.id,
            "email": current_user.email,
            "has_active_subscription": True if subscription else False,
            "is_superuser": current_user.is_superuser,
            "plan_type": subscription.plan.plan_type.value if subscription else "free"
        },
        expires_delta=access_token_expires
    )

    return {
        "access_token": access_token,
        "token_type": "bearer",
        "expires_in": settings.ACCESS_TOKEN_EXPIRE_HOURS * 60,
        "has_active_subscription": True if subscription else False,
        "plan_type": subscription.plan.plan_type.value if subscription else "free",
        "message": "Statut d'abonnement mis à jour"
    }


@users_router.get("/check-premium-access")
async def check_premium_access(
    current_user: User = Depends(auth_service.get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Vérifie si l'utilisateur a accès au contenu premium
    """
    # Note: check_user_access n'existe pas dans le service asynchrone
    # Nous devons implémenter une logique simple ici
    has_access = await payment_service.get_user_subscription(db, current_user.id) is not None

    if not has_access:
        plans = await payment_service.get_plans(db)
        free_plan = next((p for p in plans if p.plan_type.value == "free"), None)
        paid_plans = [p for p in plans if p.plan_type.value != "free" and p.is_active]

        return {
            "has_access": False,
            "message": "Abonnement premium requis pour accéder à cette fonctionnalité",
            "available_plans": [
                {
                    "id": p.id,
                    "name": p.name,
                    "price": p.price,
                    "currency": p.currency.value,
                    "features": p.features
                }
                for p in paid_plans
            ],
            "current_plan": free_plan.name if free_plan else "Gratuit"
        }

    subscription = await payment_service.get_user_subscription(db, current_user.id)
    plan = await payment_service.get_plan(db, subscription.plan_id) if subscription else None

    return {
        "has_access": True,
        "message": "Accès premium autorisé",
        "subscription": {
            "plan_name": plan.name if plan else "Inconnu",
            "plan_type": plan.plan_type.value if plan else None,
            "start_date": subscription.start_date if subscription else None,
            "end_date": subscription.end_date if subscription else None,
            "status": subscription.status if subscription else None
        }
    }
