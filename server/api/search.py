from fastapi import APIRouter
from typing import Dict, Any, List
from server.core.synthesis import AGENTOS_MEMORY_TRUTH

router = APIRouter()

def mock_vector_similarity(query: str, target: str) -> float:
    """Mocking ChromaDB cosine similarity."""
    query_words = set(query.lower().split())
    target_words = set(target.lower().split())
    overlap = len(query_words.intersection(target_words))
    return overlap / max(len(query_words), len(target_words)) if query_words else 0.0

@router.get("/search")
async def public_search(q: str) -> Dict[str, Any]:
    """
    Search previously-checked claims by keyword/topic.
    """
    results = []
    for claim_id, verdict in AGENTOS_MEMORY_TRUTH.items():
        if q.lower() in verdict["original_claim"].lower():
            results.append({
                "claim_id": verdict["claim_id"],
                "original_claim": verdict["original_claim"],
                "verdict": verdict["overall_confidence"],
                "summary": verdict["overall_summary"],
                "chain_url": f"https://truthlayer.agentos.dev/claims/{claim_id}"
            })
    return {"results": results}

@router.get("/check_duplicate")
async def check_near_duplicate(text: str) -> Dict[str, Any]:
    """
    Used by the browser extension to see if a highlighted claim was already checked.
    Mocks ChromaDB evidence corpus embedding similarity.
    """
    best_match = None
    highest_score = 0.0
    
    for claim_id, verdict in AGENTOS_MEMORY_TRUTH.items():
        score = mock_vector_similarity(text, verdict["original_claim"])
        if score > 0.4 and score > highest_score:
            highest_score = score
            best_match = verdict
            
    if best_match:
        return {
            "duplicate_found": True,
            "similarity_score": highest_score,
            "claim_id": best_match["claim_id"],
            "verdict": best_match["overall_confidence"],
            "chain_url": f"https://truthlayer.agentos.dev/claims/{best_match['claim_id']}"
        }
        
    return {"duplicate_found": False}
