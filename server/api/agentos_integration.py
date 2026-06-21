from fastapi import APIRouter, HTTPException, Depends, Header
from typing import Dict, Any, Optional
from server.core.synthesis import AGENTOS_MEMORY_TRUTH
import os

router = APIRouter()

# Mocking the env var for testing
EXPECTED_TOKEN = os.getenv("AGENTOS_SERVICE_TOKEN", "your_secure_inter_agent_token_here")

def verify_agentos_token(x_agentos_service_token: Optional[str] = Header(None)):
    """Validates cross-agent requests within AgentOS."""
    if not x_agentos_service_token or x_agentos_service_token != EXPECTED_TOKEN:
        raise HTTPException(status_code=401, detail="Invalid X-AgentOS-Service-Token")
    return True

@router.get("/query/{claim_id}")
async def query_truth_verdict(claim_id: str, authorized: bool = Depends(verify_agentos_token)) -> Dict[str, Any]:
    """
    Called by other AgentOS agents (e.g. NarrateNow, ThreadSmith) to verify a claim before
    surfacing it to an end user.
    """
    if claim_id not in AGENTOS_MEMORY_TRUTH:
        raise HTTPException(status_code=404, detail="Claim not found in TruthLayer memory")
        
    verdict = AGENTOS_MEMORY_TRUTH[claim_id]
    
    # Contract: MUST return confidence tier + link to full evidence chain
    return {
        "claim_id": claim_id,
        "original_claim": verdict["original_claim"],
        "confidence_tier": verdict["overall_confidence"],
        "chain_url": f"https://truthlayer.agentos.dev/claims/{claim_id}",
        "enforcement_note": "Calling agent MUST surface the chain_url alongside the confidence_tier."
    }
