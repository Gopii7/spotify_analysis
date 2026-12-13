"""Page 5: Singer Analytics — Playback Singer Contributions & Comparisons."""

from __future__ import annotations

import plotly.express as px
import streamlit as st

from src.artist_analysis import compare_two_singers, director_singer_collaborations, top_singers
from src.chart_utils import ACCENT_CYAN, ACCENT_EMERALD, PALETTE
from src.components import (
    get_cached_dataset,
    render_artist_card,
    render_chart_container,
    render_footer,
    render_page_header,
    render_top_nav,
)
from src.data_cleaner import split_singers

full_df = get_cached_dataset()
include_syn = st.session_state.get("include_synthetic", True)
df = render_top_nav("Singer Analytics", full_df, include_synthetic=include_syn)

render_page_header(
    "Singer Analytics",
    "Inspect Tamil playback singer representation, director partnerships, decade trajectories, and singer comparisons.",
    accent_word="Analytics",
)

if df.empty:
    st.warning("No records match the current filters.")
    render_footer()
    st.stop()

col1, col2 = st.columns(2)
with col1:
    sg_df = top_singers(df, top_n=15)
    fig_sg = px.bar(
        sg_df.sort_values("song_count"),
        x="song_count",
        y="singer",
        orientation="h",
        color_discrete_sequence=[ACCENT_EMERALD],
    )
    render_chart_container(fig_sg, "Most Represented Singers", "Top 15 vocalists by credited song appearances")

with col2:
    collabs = director_singer_collaborations(df, top_n=15)
    if not collabs.empty:
        fig_heat = px.density_heatmap(
            collabs,
            x="music_director",
            y="singer",
            z="collaboration_count",
            color_continuous_scale=["#101720", "#16D68A"],
        )
        render_chart_container(fig_heat, "Singer × Music Director Collaboration Matrix", "Top 15 pairings")

st.markdown("### Compare Two Singers")
verified_only = st.checkbox("Use Verified Public Metadata Only", value=True, key="singer_verified_only")
scope = df[~df["is_synthetic"]] if (verified_only and "is_synthetic" in df.columns) else df
avail_singers = sorted(split_singers(scope["singers"]).unique().tolist())

if len(avail_singers) >= 2:
    def_a = avail_singers.index("S. P. Balasubrahmanyam") if "S. P. Balasubrahmanyam" in avail_singers else 0
    def_b = avail_singers.index("K. S. Chithra") if "K. S. Chithra" in avail_singers else 1
    ca, cb = st.columns(2)
    with ca:
        singer_a = st.selectbox("Select Singer A", avail_singers, index=def_a)
    with cb:
        singer_b = st.selectbox("Select Singer B", avail_singers, index=def_b)

    sa, sb, dec_sg = compare_two_singers(df, singer_a, singer_b, verified_only=verified_only)
    c1, c2 = st.columns(2)
    with c1:
        render_artist_card(singer_a, f"Top Director: {sa['top_director']}", sa, ACCENT_EMERALD)
    with c2:
        render_artist_card(singer_b, f"Top Director: {sb['top_director']}", sb, ACCENT_CYAN)

    if not dec_sg.empty:
        fig_dec = px.bar(
            dec_sg,
            x="decade",
            y="song_count",
            color="singer",
            barmode="group",
            color_discrete_sequence=[ACCENT_EMERALD, ACCENT_CYAN],
        )
        render_chart_container(fig_dec, f"{singer_a} vs {singer_b} — Songs by Decade")
else:
    st.info("Not enough singers in the current filter to compare.")

render_footer()
