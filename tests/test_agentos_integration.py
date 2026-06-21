import pytest
from fastapi.testclient import TestClient
from server.main import app
from server.core.synthesis import AGENTOS_MEMORY_TRUTH

client = TestClient(app)

def setup_function():
    AGENTOS_MEMORY_TRUTH.clear()
    AGENTOS_MEMORY_TRUTH["c_agent_test"] = {
        "claim_id": "c_agent_test",
        "original_claim": "The stadium holds 100,000 people.",
        "overall_confidence": "likely-true",
        "overall_summary": "Supported by primary venue documentation.",
        "evidence_chain": []
    }

def test_internal_api_authentication_failure():
    # Missing Token
    res1 = client.get("/api/v1/internal/truth/query/c_agent_test")
    assert res1.status_code == 401
    
    # Invalid Token
    res2 = client.get("/api/v1/internal/truth/query/c_agent_test", headers={"X-AgentOS-Service-Token": "wrong_token"})
    assert res2.status_code == 401

def test_internal_api_success_and_contract():
    # Valid Token
    res = client.get("/api/v1/internal/truth/query/c_agent_test", headers={"X-AgentOS-Service-Token": "your_secure_inter_agent_token_here"})
    assert res.status_code == 200
    
    data = res.json()
    assert data["confidence_tier"] == "likely-true"
    
    # The crucial "no bare label" contract requirement
    assert "chain_url" in data
    assert data["chain_url"] == "https://truthlayer.agentos.dev/claims/c_agent_test"
    assert "MUST surface the chain_url" in data["enforcement_note"]
