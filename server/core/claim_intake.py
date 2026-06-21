"""
TruthLayer: Claim Intake Node
Classifies incoming statements into routine categories (news, statistic, quote, image-caption).
"""
import logging
from uuid import uuid4
from typing import Dict, Any

logger = logging.getLogger("truthlayer.core.claim_intake")

# MOCK DB for MVP to avoid external dependency overhead in tests
MOCK_CLAIM_DB = {}

def classify_claim_type(text: str) -> str:
    """
    Mocking llama-3.1-8b-instant for routine classification.
    """
    text_lower = text.lower()
    if any(word in text_lower for word in ["percent", "%", "average", "increased by"]):
        return "statistic"
    elif "said" in text_lower or '\"' in text_lower:
        return "quote"
    elif "shows" in text_lower or "photo of" in text_lower:
        return "image-caption"
    return "news"

def intake_claim(original_text: str, submitted_by: str) -> Dict[str, Any]:
    """
    Intake a claim, classify it, and register it in the system.
    """
    claim_id = f"claim_{uuid4().hex[:8]}"
    claim_type = classify_claim_type(original_text)
    
    claim_record = {
        "id": claim_id,
        "original_text": original_text,
        "submitted_by": submitted_by,
        "claim_type": claim_type,
        "status": "pending"
    }
    
    MOCK_CLAIM_DB[claim_id] = claim_record
    logger.info(f"Intake Claim {claim_id}: Classified as '{claim_type}'")
    return claim_record
