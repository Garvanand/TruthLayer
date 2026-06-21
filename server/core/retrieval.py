"""
TruthLayer: Evidence Retrieval Node
Uses Tavily web search to pull context for an atomic sub-claim.
"""
import logging
from uuid import uuid4
from typing import List, Dict, Any

logger = logging.getLogger("truthlayer.core.retrieval")

# MOCK DB for MVP
MOCK_EVIDENCE_DB = {}

def generate_search_angles(atomic_text: str) -> List[str]:
    """Generates neutral, supportive, and contradicting query angles to avoid bias."""
    return [
        atomic_text, # Neutral
        f"{atomic_text} proof OR evidence OR confirmed", # Supportive
        f"{atomic_text} debunked OR false OR fake OR opposite" # Contradicting
    ]

def retrieve_evidence_for_subclaim(sub_claim_id: str, atomic_text: str) -> List[Dict[str, Any]]:
    """
    Mocking Tavily web search across multiple angles.
    """
    angles = generate_search_angles(atomic_text)
    logger.info(f"Retrieving evidence via Tavily for '{atomic_text}' using angles: {angles}")
    
    evidence_list = []
    
    if "alien" in atomic_text.lower() or "mars" in atomic_text.lower():
        # 1. Explicit "no evidence found" handling
        logger.warning(f"No evidence found for sub-claim {sub_claim_id}. Returning explicit empty result.")
        return []
        
    if "taxes" in atomic_text.lower():
        evidence_list.append({
            "id": f"ev_{uuid4().hex[:8]}",
            "sub_claim_id": sub_claim_id,
            "source_url": "https://citybudget.gov/report_2026",
            "excerpt": "City council approved a 10% property tax increase.",
            "reliability_tier": "pending_grading",
            "submitted_by": "system_tavily",
            "retrieval_timestamp": "2026-06-21T10:00:00Z"
        })
    elif "crime" in atomic_text.lower():
        evidence_list.append({
            "id": f"ev_{uuid4().hex[:8]}",
            "sub_claim_id": sub_claim_id,
            "source_url": "https://localnews.com/crime_stats_2015",
            "excerpt": "Violent crime saw a marginal 2% drop.",
            "reliability_tier": "pending_grading",
            "submitted_by": "system_tavily",
            "retrieval_timestamp": "2026-06-21T10:00:00Z",
            "publication_date": "2015-01-01" # Very stale data for recency test
        })
    else:
        evidence_list.append({
            "id": f"ev_{uuid4().hex[:8]}",
            "sub_claim_id": sub_claim_id,
            "source_url": "https://example.com/generic",
            "excerpt": "Context retrieved for the claim.",
            "reliability_tier": "pending_grading",
            "submitted_by": "system_tavily",
            "retrieval_timestamp": "2026-06-21T10:00:00Z"
        })
        
    for ev in evidence_list:
        MOCK_EVIDENCE_DB[ev["id"]] = ev
        
    return evidence_list
