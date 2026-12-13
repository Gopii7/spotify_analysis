"""Page 2: Music Explorer — Modern Card & Table Discovery Interface."""

from __future__ import annotations

import streamlit as st

from src.analytics import filter_dataset
from src.components import (
    get_cached_dataset,
    render_footer,
    render_page_header,
    render_song_card,
    render_top_nav,
)
from src.data_cleaner import split_singers

full_df = get_cached_dataset()
include_syn = st.session_state.get("include_synthetic", True)
df = render_top_nav("Music Explorer", full_df, include_synthetic=include_syn)

render_page_header(
    "Music Explorer",
    "Discover Tamil tracks by English or Tamil title, movie, music director, singer, release year, and genre.",
)

c1, c2, c3 = st.columns(3)
with c1:
    q_song = st.text_input("Search Song / Tamil Title / Movie", placeholder="e.g., தமிழ்த்தாய், Roja, Melody...")
with c2:
    q_artist = st.text_input("Search Artist / Music Director", placeholder="e.g., Ilaiyaraaja, Rahman, Chithra...")
with c3:
    view_mode = st.radio("View Mode", ["Modern Cards", "Interactive Table"], horizontal=True)

c4, c5, c6 = st.columns(3)
years = df["release_year"].dropna()
y_min, y_max = (int(years.min()), int(years.max())) if not years.empty else (1950, 2025)
with c4:
    if y_min < y_max:
        yr_range = st.slider("Release Year", min_value=y_min, max_value=y_max, value=(y_min, y_max))
    else:
        yr_range = (y_min, y_max)
        st.caption(f"Year: {y_min}")
with c5:
    sel_genres = st.multiselect("Filter by Genre", sorted(df["genre"].dropna().unique().tolist()))
with c6:
    sel_singers = st.multiselect("Filter by Singer", sorted(split_singers(df["singers"]).unique().tolist()))

filtered = filter_dataset(
    df,
    song_query=q_song,
    artist_query=q_artist,
    year_range=yr_range,
    singers=sel_singers or None,
    genres=sel_genres or None,
    include_synthetic=include_syn,
)

st.markdown(f"**{len(filtered):,}** songs found")

if filtered.empty:
    st.info("No songs match your search and filter criteria. Try broadening your query.")
elif view_mode == "Modern Cards":
    page_size = 18
    total_pages = max(1, (len(filtered) - 1) // page_size + 1)
    page_num = st.number_input("Page", min_value=1, max_value=total_pages, value=1, step=1)
    start = (page_num - 1) * page_size
    subset = filtered.iloc[start : start + page_size]

    left_col, right_col = st.columns(2)
    for idx, (_, row) in enumerate(subset.iterrows()):
        with (left_col if idx % 2 == 0 else right_col):
            render_song_card(row)
    st.caption(f"Showing {start + 1}–{min(start + page_size, len(filtered))} of {len(filtered):,} songs (Page {page_num}/{total_pages})")
else:
    cols = [
        "song_name_tamil",
        "song_name_english",
        "movie_name",
        "music_director",
        "singers",
        "release_year",
        "genre",
        "duration_seconds",
        "source",
    ]
    existing = [c for c in cols if c in filtered.columns]
    st.dataframe(filtered[existing], use_container_width=True, height=540, hide_index=True)

render_footer()
