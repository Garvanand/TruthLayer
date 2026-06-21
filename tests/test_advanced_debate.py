import pytest
from server.core.adversarial_engine import execute_adversarial_round, AntiFabricationError, generate_persona_response
from unittest import mock

def test_three_round_debate_transcript():
    graded_evidence = [
        {"id": "ev_1", "source_url": "https://citybudget.gov", "reliability_tier": "primary_source"}
    ]
    
    res = execute_adversarial_round("sub_123", "taxes were raised 10%", graded_evidence)
    
    # Verify transcript contains 3 rounds
    assert "transcript" in res
    assert len(res["transcript"]) == 3
    
    # Verify Round 1
    assert "Initial Verifier" in res["transcript"][0]["verifier_argument"]
    assert "Initial Skeptic" in res["transcript"][0]["skeptic_argument"]
    
    # Verify Round 2 (Response)
    assert "Verifier Round 2" in res["transcript"][1]["verifier_argument"]
    
    # Verify Round 3 (Final Position)
    assert "Final Skeptic Position" in res["transcript"][2]["skeptic_argument"]
    
    # Ensure citations are present and valid
    assert "[ev_1]" in res["transcript"][2]["verifier_argument"]

@mock.patch("server.core.adversarial_engine.generate_persona_response")
def test_debate_fabrication_gate(mock_gen):
    graded_evidence = [
        {"id": "ev_1", "source_url": "https://citybudget.gov", "reliability_tier": "primary_source"}
    ]
    
    # Force the LLM mock to hallucinate an invalid citation
    mock_gen.return_value = "This is a hallucinated argument citing [ev_fake999]."
    
    # The Anti-Fabrication gate should trigger inside the round loop
    with pytest.raises(AntiFabricationError) as exc_info:
        execute_adversarial_round("sub_123", "taxes were raised 10%", graded_evidence)
        
    assert "fabricated a citation" in str(exc_info.value)
