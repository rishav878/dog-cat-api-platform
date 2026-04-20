from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Enum, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from backend.database import Base


class UsageLog(Base):
    __tablename__ = "usage_logs"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    api_key_id = Column(Integer, ForeignKey("api_keys.id"), nullable=False)
    timestamp = Column(DateTime, server_default=func.now())
    prediction = Column(String(20), nullable=True)
    confidence = Column(Float, nullable=True)
    tokens_used = Column(Integer, nullable=True)
    credits_deducted = Column(Float, default=1.0)
    response_time_ms = Column(Integer, nullable=True)
    image_size_bytes = Column(Integer, nullable=True)
    status = Column(Enum("success", "failed"), default="success")
    error_message = Column(Text, nullable=True)

    user = relationship("User", back_populates="usage_logs")
    api_key = relationship("APIKey", back_populates="usage_logs")
