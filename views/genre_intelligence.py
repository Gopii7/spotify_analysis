"""Page 6: Genre Intelligence — Consistent Genre Classification & Trends."""

from __future__ import annotations

import plotly.express as px
import streamlit as st

from src.analytics import decade_genre_evolution, genre_intelligence_summary
from src.chart_utils import ACCENT_CYAN, ACCENT_EMERALD, PALETTE
from src.components import (
    get_cached_dataset,
    render_chart_container,
    render_footer,
    render_page_header,
    render_top_nav,
)

full_df = get_cached_dataset()
include_syn = st.session_state.get("include_synthetic", True)
df = render_top_nav("Genre Intelligence", full_df, include_synthetic=include_syn)

render_page_header(
    "Genre Intelligence",
    "Analyze Tamil music genre shares, average track durations, decade shifts, and subgenre taxonomy.",
    accent_word="Intelligence",
)

st.info(
    "ℹ️ **Taxonomy Note:** Primary analyses below use the consistent top-level `genre` field "
    "(`Tamil Film Music`, `Kollywood Melody`, `Kuthu / Dance`, `Folk / Gaana`, `Classical / Carnatic`, "
    "`Indie / Pop`, `Devotional`). Granular `subgenre` tags are summarized separately and never mixed into top-level totals."
)

if df.empty:
    st.warning("No records match the current filters.")
    render_footer()
    st.stop()

g_df = genre_intelligence_summary(df)
col1, col2 = st.columns(2)
with col1:
    fig_pie = px.pie(g_df, names="genre", values="song_count", hole=0.52, color_discrete_sequence=PALETTE)
    fig_pie.update_traces(textposition="inside", textinfo="percent+label")
    render_chart_container(fig_pie, "Genre Distribution (Share %)")

with col2:
    fig_bar = px.bar(
        g_df.sort_values("song_count"),
        x="song_count",
        y="genre",
        orientation="h",
        color="avg_duration_min",
        color_continuous_scale=["#0E4D5C", "#16D68A"],
    )
    render_chart_container(fig_bar, "Songs by Genre (Colored by Avg Duration Min)")

col3, col4 = st.columns(2)
with col3:
    fig_dur = px.bar(
        g_df.sort_values("avg_duration_min", ascending=False),
        x="genre",
        y="avg_duration_min",
        color_discrete_sequence=[ACCENT_CYAN],
    )
    render_chart_container(fig_dur, "Average Duration by Genre (Minutes)")

with col4:
    dec_gen = decade_genre_evolution(df)
    fig_dec = px.bar(
        dec_gen,
        x="decade",
        y="song_count",
        color="genre",
        barmode="stack",
        color_discrete_sequence=PALETTE,
    )
    render_chart_container(fig_dec, "Genre Trends Over Decades")

st.markdown("### Genre Summary & Subgenre Breakdown")
st.dataframe(g_df, use_container_width=True, hide_index=True)

sub_df = (
    df.dropna(subset=["genre", "subgenre"])
    .groupby(["genre", "subgenre"], as_index=False)["song_id"]
    .count()
    .rename(columns={"song_id": "song_count"})
    .sort_values(["genre", "song_count"], ascending=[True, False])
)
if not sub_df.empty:
    with st.expander("View Granular Subgenre Breakdown (Separate from Top-Level Genres)"):
        st.dataframe(sub_df, use_container_width=True, hide_index=True)

render_footer()
