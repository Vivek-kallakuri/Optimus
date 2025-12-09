"""
LLM-powered parsing service using OpenAI.
Falls back to heuristic parsing if LLM unavailable.
"""
import json
import logging
from typing import Optional
from openai import OpenAI, OpenAIError
from ..config import settings
from ..schemas import LLMParsedResult
from .fallback_parsing import FallbackParser

logger = logging.getLogger(__name__)


class ParsingService:
    """Service for parsing journal entries into structured data."""
    
    def __init__(self):
        self.client = None
        self.fallback_parser = FallbackParser()
        
        # Initialize OpenAI client if API key is available
        if settings.openai_api_key:
            try:
                self.client = OpenAI(api_key=settings.openai_api_key)
                logger.info("OpenAI client initialized successfully")
            except Exception as e:
                logger.warning(f"Failed to initialize OpenAI client: {e}")
                self.client = None
        else:
            logger.info("No OpenAI API key provided, using fallback parser only")
    
    async def parse_journal_entry(self, text: str) -> LLMParsedResult:
        """
        Parse journal entry text into structured data.
        Attempts LLM parsing first, falls back to heuristics.
        """
        if self.client:
            try:
                return await self._parse_with_llm(text)
            except Exception as e:
                logger.warning(f"LLM parsing failed: {e}, falling back to heuristics")
        
        # Fallback to heuristic parsing
        logger.info("Using fallback heuristic parser")
        return self.fallback_parser.parse(text)
    
    async def _parse_with_llm(self, text: str) -> LLMParsedResult:
        """Parse using OpenAI LLM."""
        prompt = self._build_parsing_prompt(text)
        
        try:
            response = self.client.chat.completions.create(
                model=settings.openai_model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are a financial and personal journal parser. Extract structured data from user entries."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=settings.openai_temperature,
                response_format={"type": "json_object"}
            )
            
            # Parse JSON response
            content = response.choices[0].message.content
            parsed_json = json.loads(content)
            
            # Validate and convert to Pydantic model
            result = LLMParsedResult(**parsed_json)
            logger.info(f"Successfully parsed journal entry with {len(result.events)} events")
            return result
            
        except OpenAIError as e:
            logger.error(f"OpenAI API error: {e}")
            raise
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse LLM JSON response: {e}")
            raise
        except Exception as e:
            logger.error(f"Unexpected error during LLM parsing: {e}")
            raise
    
    def _build_parsing_prompt(self, text: str) -> str:
        """Build the prompt for LLM parsing."""
        return f"""Parse the following journal entry and extract structured information.

Journal Entry:
"{text}"

Extract the following information and return ONLY valid JSON (no markdown, no explanations):

{{
  "events": [
    // Array of events found in the entry. Each event should be one of:
    // 1. Expense: {{"type": "expense", "amount": float, "category": str, "merchant": str, "confidence": float}}
    // 2. Income: {{"type": "income", "amount": float, "source": str, "confidence": float}}
    // 3. Budget Set: {{"type": "budget_set", "amount": float, "period": "month", "confidence": float}}
    // 4. Budget Add: {{"type": "budget_add", "amount": float, "reason": str, "confidence": float}}
    // 5. Habit: {{"type": "habit", "name": str, "action": str, "units": float, "unit_label": str}}
  ],
  "mood": {{
    "primary": "string or null",  // Main mood: happy, sad, stressed, tired, excited, etc.
    "secondary": ["array", "of", "moods"],  // Additional mood descriptors
    "intensity": 0.0-1.0  // How strong is the mood
  }},
  "tags": ["array", "of", "relevant", "tags"],  // e.g., ["finance", "health", "food"]
  "summary": "Brief one-sentence summary of the entry"
}}

Rules:
- For expenses, try to identify: amount (required), category (food, fuel, transport, etc.), merchant name
- For budgets, distinguish between "set" (replace existing) and "add" (add to existing)
- Include confidence scores (0.0-1.0) for financial events
- Mood is optional but helpful for tracking wellbeing
- Tags should be concise and relevant
- If nothing is clearly parseable, return empty events array
- ALWAYS return valid JSON, no other text

Current date context: Use "month" as the period for budget operations unless specified otherwise."""
    
    def is_llm_available(self) -> bool:
        """Check if LLM parsing is available."""
        return self.client is not None


# Global parsing service instance
parsing_service = ParsingService()