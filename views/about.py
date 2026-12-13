"""Page 10: About GOPI Tamil Music Intelligence."""

from __future__ import annotations

import streamlit as st

from src.analytics import compute_kpis
from src.components import (
    get_cached_dataset,
    render_footer,
    render_page_header,
    render_top_nav,
)

full_df = get_cached_dataset()
include_syn = st.session_state.get("include_synthetic", True)
df = render_top_nav("About", full_df, include_synthetic=include_syn, show_filters=False)
kpis = compute_kpis(full_df)

render_page_header(
    "About GOPI Tamil Music Intelligence",
    "Explore. Analyze. Discover Tamil Music. — Creator: Gopi • Brand: GOPI ANALYTICS",
    accent_word="GOPI",
)

col1, col2 = st.columns(2)
with col1:
    st.markdown(
        """
        <div class="section-card">
            <h4 style="color:#16D68A;margin-top:0;">Project Objectives</h4>
            <p style="color:#A7B0BA;line-height:1.6;">
                <b>GOPI – TAMIL MUSIC INTELLIGENCE</b> is an independent, data-driven Tamil music analytics
                and discovery platform. It unifies public musicological metadata, SQL-backed aggregations,
                statistical analysis, and machine learning into a modern dark-mode intelligence interface.
            </p>
            <h4 style="color:#00C9D8;">Technology Stack</h4>
            <ul style="color:#A7B0BA;line-height:1.6;">
                <li><b>Application &amp; UI:</b> Streamlit, Custom CSS, Noto Sans Tamil &amp; Inter typography</li>
                <li><b>Data &amp; SQL:</b> Python 3.13, Pandas, NumPy, SQLite SQL</li>
                <li><b>Visualization:</b> Plotly Express, Plotly Graph Objects, Matplotlib, Seaborn</li>
                <li><b>Machine Learning:</b> Scikit-learn (Cosine Similarity, K-Means Clustering, PCA, StandardScaler)</li>
                <li><b>EDA &amp; QA:</b> Jupyter Notebook, Pytest</li>
            </ul>
        </div>
        """,
        unsafe_allow_html=True,
    )

with col2:
    st.markdown(
        f"""
        <div class="section-card">
            <h4 style="color:#16D68A;margin-top:0;">Data Sources &amp; Provenance</h4>
            <ul style="color:#A7B0BA;line-height:1.6;">
                <li><b>Verified Public Metadata ({kpis['verified_count']:,} records):</b> Sourced from
                <b>Wikidata SPARQL</b> and <b>MusicBrainz API</b>. Real artist-song relationships and Tamil
                Unicode titles are preserved directly from upstream records.</li>
                <li><b>Synthetic Demonstration Records ({kpis['synthetic_count']:,} records):</b> Clearly
                tagged with <code>source = "Synthetic Demonstration"</code> and <code>[Synthetic]</code> titles
                to support 5,000+ track scale without fabricating factual artist-song claims.</li>
                <li><b>Simulated Audio Characteristics:</b> <code>tempo</code>, <code>energy</code>,
                <code>danceability</code>, <code>acousticness</code>, <code>instrumentalness</code>,
                <code>valence</code>, and <code>popularity_score</code> are simulated analytical estimates.</li>
            </ul>
            <h4 style="color:#00C9D8;">Analytical Methods &amp; Limitations</h4>
            <ul style="color:#A7B0BA;line-height:1.6;">
                <li>Content-based recommendations use Cosine Similarity over genre, composer, singer, and simulated audio features.</li>
                <li>No real-world Spotify streaming numbers or listener preferences are claimed or fabricated.</li>
                <li>Missing upstream metadata (e.g., lyricist, record label) is preserved as <code>NaN</code>.</li>
            </ul>
        </div>
        """,
        unsafe_allow_html=True,
    )

render_footer()
