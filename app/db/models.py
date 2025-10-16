# models.py

import uuid
from sqlalchemy import (
    Column, String, Integer, Float, Boolean,
    ForeignKey, DateTime, JSON, Text
)
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import declarative_base, relationship
from sqlalchemy.sql import func

from app.db.base import Base


# -----------------------------
# 1. Şirket Modeli
# -----------------------------
class Company(Base):
    __tablename__ = "companies"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String, unique=True, nullable=False)
    contact_name = Column(String)
    contact_phone = Column(String)
    contact_email = Column(String)
    contact_title = Column(String)

    # İlişkiler
    sessions = relationship("ChatSession", back_populates="company", cascade="all, delete-orphan")
    products = relationship("MainProduct", back_populates="company_rel", cascade="all, delete-orphan")


# -----------------------------
# 2. Ürün Modeli
# -----------------------------
class MainProduct(Base):
    __tablename__ = "main_products"

    product_id = Column(Integer, primary_key=True, index=True)
    brand = Column(String(255), nullable=False)
    description = Column(Text, nullable=False)
    product_name = Column(Text, nullable=False)
    retail_price = Column(Float, nullable=False)
    product_specifications = Column(Text, nullable=False)
    product_category_tree = Column(Text, nullable=False)
    stock_quantity = Column(Integer, nullable=False)

    company_id = Column(Integer, ForeignKey("companies.id", ondelete="CASCADE"), nullable=False)
    company_rel = relationship("Company", back_populates="products")


# -----------------------------
# 3. Sohbet Oturumu Modeli
# -----------------------------
class ChatSession(Base):
    __tablename__ = "chat_sessions"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    company_id = Column(Integer, ForeignKey("companies.id", ondelete="CASCADE"), nullable=False)
    company_name = Column(String)  # denormalize: sadece görüntüleme kolaylığı için

    session_name = Column(String, nullable=True)
    is_active = Column(Boolean, default=True)

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    last_activity_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    extra_data = Column(JSONB, nullable=True)

    company = relationship("Company", back_populates="sessions")
    messages = relationship("ChatMessage", back_populates="session", cascade="all, delete-orphan")


# -----------------------------
# 4. Sohbet Mesajı Modeli
# -----------------------------
class ChatMessage(Base):
    __tablename__ = "chat_messages"

    id = Column(Integer, primary_key=True, autoincrement=True)
    session_id = Column(UUID(as_uuid=True), ForeignKey("chat_sessions.id", ondelete="CASCADE"), nullable=False)

    role = Column(String, nullable=False)  # user | ai | tool | system
    message_data = Column(JSONB, nullable=False)

    token_usage = Column(Integer, nullable=True)
    duration_ms = Column(Integer, nullable=True)
    error = Column(String, nullable=True)

    created_at = Column(DateTime(timezone=True), server_default=func.now())

    session = relationship("ChatSession", back_populates="messages")
