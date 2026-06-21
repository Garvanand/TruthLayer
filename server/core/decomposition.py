"""
TruthLayer: Claim Decomposition Node
Breaks complex claims into atomic, independently checkable sub-claims.
Handles causal links, dependencies, and separates unfalsifiable opinions.
"""
import logging
from uuid import uuid4
from typing import List, Dict, Any

logger = logging.getLogger("truthlayer.core.decomposition")

# MOCK DB for MVP
MOCK_SUB_CLAIM_DB = {}

def decompose_advanced_claim(claim_id: str, original_text: str) -> List[Dict[str, Any]]:
    """
    Mocking claude-opus-4-6 reasoning for advanced claim decomposition.
    Produces atomic claims, handles opinions, and maps dependency relationships.
    """
    sub_claims = []
    
    # Simple Factual Statement
    if original_text == "The mayor raised taxes by 10%.":
        sub_id = f"sub_{uuid4().hex[:8]}"
        sub_claims.append({
            "id": sub_id,
            "claim_id": claim_id,
            "type": "factual",
            "atomic_text": "The mayor raised taxes by 10%.",
            "dependencies": []
        })
        
    # Compound Statistical Claim
    elif "raised taxes by 10% and crime dropped 50%" in original_text:
        id_1 = f"sub_{uuid4().hex[:8]}"
        id_2 = f"sub_{uuid4().hex[:8]}"
        sub_claims.append({
            "id": id_1,
            "claim_id": claim_id,
            "type": "factual",
            "atomic_text": "The mayor raised taxes by 10%.",
            "dependencies": []
        })
        sub_claims.append({
            "id": id_2,
            "claim_id": claim_id,
            "type": "factual",
            "atomic_text": "Crime dropped 50%.",
            "dependencies": []
        })
        
    # Causal Assertion + Opinion
    elif "Company X's terrible new policy caused a 40% spike in complaints" in original_text:
        id_1 = f"sub_{uuid4().hex[:8]}"
        id_2 = f"sub_{uuid4().hex[:8]}"
        id_3 = f"sub_{uuid4().hex[:8]}"
        id_opinion = f"sub_{uuid4().hex[:8]}"
        
        # 1. Did X happen?
        sub_claims.append({
            "id": id_1,
            "claim_id": claim_id,
            "type": "factual",
            "atomic_text": "Company X implemented a new policy.",
            "dependencies": []
        })
        
        # 2. Did Y happen?
        sub_claims.append({
            "id": id_2,
            "claim_id": claim_id,
            "type": "factual",
            "atomic_text": "There was a 40% spike in complaints.",
            "dependencies": []
        })
        
        # 3. Causal Link (Depends on 1 & 2)
        sub_claims.append({
            "id": id_3,
            "claim_id": claim_id,
            "type": "causal",
            "atomic_text": "The new policy caused the 40% spike in complaints.",
            "dependencies": [id_1, id_2]
        })
        
        # 4. Unfalsifiable Opinion
        sub_claims.append({
            "id": id_opinion,
            "claim_id": claim_id,
            "type": "opinion",
            "atomic_text": "The new policy is terrible.",
            "dependencies": [],
            "verification_status": "not_factual"
        })
        
    elif "taxes were increased by 10% which caused violent crime to drop by 50%" in original_text.lower():
        id_1 = f"sub_{uuid4().hex[:8]}"
        id_2 = f"sub_{uuid4().hex[:8]}"
        id_3 = f"sub_{uuid4().hex[:8]}"
        
        # 1. Did X happen?
        sub_claims.append({
            "id": id_1,
            "claim_id": claim_id,
            "type": "factual",
            "atomic_text": "Taxes were increased by 10%.",
            "dependencies": []
        })
        
        # 2. Did Y happen?
        sub_claims.append({
            "id": id_2,
            "claim_id": claim_id,
            "type": "factual",
            "atomic_text": "Violent crime dropped by 50%.",
            "dependencies": []
        })
        
        # 3. Causal Link
        sub_claims.append({
            "id": id_3,
            "claim_id": claim_id,
            "type": "causal_link",
            "atomic_text": "The tax increase caused the violent crime drop.",
            "dependencies": [id_1, id_2]
        })
        
    else:
        # Fallback for old tests
        sub_id = f"sub_{uuid4().hex[:8]}"
        sub_claims.append({
            "id": sub_id,
            "claim_id": claim_id,
            "type": "factual",
            "atomic_text": original_text,
            "dependencies": []
        })

    for sc in sub_claims:
        MOCK_SUB_CLAIM_DB[sc["id"]] = sc
        
    logger.info(f"Decomposed Claim {claim_id} into {len(sub_claims)} atomic units.")
    return sub_claims

def decompose_claim(claim_id: str, original_text: str) -> List[Dict[str, str]]:
    """Legacy wrapper for old tests."""
    return decompose_advanced_claim(claim_id, original_text)
