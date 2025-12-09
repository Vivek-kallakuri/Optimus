"""
Budget management service.
Handles budget creation, updates, and calculations.
"""
import logging
from datetime import datetime
from typing import Optional, Dict, Any
from sqlmodel import Session, select, func, and_
from ..models import Budget, BudgetAdjustment, Expense
from ..config import settings

logger = logging.getLogger(__name__)


class BudgetService:
    """Service for managing budgets and calculating summaries."""
    
    @staticmethod
    def get_current_month() -> str:
        """Get current month in YYYY-MM format."""
        return datetime.now().strftime("%Y-%m")
    
    @staticmethod
    def get_or_create_budget(
        session: Session,
        user_id: int,
        month: Optional[str] = None
    ) -> Budget:
        """Get existing budget or create new one for the month."""
        if not month:
            month = BudgetService.get_current_month()
        
        # Try to get existing budget
        statement = select(Budget).where(
            Budget.user_id == user_id,
            Budget.month == month
        )
        budget = session.exec(statement).first()
        
        if budget:
            return budget
        
        # Create new budget with zero amount
        budget = Budget(
            user_id=user_id,
            month=month,
            total_amount=0.0
        )
        session.add(budget)
        session.commit()
        session.refresh(budget)
        
        logger.info(f"Created new budget for user {user_id}, month {month}")
        return budget
    
    @staticmethod
    def set_budget(
        session: Session,
        user_id: int,
        amount: float,
        month: Optional[str] = None
    ) -> Budget:
        """Set or replace budget for a month."""
        if not month:
            month = BudgetService.get_current_month()
        
        # Get or create budget
        budget = BudgetService.get_or_create_budget(session, user_id, month)
        
        # Update amount
        old_amount = budget.total_amount
        budget.total_amount = amount
        session.add(budget)
        
        # Record adjustment
        if old_amount != amount:
            adjustment = BudgetAdjustment(
                budget_id=budget.id,
                delta_amount=amount - old_amount,
                reason=f"Budget set to ${amount:.2f}"
            )
            session.add(adjustment)
        
        session.commit()
        session.refresh(budget)
        
        logger.info(f"Set budget for {month} to ${amount:.2f}")
        return budget
    
    @staticmethod
    def add_to_budget(
        session: Session,
        user_id: int,
        amount: float,
        reason: Optional[str] = None,
        month: Optional[str] = None
    ) -> Budget:
        """Add (or subtract) from existing budget."""
        if not month:
            month = BudgetService.get_current_month()
        
        # Get or create budget
        budget = BudgetService.get_or_create_budget(session, user_id, month)
        
        # Update amount
        budget.total_amount += amount
        session.add(budget)
        
        # Record adjustment
        adjustment = BudgetAdjustment(
            budget_id=budget.id,
            delta_amount=amount,
            reason=reason or f"Manual adjustment: ${amount:+.2f}"
        )
        session.add(adjustment)
        
        session.commit()
        session.refresh(budget)
        
        logger.info(f"Added ${amount:.2f} to budget for {month}")
        return budget
    
    @staticmethod
    def get_budget_summary(
        session: Session,
        user_id: int,
        month: Optional[str] = None
    ) -> Dict[str, Any]:
        """Get comprehensive budget summary with spending breakdown."""
        if not month:
            month = BudgetService.get_current_month()
        
        # Get budget
        budget = BudgetService.get_or_create_budget(session, user_id, month)
        
        # Calculate total spent
        statement = select(func.sum(Expense.amount)).where(
            Expense.user_id == user_id,
            Expense.budget_id == budget.id
        )
        total_spent = session.exec(statement).first() or 0.0
        
        # Count expenses
        count_statement = select(func.count(Expense.id)).where(
            Expense.user_id == user_id,
            Expense.budget_id == budget.id
        )
        expense_count = session.exec(count_statement).first() or 0
        
        # Get spending by category
        category_statement = select(
            Expense.category,
            func.sum(Expense.amount).label("total"),
            func.count(Expense.id).label("count")
        ).where(
            Expense.user_id == user_id,
            Expense.budget_id == budget.id
        ).group_by(Expense.category).order_by(func.sum(Expense.amount).desc())
        
        category_results = session.exec(category_statement).all()
        
        top_categories = [
            {
                "category": row[0] or "uncategorized",
                "amount": float(row[1]),
                "count": row[2]
            }
            for row in category_results
        ]
        
        return {
            "month": month,
            "total_budget": budget.total_amount,
            "total_spent": float(total_spent),
            "remaining": budget.total_amount - float(total_spent),
            "expense_count": expense_count,
            "top_categories": top_categories
        }
    
    @staticmethod
    def create_expense(
        session: Session,
        user_id: int,
        amount: float,
        category: Optional[str] = None,
        merchant: Optional[str] = None,
        journal_entry_id: Optional[int] = None,
        month: Optional[str] = None
    ) -> Expense:
        """Create a new expense and link to budget."""
        if not month:
            month = BudgetService.get_current_month()
        
        # Get budget for this month
        budget = BudgetService.get_or_create_budget(session, user_id, month)
        
        # Create expense
        expense = Expense(
            user_id=user_id,
            budget_id=budget.id,
            amount=amount,
            category=category,
            merchant=merchant,
            source_journal_entry_id=journal_entry_id
        )
        session.add(expense)
        session.commit()
        session.refresh(expense)
        
        logger.info(f"Created expense: ${amount:.2f} in {category or 'uncategorized'}")
        return expense