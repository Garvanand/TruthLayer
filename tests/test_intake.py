import pytest
from fastapi.testclient import TestClient
from server.main import app
from server.core.claim_intake import MOCK_CLAIM_DB

client = TestClient(app)

def test_health_check():
    res = client.get("/health")
    assert res.status_code == 200
    assert res.json()["status"] == "healthy"

def test_claim_intake_classification():
    # 1. Test Statistic
    res1 = client.post("/api/v1/truth/verify", json={
        "original_text": "Employment increased by 5 percent this quarter.",
        "submitted_by": "agent_newsbot"
    })
    assert res1.status_code == 200
    assert res1.json()["type"] == "statistic"
    
    # 2. Test Quote
    res2 = client.post("/api/v1/truth/verify", json={
        "original_text": "The CEO said 'We are bankrupt'.",
        "submitted_by": "user_123"
    })
    assert res2.status_code == 200
    assert res2.json()["type"] == "quote"
    
    # Verify it was saved to DB
    claim_id = res2.json()["claim_id"]
    assert claim_id in MOCK_CLAIM_DB
    assert MOCK_CLAIM_DB[claim_id]["status"] == "pending"
