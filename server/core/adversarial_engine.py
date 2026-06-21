import logging
from typing import Dict, List, Any
from uuid import uuid4
from server.core.synthesis import validate_anti_fabrication

logger = logging.getLogger("truthlayer.core.adversarial")

# MOCK DB
MOCK_VERIFICATION_ROUNDS = {}

class AntiFabricationError(Exception):
    pass

def generate_persona_response(persona: str, round_num: int, atomic_text: str, citations: List[str], previous_transcript: List[Dict[str, str]]) -> str:
    """Mocking claude-opus-4-6 for Verifier or Skeptic generation."""
    
    # In a real implementation, this would prompt the LLM. 
    # For MVP testing, we generate structured mock responses that adhere to the rules.
    
    if len(citations) == 0:
        return f"{persona} finds no evidence to support or refute the claim."
        
    if round_num == 1:
        if persona == "Verifier":
            if "taxes" in atomic_text.lower():
                return f"Initial Verifier: The claim is supported. The city council approved a 10% increase per the budget report {citations[0]}. However, it is a proposed document."
            elif "crime" in atomic_text.lower():
                return f"Initial Verifier: The claim states 50%, but evidence {citations[0]} shows a 2% drop. I must concede weakness here."
        else: # Skeptic
            if "taxes" in atomic_text.lower():
                return f"Initial Skeptic: The budget report {citations[0]} exists, but it was a proposed increase, not enacted."
            elif "crime" in atomic_text.lower():
                return f"Initial Skeptic: The claim is blatantly false. A 2% drop {citations[0]} heavily contradicts the stated 50%."

    elif round_num == 2:
        if persona == "Verifier":
            return f"Verifier Round 2: Acknowledging the Skeptic's point, the proposal {citations[0]} still reflects intent."
        else:
            return f"Skeptic Round 2: Intent is not enactment. The evidence {citations[0]} does not prove implementation."

    elif round_num == 3:
        if persona == "Verifier":
            return f"Final Verifier Position: Partially supported by {citations[0]}, but lacking definitive enactment proof."
        else:
            return f"Final Skeptic Position: Unverified and misleading based on {citations[0]}."
            
    return f"{persona} generic response citing {citations[0]}"

def execute_adversarial_round(sub_claim_id: str, atomic_text: str, graded_evidence: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Executes the Day 07 EchoRoom 3-round debate pattern.
    Validates anti-fabrication AFTER EACH ROUND.
    """
    citations = [f"[{ev['id']}]" for ev in graded_evidence]
    transcript = []
    
    logger.info(f"Initiating 3-Round Adversarial Debate for sub-claim: '{atomic_text}'")

    for round_num in range(1, 4):
        # 1. Verifier Turn
        verifier_arg = generate_persona_response("Verifier", round_num, atomic_text, citations, transcript)
        if not validate_anti_fabrication(verifier_arg, graded_evidence):
            # In a real system, we'd trigger a retry mechanism here. For MVP, we raise an explicit error.
            raise AntiFabricationError(f"Verifier fabricated a citation in Round {round_num}")
            
        # 2. Skeptic Turn
        skeptic_arg = generate_persona_response("Skeptic", round_num, atomic_text, citations, transcript)
        if not validate_anti_fabrication(skeptic_arg, graded_evidence):
            raise AntiFabricationError(f"Skeptic fabricated a citation in Round {round_num}")
            
        # 3. Append to Transcript
        transcript.append({
            "round": round_num,
            "verifier_argument": verifier_arg,
            "skeptic_argument": skeptic_arg
        })
        
        logger.debug(f"Debate Round {round_num} complete.")

    round_record = {
        "id": f"vr_{uuid4().hex[:8]}",
        "sub_claim_id": sub_claim_id,
        "transcript": transcript, # Store the full transcript for user transparency
        # For legacy compatibility in test_grading_adversarial.py
        "verifier_argument": transcript[0]["verifier_argument"],
        "skeptic_argument": transcript[0]["skeptic_argument"]
    }
    
    MOCK_VERIFICATION_ROUNDS[round_record["id"]] = round_record
    logger.info(f"Completed full 3-round debate for sub-claim '{atomic_text}'")
    
    return round_record
