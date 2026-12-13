"""Page 3: Tamil Music Evolution — Decade Timeline & Historical Trends."""

from __future__ import annotations

import plotly.express as px
import streamlit as st

from src.analytics import decade_genre_evolution, decade_summary, release_year_trends
from src.chart_utils import ACCENT_CYAN, ACCENT_EMERALD, PALETTE
from src.components import (
    get_cached_dataset,
    render_chart_container,
    render_footer,
    render_page_header,
    render_top_nav,
)
from src.data_cleaner import split_singers

TARGET_DECADES = ["1960s", "1970s", "1980s", "1990s", "2000s", "2010s", "2020s"]

full_df = get_cached_dataset()
include_syn = st.session_state.get("include_synthetic", True)
df = render_top_nav("Tamil Music Evolution", full_df, include_synthetic=include_syn)

render_page_header(
    "Tamil Music Evolution",
    "Explore how Tamil film and independent music evolved from the 1960s to the 2020s.",
    accent_word="Evolution",
)

st.info(
    "ℹ️ **Dataset Coverage Note:** Counts below reflect records present in this curated dataset "
    "(Wikidata, MusicBrainz, and optional synthetic demo rows) — not exhaustive industry-wide release totals."
)

dec_scope = df[df["decade"].isin(TARGET_DECADES)].copy()
if dec_scope.empty:
    st.warning("No records found for 1960s–2020s under the current filters.")
    render_footer()
    st.stop()

dec_df = decade_summary(dec_scope)
fig_dec = px.bar(
    dec_df,
    x="decade",
    y="song_count",
    color="director_count",
    text="song_count",
    color_continuous_scale=["#0E4D5C", "#16D68A"],
)
fig_dec.update_traces(textposition="outside")
render_chart_container(fig_dec, "Song Releases by Decade (1960s–2020s)", "Color intensity indicates distinct music directors represented")

col1, col2 = st.columns(2)
with col1:
    yr_df = release_year_trends(dec_scope)
    fig_yr = px.line(yr_df, x="release_year", y="song_count", markers=True, color_discrete_sequence=[ACCENT_CYAN])
    render_chart_container(fig_yr, "Year-by-Year Historical Timeline", "Annual track representation in dataset")

with col2:
    dec_gen = decade_genre_evolution(dec_scope)
    fig_gen = px.bar(dec_gen, x="decade", y="song_count", color="genre", barmode="stack", color_discrete_sequence=PALETTE)
    render_chart_container(fig_gen, "Genre Distribution Across Decades", "Stacked genre mix per decade")

col3, col4 = st.columns(2)
with col3:
    top_dirs = dec_scope["music_director"].dropna().value_counts().head(8).index.tolist()
    dir_dec = (
        dec_scope[dec_scope["music_director"].isin(top_dirs)]
        .groupby(["decade", "music_director"], as_index=False)["song_id"]
        .count()
        .rename(columns={"song_id": "song_count"})
        .sort_values("decade")
    )
    fig_dd = px.line(dir_dec, x="decade", y="song_count", color="music_director", markers=True, color_discrete_sequence=PALETTE)
    render_chart_container(fig_dd, "Music Director Contributions by Decade", "Top 8 composers across eras")

with col4:
    valid_sg = dec_scope.dropna(subset=["singers"]).copy()
    valid_sg["singer"] = valid_sg["singers"].astype(str).str.split(",")
    exp_sg = valid_sg.explode("singer")
    exp_sg["singer"] = exp_sg["singer"].str.strip()
    top_sgs = split_singers(dec_scope["singers"]).value_counts().head(8).index.tolist()
    sg_dec = (
        exp_sg[exp_sg["singer"].isin(top_sgs)]
        .groupby(["decade", "singer"], as_index=False)["song_id"]
        .count()
        .rename(columns={"song_id": "song_count"})
        .sort_values("decade")
    )
    fig_sd = px.line(sg_dec, x="decade", y="song_count", color="singer", markers=True, color_discrete_sequence=PALETTE)
    render_chart_container(fig_sd, "Singer Contributions by Decade", "Top 8 playback singers across eras")

render_footer()
