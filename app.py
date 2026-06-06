import streamlit as st
import pandas as pd
import json
import time

# Helper functions from our backend
from src.honeypot_detector import is_honeypot
from rank import score_candidate, WEIGHTS
from src.reasoning import generate_reasoning

st.set_page_config(page_title="Redrob Ranker - Swipe UI", layout="centered")

# --- Custom CSS for Tinder-like Card ---
st.markdown("""
<style>
.candidate-card {
    border: 1px solid #ddd;
    border-radius: 15px;
    padding: 25px;
    background-color: #1e1e1e;
    color: white;
    box-shadow: 0 4px 8px rgba(0,0,0,0.2);
    margin-bottom: 20px;
    transition: 0.3s;
}
.candidate-name {
    font-size: 28px;
    font-weight: bold;
    margin-bottom: 5px;
}
.candidate-headline {
    font-size: 18px;
    color: #b0b0b0;
    margin-bottom: 15px;
}
.score-badge {
    background-color: #ff4b4b;
    color: white;
    padding: 5px 10px;
    border-radius: 10px;
    font-weight: bold;
    display: inline-block;
    margin-bottom: 15px;
}
.reasoning-box {
    background-color: #2e2e2e;
    padding: 15px;
    border-radius: 10px;
    border-left: 5px solid #ff4b4b;
    margin-bottom: 15px;
}
.stButton>button {
    width: 100%;
    border-radius: 20px;
    height: 60px;
    font-size: 20px;
    font-weight: bold;
}
.btn-pass>button {
    background-color: #2b2b2b !important;
    color: #ff4b4b !important;
    border: 2px solid #ff4b4b !important;
}
.btn-match>button {
    background-color: #2b2b2b !important;
    color: #00cc66 !important;
    border: 2px solid #00cc66 !important;
}
</style>
""", unsafe_allow_html=True)

# --- Session State Initialization ---
if 'processed' not in st.session_state:
    st.session_state.processed = False
if 'top_candidates' not in st.session_state:
    st.session_state.top_candidates = []
if 'current_index' not in st.session_state:
    st.session_state.current_index = 0
if 'matches' not in st.session_state:
    st.session_state.matches = []
if 'passes' not in st.session_state:
    st.session_state.passes = []

st.title("🔥 Redrob AI Recruiter")

# --- Phase 1: Upload and Process ---
if not st.session_state.processed:
    st.markdown("Upload the `candidates.jsonl` file. The server allows up to 1000MB.")
    candidates_file = st.file_uploader("Upload candidates.jsonl", type=["jsonl", "json"])

    if candidates_file is not None:
        if st.button("🚀 Process & Rank Candidates", use_container_width=True):
            st.info("Reading file into memory...")
            candidates = []
            
            # Read efficiently
            file_content = candidates_file.getvalue().decode("utf-8")
            lines = file_content.split('\n')
            for line in lines:
                if line.strip():
                    try:
                        candidates.append(json.loads(line))
                    except json.JSONDecodeError:
                        pass
                        
            st.success(f"Loaded {len(candidates)} candidates. Scoring now...")
            
            progress_bar = st.progress(0)
            scored_candidates = []
            
            start_time = time.time()
            total = len(candidates)
            for i, cand in enumerate(candidates):
                score, comps, status = score_candidate(cand)
                score_str = f"{score:.4f}"
                scored_candidates.append({
                    "candidate_id": cand["candidate_id"],
                    "score": score,
                    "score_str": score_str,
                    "components": comps,
                    "raw": cand,
                    "is_honeypot": status == "honeypot"
                })
                if i % max(1, total // 100) == 0:
                    progress_bar.progress(min(1.0, i / total))
                    
            progress_bar.progress(1.0)
            run_time = time.time() - start_time
            
            # Sort and take top 100
            scored_candidates.sort(key=lambda x: (-float(x["score_str"]), x["candidate_id"]))
            top_100 = scored_candidates[:min(100, len(scored_candidates))]
            
            # Generate reasoning for top 100
            for i, item in enumerate(top_100):
                item['rank'] = i + 1
                item['reasoning'] = generate_reasoning(item["raw"], item['rank'], item["score"], item["components"])
            
            st.session_state.top_candidates = top_100
            st.session_state.processed = True
            st.success(f"Ranking complete in {run_time:.2f} seconds! Ready to swipe.")
            time.sleep(1)
            st.rerun()

# --- Phase 2: Tinder Swipe UI ---
else:
    if st.session_state.current_index < len(st.session_state.top_candidates):
        cand = st.session_state.top_candidates[st.session_state.current_index]
        profile = cand["raw"].get("profile", {})
        signals = cand["raw"].get("redrob_signals", {})
        
        # UI Card
        st.markdown(f"""
        <div class="candidate-card">
            <div class="score-badge">Rank #{cand['rank']} • Score: {cand['score_str']}</div>
            <div class="candidate-name">{profile.get('anonymized_name', 'Unknown Candidate')}</div>
            <div class="candidate-headline">{profile.get('current_title', '')} @ {profile.get('current_company', '')} • {profile.get('years_of_experience', 0)} YOE</div>
            
            <div class="reasoning-box">
                <strong>🤖 AI Reasoning:</strong><br/>
                {cand['reasoning']}
            </div>
            
            <p><strong>📍 Location:</strong> {profile.get('location', '')}, {profile.get('country', '')}</p>
            <p><strong>🕒 Notice Period:</strong> {signals.get('notice_period_days', 'Unknown')} days</p>
            <p><strong>💬 Response Rate:</strong> {int(signals.get('recruiter_response_rate', 0)*100)}%</p>
            
            <strong>Top Skills:</strong><br/>
            {", ".join([s.get('name') for s in cand["raw"].get("skills", [])][:8])}...
        </div>
        """, unsafe_allow_html=True)
        
        # Buttons
        col1, col2 = st.columns(2)
        with col1:
            if st.button("❌ Pass", key=f"pass_{cand['candidate_id']}"):
                st.session_state.passes.append(cand)
                st.session_state.current_index += 1
                st.rerun()
        with col2:
            if st.button("💚 Match", key=f"match_{cand['candidate_id']}"):
                st.session_state.matches.append(cand)
                st.session_state.current_index += 1
                st.rerun()
                
        st.progress((st.session_state.current_index) / len(st.session_state.top_candidates))
        st.caption(f"Reviewed {st.session_state.current_index} of {len(st.session_state.top_candidates)}")
        
        if st.button("Reset Session"):
            st.session_state.processed = False
            st.session_state.current_index = 0
            st.session_state.matches = []
            st.session_state.passes = []
            st.rerun()

# --- Phase 3: Results ---
    else:
        st.success("🎉 You've reviewed all top candidates!")
        st.subheader(f"You matched with {len(st.session_state.matches)} candidates.")
        
        if len(st.session_state.matches) > 0:
            # Create a dataframe for matches
            match_data = []
            for m in st.session_state.matches:
                match_data.append({
                    "candidate_id": m["candidate_id"],
                    "rank": m["rank"],
                    "score": m["score_str"],
                    "reasoning": m["reasoning"]
                })
            df_matches = pd.DataFrame(match_data)
            st.dataframe(df_matches, use_container_width=True)
            
            st.download_button(
                label="📥 Download Matches CSV",
                data=df_matches.to_csv(index=False),
                file_name="matched_candidates.csv",
                mime="text/csv"
            )
            
        if st.button("Start Over"):
            st.session_state.processed = False
            st.session_state.current_index = 0
            st.session_state.matches = []
            st.session_state.passes = []
            st.rerun()
