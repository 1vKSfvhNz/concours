# routes/payment.py
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List

from core.database_async import get_db
from services import auth_service, payment_service
from schemas.payment import (
    PlanResponse,
    SubscriptionCreate, SubscriptionResponse,
    PaymentCreate, PaymentResponse,
    PaymentIntentRequest, PaymentIntentResponse,
    MobileMoneyPayment, RefundRequest,
    InvoiceResponse, AddCreditsRequest
)
from models.users import User
from models.payment import Invoice, Payment

payment_router = APIRouter(prefix="/payments", tags=["payments"])

# ==================== PLANS ====================

@payment_router.get("/plans", response_model=List[PlanResponse])
async def get_plans(
    active_only: bool = True,
    plan_id: int = None,
    db: AsyncSession = Depends(get_db)
):
    """Récupère tous les plans d'abonnement"""
    if plan_id:
        plan = await payment_service.get_plan(db, plan_id)
        return [plan] if plan else []
    return await payment_service.get_plans(db, active_only)


@payment_router.get("/plans/{plan_id}", response_model=PlanResponse)
async def get_plan_by_id(
    plan_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Récupère un plan par ID"""
    plan = await payment_service.get_plan(db, plan_id)
    if not plan:
        raise HTTPException(status_code=404, detail="Plan introuvable")
    return plan

# ==================== ABONNEMENTS ====================
@payment_router.post("/subscribe", response_model=SubscriptionResponse, status_code=status.HTTP_201_CREATED)
async def subscribe(
    subscription_data: SubscriptionCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(auth_service.get_current_user)
):
    """Souscrire à un plan d'abonnement"""
    return await payment_service.create_subscription(db, current_user.id, subscription_data)

@payment_router.get("/subscription", response_model=SubscriptionResponse)
async def get_subscription(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(auth_service.get_current_user)
):
    """Récupère l'abonnement actuel de l'utilisateur"""
    subscription = await payment_service.get_user_subscription(db, current_user.id)
    if not subscription:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Aucun abonnement actif"
        )
    return subscription


@payment_router.delete("/subscription")
async def cancel_subscription(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(auth_service.get_current_user)
):
    """Annule l'abonnement actuel de l'utilisateur"""
    subscription = await payment_service.get_user_subscription(db, current_user.id)
    if not subscription:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Aucun abonnement actif à annuler"
        )

    subscription.status = "canceled"
    subscription.canceled_at = datetime.now(timezone.utc)
    await db.commit()

    return {"message": "Abonnement annulé avec succès"}


# NOTE: l'endpoint check-access n'existe pas dans le service asynchrone
# Si nécessaire, il faudrait l'implémenter
# @payment_router.get("/check-access")
# async def check_access(...): ...


# ==================== PAIEMENTS ====================

@payment_router.post("/create-intent", response_model=PaymentIntentResponse)
async def create_payment_intent(
    intent_data: PaymentIntentRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(auth_service.get_current_user)
):
    """Crée une intention de paiement"""
    return await payment_service.process_payment_intent(db, current_user.id, intent_data)


@payment_router.post("/pay", response_model=PaymentResponse, status_code=status.HTTP_201_CREATED)
async def process_payment(
    payment_data: PaymentCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(auth_service.get_current_user)
):
    """Traite un paiement"""
    payment = await payment_service.create_payment(db, current_user.id, payment_data)

    # Simuler un paiement réussi (en production, intégrer avec un processeur de paiement)
    if payment_data.payment_method == "card" and getattr(payment_data, "card_token", None):
        payment.status = "completed"
        payment.paid_at = datetime.now(timezone.utc)
        await db.commit()

    return payment


@payment_router.post("/mobile-money", response_model=PaymentResponse, status_code=status.HTTP_201_CREATED)
async def process_mobile_money(
    mobile_payment: MobileMoneyPayment,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(auth_service.get_current_user)
):
    """Traite un paiement par mobile money"""
    payment_data = PaymentCreate(
        amount=mobile_payment.amount,
        currency=mobile_payment.currency,
        payment_method=mobile_payment.provider,
        transaction_type="one_time",
        description=f"Paiement {mobile_payment.provider} via {mobile_payment.phone_number}"
    )

    payment = await payment_service.create_payment(db, current_user.id, payment_data)

    # Simulation de traitement mobile money
    payment.status = "completed"
    payment.paid_at = datetime.now(timezone.utc)
    await db.commit()

    return payment


@payment_router.get("/history", response_model=List[PaymentResponse])
async def get_payment_history(
    limit: int = 50,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(auth_service.get_current_user)
):
    """Récupère l'historique des paiements"""
    return await payment_service.get_user_payment_history(db, current_user.id, limit)


@payment_router.post("/refund", response_model=PaymentResponse)
async def process_refund(
    refund_data: RefundRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(auth_service.get_current_user)
):
    """Traite un remboursement (admin seulement)"""
    if not current_user.is_superuser:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Permissions insuffisantes"
        )

    # Trouver le paiement
    stmt = select(Payment).where(Payment.id == refund_data.payment_id)
    result = await db.execute(stmt)
    payment = result.scalar_one_or_none()
    if not payment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Paiement non trouvé"
        )

    if payment.status != "completed":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Seuls les paiements complétés peuvent être remboursés"
        )

    refund_amount = refund_data.amount if refund_data.amount else payment.amount

    refund_payment = Payment(
        user_id=payment.user_id,
        subscription_id=payment.subscription_id,
        transaction_id=f"REFUND-{payment.transaction_id}",
        amount=refund_amount,
        currency=payment.currency,
        payment_method=payment.payment_method,
        transaction_type="refund",
        status="completed",
        description=f"Remboursement: {refund_data.reason or 'Remboursement standard'}",
        paid_at=datetime.now(timezone.utc)
    )
    db.add(refund_payment)

    payment.status = "refunded"
    payment.refunded_at = datetime.now(timezone.utc)

    await db.commit()
    await db.refresh(refund_payment)

    return refund_payment


# ==================== FACTURES ====================

@payment_router.get("/invoices", response_model=List[InvoiceResponse])
async def get_invoices(
    limit: int = 50,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(auth_service.get_current_user)
):
    """Récupère les factures de l'utilisateur"""
    invoices = await payment_service.get_user_invoices(db, current_user.id)
    return invoices[:limit]


@payment_router.get("/invoices/{invoice_number}")
async def get_invoice(
    invoice_number: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(auth_service.get_current_user)
):
    """Récupère une facture spécifique"""
    stmt = select(Invoice).where(
        Invoice.invoice_number == invoice_number,
        Invoice.user_id == current_user.id
    )
    result = await db.execute(stmt)
    invoice = result.scalar_one_or_none()
    if not invoice:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Facture non trouvée"
        )
    return invoice


# ==================== CRÉDITS ====================

@payment_router.post("/add-credits", response_model=dict)
async def add_credits(
    credits_data: AddCreditsRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(auth_service.get_current_user)
):
    """Ajoute des crédits au compte utilisateur"""
    success, message = await payment_service.add_user_credits(
        db,
        current_user.id,
        credits_data.amount,
        credits_data.payment_method
    )

    if not success:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=message
        )

    # Récupérer l'utilisateur mis à jour
    stmt = select(User).where(User.id == current_user.id)
    result = await db.execute(stmt)
    user = result.scalar_one()

    return {
        "message": message,
        "credits": user.credits if user.credits else 0.0
    }


@payment_router.get("/credits")
async def get_credits(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(auth_service.get_current_user)
):
    """Récupère le solde de crédits"""
    stmt = select(User).where(User.id == current_user.id)
    result = await db.execute(stmt)
    user = result.scalar_one()
    return {"credits": user.credits or 0.0}


# ==================== WEBHOOKS ====================

@payment_router.post("/webhook/orange-money")
async def orange_money_webhook(
    background_tasks: BackgroundTasks,
    payload: dict,
    db: AsyncSession = Depends(get_db)  # session non utilisée directement ici
):
    """Webhook pour les notifications Orange Money"""
    # On passe la session uniquement si la tâche background peut l'utiliser
    # mais il est préférable de créer une nouvelle session dans la tâche
    background_tasks.add_task(process_orange_money_event, payload)
    return {"received": True}


async def process_orange_money_event(payload: dict):
    """Traite les événements Orange Money (tâche asynchrone)"""
    from app.core.database_async import AsyncSessionLocal

    transaction_id = payload.get("transaction_id")
    status = payload.get("status")

    if transaction_id and status == "SUCCESS":
        async with AsyncSessionLocal() as db:
            stmt = select(Payment).where(Payment.external_id == transaction_id)
            result = await db.execute(stmt)
            payment = result.scalar_one_or_none()
            if payment:
                await payment_service.complete_payment(db, payment.id, transaction_id)