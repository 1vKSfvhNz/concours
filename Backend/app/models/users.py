from datetime import datetime
from sqlalchemy import (Column, Integer, String, Boolean, DateTime, 
                        ForeignKey, JSON, Float, TIMESTAMP, UniqueConstraint)
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from core.database_async import Base

class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    username = Column(String, unique=True, index=True)
    hashed_code = Column(String, nullable=False)
    full_name = Column(String)
    is_active = Column(Boolean, default=True)
    is_superuser = Column(Boolean, default=False)
    
    # Champs de paiement
    current_subscription_id = Column(Integer, ForeignKey("subscriptions.id", ondelete="SET NULL"), nullable=True)
    stripe_customer_id = Column(String(100), index=True)
    orange_money_number = Column(String(20))
    moov_money_number = Column(String(20))
    payment_preferences = Column(JSON, default=dict)
    billing_address = Column(JSON, default=dict)
    credits = Column(Float, default=0.0)  # Crédits pour les micro-paiements
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relations
    devices = relationship("UserDevice", back_populates="user", cascade="all, delete-orphan")
    examens = relationship("ResultatExamen", back_populates="user", cascade="all, delete-orphan")
    subscriptions = relationship(
        "Subscription",
        primaryjoin="User.id == Subscription.user_id",
        back_populates="user",
        cascade="all, delete-orphan"
    )
    
    payments = relationship(
        "Payment",
        primaryjoin="User.id == Payment.user_id",
        back_populates="user",
        cascade="all, delete-orphan"
    )
    
    invoices = relationship(
        "Invoice",
        primaryjoin="User.id == Invoice.user_id",
        back_populates="user",
        cascade="all, delete-orphan"
    )

    def __repr__(self):
        return f"<User id={self.id} email={self.email}>"

class UserDevice(Base):
    __tablename__ = "user_devices"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"))
    name = Column(String(1024))
    active = Column(Boolean, default=True)
    last_seen = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    user = relationship("User", back_populates="devices")


class RegistrationTemp(Base):
    __tablename__ = "registration_temp"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True)
    username = Column(String, nullable=True)
    full_name = Column(String, nullable=True)
    login_code = Column(String(6), nullable=False)
    code = Column(String(6), nullable=False)
    expires_at = Column(DateTime, nullable=False)
    attempts = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.now)

class PasswordReset(Base):
    __tablename__ = "password_resets"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, index=True, nullable=False)          # user’s email
    code = Column(String(6), nullable=False)                   # 6‑digit reset code
    expires_at = Column(DateTime, nullable=False)              # expiration time
    attempts = Column(Integer, default=0)                      # number of reset attempts
    created_at = Column(DateTime, default=datetime.now)
