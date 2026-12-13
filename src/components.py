"""Reusable UI components for GOPI - TAMIL MUSIC INTELLIGENCE."""

from __future__ import annotations

import html
from pathlib import Path
from typing import Any

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from src.analytics import filter_dataset
from src.chart_utils import ACCENT_CYAN, ACCENT_EMERALD, render_kpi_card, style_plotly
from src.data_loader import load_dataset

ROOT_DIR = Path(__file__).resolve().parent.parent
CSS_PATH = ROOT_DIR / "assets" / "css" / "theme.css"
LOGO_PATH = ROOT_DIR / "assets" / "images" / "gopi_logo.svg"


@st.cache_data(show_spinner="Loading Tamil music intelligence dataset...")
def get_cached_dataset() -> pd.DataFrame:
    """Load and cache the full Tamil music dataset."""
    return load_dataset()


def inject_design_system() -> None:
    """Load custom CSS and Tamil Unicode fonts."""
    if CSS_PATH.exists():
        st.markdown(f"<style>{CSS_PATH.read_text(encoding='utf-8')}</style>", unsafe_allow_html=True)


def render_sidebar(full_df: pd.DataFrame) -> bool:
    """Render the compact brand header and dataset scope control in the sidebar."""
    with st.sidebar:
        if LOGO_PATH.exists():
            st.image(str(LOGO_PATH), use_container_width=True)
        st.markdown(
            """
            <div class="gopi-brand-box">
                <div class="gopi-brand-name">GOPI</div>
                <div class="gopi-brand-sub">Tamil Music Intelligence</div>
                <div class="gopi-brand-tag">Explore. Analyze. Discover Tamil Music.</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        include_syn = st.toggle(
            "Include Synthetic Demo Rows",
            value=st.session_state.get("include_synthetic", True),
            key="include_synthetic",
            help="Toggle off to inspect only verified public metadata (Wikidata & MusicBrainz).",
        )
        verified_n = int((~full_df["is_synthetic"]).sum()) if "is_synthetic" in full_df.columns else len(full_df)
        syn_n = len(full_df) - verified_n
        st.caption(f"Catalog: **{verified_n:,}** verified • **{syn_n:,}** synthetic demo")
    return include_syn


def render_top_nav(
    page_title: str,
    full_df: pd.DataFrame,
    include_synthetic: bool = True,
    show_filters: bool = True,
) -> pd.DataFrame:
    """Render the top navigation bar with page title, global search, decade filter, and dataset info."""
    base_df = full_df if include_synthetic else full_df[~full_df["is_synthetic"]]

    if show_filters:
        c_title, c_search, c_decade = st.columns([2.2, 2.0, 1.3])
        with c_title:
            st.markdown(
                f"<div style='padding-top:6px;'><span style='font-size:1.15rem;font-weight:700;color:#FFFFFF;'>{html.escape(page_title)}</span>"
                f"<br><span style='font-size:0.75rem;color:#A7B0BA;'>Creator: Gopi &bull; GOPI Analytics</span></div>",
                unsafe_allow_html=True,
            )
        with c_search:
            global_q = st.text_input(
                "Global Search",
                value=st.session_state.get("global_search", ""),
                placeholder="Search song, Tamil title, movie, director, or singer...",
                label_visibility="collapsed",
                key="global_search_input",
            )
            st.session_state["global_search"] = global_q
        with c_decade:
            decades = sorted(base_df["decade"].dropna().unique().tolist())
            selected_decade = st.selectbox(
                "Decade",
                options=["All Decades"] + decades,
                index=0,
                label_visibility="collapsed",
                key="global_decade_select",
            )
    else:
        global_q = ""
        selected_decade = "All Decades"

    filtered = base_df.copy()
    if global_q.strip():
        filtered = filter_dataset(filtered, song_query=global_q)
        # Also match artist/director/singer if song_query alone missed
        artist_hits = filter_dataset(base_df, artist_query=global_q)
        if not artist_hits.empty:
            filtered = pd.concat([filtered, artist_hits]).drop_duplicates(subset=["song_id"])

    if selected_decade != "All Decades":
        filtered = filtered[filtered["decade"] == selected_decade]

    verified_active = int((~filtered["is_synthetic"]).sum()) if "is_synthetic" in filtered.columns else len(filtered)
    st.markdown(
        f"""
        <div class="top-nav-shell">
            <div class="top-nav-title">{html.escape(page_title)}</div>
            <div class="top-nav-meta">
                <span class="nav-pill nav-pill-accent">{len(filtered):,} / {len(full_df):,} Tracks</span>
                <span class="nav-pill">Verified: {verified_active:,}</span>
                <span class="nav-pill">Decade: {html.escape(selected_decade)}</span>
                <span class="nav-pill">Creator: Gopi</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    return filtered


def render_page_header(title: str, description: str, accent_word: str = "") -> None:
    """Render a clean, modern hero/page header."""
    if accent_word and accent_word in title:
        formatted_title = title.replace(accent_word, f'<span class="gopi-hero-accent">{html.escape(accent_word)}</span>')
    else:
        formatted_title = f'<span class="gopi-hero-accent">{html.escape(title)}</span>'
    st.markdown(
        f"""
        <div class="gopi-hero">
            <div class="gopi-hero-title">{formatted_title}</div>
            <div class="gopi-hero-desc">{html.escape(description)}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_chart_container(
    fig: go.Figure | None,
    title: str,
    subtitle: str = "",
    height: int = 400,
    empty_msg: str = "No records match the current filters.",
) -> None:
    """Render a Plotly figure inside a consistent dark card container with empty-state handling."""
    if fig is None or len(fig.data) == 0:
        st.info(empty_msg)
        return
    if subtitle:
        st.markdown(f"<div class='chart-sub'>{html.escape(subtitle)}</div>", unsafe_allow_html=True)
    st.plotly_chart(style_plotly(fig, title=title, height=height), use_container_width=True)


def _clean_text(val: Any, fallback: str = "N/A") -> str:
    """Safely convert a pandas/scalar value to string without 'nan' or '<NA>'."""
    if val is None or pd.isna(val):
        return fallback
    s = str(val).strip()
    return s if s and s.lower() not in ("nan", "<na>", "none") else fallback


def render_song_card(row: pd.Series, extra_badge: str | None = None) -> None:
    """Render a modern song card with typography-based abstract artwork and Tamil Unicode support."""
    en_title = _clean_text(row.get("song_name_english"), "Untitled Track")
    ta_str = _clean_text(row.get("song_name_tamil"), "")

    movie = _clean_text(row.get("movie_name"), _clean_text(row.get("album_name"), "Unknown Album"))
    director = _clean_text(row.get("music_director"), "N/A")
    singers = _clean_text(row.get("singers"), "N/A")
    year = str(int(row["release_year"])) if pd.notna(row.get("release_year")) else "N/A"
    genre = _clean_text(row.get("genre"), "Tamil Music")
    dur = (
        f"{int(row['duration_seconds'] // 60)}:{int(row['duration_seconds'] % 60):02d}"
        if pd.notna(row.get("duration_seconds"))
        else "N/A"
    )
    source = _clean_text(row.get("source"), "Unknown")
    is_syn = bool(row.get("is_synthetic", False))

    initials = "".join([w[0].upper() for w in en_title.split()[:2] if w and w[0].isalnum()]) or "TM"
    ta_html = f'<div class="song-title-ta">{html.escape(ta_str)}</div>' if ta_str else ""
    prov_cls = "badge-synthetic" if is_syn else "badge-verified"
    extra_html = f'<span class="badge badge-verified">{html.escape(extra_badge)}</span>' if extra_badge else ""

    # Flush-left single-line HTML prevents Markdown from interpreting 4-space indentation as <pre><code>
    card_html = (
        f'<div class="song-card">'
        f'<div class="song-art">{html.escape(initials)}</div>'
        f'<div class="song-body">'
        f'{ta_html}'
        f'<div class="song-title-en">{html.escape(en_title)}</div>'
        f'<div class="song-meta"><b>Movie/Album:</b> {html.escape(movie)} &bull; '
        f'<b>Composer:</b> {html.escape(director)} &bull; '
        f'<b>Singer(s):</b> {html.escape(singers)}</div>'
        f'<div class="song-badges">'
        f'<span class="badge">{html.escape(year)}</span>'
        f'<span class="badge">{html.escape(genre)}</span>'
        f'<span class="badge">⏱ {html.escape(dur)}</span>'
        f'<span class="badge {prov_cls}">{html.escape(source)}</span>'
        f'{extra_html}'
        f'</div></div></div>'
    )
    st.markdown(card_html, unsafe_allow_html=True)


def render_artist_card(name: str, role: str, stats: dict[str, Any], accent: str = ACCENT_EMERALD) -> None:
    """Render an artist/composer intelligence profile card."""
    st.markdown(
        f"""
        <div class="artist-card" style="border-top-color: {accent};">
            <div class="artist-name">{html.escape(name)}</div>
            <div class="artist-sub">{html.escape(role)} &bull; Active: {html.escape(str(stats.get('year_span', 'N/A')))}</div>
            <div class="song-badges" style="margin-top:0.65rem;">
                <span class="badge badge-verified">{stats.get('song_count', 0):,} Songs</span>
                <span class="badge">{stats.get('album_count', 0):,} Albums</span>
                <span class="badge">Top Genre: {html.escape(str(stats.get('top_genre', 'N/A')))}</span>
                <span class="badge">Avg Dur: {stats.get('avg_duration_min', 'N/A')} min</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_footer() -> None:
    """Render the platform footer."""
    st.markdown(
        """
        <div class="gopi-footer">
            <div><b>GOPI – TAMIL MUSIC INTELLIGENCE</b> &bull; Explore. Analyze. Discover Tamil Music.</div>
            <div>Creator: <b>Gopi</b> &bull; Built with Python, SQL, Scikit-learn &amp; Streamlit</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
