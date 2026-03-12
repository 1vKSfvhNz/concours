# services/payment_service.py
from typing import List, Tuple
from datetime import datetime, timedelta, timezone
import uuid
from fastapi import HTTPException, status
from sqlalchemy import select, desc
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession

from models.payment import (
    Plan, Subscription, Payment, Invoice, InvoiceItem,
    PaymentStatus, PaymentMethod, PlanType, TransactionType, Currency
)
from models.users import User
from schemas.payment import (
    PlanCreate, SubscriptionCreate, PaymentCreate,
    PaymentIntentRequest, PaymentIntentResponse
)

class PaymentService:

    @staticmethod
    async def create_plan(db: AsyncSession, plan_data: PlanCreate) -> Plan:
        """Crée un nouveau plan d'abonnement"""
        plan = Plan(
            name=plan_data.name,
            description=plan_data.description,
            plan_type=plan_data.plan_type,
            price=plan_data.price,
            currency=plan_data.currency,
            billing_period=plan_data.billing_period,
            billing_cycle_days=plan_data.billing_cycle_days,
            max_questions=plan_data.max_questions,
            max_concurrent_tests=plan_data.max_concurrent_tests,
            has_analytics=plan_data.has_analytics,
            has_custom_branding=plan_data.has_custom_branding,
            has_priority_support=plan_data.has_priority_support,
            features=plan_data.features,
            is_active=plan_data.is_active,
            display_order=plan_data.display_order
        )
        db.add(plan)
        await db.commit()
        await db.refresh(plan)
        return plan

    @staticmethod
    async def get_plans(db: AsyncSession, active_only: bool = True) -> List[Plan]:
        """Récupère la liste des plans"""
        stmt = select(Plan)
        if active_only:
            stmt = stmt.where(Plan.is_active.is_(True))
        stmt = stmt.order_by(Plan.display_order, Plan.price)
        result = await db.execute(stmt)
        return result.scalars().all()

    @staticmethod
    async def get_plan(db: AsyncSession, plan_id: int) -> Plan:
        """
        Récupère un plan par ID.
        Lève HTTPException 404 si le plan n'existe pas.
        """
        stmt = select(Plan).where(Plan.id == plan_id)
        result = await db.execute(stmt)
        plan = result.scalar_one_or_none()
        if not plan:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Plan avec l'ID {plan_id} introuvable."
            )
        return plan

    @staticmethod
    async def get_plan_by_type(db: AsyncSession, plan_type: PlanType) -> Plan:
        """
        Récupère un plan par type (actif).
        Lève HTTPException 404 si aucun plan actif de ce type n'existe.
        """
        stmt = select(Plan).where(
            Plan.plan_type == plan_type,
            Plan.is_active.is_(True)
        )
        result = await db.execute(stmt)
        plan = result.scalar_one_or_none()
        if not plan:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Aucun plan actif de type {plan_type.value} trouvé."
            )
        return plan

    @staticmethod
    async def create_subscription(db: AsyncSession, user_id: int,
                                  subscription_data: SubscriptionCreate) -> Subscription:
        """Crée un nouvel abonnement"""
        # Vérifier si l'utilisateur a déjà un abonnement actif
        stmt_active = select(Subscription).where(
            Subscription.user_id == user_id,
            Subscription.status == "active"
        )
        result_active = await db.execute(stmt_active)
        existing_active = result_active.scalar_one_or_none()

        if existing_active:
            existing_active.status = "canceled"
            existing_active.canceled_at = datetime.now(timezone.utc)

        # Récupérer le plan (lève 404 si inexistant)
        plan = await PaymentService.get_plan(db, subscription_data.plan_id)

        # Calculer les dates
        start_date = datetime.now(timezone.utc)
        end_date = start_date + timedelta(days=plan.billing_cycle_days)

        # Créer le nouvel abonnement
        subscription = Subscription(
            user_id=user_id,
            plan_id=subscription_data.plan_id,
            start_date=start_date,
            end_date=end_date,
            status="active",
            auto_renew=subscription_data.auto_renew,
            payment_method=subscription_data.payment_method
        )
        db.add(subscription)
        await db.flush()  # pour obtenir l'ID sans commit final

        # Mettre à jour l'utilisateur
        stmt_user = select(User).where(User.id == user_id)
        result_user = await db.execute(stmt_user)
        user = result_user.scalar_one_or_none()
        if user:
            user.current_subscription_id = subscription.id

        await db.commit()
        await db.refresh(subscription)

        # Créer la première facture
        await PaymentService.create_invoice_for_subscription(db, subscription.id)

        return subscription

    @staticmethod
    async def create_invoice_for_subscription(db: AsyncSession, subscription_id: int) -> Invoice:
        """Crée une facture pour un abonnement"""
        stmt_sub = (
            select(Subscription)
            .options(selectinload(Subscription.plan))
            .where(Subscription.id == subscription_id)
        )
        result_sub = await db.execute(stmt_sub)
        subscription = result_sub.scalar_one_or_none()
        if not subscription:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Abonnement avec l'ID {subscription_id} introuvable."
            )

        plan: Plan = subscription.plan

        # Générer un numéro de facture unique
        invoice_number = f"INV-{datetime.now(timezone.utc).strftime('%Y%m%d')}-{uuid.uuid4().hex[:8].upper()}"

        invoice = Invoice(
            user_id=subscription.user_id,
            subscription_id=subscription_id,
            plan_id=plan.id,
            invoice_number=invoice_number,
            amount=plan.price,
            tax_amount=0,
            total_amount=plan.price,
            currency=plan.currency,
            period_start=subscription.start_date,
            period_end=subscription.end_date,
            due_date=subscription.start_date + timedelta(days=7),
            status="pending"
        )
        db.add(invoice)
        await db.flush()  # pour obtenir invoice.id

        # Créer les lignes de facture
        invoice_item = InvoiceItem(
            invoice_id=invoice.id,
            description=f"Abonnement {plan.name} - {plan.billing_period}",
            quantity=1,
            unit_price=plan.price,
            amount=plan.price
        )
        db.add(invoice_item)

        await db.commit()
        await db.refresh(invoice)
        return invoice

    @staticmethod
    async def create_payment(db: AsyncSession, user_id: int, payment_data: PaymentCreate) -> Payment:
        """Crée un paiement"""
        transaction_id = f"PAY-{datetime.now(timezone.utc).strftime('%Y%m%d')}-{uuid.uuid4().hex[:8].upper()}"

        payment = Payment(
            user_id=user_id,
            subscription_id=payment_data.subscription_id,
            transaction_id=transaction_id,
            amount=payment_data.amount,
            currency=payment_data.currency,
            payment_method=payment_data.payment_method,
            transaction_type=payment_data.transaction_type,
            status=PaymentStatus.PENDING,
            description=payment_data.description,
            payment_metadata=payment_data.metadata,
            card_last4=payment_data.card_last4,
            card_brand=payment_data.card_brand
        )
        db.add(payment)
        await db.commit()
        await db.refresh(payment)
        return payment

    @staticmethod
    async def process_payment_intent(db: AsyncSession, user_id: int,
                                     intent_data: PaymentIntentRequest) -> PaymentIntentResponse:
        """Traite une intention de paiement (simulation, pas de DB)"""
        transaction_id = f"INTENT-{uuid.uuid4().hex[:16]}"

        if intent_data.payment_method == PaymentMethod.ORANGE_MONEY:
            return PaymentIntentResponse(
                client_secret=None,
                payment_intent_id=transaction_id,
                orange_money_url=f"https://orange-money.simulate/pay/{transaction_id}",
                moov_money_url=None,
                wave_payment_url=None,
                requires_action=True,
                status="requires_action",
                message="Veuillez confirmer le paiement sur Orange Money"
            )
        elif intent_data.payment_method == PaymentMethod.MOOV_MONEY:
            return PaymentIntentResponse(
                client_secret=None,
                payment_intent_id=transaction_id,
                orange_money_url=None,
                moov_money_url=f"https://moov-money.simulate/pay/{transaction_id}",
                wave_payment_url=None,
                requires_action=True,
                status="requires_action",
                message="Veuillez confirmer le paiement sur Moov Money"
            )
        elif intent_data.payment_method == PaymentMethod.CARD:
            return PaymentIntentResponse(
                client_secret=f"cs_test_{uuid.uuid4().hex[:32]}",
                payment_intent_id=transaction_id,
                orange_money_url=None,
                moov_money_url=None,
                wave_payment_url=None,
                requires_action=False,
                status="succeeded",
                message="Paiement par carte traité avec succès"
            )
        else:
            return PaymentIntentResponse(
                client_secret=None,
                payment_intent_id=transaction_id,
                orange_money_url=None,
                moov_money_url=None,
                wave_payment_url=None,
                requires_action=False,
                status="failed",
                message="Méthode de paiement non supportée"
            )

    @staticmethod
    async def complete_payment(db: AsyncSession, payment_id: int, external_id: str = None) -> Payment:
        """Marque un paiement comme complété. Lève 404 si le paiement est introuvable."""
        stmt = select(Payment).where(Payment.id == payment_id)
        result = await db.execute(stmt)
        payment = result.scalar_one_or_none()
        if not payment:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Paiement avec l'ID {payment_id} introuvable."
            )

        payment.status = PaymentStatus.COMPLETED
        payment.paid_at = datetime.now(timezone.utc)
        payment.external_id = external_id

        # Mettre à jour la facture associée
        if payment.subscription_id:
            stmt_inv = select(Invoice).where(
                Invoice.subscription_id == payment.subscription_id,
                Invoice.status == "pending"
            )
            result_inv = await db.execute(stmt_inv)
            invoice = result_inv.scalar_one_or_none()
            if invoice:
                invoice.status = "paid"
                invoice.paid_at = datetime.now(timezone.utc)

        # Ajouter des crédits si rechargement
        if payment.transaction_type == TransactionType.ONE_TIME and payment.description == "Rechargement de crédits":
            stmt_user = select(User).where(User.id == payment.user_id)
            result_user = await db.execute(stmt_user)
            user = result_user.scalar_one_or_none()
            if user:
                user.credits += payment.amount

        await db.commit()
        await db.refresh(payment)
        return payment

    @staticmethod
    async def get_user_subscription(db: AsyncSession, user_id: int) -> Subscription:
        # 1. Chercher un abonnement actif
        stmt = select(Subscription).options(selectinload(Subscription.plan)).where(
            Subscription.user_id == user_id,
            Subscription.status == "active"
        )
        result = await db.execute(stmt)
        subscription = result.scalar_one_or_none()

        now = datetime.now(timezone.utc)

        # 2. Si un abonnement actif existe, vérifier sa date
        if subscription:
            if subscription.end_date and subscription.end_date < now:
                # Expiré → on le marque comme expired
                subscription.status = "expired"
                await db.commit()
            else:
                return subscription

        # 3. Pas d'abonnement actif ou il a expiré → créer un abonnement gratuit
        free_plan = await PaymentService.get_plan_by_type(db, PlanType.FREE)
        # Créer une nouvelle souscription (les dates sont calculées dans create_subscription)
        subscription_data = SubscriptionCreate(
            plan_id=free_plan.id,
            auto_renew=False,  # pas de renouvellement pour le gratuit
            payment_method=None
        )
        new_sub = await PaymentService.create_subscription(db, user_id, subscription_data)
        return new_sub


    @staticmethod
    async def get_user_plan(db: AsyncSession, user_id: int) -> Plan:
        """
        Récupère le plan actuel d'un utilisateur.
        Lève 404 si aucun abonnement actif ni plan par défaut n'est trouvé.
        """
        try:
            subscription = await PaymentService.get_user_subscription(db, user_id)
            if subscription.plan:
                return subscription.plan
        except HTTPException:
            # Pas d'abonnement actif, on tente le plan gratuit par défaut
            pass

        # Plan par défaut (à ajuster selon votre logique métier)
        try:
            return await PaymentService.get_plan_by_type(db, PlanType.FREE)
        except HTTPException:
            # Aucun plan gratuit actif → erreur
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Aucun plan disponible pour cet utilisateur."
            )

    @staticmethod
    async def get_plan_utilisateur(db: AsyncSession, user_id: int) -> str:
        """
        Retourne le plan utilisateur sous forme de string (free, basic, premium...)
        Lève 404 si aucun plan n'est trouvé.
        """
        plan = await PaymentService.get_user_plan(db, user_id)
        return plan.plan_type.value

    @staticmethod
    async def get_user_payment_history(db: AsyncSession, user_id: int, limit: int = 10) -> List[Payment]:
        """Récupère l'historique des paiements d'un utilisateur (liste vide si aucun)."""
        stmt = select(Payment).where(
            Payment.user_id == user_id
        ).order_by(desc(Payment.created_at)).limit(limit)
        result = await db.execute(stmt)
        return result.scalars().all()

    @staticmethod
    async def get_user_invoices(db: AsyncSession, user_id: int) -> List[Invoice]:
        """Récupère les factures d'un utilisateur (liste vide si aucune)."""
        stmt = select(Invoice).where(
            Invoice.user_id == user_id
        ).order_by(desc(Invoice.created_at))
        result = await db.execute(stmt)
        return result.scalars().all()

    @staticmethod
    async def add_user_credits(db: AsyncSession, user_id: int, amount: float,
                               payment_method: PaymentMethod) -> Tuple[bool, str]:
        """Ajoute des crédits à un utilisateur. Lève 404 si l'utilisateur n'existe pas."""
        stmt_user = select(User).where(User.id == user_id)
        result_user = await db.execute(stmt_user)
        user = result_user.scalar_one_or_none()
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Utilisateur non trouvé."
            )

        # Créer un paiement pour les crédits
        payment = await PaymentService.create_payment(
            db=db,
            user_id=user_id,
            payment_data=PaymentCreate(
                amount=amount,
                currency=Currency.XOF,
                payment_method=payment_method,
                transaction_type=TransactionType.ONE_TIME,
                description="Rechargement de crédits"
            )
        )

        # Simuler le traitement du paiement
        await PaymentService.complete_payment(db, payment.id)

        return True, f"{amount} XOF crédités sur votre compte"
