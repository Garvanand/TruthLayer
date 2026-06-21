"""
TruthLayer API Routes for Intake
"""
from fastapi import APIRouter
from pydantic import BaseModel
from server.core.claim_intake import intake_claim

router = APIRouter()

class ClaimSubmission(BaseModel):
    original_text: str
    submitted_by: str

@router.post("/verify")
async def verify_claim(submission: ClaimSubmission):
    """
    Initiates the Verification workflow.
    """
    claim_record = intake_claim(submission.original_text, submission.submitted_by)
    # In full LangGraph, this would invoke the graph state machine
    return {"status": "accepted", "claim_id": claim_record["id"], "type": claim_record["claim_type"]}

class CrowdEvidenceSubmission(BaseModel):
    claim_id: str
    contributor_id: str
    source_url: str
    excerpt: str

@router.post("/crowd/submit_evidence")
async def crowd_submit(evidence: CrowdEvidenceSubmission):
    from server.core.crowd_network import submit_crowd_evidence
    try:
        res = submit_crowd_evidence(
            evidence.claim_id, 
            evidence.contributor_id, 
            evidence.source_url, 
            evidence.excerpt
        )
        return {"status": "success", "submission": res}
    except ValueError as e:
        return {"status": "error", "message": str(e)}
