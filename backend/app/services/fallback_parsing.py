"""
Fallback parsing using regex and heuristics.
Used when LLM is unavailable or fails.
"""
import re
from typing import List, Dict, Any, Optional
from ..schemas import ParsedEvent, LLMParsedResult, MoodInfo


class FallbackParser:
    """Rule-based parser for common journal entry patterns."""
    
    # Regex patterns for common expressions
    EXPENSE_PATTERNS = [
        r"(?:spent|paid|cost|bought)\s*\$?(\d+(?:\.\d{2})?)",
        r"\$(\d+(?:\.\d{2})?)\s*(?:at|for|on)",
        r"(\d+(?:\.\d{2})?)\s*dollars?",
    ]
    
    BUDGET_SET_PATTERNS = [
        r"(?:set|make)\s+(?:my\s+)?budget\s+(?:to\s+)?\$?(\d+(?:\.\d{2})?)",
        r"budget\s+(?:is|of)\s+\$?(\d+(?:\.\d{2})?)",
    ]
    
    BUDGET_ADD_PATTERNS = [
        r"add\s+\$?(\d+(?:\.\d{2})?)\s+to\s+(?:my\s+)?budget",
        r"increase\s+budget\s+by\s+\$?(\d+(?:\.\d{2})?)",
    ]
    
    CATEGORY_KEYWORDS = {
        "food": ["food", "restaurant", "meal", "lunch", "dinner", "breakfast", 
                 "whataburger", "mcdonalds", "taco", "pizza"],
        "fuel": ["gas", "fuel", "gasoline", "station"],
        "transport": ["uber", "lyft", "taxi", "transit", "bus", "train"],
        "entertainment": ["movie", "concert", "game", "netflix", "spotify"],
        "groceries": ["grocery", "groceries", "supermarket", "walmart", "target"],
        "health": ["doctor", "pharmacy", "medicine", "gym", "fitness"],
        "utilities": ["electric", "water", "internet", "phone", "bill"],
    }
    
    MERCHANT_PATTERNS = [
        r"at\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)",
        r"from\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)",
    ]
    
    def parse(self, text: str) -> LLMParsedResult:
        """Parse text using heuristic rules."""
        text_lower = text.lower()
        events = []
        
        # Try to parse budget set
        budget_set = self._parse_budget_set(text_lower)
        if budget_set:
            events.append(budget_set)
        
        # Try to parse budget add
        budget_add = self._parse_budget_add(text_lower)
        if budget_add:
            events.append(budget_add)
        
        # Try to parse expense
        expense = self._parse_expense(text, text_lower)
        if expense:
            events.append(expense)
        
        # Extract basic mood
        mood = self._extract_mood(text_lower)
        
        # Generate summary
        summary = self._generate_summary(events)
        
        return LLMParsedResult(
            events=events,
            mood=mood,
            tags=self._extract_tags(text_lower),
            summary=summary
        )
    
    def _parse_budget_set(self, text: str) -> Optional[ParsedEvent]:
        """Try to parse budget set command."""
        for pattern in self.BUDGET_SET_PATTERNS:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return ParsedEvent(
                    type="budget_set",
                    amount=float(match.group(1)),
                    period="month",
                    confidence=0.7
                )
        return None
    
    def _parse_budget_add(self, text: str) -> Optional[ParsedEvent]:
        """Try to parse budget add command."""
        for pattern in self.BUDGET_ADD_PATTERNS:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return ParsedEvent(
                    type="budget_add",
                    amount=float(match.group(1)),
                    reason="manual adjustment",
                    confidence=0.7
                )
        return None
    
    def _parse_expense(self, text: str, text_lower: str) -> Optional[ParsedEvent]:
        """Try to parse expense from text."""
        amount = None
        
        # Try to extract amount
        for pattern in self.EXPENSE_PATTERNS:
            match = re.search(pattern, text_lower)
            if match:
                amount = float(match.group(1))
                break
        
        if not amount:
            return None
        
        # Try to extract merchant
        merchant = None
        for pattern in self.MERCHANT_PATTERNS:
            match = re.search(pattern, text)
            if match:
                merchant = match.group(1)
                break
        
        # Try to infer category
        category = self._infer_category(text_lower, merchant)
        
        return ParsedEvent(
            type="expense",
            amount=amount,
            category=category,
            merchant=merchant,
            confidence=0.6
        )
    
    def _infer_category(self, text: str, merchant: Optional[str] = None) -> Optional[str]:
        """Infer category from keywords."""
        text_to_check = text
        if merchant:
            text_to_check += " " + merchant.lower()
        
        for category, keywords in self.CATEGORY_KEYWORDS.items():
            for keyword in keywords:
                if keyword in text_to_check:
                    return category
        
        return "other"
    
    def _extract_mood(self, text: str) -> Optional[MoodInfo]:
        """Extract basic mood indicators."""
        positive_words = ["happy", "great", "good", "excited", "hopeful", "grateful"]
        negative_words = ["stressed", "tired", "sad", "anxious", "worried", "frustrated"]
        
        found_positive = [w for w in positive_words if w in text]
        found_negative = [w for w in negative_words if w in text]
        
        if found_positive or found_negative:
            primary = None
            if found_negative:
                primary = found_negative[0]
            elif found_positive:
                primary = found_positive[0]
            
            return MoodInfo(
                primary=primary,
                secondary=found_positive + found_negative,
                intensity=0.5
            )
        
        return None
    
    def _extract_tags(self, text: str) -> List[str]:
        """Extract basic tags."""
        tags = []
        
        if any(word in text for word in ["spent", "paid", "bought", "cost"]):
            tags.append("finance")
        
        if any(word in text for word in ["gym", "workout", "exercise", "run"]):
            tags.append("health")
        
        if any(word in text for word in ["food", "meal", "ate", "restaurant"]):
            tags.append("food")
        
        return tags
    
    def _generate_summary(self, events: List[ParsedEvent]) -> str:
        """Generate a simple summary of parsed events."""
        if not events:
            return "No specific actions detected."
        
        summaries = []
        for event in events:
            if event.type == "expense":
                summaries.append(f"Logged expense of ${event.amount:.2f}")
            elif event.type == "budget_set":
                summaries.append(f"Set budget to ${event.amount:.2f}")
            elif event.type == "budget_add":
                summaries.append(f"Added ${event.amount:.2f} to budget")
        
        return "; ".join(summaries) if summaries else "Journal entry recorded."