import pytest
from server.core.decomposition import decompose_advanced_claim

def test_decomposition_simple_factual():
    claim_text = "The mayor raised taxes by 10%."
    subs = decompose_advanced_claim("c1", claim_text)
    
    assert len(subs) == 1
    assert subs[0]["type"] == "factual"
    assert "10%" in subs[0]["atomic_text"]
    assert len(subs[0]["dependencies"]) == 0

def test_decomposition_compound_statistical():
    claim_text = "The mayor raised taxes by 10% and crime dropped 50%"
    subs = decompose_advanced_claim("c2", claim_text)
    
    assert len(subs) == 2
    assert subs[0]["type"] == "factual"
    assert subs[1]["type"] == "factual"
    assert "crime dropped" in subs[1]["atomic_text"].lower()

def test_decomposition_causal_and_opinion():
    claim_text = "Company X's terrible new policy caused a 40% spike in complaints"
    subs = decompose_advanced_claim("c3", claim_text)
    
    assert len(subs) == 4
    
    # Verify the causal link dependencies
    causal_claim = next(s for s in subs if s["type"] == "causal")
    assert len(causal_claim["dependencies"]) == 2
    
    # Verify the opinion drop
    opinion_claim = next(s for s in subs if s["type"] == "opinion")
    assert opinion_claim["verification_status"] == "not_factual"
