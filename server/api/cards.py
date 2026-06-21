from fastapi import APIRouter, HTTPException
from typing import Dict, Any
from server.core.synthesis import AGENTOS_MEMORY_TRUTH

router = APIRouter()

@router.get("/cards/{claim_id}")
async def get_shareable_card(claim_id: str) -> Dict[str, Any]:
    """
    Generates a compact, embeddable summary suitable for sharing.
    Never just the label, always links to the full reasoning.
    """
    if claim_id not in AGENTOS_MEMORY_TRUTH:
        raise HTTPException(status_code=404, detail="Claim not found")
        
    verdict = AGENTOS_MEMORY_TRUTH[claim_id]
    
    # Extract top citation from evidence chain
    top_citation = None
    if "evidence_chain" in verdict and len(verdict["evidence_chain"]) > 0:
        # Just grabbing the first available sub-claim's top logic for mock
        top_citation = "Primary Document referenced in debate"
        
    return {
        "card_format": "v1",
        "original_claim": verdict["original_claim"],
        "verdict_tier": verdict["overall_confidence"],
        "top_citation": top_citation or "No evidence cited",
        "full_reasoning_link": f"https://truthlayer.agentos.dev/claims/{claim_id}"
    }
