from datetime import date, datetime
from sqlalchemy import Column, Integer, String, Float, Date, DateTime, ForeignKey, JSON, Text
from sqlalchemy.orm import relationship
from .database import Base


class Ledger(Base):
    __tablename__ = "ledgers"

    id = Column(String(36), primary_key=True, index=True)
    name = Column(String(100), nullable=False, unique=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    is_default = Column(Integer, default=0)

    expenses = relationship("Expense", back_populates="ledger", cascade="all, delete-orphan")
    budget = relationship("Budget", back_populates="ledger", uselist=False, cascade="all, delete-orphan")


class Expense(Base):
    __tablename__ = "expenses"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    ledger_id = Column(String(36), ForeignKey("ledgers.id"), nullable=False, index=True)
    date = Column(Date, nullable=False, index=True)
    category = Column(String(50), nullable=False, index=True)
    amount = Column(Float, nullable=False)
    currency = Column(String(10), default="CNY")
    payment_method = Column(String(50), default="其他")
    location = Column(String(200), default="")
    rating = Column(Integer, default=3)
    feeling = Column(Text, default="")
    note = Column(Text, default="")
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    ledger = relationship("Ledger", back_populates="expenses")


class Budget(Base):
    __tablename__ = "budgets"

    id = Column(Integer, primary_key=True, index=True)
    ledger_id = Column(String(36), ForeignKey("ledgers.id"), nullable=False, unique=True, index=True)
    monthly_budget = Column(Float, default=3000.0)
    category_budgets = Column(JSON, default=dict)
    last_updated = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    ledger = relationship("Ledger", back_populates="budget")
