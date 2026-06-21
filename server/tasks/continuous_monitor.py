"""
TruthLayer: Continuous Monitoring Job
Runs via Celery Beat. Re-samples historical verdicts and re-validates their citation chains
to flag any drift (e.g., a cited source page later removed or altered).
"""
import logging
from typing import Dict, Any, List
from server.core.synthesis import AGENTOS_MEMORY_TRUTH

logger = logging.getLogger("truthlayer.tasks.continuous_monitor")

# MOCK DB for drift flagged items
MOCK_DRIFT_QUEUE = []

def ping_source_url(url: str) -> bool:
    """Mocking a live HTTP HEAD request to check if a URL is still alive."""
    # For testing, we mock that a specific URL returns 404
    if "removed_source" in url:
        return False
    return True

def continuous_monitor_job() -> List[Dict[str, Any]]:
    """
    Periodically re-evaluates historical verdicts.
    """
    logger.info("Starting continuous monitor job for historical citation validation...")
    
    flagged_claims = []
    
    # Iterate over all stored verdicts
    for claim_id, verdict in AGENTOS_MEMORY_TRUTH.items():
        drift_detected = False
        drift_reason = []
        
        # 1. Iterate through evidence chain
        evidence_chain = verdict.get("evidence_chain", [])
        
        for sub_claim_result in evidence_chain:
            # Assuming the structure has a list of evidence items (mocked for simplicity here)
            # In a real run, this would be `sub_claim_result["retrieved_evidence"]`
            evidence_used = sub_claim_result.get("retrieved_evidence", [])
            
            for ev in evidence_used:
                url = ev.get("source_url", "")
                
                # Check for Link Rot
                if not ping_source_url(url):
                    drift_detected = True
                    drift_reason.append(f"Link Rot: {url} is no longer accessible.")
                    
        if drift_detected:
            # Rather than silently reverting the verdict, flag it for human review
            flag_record = {
                "claim_id": claim_id,
                "original_claim": verdict["original_claim"],
                "drift_reasons": drift_reason,
                "status": "pending_human_review"
            }
            MOCK_DRIFT_QUEUE.append(flag_record)
            flagged_claims.append(flag_record)
            logger.warning(f"Drift detected for claim {claim_id}: {drift_reason}")
            
    return flagged_claims
