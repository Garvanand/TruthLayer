import pytest
from server.core.decomposition import decompose_claim
from server.core.retrieval import retrieve_evidence_for_subclaim
from server.core.source_grading import grade_evidence_sources
from server.core.adversarial_engine import execute_adversarial_round
from server.core.synthesis import aggregate_parent_claim, judge_debate

def test_end_of_day_milestone():
    """
    E2E Milestone: Submit a seeded compound claim with one well-supported factual component
    and one unsupported causal component.
    """
    compound_claim = "Taxes were increased by 10% which caused violent crime to drop by 50%."
    
    # 1. Decomposition correctly separates the two components (and the causal link)
    sub_claims = decompose_claim("c_e2e_1", compound_claim)
    assert len(sub_claims) >= 3 # Factual 1, Factual 2, Causal Link
    
    factual_1 = next(c for c in sub_claims if "Taxes" in c["atomic_text"])
    factual_2 = next(c for c in sub_claims if "crime" in c["atomic_text"].lower())
    causal_link = next(c for c in sub_claims if c["type"] == "causal_link")
    
    # 2 & 3. Pipeline execution for each sub-claim
    results = []
    for sc in [factual_1, factual_2, causal_link]:
        # Retrieval
        ev_list = retrieve_evidence_for_subclaim(sc["id"], sc["atomic_text"])
        
        # Grading
        graded_ev = grade_evidence_sources(ev_list)
        
        # Adversarial Debate (Throws error if fabricated)
        debate_res = execute_adversarial_round(sc["id"], sc["atomic_text"], graded_ev)
        
        # Judge
        judge_res = judge_debate(sc["id"], debate_res["transcript"], graded_ev)
        
        results.append({
            "sub_claim_id": sc["id"],
            "sub_claim_text": sc["atomic_text"],
            "judge_result": judge_res,
            "debate_transcript": debate_res["transcript"]
        })
        
    # Analyze the debates to confirm surface disagreement on the causal/second component
    crime_debate = next(r for r in results if r["sub_claim_id"] == factual_2["id"])
    assert "concede weakness" in crime_debate["debate_transcript"][0]["verifier_argument"].lower()
    
    # 3. Synthesis verdict reflects the nuance (not a single averaged score)
    parent_verdict = aggregate_parent_claim("claim_compound_e2e", compound_claim, results)
    
    # Because the crime stat is well-contradicted, the whole claim is mostly-contradicted, not mixed.
    assert parent_verdict["overall_confidence"] == "mostly-contradicted"
    assert "causal link is contradicted" in parent_verdict["overall_summary"]
    
    # 4. Zero fabricated references
    # Assured by the fact that execute_adversarial_round did not raise AntiFabricationError
    
    # 5. Claim with no findable evidence returns "insufficient evidence"
    sc_alien = {"id": "sub_alien", "atomic_text": "Aliens built the pyramids."}
    ev_alien = retrieve_evidence_for_subclaim(sc_alien["id"], sc_alien["atomic_text"])
    assert len(ev_alien) == 0
    
    # Simulated debate for alien
    judge_res_alien = judge_debate(sc_alien["id"], [{"verifier_argument": "X", "skeptic_argument": "Y"}], ev_alien)
    assert judge_res_alien["confidence_grade"] == "insufficient-evidence"
