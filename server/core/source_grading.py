"""
TruthLayer: Source Grading Node
Classifies retrieved evidence into reliability tiers.
"""
import logging
from typing import Dict, List, Any

logger = logging.getLogger("truthlayer.core.grading")

def grade_evidence_sources(evidence_list: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Mocking llama-3.3-70b-versatile for reliability tier classification.
    Inspectable ruleset:
    - primary: .gov, official institutional domains
    - peer-reviewed: academic journals (.edu, nature.com)
    - reputable: major reporting outlets with named authors
    - aggregator: news aggregators without primary reporting
    - anonymous: social media, unverifiable blogs
    """
    for ev in evidence_list:
        url = ev["source_url"].lower()
        if ".gov" in url:
            ev["reliability_tier"] = "primary_source"
        elif "nature.com" in url or ".edu" in url:
            ev["reliability_tier"] = "peer_reviewed"
        elif "nytimes.com" in url or "localnews.com" in url:
            ev["reliability_tier"] = "reputable_reporting"
        elif "reddit.com" in url or "blog" in url:
            ev["reliability_tier"] = "anonymous_social"
        else:
            ev["reliability_tier"] = "unverified_aggregator"
            
        # Recency Handling
        if ev.get("publication_date", "").startswith("2015"):
            ev["is_stale"] = True
            logger.warning(f"Evidence {ev['id']} flagged as STALE (Publication: {ev['publication_date']})")
        else:
            ev["is_stale"] = False
            
        logger.info(f"Graded Evidence {ev['id']} as '{ev['reliability_tier']}' ({url})")
            
    return evidence_list
