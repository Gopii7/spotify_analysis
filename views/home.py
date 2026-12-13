"""Page 1: Home — GOPI Tamil Music Intelligence Landing Dashboard."""

from __future__ import annotations

from pathlib import Path

import plotly.express as px
import streamlit as st

from src.analytics import compute_kpis, decade_summary, genre_distribution
from src.artist_analysis import top_music_directors, top_singers
from src.chart_utils import (
    ACCENT_CYAN,
    ACCENT_EMERALD,
    PALETTE,
    render_data_provenance_banner,
    render_kpi_card,
)
from src.components import (
    get_cached_dataset,
    render_chart_container,
    render_footer,
    render_page_header,
    render_top_nav,
)

full_df = get_cached_dataset()
include_syn = st.session_state.get("include_synthetic", True)
df = render_top_nav("Home", full_df, include_synthetic=include_syn)

render_page_header(
    "Discover Tamil Music Through Data",
    "Explore Tamil songs, music directors, singers, genres, and the evolution of Tamil music through interactive analytics.",
    accent_word="Tamil Music",
)

spectrum_path = Path(__file__).resolve().parent.parent / "assets" / "images" / "hero_intelligence.svg"
if spectrum_path.exists():
    st.image(str(spectrum_path), use_container_width=True)

kpis = compute_kpis(df)
render_data_provenance_banner(kpis["verified_count"], kpis["synthetic_count"])

c1, c2, c3, c4, c5 = st.columns(5)
with c1:
    st.markdown(render_kpi_card("Total Songs", f"{kpis['total_songs']:,}", "Active catalog", ACCENT_EMERALD), unsafe_allow_html=True)
with c2:
    st.markdown(render_kpi_card("Total Artists", f"{kpis['total_artists']:,}", "Primary credited", ACCENT_CYAN), unsafe_allow_html=True)
with c3:
    st.markdown(render_kpi_card("Music Directors", f"{kpis['total_directors']:,}", "Composers", ACCENT_EMERALD), unsafe_allow_html=True)
with c4:
    st.markdown(render_kpi_card("Total Singers", f"{kpis['total_singers']:,}", "Unique vocalists", ACCENT_CYAN), unsafe_allow_html=True)
with c5:
    st.markdown(render_kpi_card("Years Covered", kpis["year_coverage"], f"{kpis['total_albums']:,} albums", ACCENT_EMERALD), unsafe_allow_html=True)

if df.empty:
    st.warning("No records match the current search or decade filter.")
    render_footer()
    st.stop()

col1, col2 = st.columns([1.35, 1])
with col1:
    dec_df = decade_summary(df)
    fig_dec = px.area(dec_df, x="decade", y="song_count", markers=True, color_discrete_sequence=[ACCENT_EMERALD])
    render_chart_container(fig_dec, "1. Tamil Music Through the Decades", "Song volume by release decade in the active catalog")

with col2:
    gen_df = genre_distribution(df)
    fig_gen = px.pie(gen_df, names="genre", values="song_count", hole=0.55, color_discrete_sequence=PALETTE)
    fig_gen.update_traces(textposition="inside", textinfo="percent+label")
    render_chart_container(fig_gen, "2. Songs by Genre", "Catalog share across Tamil music genres")

col3, col4 = st.columns(2)
with col3:
    dirs_df = top_music_directors(df, top_n=10)
    fig_dirs = px.bar(
        dirs_df.sort_values("song_count"),
        x="song_count",
        y="music_director",
        orientation="h",
        color_discrete_sequence=[ACCENT_EMERALD],
    )
    render_chart_container(fig_dirs, "3. Most Represented Music Directors", "Top 10 composers by track count")

with col4:
    sg_df = top_singers(df, top_n=10)
    fig_sg = px.bar(
        sg_df.sort_values("song_count"),
        x="song_count",
        y="singer",
        orientation="h",
        color_discrete_sequence=[ACCENT_CYAN],
    )
    render_chart_container(fig_sg, "4. Most Represented Singers", "Top 10 credited vocalists")

dur_valid = df.dropna(subset=["duration_minutes"])
fig_dur = px.histogram(dur_valid, x="duration_minutes", nbins=36, color_discrete_sequence=[ACCENT_EMERALD])
render_chart_container(fig_dur, "5. Song Duration Distribution (Minutes)", "Distribution across tracks with verified or simulated durations", height=340)

render_footer()
