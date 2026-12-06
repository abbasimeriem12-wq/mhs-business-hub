"""Memory module for validated human corrections.

Provides functions to load, save and search for corrections using the existing sentence‑transformer embeddings.
"""
import json
from pathlib import Path
from typing import List, Dict, Optional

from ..knowledge.embeddings import encode, cosine_similarity

# Path to the JSON file that stores validated corrections
CORRECTIONS_JSON = Path(__file__).resolve().parents[2] / "data" / "validated_knowledge" / "corrections.json"

def _ensure_storage() -> None:
    """Create the storage directory and empty file if they do not exist."""
    CORRECTIONS_JSON.parent.mkdir(parents=True, exist_ok=True)
    if not CORRECTIONS_JSON.exists():
        CORRECTIONS_JSON.write_text("[]", encoding="utf-8")

def load_corrections() -> List[Dict]:
    """Load the list of validated corrections.

    Returns an empty list when the file is missing or malformed.
    """
    _ensure_storage()
    try:
        return json.loads(CORRECTIONS_JSON.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return []

def save_corrections(corrections: List[Dict]) -> None:
    """Persist the whole list of corrections back to disk."""
    _ensure_storage()
    CORRECTIONS_JSON.write_text(json.dumps(corrections, ensure_ascii=False, indent=2), encoding="utf-8")

from datetime import datetime

def add_correction(correction: Dict) -> Dict:
    """Add a single correction and persist it.

    Ensures fields like id, created_at, validated exist.
    """
    corrections = load_corrections()
    
    if "id" not in correction or not correction["id"]:
        existing_ids = [c.get("id", "") for c in corrections if c.get("id", "").startswith("CORR-")]
        nums = [int(x.replace("CORR-", "")) for x in existing_ids if x.replace("CORR-", "").isdigit()]
        next_num = max(nums, default=0) + 1
        correction["id"] = f"CORR-{next_num:03d}"
        
    if "created_at" not in correction:
        correction["created_at"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    if "validated" not in correction:
        correction["validated"] = True
    if "normalized_requirement" not in correction:
        correction["normalized_requirement"] = correction.get("requirement", "").lower().strip()
        
    # Check if a correction with the same requirement text already exists and update it
    updated = False
    for idx, c in enumerate(corrections):
        if c.get("id") == correction["id"] or c.get("requirement", "").strip().lower() == correction.get("requirement", "").strip().lower():
            correction["updated_at"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            corrections[idx] = correction
            updated = True
            break
            
    if not updated:
        corrections.append(correction)
        
    save_corrections(corrections)
    return correction

def delete_correction(corr_id: str) -> bool:
    """Delete a correction by its ID."""
    corrections = load_corrections()
    initial_count = len(corrections)
    corrections = [c for c in corrections if c.get("id") != corr_id]
    if len(corrections) < initial_count:
        save_corrections(corrections)
        return True
    return False

import re

def _clean_req_prefix(text: str) -> str:
    cleaned = re.sub(r'^(?:Exigence|Spécification|Article|Clause|REQ|Req)[\s\d:._-]+', '', text, flags=re.IGNORECASE).strip()
    return cleaned if len(cleaned) > 5 else text

_CORRECTIONS_CACHE_KEY = None
_CORRECTIONS_EMBEDDINGS_CACHE = None

def find_similar_correction(requirement_text: str, threshold: float = 0.90) -> Optional[Dict]:
    """Return a stored correction whose normalized requirement is similar enough.

    similarity is computed with batch cosine similarity on sentence‑transformer embeddings.
    """
    global _CORRECTIONS_CACHE_KEY, _CORRECTIONS_EMBEDDINGS_CACHE
    import numpy as np

    corrections = load_corrections()
    if not corrections:
        return None

    # Filter only validated corrections
    valid_corrections = [c for c in corrections if c.get("validated", True)]
    if not valid_corrections:
        return None

    cache_key = (len(valid_corrections), valid_corrections[-1].get("id", ""), valid_corrections[-1].get("updated_at", ""))
    
    if _CORRECTIONS_CACHE_KEY != cache_key or _CORRECTIONS_EMBEDDINGS_CACHE is None:
        targets = [_clean_req_prefix(c.get("normalized_requirement") or c.get("requirement", "")).lower() for c in valid_corrections]
        _CORRECTIONS_EMBEDDINGS_CACHE = encode(targets)  # Shape (N, D)
        _CORRECTIONS_CACHE_KEY = cache_key

    cleaned_query = _clean_req_prefix(requirement_text).lower()

    # Encode the incoming requirement once (1, D)
    req_emb = encode([cleaned_query])[0]  # Shape (D,)

    # Matrix dot product for all cosine similarities at once
    sims = np.dot(_CORRECTIONS_EMBEDDINGS_CACHE, req_emb)  # Shape (N,)
    
    best_idx = int(np.argmax(sims))
    best_sim = float(sims[best_idx])

    if best_sim >= threshold:
        result = dict(valid_corrections[best_idx])
        result["_similarity"] = best_sim
        return result

    return None

