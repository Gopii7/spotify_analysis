"""Page 7: Music Characteristics — Statistical & Correlation Analysis."""

from __future__ import annotations

import plotly.express as px
import streamlit as st

from src.chart_utils import ACCENT_CYAN, ACCENT_EMERALD, PALETTE
from src.components import (
    get_cached_dataset,
    render_chart_container,
    render_footer,
    render_page_header,
    render_top_nav,
)
from src.music_analysis import (
    AUDIO_FEATURE_COLS,
    characteristics_correlation,
    characteristics_summary,
)

full_df = get_cached_dataset()
include_syn = st.session_state.get("include_synthetic", True)
df = render_top_nav("Music Characteristics", full_df, include_synthetic=include_syn)

render_page_header(
    "Music Characteristics",
    "Statistical distributions, correlation heatmaps, scatter relationships, and genre box plots.",
    accent_word="Characteristics",
)

st.warning(
    "⚠️ **Simulated Analytical Estimates:** Public metadata sources (Wikidata & MusicBrainz) do not supply "
    "measured DSP audio descriptors. `tempo`, `energy`, `danceability`, `acousticness`, `instrumentalness`, "
    "and `valence` are **clearly labelled simulated estimates** — not genuine audio measurements."
)

if df.empty:
    st.warning("No records match the current filters.")
    render_footer()
    st.stop()

all_num_feats = AUDIO_FEATURE_COLS + ["duration_seconds"]
c1, c2, c3 = st.columns(3)
with c1:
    feat_x = st.selectbox("Primary Feature (Distribution & Scatter X)", all_num_feats, index=4)
with c2:
    feat_y = st.selectbox("Secondary Feature (Scatter Y)", all_num_feats, index=1)
with c3:
    box_feat = st.selectbox("Genre Box-Plot Feature", all_num_feats, index=0)

col1, col2 = st.columns(2)
with col1:
    corr_df = characteristics_correlation(df)
    fig_corr = px.imshow(
        corr_df,
        text_auto=".2f",
        color_continuous_scale=["#FB7185", "#151F29", "#16D68A"],
        zmin=-1,
        zmax=1,
        aspect="auto",
    )
    render_chart_container(fig_corr, "Feature Correlation Heatmap (Pearson r)")

with col2:
    dist_valid = df.dropna(subset=[feat_x])
    fig_hist = px.histogram(dist_valid, x=feat_x, nbins=36, color_discrete_sequence=[ACCENT_EMERALD])
    render_chart_container(fig_hist, f"{feat_x.replace('_', ' ').title()} Distribution")

col3, col4 = st.columns(2)
with col3:
    scat_valid = df.dropna(subset=[feat_x, feat_y, "genre"])
    scat_sample = scat_valid.sample(min(1500, len(scat_valid)), random_state=42) if not scat_valid.empty else scat_valid
    fig_scat = px.scatter(
        scat_sample,
        x=feat_x,
        y=feat_y,
        color="genre",
        hover_data=["song_name_english", "music_director"],
        color_discrete_sequence=PALETTE,
        opacity=0.72,
    )
    render_chart_container(fig_scat, f"{feat_x.title()} vs {feat_y.title()} (Sampled)")

with col4:
    box_valid = df.dropna(subset=[box_feat, "genre"])
    fig_box = px.box(box_valid, x="genre", y=box_feat, color="genre", color_discrete_sequence=PALETTE)
    fig_box.update_layout(showlegend=False)
    render_chart_container(fig_box, f"{box_feat.replace('_', ' ').title()} by Genre")

st.markdown("### Statistical Summary Table")
st.dataframe(characteristics_summary(df), use_container_width=True)

render_footer()
