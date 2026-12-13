"""Page 9: Data Explorer — Search, Sort, Paginate, Select Columns & Export CSV."""

from __future__ import annotations

import streamlit as st

from src.analytics import compute_kpis, filter_dataset
from src.chart_utils import ACCENT_CYAN, ACCENT_EMERALD, render_kpi_card
from src.components import (
    get_cached_dataset,
    render_footer,
    render_page_header,
    render_top_nav,
)
from src.data_cleaner import split_singers

full_df = get_cached_dataset()
include_syn = st.session_state.get("include_synthetic", True)
df = render_top_nav("Data Explorer", full_df, include_synthetic=include_syn)

render_page_header(
    "Data Explorer",
    "Inspect raw & cleaned records, audit missing values, customize columns, paginate, and export filtered CSVs.",
    accent_word="Explorer",
)

kpis = compute_kpis(df)
missing_total = int(df.isna().sum().sum())
unique_genres = int(df["genre"].dropna().nunique())

c1, c2, c3, c4, c5 = st.columns(5)
with c1:
    st.markdown(render_kpi_card("Total Records", f"{kpis['total_songs']:,}", accent=ACCENT_EMERALD), unsafe_allow_html=True)
with c2:
    st.markdown(render_kpi_card("Missing Cells", f"{missing_total:,}", "Preserved honestly", ACCENT_CYAN), unsafe_allow_html=True)
with c3:
    st.markdown(render_kpi_card("Unique Artists", f"{kpis['total_artists']:,}", accent=ACCENT_EMERALD), unsafe_allow_html=True)
with c4:
    st.markdown(render_kpi_card("Unique Genres", f"{unique_genres:,}", accent=ACCENT_CYAN), unsafe_allow_html=True)
with c5:
    st.markdown(render_kpi_card("Coverage", kpis["year_coverage"], accent=ACCENT_EMERALD), unsafe_allow_html=True)

with st.expander("Filter & Sort Controls", expanded=True):
    f1, f2, f3, f4 = st.columns(4)
    with f1:
        q_song = st.text_input("Search Song / Movie", key="de_song")
    with f2:
        q_art = st.text_input("Search Artist / Director", key="de_art")
    with f3:
        sel_dirs = st.multiselect("Music Director", sorted(df["music_director"].dropna().unique().tolist()), key="de_dirs")
    with f4:
        sel_genres = st.multiselect("Genre", sorted(df["genre"].dropna().unique().tolist()), key="de_genres")

    f5, f6, f7 = st.columns(3)
    with f5:
        sel_singers = st.multiselect("Singer", sorted(split_singers(df["singers"]).unique().tolist()), key="de_singers")
    with f6:
        sort_col = st.selectbox("Sort By", ["release_year", "song_name_english", "music_director", "duration_seconds", "popularity_score"], index=0)
    with f7:
        sort_asc = st.radio("Sort Order", ["Descending", "Ascending"], horizontal=True) == "Ascending"

filtered = filter_dataset(
    df,
    song_query=q_song,
    artist_query=q_art,
    directors=sel_dirs or None,
    singers=sel_singers or None,
    genres=sel_genres or None,
    include_synthetic=include_syn,
).sort_values(sort_col, ascending=sort_asc, na_position="last")

default_cols = [
    "song_id",
    "song_name_english",
    "song_name_tamil",
    "movie_name",
    "music_director",
    "singers",
    "release_year",
    "genre",
    "duration_seconds",
    "source",
    "metadata_status",
]
selected_cols = st.multiselect(
    "Select Columns to Display",
    options=list(filtered.columns),
    default=[c for c in default_cols if c in filtered.columns],
)

if not selected_cols:
    selected_cols = ["song_id", "song_name_english"]

# Pagination
p_col1, p_col2, p_col3 = st.columns([1, 1, 2])
with p_col1:
    page_size = st.selectbox("Rows per page", [25, 50, 100, 250], index=1)
total_pages = max(1, (len(filtered) - 1) // page_size + 1)
with p_col2:
    page_num = st.number_input("Page", min_value=1, max_value=total_pages, value=1, step=1)
with p_col3:
    csv_bytes = filtered[selected_cols].to_csv(index=False, encoding="utf-8-sig").encode("utf-8-sig")
    st.download_button(
        label=f"⬇️ Download Filtered CSV ({len(filtered):,} rows)",
        data=csv_bytes,
        file_name="gopi_tamil_music_filtered.csv",
        mime="text/csv",
    )

start = (page_num - 1) * page_size
st.dataframe(filtered[selected_cols].iloc[start : start + page_size], use_container_width=True, height=480, hide_index=True)
st.caption(f"Showing rows {start + 1}–{min(start + page_size, len(filtered))} of {len(filtered):,} (Page {page_num}/{total_pages})")

render_footer()
