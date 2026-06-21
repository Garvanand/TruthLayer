"""
TruthLayer: Crowd Verification Network
Reuses SilkMap (Day 10) patterns for reputation, trust weighting, and k-anonymity.
"""
import logging
import random
from uuid import uuid4
from typing import Dict, Any, List

logger = logging.getLogger("truthlayer.core.crowd")

# MOCK DBs
MOCK_TRUST_SCORES = {}
MOCK_CROWD_SUBMISSIONS = []

TRUST_AUTO_APPROVE_THRESHOLD = 5.0
K_ANONYMITY_FLOOR = 5

def get_trust_score(contributor_id: str) -> float:
    if contributor_id not in MOCK_TRUST_SCORES:
        # Cold start fairness
        MOCK_TRUST_SCORES[contributor_id] = 1.0
    return MOCK_TRUST_SCORES[contributor_id]

def update_trust_score(contributor_id: str, verified_success: bool):
    """
    Adjusts trust based on track record.
    """
    current = get_trust_score(contributor_id)
    if verified_success:
        new_score = current + 0.5
    else:
        # Penalize, but never drop below 0.1 so they aren't fully excluded
        new_score = max(0.1, current - 1.0)
    
    MOCK_TRUST_SCORES[contributor_id] = new_score
    logger.info(f"Updated Trust Score for {contributor_id} to {new_score}")

def submit_crowd_evidence(claim_id: str, contributor_id: str, source_url: str, excerpt: str) -> Dict[str, Any]:
    """
    Process a new evidence submission. Rejects unsourced assertions.
    Routes to moderation queue based on trust score.
    """
    if not source_url or not source_url.startswith("http"):
        raise ValueError("Evidence must include a valid source URL.")
        
    trust_score = get_trust_score(contributor_id)
    
    # Moderation Queue Logic
    if trust_score >= TRUST_AUTO_APPROVE_THRESHOLD:
        status = "auto_approved"
    else:
        status = "pending_moderation"
        
    submission = {
        "id": f"crowd_{uuid4().hex[:8]}",
        "claim_id": claim_id,
        "contributor_id": contributor_id,
        "source_url": source_url,
        "excerpt": excerpt,
        "status": status,
        "weight": trust_score
    }
    
    MOCK_CROWD_SUBMISSIONS.append(submission)
    logger.info(f"Crowd Evidence submitted by {contributor_id}. Status: {status}")
    return submission

def get_aggregated_crowd_signal(claim_id: str) -> Dict[str, Any]:
    """
    Applies k-anonymity and differential privacy noise to aggregate crowd counts.
    Reused from SilkMap Day 10.
    """
    relevant_subs = [s for s in MOCK_CROWD_SUBMISSIONS if s["claim_id"] == claim_id and s["status"] == "auto_approved"]
    
    actual_count = len(relevant_subs)
    
    if actual_count < K_ANONYMITY_FLOOR:
        return {
            "display_count": f"< {K_ANONYMITY_FLOOR}",
            "note": "Insufficient crowd volume for differential privacy display."
        }
    
    # Differential Privacy Noise (Laplace-style simple integer noise)
    noise = random.choice([-1, 0, 1])
    noisy_count = max(K_ANONYMITY_FLOOR, actual_count + noise)
    
    return {
        "display_count": f"Approximately {noisy_count}",
        "note": "k-anonymity and DP noise applied."
    }
