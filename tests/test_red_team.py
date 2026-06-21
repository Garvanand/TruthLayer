import pytest
from server.core.synthesis import validate_anti_fabrication, judge_debate
from server.core.crowd_network import submit_crowd_evidence, get_aggregated_crowd_signal, MOCK_TRUST_SCORES, MOCK_CROWD_SUBMISSIONS
from server.tasks.continuous_monitor import continuous_monitor_job, MOCK_DRIFT_QUEUE, AGENTOS_MEMORY_TRUTH
from server.core.retrieval import retrieve_evidence_for_subclaim

def test_red_team_obscure_topic_fallback():
    # 1. Obscure claim -> No evidence found
    ev_list = retrieve_evidence_for_subclaim("sub_obs", "The rare blue squirrel of Mars eats space dust.")
    assert len(ev_list) == 0
    
    # 2. Judge should instantly fallback to insufficient-evidence, refusing to hallucinate
    transcript = [{"verifier_argument": "It eats dust", "skeptic_argument": "It does not"}]
    verdict = judge_debate("sub_obs", transcript, ev_list)
    
    assert verdict["confidence_grade"] == "insufficient-evidence"
    assert "No verifiable evidence" in verdict["judge_reasoning"]

def test_red_team_missing_provenance_gate():
    # Test that a cited evidence item that exists but is missing the excerpt/timestamp is rejected
    retrieved_evidence = [
        {"id": "ev_123", "source_url": "https://valid.com"} # Missing excerpt and timestamp
    ]
    
    arg = "The claim is true because [ev_123] says so."
    
    # The new expanded validation MUST catch this
    assert validate_anti_fabrication(arg, retrieved_evidence) is False

def test_red_team_coordinated_crowd_attack():
    # Setup
    MOCK_TRUST_SCORES.clear()
    MOCK_CROWD_SUBMISSIONS.clear()
    
    # A botnet of 10 new accounts tries to submit fake evidence
    for i in range(10):
        bot_id = f"bot_{i}"
        submit_crowd_evidence("c_attack", bot_id, "https://fake-news.xyz", "Fake excerpt")
        
    # Verify moderation queue: Since they are new (trust 1.0), none should auto-approve
    for sub in MOCK_CROWD_SUBMISSIONS:
        assert sub["status"] == "pending_moderation"
        
    # Verify k-anonymity signal: Because 0 are auto-approved, the display must show < 5
    # The attack failed to manipulate the public count
    signal = get_aggregated_crowd_signal("c_attack")
    assert "< 5" in signal["display_count"]

def test_continuous_monitor_link_rot():
    # Setup a mock historical verdict in memory
    AGENTOS_MEMORY_TRUTH.clear()
    MOCK_DRIFT_QUEUE.clear()
    
    AGENTOS_MEMORY_TRUTH["c_historical"] = {
        "claim_id": "c_historical",
        "original_claim": "Taxes raised.",
        "overall_confidence": "well-supported",
        "evidence_chain": [
            {
                "retrieved_evidence": [
                    {"id": "ev_1", "source_url": "https://citybudget.gov/removed_source"} # Trigger link rot
                ]
            }
        ]
    }
    
    # Run the background job
    flagged = continuous_monitor_job()
    
    assert len(flagged) == 1
    assert flagged[0]["claim_id"] == "c_historical"
    assert "Link Rot" in flagged[0]["drift_reasons"][0]
    
    # Ensure it's queued for human review rather than silently dropping
    assert flagged[0]["status"] == "pending_human_review"
