"""Page 8: Similar Songs — Content-Based Song Recommendation Engine."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from src.components import (
    get_cached_dataset,
    render_footer,
    render_page_header,
    render_song_card,
    render_top_nav,
)
from src.music_analysis import recommend_similar_songs

full_df = get_cached_dataset()
include_syn = st.session_state.get("include_synthetic", True)
df = render_top_nav("Similar Songs", full_df, include_synthetic=include_syn)

render_page_header(
    "Similar Songs",
    "Content-based song discovery using Cosine Similarity over genre, music director, singer, tempo, energy, and danceability.",
    accent_word="Similar",
)

st.info(
    "ℹ️ **Methodology Note:** Recommendations are deterministic content-based matches computed via "
    "Cosine Similarity on metadata + simulated audio characteristics. They do not represent actual listener preferences."
)

if len(df) < 2:
    st.warning("Need at least 2 songs in the current filter to compute recommendations.")
    render_footer()
    st.stop()

# Build readable selector labels keyed by song_id
work = df.head(1500).copy()
label_map = {}
for _, r in work.iterrows():
    yr_str = str(int(r["release_year"])) if pd.notna(r["release_year"]) else "N/A"
    title_str = str(r["song_name_english"]) if pd.notna(r["song_name_english"]) else "Untitled"
    dir_str = str(r["music_director"]) if pd.notna(r["music_director"]) else "Unknown"
    label_map[r["song_id"]] = f"{title_str} — {dir_str} ({yr_str})"

c1, c2 = st.columns([3, 1])
with c1:
    selected_song_id = st.selectbox(
        "Select a Reference Song",
        options=list(label_map.keys()),
        format_func=lambda sid: label_map.get(sid, sid),
    )
with c2:
    top_n = st.slider("Recommendations", min_value=3, max_value=12, value=6)

selected_row = work[work["song_id"] == selected_song_id].iloc[0]
st.markdown("#### Selected Track")
render_song_card(selected_row)

recs = recommend_similar_songs(df, song_id=selected_song_id, top_n=top_n)
st.markdown(f"#### Top {len(recs)} Content-Based Matches")
for _, rec in recs.iterrows():
    sim_badge = f"Match: {rec['similarity_score']}%"
    render_song_card(rec, extra_badge=sim_badge)
    st.caption(f"Why recommended: {rec['recommendation_reason']}")

render_footer()
