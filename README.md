# Intelligent Candidate Discovery & Ranking System

This is our team's submission for the Redrob AI Hackathon.

## Architecture

Our approach uses a **multi-dimensional rule-based scoring engine** that translates the JD deeply into structured requirements. We explicitly avoided LLM API dependencies during ranking to ensure we strictly meet the 5-minute CPU-only compute budget and securely run on the full 100K dataset.

The scorer evaluates 5 dimensions:
1. **Role Fit (40%)**: Emphasizes product engineering vs pure research; penalizes pure consulting history; scans descriptions for production ML signals over theoretical.
2. **Skills Match (25%)**: Prioritizes must-haves (embeddings, vector DBs) over nice-to-haves. Crucially, uses a *'Trust Multiplier'* derived from endorsements and duration to penalize keyword-stuffers.
3. **Experience Fit (15%)**: Hits the 5-9 year sweet spot, penalizes job hoppers.
4. **Behavioral Signals (15%)**: Factor in candidate hireability (response rate, recency).
5. **Location and Logistics (5%)**: Notice period and tier-1 India locations.

A built-in honeypot detector eliminates trap profiles with impossible parameters.

## Reproduction Instructions

### 1. Local Setup
```bash
# Provide python 3.10+
pip install -r requirements.txt
```

### 2. Run Ranking
To produce the output `submission.csv` from the 100K `candidates.jsonl`:
```bash
python rank.py --candidates /path/to/candidates.jsonl --out submission.csv
```
Runtime on an M2/i7 CPU is ~15-20 seconds. Memory usage is under 1 GB.

## Sandbox App

A Streamlit sandbox application is included that mirrors the ranking logic. 
You can run it locally with:
```bash
pip install streamlit pandas
streamlit run app.py
```
Upload `sample_candidates.json` through the UI to test the pipeline on a small subset.
