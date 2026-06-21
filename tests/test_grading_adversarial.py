import pytest
from server.core.source_grading import grade_evidence_sources
from server.core.adversarial_engine import execute_adversarial_round

def test_source_grading():
    evidence_list = [
        {"id": "ev_1", "source_url": "https://citybudget.gov/report", "reliability_tier": "pending_grading"},
        {"id": "ev_2", "source_url": "https://randomblog.xyz/post", "reliability_tier": "pending_grading"}
    ]
    
    graded = grade_evidence_sources(evidence_list)
    assert graded[0]["reliability_tier"] == "primary_source"
    assert graded[1]["reliability_tier"] == "anonymous_social"

def test_adversarial_engine():
    graded_evidence = [
        {"id": "ev_1", "source_url": "https://citybudget.gov", "reliability_tier": "primary"}
    ]
    
    res = execute_adversarial_round("sub_123", "taxes were raised 10%", graded_evidence)
    
    # Ensure both sides of the debate are represented
    assert "The claim is supported" in res["verifier_argument"]
    assert "proposed increase, not enacted" in res["skeptic_argument"]
    
    # Crucially, ensure the evidence ID is cited in the arguments
    assert "[ev_1]" in res["verifier_argument"]
    assert "[ev_1]" in res["skeptic_argument"]
