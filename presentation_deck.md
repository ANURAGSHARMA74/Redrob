# Slide 1: Title Slide
**Title:** Intelligent Candidate Discovery & Ranking
**Subtitle:** A deterministic, rule-based approach to precision hiring
**Team:** Antigravity Squad
**Role:** Senior AI Engineer - Founding Team

---

# Slide 2: The Core Challenge
**What we are solving:**
- **The "Recruiter's Challenge"**: Filtering 100,000 candidates efficiently without falling for keyword stuffing.
- **The Compute Constraint**: Processing at scale within a 5-minute, CPU-only, 16GB RAM limit, with no external APIs.
- **The Honeypot Trap**: Identifying and bypassing synthetic profiles designed to fool naive semantic-search models.

---

# Slide 3: Our Approach — Why Rule-Based?
**Why we chose a Multi-Dimensional Rule-Based Engine over LLMs/Embeddings:**
1. **Speed & Scale**: Processes 100K candidates in ~15 seconds on a standard CPU.
2. **Precision vs. Noise**: The JD is highly explicit. Embeddings often conflate "Marketing Manager using ChatGPT" with "AI Engineer building LLMs." Our engine strictly maps to JD requirements.
3. **Trap Evasion**: A strict logic engine naturally sidesteps "honeypot" traps by cross-referencing timeline consistency and skill-to-endorsement ratios.

---

# Slide 4: The Multi-Dimensional Scoring Engine
**How we calculate the final score (Weighted out of 100%):**
- **40% Role Fit**: Analyzes job titles and parses career descriptions for "production" and "shipping" signals over pure "academic/research" roles.
- **25% Skills Match**: Weighs Must-Haves (Vector DBs, Python, Eval Frameworks) vs Nice-to-Haves. Applies a **"Trust Multiplier"** (Duration × Endorsements) to neutralize keyword stuffers.
- **15% Behavioral Signals**: Prioritizes actual hireability (Recruiter response rate, recency, interview completion).
- **15% Experience Fit**: Targets the specific 5–9 year "sweet spot" and penalizes severe job-hopping.
- **5% Location & Logistics**: Boosts Tier-1 Indian cities, hybrid work mode, and <30-day notice periods.

---

# Slide 5: Handling Edge Cases & Honeypots
**How we ensure output integrity:**
- **The Honeypot Detector**: A zero-trust layer that flags impossible profiles (e.g., "Expert" in 10 AI domains but 0 months of usage or endorsements). Score forced to 0.
- **Automated Reasoning Generation**: The engine programmatically synthesizes a 1-2 sentence logical breakdown for *why* a candidate was ranked, using exact facts from their profile to pass Stage 4 manual reviews without hallucinations.

---

# Slide 6: Results & Architecture
**What we built:**
- **Language**: 100% Python (pandas, json, Streamlit)
- **Performance**: Validated Top 100 CSV generated natively in < 20s.
- **Sandbox**: A deployed Tinder-style swipe UI in Streamlit for recruiters to intuitively review the ranked candidates. 
- **Validation**: 0 honeypots in the Top 100. Fully validated against `validate_submission.py`.
