import pytest
from server.core.crowd_network import submit_crowd_evidence, update_trust_score, get_aggregated_crowd_signal, MOCK_TRUST_SCORES, MOCK_CROWD_SUBMISSIONS

def setup_function():
    MOCK_TRUST_SCORES.clear()
    MOCK_CROWD_SUBMISSIONS.clear()

def test_crowd_submission_moderation_queue():
    # New user (cold start = 1.0)
    sub1 = submit_crowd_evidence("c1", "user_new", "https://source.com", "Excerpt text")
    assert sub1["status"] == "pending_moderation"
    assert sub1["weight"] == 1.0
    
    # Highly trusted user
    MOCK_TRUST_SCORES["user_elite"] = 8.0
    sub2 = submit_crowd_evidence("c1", "user_elite", "https://source.com", "Valid point")
    assert sub2["status"] == "auto_approved"
    assert sub2["weight"] == 8.0

def test_submission_rejects_unsourced():
    with pytest.raises(ValueError) as exc:
        submit_crowd_evidence("c1", "user_new", "", "I heard it was true")
    assert "valid source URL" in str(exc.value)

def test_trust_score_updating():
    MOCK_TRUST_SCORES["user_1"] = 2.0
    update_trust_score("user_1", verified_success=True)
    assert MOCK_TRUST_SCORES["user_1"] == 2.5
    
    update_trust_score("user_1", verified_success=False)
    assert MOCK_TRUST_SCORES["user_1"] == 1.5
    
    # Penalty floor
    MOCK_TRUST_SCORES["user_floor"] = 0.5
    update_trust_score("user_floor", verified_success=False)
    assert MOCK_TRUST_SCORES["user_floor"] == 0.1 # Floor reached, not 0.0

def test_k_anonymity_aggregation():
    # 1 submission -> < 5
    submit_crowd_evidence("c_anon", "user_elite", "https://valid", "ex")
    # Mark it auto-approved since user_elite has 8.0 trust from setup
    
    signal_low = get_aggregated_crowd_signal("c_anon")
    assert "< 5" in signal_low["display_count"]
    
    # Add 5 more
    for i in range(5):
        MOCK_CROWD_SUBMISSIONS.append({
            "claim_id": "c_anon", "status": "auto_approved"
        })
        
    signal_high = get_aggregated_crowd_signal("c_anon")
    assert "Approximately" in signal_high["display_count"]
    assert "k-anonymity and DP noise" in signal_high["note"]
