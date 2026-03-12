from sqlalchemy import Column, Integer, SmallInteger, String, Boolean, DateTime, Float, ForeignKey, Text, JSON, Enum
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from core.database_async import Base
from enums.payment import PlanType, Currency, PaymentMethod, TransactionType, PaymentStatus

# ==================== MODÈLES ====================

class Plan(Base):
    __tablename__ = "plans"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(16), nullable=False, unique=True)
    description = Column(Text)
    plan_type = Column(Enum(PlanType), default=PlanType.FREE)
    
    price = Column(Float, default=0.0)
    currency = Column(Enum(Currency), default=Currency.XOF)
    billing_period = Column(String(12), default="monthly")
    billing_cycle_days = Column(SmallInteger, default=30)
    
    max_devices = Column(SmallInteger, default=1)
    max_questions = Column(Integer, default=10)
    max_concurrent_tests = Column(SmallInteger, default=1)
    has_analytics = Column(Boolean, default=False)
    has_custom_branding = Column(Boolean, default=False)
    has_priority_support = Column(Boolean, default=False)
    features = Column(JSON, default=list)
    
    is_active = Column(Boolean, default=True)
    display_order = Column(Integer, default=0)

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    subscriptions = relationship("Subscription", back_populates="plan")
    invoices = relationship("Invoice", back_populates="plan")

class Subscription(Base):
    __tablename__ = "subscriptions"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"))
    plan_id = Column(Integer, ForeignKey("plans.id", ondelete="SET NULL"))
    
    start_date = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    end_date = Column(DateTime(timezone=True), nullable=False)
    trial_end_date = Column(DateTime(timezone=True))
    canceled_at = Column(DateTime(timezone=True))
    
    status = Column(String(12), default="active")
    auto_renew = Column(Boolean, default=True)
    payment_method = Column(Enum(PaymentMethod), nullable=True)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relations simplifiées
    user = relationship(
        "User",
        foreign_keys=[user_id],
        back_populates="subscriptions"
    )
    
    plan = relationship("Plan", back_populates="subscriptions")
    invoices = relationship("Invoice", back_populates="subscription")
    payments = relationship("Payment", back_populates="subscription")

class Payment(Base):
    __tablename__ = "payments"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"))
    subscription_id = Column(Integer, ForeignKey("subscriptions.id", ondelete="SET NULL"), nullable=True)
    invoice_id = Column(Integer, ForeignKey("invoices.id", ondelete="SET NULL"), nullable=True)
    
    transaction_id = Column(String(100), unique=True, index=True)
    external_id = Column(String(100), index=True)
    amount = Column(Float, nullable=False)
    currency = Column(Enum(Currency), default=Currency.XOF)
    payment_method = Column(Enum(PaymentMethod), nullable=False)
    transaction_type = Column(Enum(TransactionType), default=TransactionType.SUBSCRIPTION)
    
    status = Column(Enum(PaymentStatus), default=PaymentStatus.PENDING)
    paid_at = Column(DateTime(timezone=True))
    refunded_at = Column(DateTime(timezone=True))
    
    card_last4 = Column(String(4))
    card_brand = Column(String(20))
    card_country = Column(String(2))
    
    description = Column(Text)
    payment_metadata = Column("metadata", JSON)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relations
    user = relationship(
        "User",
        foreign_keys=[user_id],
        back_populates="payments"
    )
    
    subscription = relationship("Subscription", back_populates="payments")
    invoice = relationship("Invoice", back_populates="payments")

class Invoice(Base):
    __tablename__ = "invoices"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"))
    subscription_id = Column(Integer, ForeignKey("subscriptions.id", ondelete="SET NULL"), nullable=True)
    plan_id = Column(Integer, ForeignKey("plans.id", ondelete="SET NULL"), nullable=True)
    
    invoice_number = Column(String(50), unique=True, index=True)
    amount = Column(Float, nullable=False)
    tax_amount = Column(Float, default=0.0)
    total_amount = Column(Float, nullable=False)
    currency = Column(Enum(Currency), default=Currency.XOF)
    
    period_start = Column(DateTime(timezone=True))
    period_end = Column(DateTime(timezone=True))
    due_date = Column(DateTime(timezone=True))
    
    status = Column(String(20), default="draft")
    paid_at = Column(DateTime(timezone=True))
    
    pdf_url = Column(String(500))
    
    notes = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relations
    user = relationship(
        "User",
        foreign_keys=[user_id],
        back_populates="invoices"
    )
    
    subscription = relationship("Subscription", back_populates="invoices")
    plan = relationship("Plan", back_populates="invoices")
    payments = relationship("Payment", back_populates="invoice")
    invoice_items = relationship("InvoiceItem", back_populates="invoice")

class InvoiceItem(Base):
    __tablename__ = "invoice_items"
    
    id = Column(Integer, primary_key=True, index=True)
    invoice_id = Column(Integer, ForeignKey("invoices.id", ondelete="CASCADE"))
    
    description = Column(String(500), nullable=False)
    quantity = Column(Integer, default=1)
    unit_price = Column(Float, nullable=False)
    amount = Column(Float, nullable=False)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    invoice = relationship("Invoice", back_populates="invoice_items")
