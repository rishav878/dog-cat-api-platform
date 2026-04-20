from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, Enum
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from backend.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name = Column(String(100), nullable=False)
    email = Column(String(150), nullable=False, unique=True, index=True)
    password_hash = Column(String(255), nullable=False)
    role = Column(Enum("user", "admin"), default="user")
    credits = Column(Float, default=0.0)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, server_default=func.now())

    api_keys = relationship("APIKey", back_populates="user", cascade="all, delete")
    usage_logs = relationship("UsageLog", back_populates="user", cascade="all, delete")
    credit_transactions = relationship("CreditTransaction", foreign_keys="CreditTransaction.user_id", back_populates="user", cascade="all, delete")
