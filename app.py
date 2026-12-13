"""GOPI - TAMIL MUSIC INTELLIGENCE: Application Entry Point & Navigation Shell."""

from __future__ import annotations

import streamlit as st

from src.components import get_cached_dataset, inject_design_system, render_sidebar

st.set_page_config(
    page_title="GOPI – Tamil Music Intelligence",
    page_icon="🎵",
    layout="wide",
    initial_sidebar_state="expanded",
)

inject_design_system()
full_df = get_cached_dataset()
render_sidebar(full_df)

pages = [
    st.Page("views/home.py", title="Home", icon="🏠", default=True),
    st.Page("views/music_explorer.py", title="Music Explorer", icon="🎵"),
    st.Page("views/evolution.py", title="Tamil Music Evolution", icon="⏳"),
    st.Page("views/artist_intelligence.py", title="Artist Intelligence", icon="🎼"),
    st.Page("views/singer_analytics.py", title="Singer Analytics", icon="🎤"),
    st.Page("views/genre_intelligence.py", title="Genre Intelligence", icon="🏷️"),
    st.Page("views/music_characteristics.py", title="Music Characteristics", icon="🎛️"),
    st.Page("views/similar_songs.py", title="Similar Songs", icon="✨"),
    st.Page("views/data_explorer.py", title="Data Explorer", icon="🗂️"),
    st.Page("views/about.py", title="About", icon="ℹ️"),
]

nav = st.navigation(pages, position="sidebar")
nav.run()
