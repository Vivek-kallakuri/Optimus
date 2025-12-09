"""
Pydantic schemas for API request/response validation.
Separate from database models for clean API contracts.
"""
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime


# ============================================================================
# Journal Entry Schemas
# ============================================================================

class JournalEntryCreate(BaseModel):
    """Request to create a journal entry."""
    text: str = Field(..., min_length=1, description="Raw journal entry text")


class ParsedEvent(BaseModel):
    """A single parsed event from journal entry."""
    type: str  # expense, income, budget_set, budget_add, habit
    amount: Optional[float] = None
    category: Optional[str] = None
    merchant: Optional[str] = None
    source: Optional[str] = None
    reason: Optional[str] = None
    name: Optional[str] = None
    action: Optional[str] = None
    units: Optional[float] = None
    unit_label: Optional[str] = None
    confidence: Optional[float] = None
    period: Optional[str] = None


class MoodInfo(BaseModel):
    """Mood information extracted from journal."""
    primary: Optional[str] = None
    secondary: Optional[List[str]] = None
    intensity: Optional[float] = None


class LLMParsedResult(BaseModel):
    """Expected structure from LLM parsing."""
    events: List[ParsedEvent] = []
    mood: Optional[MoodInfo] = None
    tags: List[str] = []
    summary: Optional[str] = None


class JournalEntryResponse(BaseModel):
    """Response after creating journal entry."""
    id: int
    raw_text: str
    created_at: datetime
    llm_summary: Optional[str]
    interpretation: str  # Human-readable summary of actions taken
    budget_snapshot: Optional[Dict[str, Any]] = None
    
    class Config:
        from_attributes = True


# ============================================================================
# Budget Schemas
# ============================================================================

class BudgetSetRequest(BaseModel):
    """Request to set budget for current month."""
    amount: float = Field(..., gt=0, description="Total budget amount")
    month: Optional[str] = None  # If not provided, uses current month


class BudgetAddRequest(BaseModel):
    """Request to add to existing budget."""
    amount: float = Field(..., description="Amount to add (can be negative)")
    reason: Optional[str] = None


class BudgetSummary(BaseModel):
    """Current budget status summary."""
    month: str
    total_budget: float
    total_spent: float
    remaining: float
    expense_count: int
    top_categories: List[Dict[str, Any]]  # [{category: str, amount: float, count: int}]


# ============================================================================
# Expense Schemas
# ============================================================================

class ExpenseResponse(BaseModel):
    """Expense detail for API responses."""
    id: int
    amount: float
    category: Optional[str]
    merchant: Optional[str]
    created_at: datetime
    source_journal_entry_id: Optional[int]
    
    class Config:
        from_attributes = True


class ExpenseListResponse(BaseModel):
    """Paginated list of expenses."""
    expenses: List[ExpenseResponse]
    total_count: int
    month: Optional[str] = None


# ============================================================================
# Health Check
# ============================================================================

class HealthResponse(BaseModel):
    """API health check response."""
    status: str
    database: str
    llm_available: bool
    version: str = "1.0.0"