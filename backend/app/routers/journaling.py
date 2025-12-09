"""
Journal entry API endpoints.
"""
from fastapi import APIRouter, Depends, Query
from sqlmodel import Session, select
from typing import List
from ..database import get_session
from ..config import settings
from ..schemas import JournalEntryCreate, JournalEntryResponse
from ..services.journaling import JournalingService
from ..models import JournalEntry

router = APIRouter(prefix="/api", tags=["journal"])


@router.post("/expenses/add-via-journal", response_model=JournalEntryResponse)
async def add_expense_via_journal(
    entry: JournalEntryCreate,
    session: Session = Depends(get_session)
):
    """
    Add expense via natural language journal entry.
    Parses the text, extracts structured data, and executes side effects.
    Examples: "I spent $12 at Whataburger", "Set budget to $2500"
    """
    result = await JournalingService.create_entry(
        session=session,
        user_id=settings.default_user_id,
        entry_create=entry
    )
    
    return JournalEntryResponse(**result)


@router.get("/journal/history", response_model=List[JournalEntryResponse])
async def get_journal_history(
    limit: int = Query(50, ge=1, le=200),
    session: Session = Depends(get_session)
):
    """Get journal entry history."""
    entries = JournalingService.get_recent_entries(
        session=session,
        user_id=settings.default_user_id,
        limit=limit
    )
    
    # Convert to response format
    result = []
    for entry in entries:
        result.append(JournalEntryResponse(
            id=entry.id,
            raw_text=entry.raw_text,
            created_at=entry.created_at,
            llm_summary=entry.llm_summary,
            interpretation=entry.llm_summary or "Journal entry",
            budget_snapshot=None
        ))
    
    return result


@router.get("/journal/history/{entry_id}", response_model=JournalEntryResponse)
async def get_journal_entry_by_id(
    entry_id: int,
    session: Session = Depends(get_session)
):
    """Get a specific journal entry by ID."""
    entry = session.get(JournalEntry, entry_id)
    
    if not entry or entry.user_id != settings.default_user_id:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Journal entry not found")
    
    return JournalEntryResponse(
        id=entry.id,
        raw_text=entry.raw_text,
        created_at=entry.created_at,
        llm_summary=entry.llm_summary,
        interpretation=entry.llm_summary or "Journal entry",
        budget_snapshot=None
    )