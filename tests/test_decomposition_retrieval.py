import pytest
from server.core.decomposition import decompose_claim, MOCK_SUB_CLAIM_DB
from server.core.retrieval import retrieve_evidence_for_subclaim, MOCK_EVIDENCE_DB

def test_decomposition_and_retrieval():
    # 1. Test Decomposition
    claim_id = "claim_abc123"
    original_text = "The mayor raised taxes by 10% and crime dropped 50%"
    
    sub_claims = decompose_claim(claim_id, original_text)
    assert len(sub_claims) == 2
    assert "taxes" in sub_claims[0]["atomic_text"].lower()
    assert "crime" in sub_claims[1]["atomic_text"].lower()
    
    # Verify DB insertion
    assert sub_claims[0]["id"] in MOCK_SUB_CLAIM_DB
    
    # 2. Test Evidence Retrieval (Parallel mock)
    ev_taxes = retrieve_evidence_for_subclaim(sub_claims[0]["id"], sub_claims[0]["atomic_text"])
    ev_crime = retrieve_evidence_for_subclaim(sub_claims[1]["id"], sub_claims[1]["atomic_text"])
    
    assert len(ev_taxes) == 1
    assert "10% property tax increase" in ev_taxes[0]["excerpt"]
    assert "citybudget.gov" in ev_taxes[0]["source_url"]
    
    assert len(ev_crime) == 1
    assert "marginal 2% drop" in ev_crime[0]["excerpt"]
    
    # Verify DB insertion
    assert ev_taxes[0]["id"] in MOCK_EVIDENCE_DB
    assert ev_taxes[0]["reliability_tier"] == "pending_grading"
