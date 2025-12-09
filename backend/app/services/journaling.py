"""
Journaling service.
Handles journal entry creation, parsing, and side effects.
"""
import json
import logging
from typing import Dict, Any, List
from sqlmodel import Session
from ..models import JournalEntry, Income
from ..schemas import JournalEntryCreate, LLMParsedResult, ParsedEvent
from .parsing import parsing_service
from .budgeting import BudgetService

logger = logging.getLogger(__name__)


class JournalingService:
    """Service for managing journal entries and coordinating side effects."""
    
    @staticmethod
    async def create_entry(
        session: Session,
        user_id: int,
        entry_create: JournalEntryCreate
    ) -> Dict[str, Any]:
        """
        Create journal entry, parse it, and execute side effects.
        Returns entry data plus human-readable interpretation.
        """
        text = entry_create.text.strip()
        
        # Parse the entry
        logger.info(f"Parsing journal entry: {text[:100]}...")
        parsed_result = await parsing_service.parse_journal_entry(text)
        
        # Create journal entry
        journal_entry = JournalEntry(
            user_id=user_id,
            raw_text=text,
            llm_summary=parsed_result.summary,
            llm_tags=json.dumps(parsed_result.tags) if parsed_result.tags else None,
            structured_payload=parsed_result.model_dump_json()
        )
        session.add(journal_entry)
        session.commit()
        session.refresh(journal_entry)
        
        logger.info(f"Created journal entry {journal_entry.id}")
        
        # Execute side effects based on parsed events
        interpretation_parts = []
        
        for event in parsed_result.events:
            result = await JournalingService._handle_event(
                session, user_id, event, journal_entry.id
            )
            if result:
                interpretation_parts.append(result)
        
        # Get current budget snapshot
        budget_snapshot = BudgetService.get_budget_summary(session, user_id)
        
        # Build human-readable interpretation
        if interpretation_parts:
            interpretation = " | ".join(interpretation_parts)
        else:
            interpretation = "Journal entry recorded."
        
        if parsed_result.mood and parsed_result.mood.primary:
            interpretation += f" (Mood: {parsed_result.mood.primary})"
        
        return {
            "id": journal_entry.id,
            "raw_text": text,
            "created_at": journal_entry.created_at,
            "llm_summary": journal_entry.llm_summary,
            "interpretation": interpretation,
            "budget_snapshot": budget_snapshot
        }
    
    @staticmethod
    async def _handle_event(
        session: Session,
        user_id: int,
        event: ParsedEvent,
        journal_entry_id: int
    ) -> str:
        """
        Handle a single parsed event and return human-readable result.
        """
        try:
            if event.type == "expense":
                return JournalingService._handle_expense(
                    session, user_id, event, journal_entry_id
                )
            
            elif event.type == "income":
                return JournalingService._handle_income(
                    session, user_id, event, journal_entry_id
                )
            
            elif event.type == "budget_set":
                return JournalingService._handle_budget_set(
                    session, user_id, event
                )
            
            elif event.type == "budget_add":
                return JournalingService._handle_budget_add(
                    session, user_id, event
                )
            
            elif event.type == "habit":
                return JournalingService._handle_habit(event)
            
            else:
                logger.warning(f"Unknown event type: {event.type}")
                return None
                
        except Exception as e:
            logger.error(f"Error handling event {event.type}: {e}")
            return None
    
    @staticmethod
    def _handle_expense(
        session: Session,
        user_id: int,
        event: ParsedEvent,
        journal_entry_id: int
    ) -> str:
        """Handle expense event."""
        expense = BudgetService.create_expense(
            session=session,
            user_id=user_id,
            amount=event.amount,
            category=event.category,
            merchant=event.merchant,
            journal_entry_id=journal_entry_id
        )
        
        result = f"Logged ${event.amount:.2f} expense"
        if event.category:
            result += f" ({event.category})"
        if event.merchant:
            result += f" at {event.merchant}"
        
        return result
    
    @staticmethod
    def _handle_income(
        session: Session,
        user_id: int,
        event: ParsedEvent,
        journal_entry_id: int
    ) -> str:
        """Handle income event."""
        income = Income(
            user_id=user_id,
            amount=event.amount,
            source=event.source or "income",
            source_journal_entry_id=journal_entry_id
        )
        session.add(income)
        session.commit()
        
        result = f"Logged ${event.amount:.2f} income"
        if event.source:
            result += f" from {event.source}"
        
        return result
    
    @staticmethod
    def _handle_budget_set(
        session: Session,
        user_id: int,
        event: ParsedEvent
    ) -> str:
        """Handle budget set event."""
        budget = BudgetService.set_budget(
            session=session,
            user_id=user_id,
            amount=event.amount
        )
        
        return f"Set budget to ${event.amount:.2f} for {budget.month}"
    
    @staticmethod
    def _handle_budget_add(
        session: Session,
        user_id: int,
        event: ParsedEvent
    ) -> str:
        """Handle budget add event."""
        budget = BudgetService.add_to_budget(
            session=session,
            user_id=user_id,
            amount=event.amount,
            reason=event.reason
        )
        
        return f"Added ${event.amount:.2f} to budget (total now: ${budget.total_amount:.2f})"
    
    @staticmethod
    def _handle_habit(event: ParsedEvent) -> str:
        """Handle habit event (logged but not persisted to separate table yet)."""
        result = f"Logged habit: {event.name}"
        if event.units:
            result += f" ({event.units} {event.unit_label or 'times'})"
        
        return result
    
    @staticmethod
    def get_recent_entries(
        session: Session,
        user_id: int,
        limit: int = 50
    ) -> List[JournalEntry]:
        """Get recent journal entries for a user."""
        from sqlmodel import select
        
        statement = select(JournalEntry).where(
            JournalEntry.user_id == user_id
        ).order_by(JournalEntry.created_at.desc()).limit(limit)
        
        return session.exec(statement).all()