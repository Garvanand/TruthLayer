import pytest
from fastapi.testclient import TestClient
from server.main import app
from server.core.synthesis import AGENTOS_MEMORY_TRUTH

client = TestClient(app)

def setup_function():
    AGENTOS_MEMORY_TRUTH.clear()
    AGENTOS_MEMORY_TRUTH["c_test1"] = {
        "claim_id": "c_test1",
        "original_claim": "The mayor raised taxes by 10%.",
        "overall_confidence": "well-supported",
        "overall_summary": "Documented in budget.",
        "evidence_chain": []
    }

def test_public_search():
    res = client.get("/api/v1/truth/search?q=taxes")
    assert res.status_code == 200
    results = res.json()["results"]
    assert len(results) == 1
    assert results[0]["verdict"] == "well-supported"
    assert "https://truthlayer.agentos.dev/claims/c_test1" in results[0]["chain_url"]

def test_near_duplicate_detection():
    # Test a claim that is very similar
    similar_text = "Did the mayor raise taxes by 10 percent?"
    res = client.get(f"/api/v1/truth/check_duplicate?text={similar_text}")
    
    assert res.status_code == 200
    data = res.json()
    assert data["duplicate_found"] is True
    assert data["claim_id"] == "c_test1"
    
    # Test an unrelated claim
    diff_text = "Aliens built the pyramids."
    res2 = client.get(f"/api/v1/truth/check_duplicate?text={diff_text}")
    assert res2.json()["duplicate_found"] is False

def test_shareable_cards():
    res = client.get("/api/v1/truth/cards/c_test1")
    assert res.status_code == 200
    card = res.json()
    
    # Assert format constraints
    assert card["card_format"] == "v1"
    assert card["verdict_tier"] == "well-supported"
    assert "top_citation" in card
    # Crucial: Must link to full reasoning
    assert card["full_reasoning_link"] == "https://truthlayer.agentos.dev/claims/c_test1"
