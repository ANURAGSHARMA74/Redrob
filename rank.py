# rank.py
import json
import csv
import sys
import argparse
from typing import List, Dict, Tuple
from tqdm import tqdm

from src.honeypot_detector import is_honeypot
from src.scorers.role_fit import score_role_fit
from src.scorers.skills_match import score_skills_match
from src.scorers.experience_fit import score_experience_fit
from src.scorers.location_logistics import score_location_logistics
from src.scorers.behavioral_signals import score_behavioral_signals
from src.reasoning import generate_reasoning

WEIGHTS = {
    "role_fit": 0.40,
    "skills_match": 0.25,
    "experience_fit": 0.15,
    "behavioral_signals": 0.15,
    "location_logistics": 0.05
}

def load_candidates(filepath: str) -> List[dict]:
    """Streams candidates from JSONL to memory."""
    print(f"Loading candidates from {filepath}...")
    candidates = []
    with open(filepath, 'r', encoding='utf-8') as f:
        for line in tqdm(f):
            if line.strip():
                candidates.append(json.loads(line))
    return candidates

def score_candidate(candidate: dict) -> Tuple[float, dict, str]:
    """
    Returns (final_score, component_scores, status).
    Status could be "honeypot" or "valid".
    """
    if is_honeypot(candidate):
        return 0.0, {k: 0.0 for k in WEIGHTS}, "honeypot"
        
    components = {
        "role_fit": score_role_fit(candidate),
        "skills_match": score_skills_match(candidate),
        "experience_fit": score_experience_fit(candidate),
        "behavioral_signals": score_behavioral_signals(candidate),
        "location_logistics": score_location_logistics(candidate)
    }
    
    final_score = sum(components[k] * weight for k, weight in WEIGHTS.items())
    
    return final_score, components, "valid"

def main():
    parser = argparse.ArgumentParser(description="Rank candidates for Senior AI Engineer JD")
    parser.add_argument("--candidates", required=True, help="Path to candidates.jsonl")
    parser.add_argument("--out", required=True, help="Path to output submission.csv")
    args = parser.parse_args()
    
    candidates = load_candidates(args.candidates)
    print(f"Loaded {len(candidates)} candidates.")
    
    scored_candidates = []
    print("Scoring candidates...")
    
    # Process all candidates
    for cand in tqdm(candidates):
        score, comps, status = score_candidate(cand)
        
        # Format score upfront so sorting matches the output exactly
        score_str = f"{score:.4f}"
        
        scored_candidates.append({
            "candidate_id": cand["candidate_id"],
            "score": score,
            "score_str": score_str,
            "components": comps,
            "raw": cand,
            "is_honeypot": status == "honeypot"
        })
        
    # Sort candidates
    # Primary: formatted score descending (cast back to float so string ordering issues are avoided, but its exactly the precision we write out)
    # Secondary (tie-breaker): candidate_id ascending
    scored_candidates.sort(key=lambda x: (-float(x["score_str"]), x["candidate_id"]))
    
    # Get top 100
    top_100 = scored_candidates[:100]
    
    # Generate CSV
    print(f"Generating reasoning and writing to {args.out}...")
    with open(args.out, 'w', encoding='utf-8', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(["candidate_id", "rank", "score", "reasoning"])
        
        for i, item in enumerate(top_100):
            rank = i + 1
            
            # Generate reasoning
            reasoning = generate_reasoning(item["raw"], rank, item["score"], item["components"])
            
            writer.writerow([
                item["candidate_id"],
                rank,
                item["score_str"],
                reasoning
            ])

    # Check for honeypots in top 100
    honeypot_count = sum(1 for item in top_100 if item["is_honeypot"])
    if honeypot_count > 0:
        print(f"\n⚠️ WARNING: Found {honeypot_count} honeypots in the Top 100!")
    else:
        print("\n✅ Clean! No honeypots detected in the Top 100.")
        
    print(f"Done. Output written to {args.out}")

if __name__ == "__main__":
    main()
