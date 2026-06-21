import pytest
from server.core.retrieval import generate_search_angles, retrieve_evidence_for_subclaim
from server.core.source_grading import grade_evidence_sources

def test_multi_angle_search_generation():
    angles = generate_search_angles("Taxes increased by 10%")
    assert len(angles) == 3
    assert "Taxes increased by 10%" in angles[0] # Neutral
    assert "proof" in angles[1] or "evidence" in angles[1] # Supportive
    assert "debunked" in angles[2] or "false" in angles[2] # Contradicting

def test_explicit_no_evidence_handling():
    # A claim about aliens that returns no results from the mock Tavily search
    ev_list = retrieve_evidence_for_subclaim("sub_111", "Aliens built the pyramids yesterday.")
    
    assert len(ev_list) == 0 # Must explicitly return empty array, NOT ungrounded hallucinations

def test_inspectable_grading_and_recency():
    evidence_list = retrieve_evidence_for_subclaim("sub_222", "Violent crime saw a drop")
    assert len(evidence_list) == 1
    
    graded = grade_evidence_sources(evidence_list)
    assert graded[0]["reliability_tier"] == "reputable_reporting"
    
    # Prove recency handling flagged the 2015 article as stale
    assert graded[0]["is_stale"] is True
    
    # Prove full provenance is stored
    assert "retrieval_timestamp" in graded[0]
