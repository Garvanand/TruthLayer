import pytest
from server.core.synthesis import validate_anti_fabrication, judge_debate, aggregate_parent_claim, AGENTOS_MEMORY_TRUTH

def test_anti_fabrication_validator():
    retrieved_evidence = [
        {"id": "ev_123", "source_url": "https://valid.com"}
    ]
    
    valid_arg = "The claim is true because [ev_123] says so."
    assert validate_anti_fabrication(valid_arg, retrieved_evidence) is True
    
    fabricated_arg = "The claim is false because [ev_999] contradicts it."
    assert validate_anti_fabrication(fabricated_arg, retrieved_evidence) is False

def test_judge_debate_logic():
    retrieved_evidence = [{"id": "ev_1", "reliability_tier": "primary_source"}]
    transcript = [{
        "verifier_argument": "Initial Verifier: The claim states 50%, but evidence [ev_1] shows...",
        "skeptic_argument": "Skeptic [ev_1]"
    }]
    
    # The verifier concedes weakness -> Judge scores as well-contradicted
    judge_res = judge_debate("sub_1", transcript, retrieved_evidence)
    assert judge_res["confidence_grade"] == "well-contradicted"
    assert "conceded" in judge_res["judge_reasoning"].lower()

def test_aggregation_nuance():
    sub_results = [
        {"sub_claim_text": "Company X launched policy", "judge_result": {"confidence_grade": "well-supported"}},
        {"sub_claim_text": "Complaints spiked", "judge_result": {"confidence_grade": "likely-true"}},
        {"sub_claim_text": "Policy caused spike", "judge_result": {"confidence_grade": "well-contradicted"}}
    ]
    
    # A true premise with a false causal link MUST NOT average to "mixed-evidence".
    # The false causal link poisons the parent claim.
    parent_verdict = aggregate_parent_claim("claim_compound", "Company X policy caused spike", sub_results)
    
    assert parent_verdict["overall_confidence"] == "mostly-contradicted"
    assert "causal link is contradicted" in parent_verdict["overall_summary"]
    
    # Verify the transparent evidence chain is attached
    assert "evidence_chain" in parent_verdict
    assert len(parent_verdict["evidence_chain"]) == 3
