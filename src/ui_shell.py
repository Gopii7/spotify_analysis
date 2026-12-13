"""Shared Streamlit UI shell: CSS injection, sidebar logo, and global filters."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import streamlit as st

from src.analytics import filter_dataset
from src.data_loader import load_dataset

ROOT_DIR = Path(__file__).resolve().parent.parent
CSS_PATH = ROOT_DIR / "assets" / "css" / "theme.css"
LOGO_PATH = ROOT_DIR / "assets" / "images" / "gopi_logo.svg"


@st.cache_data(show_spinner="Loading Tamil music dataset...")
def get_dataset() -> pd.DataFrame:
    """Cached dataset loader for Streamlit pages."""
    return load_dataset()


def inject_theme() -> None:
    """Inject custom dark-charcoal CSS and render sidebar branding."""
    if CSS_PATH.exists():
        st.markdown(f"<style>{CSS_PATH.read_text(encoding='utf-8')}</style>", unsafe_allow_html=True)

    with st.sidebar:
        if LOGO_PATH.exists():
            st.image(str(LOGO_PATH), use_container_width=True)
        st.markdown(
            "<div style='color:#9CA3AF;font-size:0.78rem;margin-bottom:0.8rem;'>"
            "Explore Tamil Music Through Data.<br>Creator: <b>Gopi</b></div>",
            unsafe_allow_html=True,
        )
        st.divider()


def render_global_filters(df: pd.DataFrame) -> pd.DataFrame:
    """Render sidebar global filters and return the filtered DataFrame."""
    with st.sidebar:
        st.markdown("### Global Filters")
        include_syn = st.toggle("Include Synthetic Demo Rows", value=True)

        years = df["release_year"].dropna()
        if not years.empty:
            y_min, y_max = int(years.min()), int(years.max())
            year_range = st.slider("Release Year", min_value=y_min, max_value=y_max, value=(y_min, y_max))
        else:
            year_range = None

        all_directors = sorted(df["music_director"].dropna().unique().tolist())
        selected_directors = st.multiselect("Music Director", options=all_directors, default=[])

        all_genres = sorted(df["genre"].dropna().unique().tolist())
        selected_genres = st.multiselect("Genre", options=all_genres, default=[])

        filtered = filter_dataset(
            df,
            year_range=year_range,
            directors=selected_directors or None,
            genres=selected_genres or None,
            include_synthetic=include_syn,
        )
        st.caption(f"Active records: **{len(filtered):,}** / {len(df):,}")
        return filtered


def render_page_hero(title: str, subtitle: str) -> None:
    """Render a consistent styled page header."""
    st.markdown(
        f"""
        <div class="gopi-hero">
            <div class="gopi-hero-title">{title}</div>
            <div class="gopi-hero-sub">{subtitle}</div>
            <div class="gopi-hero-tagline">GOPI ANALYTICS &bull; Explore Tamil Music Through Data.</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
