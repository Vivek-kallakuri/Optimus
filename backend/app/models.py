"""
SQLModel database models.
Represents the core data structure for users, budgets, expenses, and journal entries.
"""
from sqlmodel import SQLModel, Field, Relationship
from typing import Optional, List
from datetime import datetime


class User(SQLModel, table=True):
    """User account. Designed for multi-user but defaults to single-user mode."""
    __tablename__ = "users"
    
    id: Optional[int] = Field(default=None, primary_key=True)
    username: str = Field(unique=True, index=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    
    # Relationships
    budgets: List["Budget"] = Relationship(back_populates="user")
    expenses: List["Expense"] = Relationship(back_populates="user")
    incomes: List["Income"] = Relationship(back_populates="user")
    journal_entries: List["JournalEntry"] = Relationship(back_populates="user")


class Budget(SQLModel, table=True):
    """Monthly budget. One per user per month."""
    __tablename__ = "budgets"
    
    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="users.id", index=True)
    month: str = Field(index=True)  # Format: YYYY-MM
    total_amount: float = Field(default=0.0)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    
    # Relationships
    user: Optional[User] = Relationship(back_populates="budgets")
    adjustments: List["BudgetAdjustment"] = Relationship(back_populates="budget")
    expenses: List["Expense"] = Relationship(back_populates="budget")


class BudgetAdjustment(SQLModel, table=True):
    """Track all adjustments to budgets (additions, reductions)."""
    __tablename__ = "budget_adjustments"
    
    id: Optional[int] = Field(default=None, primary_key=True)
    budget_id: int = Field(foreign_key="budgets.id", index=True)
    delta_amount: float  # Positive for add, negative for subtract
    reason: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    
    # Relationships
    budget: Optional[Budget] = Relationship(back_populates="adjustments")


class JournalEntry(SQLModel, table=True):
    """Core journal entry. Stores raw text and LLM-parsed structured data."""
    __tablename__ = "journal_entries"
    
    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="users.id", index=True)
    raw_text: str
    created_at: datetime = Field(default_factory=datetime.utcnow)
    
    # LLM-generated fields
    llm_summary: Optional[str] = None
    llm_tags: Optional[str] = None  # JSON string
    structured_payload: Optional[str] = None  # JSON string
    
    # Relationships
    user: Optional[User] = Relationship(back_populates="journal_entries")
    expenses: List["Expense"] = Relationship(back_populates="source_journal_entry")
    incomes: List["Income"] = Relationship(back_populates="source_journal_entry")


class Expense(SQLModel, table=True):
    """Individual expense transaction."""
    __tablename__ = "expenses"
    
    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="users.id", index=True)
    budget_id: Optional[int] = Field(foreign_key="budgets.id", index=True)
    amount: float
    category: Optional[str] = Field(default=None, index=True)
    merchant: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    source_journal_entry_id: Optional[int] = Field(
        foreign_key="journal_entries.id", index=True
    )
    
    # Relationships
    user: Optional[User] = Relationship(back_populates="expenses")
    budget: Optional[Budget] = Relationship(back_populates="expenses")
    source_journal_entry: Optional[JournalEntry] = Relationship(
        back_populates="expenses"
    )


class Income(SQLModel, table=True):
    """Income transaction."""
    __tablename__ = "incomes"
    
    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="users.id", index=True)
    amount: float
    source: Optional[str] = None  # salary, bonus, refund, etc.
    created_at: datetime = Field(default_factory=datetime.utcnow)
    source_journal_entry_id: Optional[int] = Field(
        foreign_key="journal_entries.id", index=True
    )
    
    # Relationships
    user: Optional[User] = Relationship(back_populates="incomes")
    source_journal_entry: Optional[JournalEntry] = Relationship(
        back_populates="incomes"
    )