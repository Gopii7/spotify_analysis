"""Page 4: Artist Intelligence — Music Director Analytics & Head-to-Head Comparison."""

from __future__ import annotations

import plotly.express as px
import streamlit as st

from src.artist_analysis import (
    compare_two_music_directors,
    director_singer_collaborations,
    top_music_directors,
)
from src.chart_utils import ACCENT_CYAN, ACCENT_EMERALD, PALETTE
from src.components import (
    get_cached_dataset,
    render_artist_card,
    render_chart_container,
    render_footer,
    render_page_header,
    render_top_nav,
)

full_df = get_cached_dataset()
include_syn = st.session_state.get("include_synthetic", True)
df = render_top_nav("Artist Intelligence", full_df, include_synthetic=include_syn)

render_page_header(
    "Artist Intelligence",
    "Analyze Tamil music directors, verified collaborations, decade footprints, and side-by-side composer comparisons.",
    accent_word="Intelligence",
)

if df.empty:
    st.warning("No records match the current filters.")
    render_footer()
    st.stop()

dirs_df = top_music_directors(df, top_n=15)
col1, col2 = st.columns(2)
with col1:
    fig_rank = px.bar(
        dirs_df.sort_values("song_count"),
        x="song_count",
        y="music_director",
        orientation="h",
        color="album_count",
        color_continuous_scale=["#0E4D5C", "#16D68A"],
    )
    render_chart_container(fig_rank, "Music Director Ranking by Song Count", "Top 15 composers in active catalog")

with col2:
    collabs = director_singer_collaborations(df, top_n=15)
    if not collabs.empty:
        collabs["pair"] = collabs["music_director"] + " × " + collabs["singer"]
    fig_col = px.bar(
        collabs.sort_values("collaboration_count") if not collabs.empty else collabs,
        x="collaboration_count" if not collabs.empty else None,
        y="pair" if not collabs.empty else None,
        orientation="h",
        color_discrete_sequence=[ACCENT_CYAN],
    )
    render_chart_container(fig_col, "Top Director × Singer Collaborations", "Most frequent composer-vocalist pairings")

st.markdown("### Head-to-Head Music Director Comparison")
verified_only_cmp = st.checkbox("Use Verified Public Metadata Only for Comparison (Recommended)", value=True)
cmp_scope = df[~df["is_synthetic"]] if (verified_only_cmp and "is_synthetic" in df.columns) else df
avail_dirs = sorted(cmp_scope["music_director"].dropna().unique().tolist())

if len(avail_dirs) >= 2:
    default_a = avail_dirs.index("A. R. Rahman") if "A. R. Rahman" in avail_dirs else 0
    default_b = avail_dirs.index("Ilaiyaraaja") if "Ilaiyaraaja" in avail_dirs else 1
    ca, cb = st.columns(2)
    with ca:
        dir_a = st.selectbox("Select Composer A", avail_dirs, index=default_a)
    with cb:
        dir_b = st.selectbox("Select Composer B", avail_dirs, index=default_b)

    stats_a, stats_b, dec_cmp = compare_two_music_directors(df, dir_a, dir_b, verified_only=verified_only_cmp)
    c_left, c_right = st.columns(2)
    with c_left:
        render_artist_card(dir_a, f"Top Collaborator: {stats_a['top_collaborator']}", stats_a, ACCENT_EMERALD)
    with c_right:
        render_artist_card(dir_b, f"Top Collaborator: {stats_b['top_collaborator']}", stats_b, ACCENT_CYAN)

    if not dec_cmp.empty:
        fig_cmp = px.bar(
            dec_cmp,
            x="decade",
            y="song_count",
            color="music_director",
            barmode="group",
            color_discrete_sequence=[ACCENT_EMERALD, ACCENT_CYAN],
        )
        render_chart_container(fig_cmp, f"{dir_a} vs {dir_b} — Songs by Release Decade")

    gen_cmp = (
        cmp_scope[cmp_scope["music_director"].isin([dir_a, dir_b])]
        .dropna(subset=["genre"])
        .groupby(["music_director", "genre"], as_index=False)["song_id"]
        .count()
        .rename(columns={"song_id": "song_count"})
    )
    if not gen_cmp.empty:
        fig_gcmp = px.bar(gen_cmp, x="genre", y="song_count", color="music_director", barmode="group", color_discrete_sequence=[ACCENT_EMERALD, ACCENT_CYAN])
        render_chart_container(fig_gcmp, f"{dir_a} vs {dir_b} — Genre Distribution", height=350)
else:
    st.info("Need at least two music directors in the current filter to compare.")

render_footer()
