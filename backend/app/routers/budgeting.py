"""
Budget and expense API endpoints.
"""
from fastapi import APIRouter, Depends, Query
from sqlmodel import Session, select
from typing import Optional
from ..database import get_session
from ..config import settings
from ..schemas import (
    BudgetSetRequest,
    BudgetAddRequest,
    BudgetSummary,
    ExpenseResponse,
    ExpenseListResponse
)
from ..services.budgeting import BudgetService
from ..models import Expense

router = APIRouter(prefix="/api/budget", tags=["budget"])


@router.post("/set", response_model=BudgetSummary)
async def set_budget(
    request: BudgetSetRequest,
    session: Session = Depends(get_session)
):
    """Set or replace budget for current (or specified) month."""
    budget = BudgetService.set_budget(
        session=session,
        user_id=settings.default_user_id,
        amount=request.amount,
        month=request.month
    )
    
    # Return summary
    return BudgetService.get_budget_summary(
        session=session,
        user_id=settings.default_user_id,
        month=budget.month
    )


@router.post("/add", response_model=BudgetSummary)
async def add_to_budget(
    request: BudgetAddRequest,
    session: Session = Depends(get_session)
):
    """Add to (or subtract from) existing budget."""
    budget = BudgetService.add_to_budget(
        session=session,
        user_id=settings.default_user_id,
        amount=request.amount,
        reason=request.reason
    )
    
    # Return summary
    return BudgetService.get_budget_summary(
        session=session,
        user_id=settings.default_user_id,
        month=budget.month
    )


@router.get("/summary", response_model=BudgetSummary)
async def get_budget_summary(
    month: Optional[str] = Query(None, description="Month in YYYY-MM format"),
    session: Session = Depends(get_session)
):
    """Get budget summary with spending breakdown."""
    return BudgetService.get_budget_summary(
        session=session,
        user_id=settings.default_user_id,
        month=month
    )


@router.get("/expenses/list", response_model=ExpenseListResponse)
async def get_expenses(
    month: Optional[str] = Query(None, description="Month in YYYY-MM format"),
    category: Optional[str] = Query(None, description="Filter by category"),
    limit: int = Query(50, ge=1, le=500),
    session: Session = Depends(get_session)
):
    """Get list of expenses with optional filters."""
    # Build query
    query = select(Expense).where(Expense.user_id == settings.default_user_id)
    
    # Filter by month if provided
    if month:
        budget = BudgetService.get_or_create_budget(
            session, settings.default_user_id, month
        )
        query = query.where(Expense.budget_id == budget.id)
    
    # Filter by category if provided
    if category:
        query = query.where(Expense.category == category)
    
    # Order and limit
    query = query.order_by(Expense.created_at.desc()).limit(limit)
    
    # Execute
    expenses = session.exec(query).all()
    
    # Get total count
    from sqlmodel import func
    count_query = select(func.count(Expense.id)).where(
        Expense.user_id == settings.default_user_id
    )
    if month:
        count_query = count_query.where(Expense.budget_id == budget.id)
    if category:
        count_query = count_query.where(Expense.category == category)
    
    total_count = session.exec(count_query).first()
    
    return ExpenseListResponse(
        expenses=[ExpenseResponse.model_validate(e) for e in expenses],
        total_count=total_count or 0,
        month=month
    )