"""GOPI - TAMIL MUSIC INTELLIGENCE dark-mode chart theme and helpers."""

from __future__ import annotations

import matplotlib.pyplot as plt
import plotly.graph_objects as go
import streamlit as st

BG_PRIMARY = "#080B10"
BG_SECONDARY = "#101720"
BG_CARD = "#151F29"
BORDER_COLOR = "#263442"
ACCENT_EMERALD = "#16D68A"
ACCENT_CYAN = "#00C9D8"
TEXT_PRIMARY = "#FFFFFF"
TEXT_SECONDARY = "#A7B0BA"

# Backwards-compatible aliases for notebook / existing imports
BG_CHARCOAL = BG_PRIMARY
SURFACE_CARD = BG_CARD
SURFACE_BORDER = BORDER_COLOR
ACCENT_GREEN = ACCENT_EMERALD
TEXT_MUTED = TEXT_SECONDARY

PALETTE = [
    "#16D68A",
    "#00C9D8",
    "#34D399",
    "#38BDF8",
    "#818CF8",
    "#F59E0B",
    "#FB7185",
    "#2DD4BF",
]


def style_plotly(fig: go.Figure, title: str = "", height: int = 410) -> go.Figure:
    """Apply the GOPI Tamil Music Intelligence dark Plotly theme."""
    fig.update_layout(
        title=dict(
            text=title,
            font=dict(size=15, color=TEXT_PRIMARY, family="Inter, Noto Sans Tamil, sans-serif"),
            x=0.01,
        ),
        height=height,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor=BG_CARD,
        font=dict(color=TEXT_PRIMARY, family="Inter, Noto Sans Tamil, sans-serif", size=12),
        colorway=PALETTE,
        margin=dict(l=44, r=24, t=48, b=42),
        legend=dict(
            bgcolor="rgba(16,23,32,0.85)",
            bordercolor=BORDER_COLOR,
            borderwidth=1,
            font=dict(color=TEXT_PRIMARY, size=11),
        ),
        xaxis=dict(gridcolor="#1D2835", zerolinecolor=BORDER_COLOR),
        yaxis=dict(gridcolor="#1D2835", zerolinecolor=BORDER_COLOR),
    )
    return fig


def apply_matplotlib_dark_theme() -> None:
    """Configure Matplotlib/Seaborn for the dark theme."""
    plt.rcParams.update({
        "figure.facecolor": BG_CARD,
        "axes.facecolor": BG_CARD,
        "axes.edgecolor": BORDER_COLOR,
        "axes.labelcolor": TEXT_PRIMARY,
        "text.color": TEXT_PRIMARY,
        "xtick.color": TEXT_SECONDARY,
        "ytick.color": TEXT_SECONDARY,
        "grid.color": "#1D2835",
        "font.size": 10,
    })


def render_kpi_card(label: str, value: str, delta: str = "", accent: str = ACCENT_EMERALD) -> str:
    """Return HTML for a styled KPI metric card."""
    delta_html = f'<div class="kpi-delta">{delta}</div>' if delta else ""
    return f"""
    <div class="kpi-card" style="border-top: 3px solid {accent};">
        <div class="kpi-label">{label}</div>
        <div class="kpi-value">{value}</div>
        {delta_html}
    </div>
    """


def render_data_provenance_banner(verified_count: int, synthetic_count: int) -> None:
    """Display a transparent data provenance notice."""
    total = verified_count + synthetic_count
    st.markdown(
        f"""
        <div class="provenance-banner">
            <strong>Data Provenance:</strong> <b>{total:,}</b> active tracks
            (<b>{verified_count:,}</b> verified public metadata from Wikidata &amp; MusicBrainz;
            <b>{synthetic_count:,}</b> clearly labelled synthetic demonstration records).
            Audio characteristics are <b>simulated analytical estimates</b> — not measured DSP audio or streaming counts.
        </div>
        """,
        unsafe_allow_html=True,
    )
