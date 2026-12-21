
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime

from app.database.db import Base


# =========================
# DEAL MODEL
# =========================

class Deal(Base):
    __tablename__ = "deals"

    id = Column(Integer, primary_key=True, index=True)
    customer_name = Column(String(200), nullable=False)
    company_name = Column(String(200), nullable=False)
    deal_value = Column(String(100))
    status = Column(String(50), default="Open")
    created_at = Column(DateTime, default=datetime.utcnow)

    interactions = relationship(
        "Interaction",
        back_populates="deal",
        cascade="all, delete-orphan"
    )

    risk = relationship(
        "DealRisk",
        back_populates="deal",
        uselist=False,
        cascade="all, delete-orphan"
    )

    history = relationship(
        "CustomerHistory",
        back_populates="deal",
        cascade="all, delete-orphan"
    )


# =========================
# INTERACTION MODEL
# =========================

class Interaction(Base):
    __tablename__ = "interactions"

    id = Column(Integer, primary_key=True, index=True)
    deal_id = Column(Integer, ForeignKey("deals.id"))

    interaction_type = Column(String(100))
    transcript = Column(Text, nullable=False)
    objections = Column(Text)
    competitors = Column(Text)
    stakeholder_concerns = Column(Text)
    pricing_discussion = Column(Text)
    ai_summary = Column(Text)

    created_at = Column(DateTime, default=datetime.utcnow)

    deal = relationship("Deal", back_populates="interactions")


# =========================
# DEAL RISK MODEL
# =========================

class DealRisk(Base):
    __tablename__ = "deal_risks"

    id = Column(Integer, primary_key=True, index=True)

    deal_id = Column(
        Integer,
        ForeignKey("deals.id"),
        unique=True,
        nullable=False
    )

    risk_level = Column(String(50))
    risk_analysis = Column(Text, nullable=False)

    updated_at = Column(
        DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow
    )

    deal = relationship("Deal", back_populates="risk")


# =========================
# CUSTOMER HISTORY MODEL
# =========================

class CustomerHistory(Base):
    __tablename__ = "customer_history"

    id = Column(Integer, primary_key=True, index=True)

    deal_id = Column(
        Integer,
        ForeignKey("deals.id"),
        nullable=False
    )

    customer_name = Column(String(200), nullable=False)
    action = Column(String(200), nullable=False)
    description = Column(Text)

    old_value = Column(Text)
    new_value = Column(Text)

    created_at = Column(
        DateTime,
        default=datetime.utcnow
    )

    deal = relationship(
        "Deal",
        back_populates="history"
    )


# =========================
# AI CHAT HISTORY MODEL
# =========================

class AIChatHistory(Base):
    __tablename__ = "ai_chat_history"

    id = Column(Integer, primary_key=True, index=True)

    deal_id = Column(
        Integer,
        ForeignKey("deals.id"),
        nullable=True
    )

    customer_name = Column(String(200))

    question = Column(Text, nullable=False)
    answer = Column(Text, nullable=False)

    created_at = Column(
        DateTime,
        default=datetime.utcnow
    )


