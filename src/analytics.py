"""General overview, genre, release-year, album, and duration analytics."""

from __future__ import annotations

from typing import Any

import pandas as pd

from src.data_cleaner import split_singers
from src.data_loader import run_sql_query


def compute_kpis(df: pd.DataFrame) -> dict[str, Any]:
    """Compute top-level KPI metrics for the filtered dataset."""
    total_songs = len(df)
    total_artists = int(df["primary_artist"].dropna().nunique())
    total_directors = int(df["music_director"].dropna().nunique())
    total_singers = int(split_singers(df["singers"]).nunique()) if "singers" in df.columns else 0
    total_albums = int(df["album_name"].dropna().nunique())
    total_movies = int(df["movie_name"].dropna().nunique())

    years = df["release_year"].dropna()
    min_year = int(years.min()) if not years.empty else None
    max_year = int(years.max()) if not years.empty else None
    year_coverage = f"{min_year}–{max_year}" if min_year and max_year else "N/A"

    avg_dur = df["duration_seconds"].dropna().mean()
    avg_dur_min = round(float(avg_dur) / 60.0, 2) if pd.notna(avg_dur) else None

    verified_count = int((~df["is_synthetic"]).sum()) if "is_synthetic" in df.columns else total_songs
    synthetic_count = total_songs - verified_count

    return {
        "total_songs": total_songs,
        "total_artists": total_artists,
        "total_directors": total_directors,
        "total_singers": total_singers,
        "total_albums": total_albums,
        "total_movies": total_movies,
        "year_coverage": year_coverage,
        "min_year": min_year,
        "max_year": max_year,
        "avg_duration_min": avg_dur_min,
        "verified_count": verified_count,
        "synthetic_count": synthetic_count,
    }


def genre_distribution(df: pd.DataFrame) -> pd.DataFrame:
    """Compute song counts and percentage share by genre via SQL."""
    if df.empty:
        return pd.DataFrame(columns=["genre", "song_count", "share_pct"])
    res = run_sql_query(
        df,
        """
        SELECT
            COALESCE(genre, 'Unspecified') AS genre,
            COUNT(*) AS song_count
        FROM tamil_songs
        GROUP BY COALESCE(genre, 'Unspecified')
        ORDER BY song_count DESC
        """,
    )
    total = res["song_count"].sum()
    res["share_pct"] = (res["song_count"] / total * 100).round(2) if total else 0.0
    return res


def release_year_trends(df: pd.DataFrame) -> pd.DataFrame:
    """Aggregate song, album, and music director counts per release year."""
    valid = df.dropna(subset=["release_year"])
    if valid.empty:
        return pd.DataFrame(columns=["release_year", "song_count", "album_count", "director_count"])
    return (
        valid.groupby("release_year", as_index=False)
        .agg(
            song_count=("song_id", "count"),
            album_count=("album_name", "nunique"),
            director_count=("music_director", "nunique"),
            avg_duration_sec=("duration_seconds", "mean"),
        )
        .sort_values("release_year")
    )


def decade_genre_evolution(df: pd.DataFrame) -> pd.DataFrame:
    """Aggregate song counts by decade and genre."""
    valid = df.dropna(subset=["decade", "genre"])
    if valid.empty:
        return pd.DataFrame(columns=["decade", "genre", "song_count"])
    return (
        valid.groupby(["decade", "genre"], as_index=False)["song_id"]
        .count()
        .rename(columns={"song_id": "song_count"})
        .sort_values(["decade", "song_count"], ascending=[True, False])
    )


def duration_summary(df: pd.DataFrame) -> dict[str, float | None]:
    """Compute summary statistics for song duration in seconds."""
    s = df["duration_seconds"].dropna()
    if s.empty:
        return {"mean": None, "median": None, "min": None, "max": None, "std": None}
    return {
        "mean": round(float(s.mean()), 1),
        "median": round(float(s.median()), 1),
        "min": round(float(s.min()), 1),
        "max": round(float(s.max()), 1),
        "std": round(float(s.std()), 1),
    }


def movie_album_summary(df: pd.DataFrame, top_n: int = 20) -> pd.DataFrame:
    """Summarize songs per movie/album with primary music director and release year."""
    valid = df.dropna(subset=["movie_name"])
    if valid.empty:
        return pd.DataFrame(
            columns=["movie_name", "song_count", "music_director", "release_year", "avg_duration_min"]
        )
    grouped = (
        valid.groupby("movie_name", as_index=False)
        .agg(
            song_count=("song_id", "count"),
            music_director=("music_director", lambda x: x.dropna().mode().iloc[0] if not x.dropna().empty else "N/A"),
            release_year=("release_year", "min"),
            avg_duration_min=("duration_minutes", "mean"),
        )
        .sort_values("song_count", ascending=False)
        .head(top_n)
    )
    grouped["avg_duration_min"] = grouped["avg_duration_min"].round(2)
    return grouped


def filter_dataset(
    df: pd.DataFrame,
    song_query: str = "",
    artist_query: str = "",
    year_range: tuple[int, int] | None = None,
    directors: list[str] | None = None,
    singers: list[str] | None = None,
    genres: list[str] | None = None,
    include_synthetic: bool = True,
) -> pd.DataFrame:
    """Apply multi-criteria interactive filters to the Tamil music dataset."""
    out = df.copy()

    if not include_synthetic and "is_synthetic" in out.columns:
        out = out[~out["is_synthetic"]]

    if song_query.strip():
        q = song_query.strip().lower()
        en_match = out["song_name_english"].fillna("").str.lower().str.contains(q, regex=False)
        ta_match = out["song_name_tamil"].fillna("").str.lower().str.contains(q, regex=False)
        mv_match = out["movie_name"].fillna("").str.lower().str.contains(q, regex=False)
        out = out[en_match | ta_match | mv_match]

    if artist_query.strip():
        q = artist_query.strip().lower()
        pa_match = out["primary_artist"].fillna("").str.lower().str.contains(q, regex=False)
        md_match = out["music_director"].fillna("").str.lower().str.contains(q, regex=False)
        sg_match = out["singers"].fillna("").str.lower().str.contains(q, regex=False)
        out = out[pa_match | md_match | sg_match]

    if year_range is not None:
        y_min, y_max = year_range
        out = out[out["release_year"].isna() | ((out["release_year"] >= y_min) & (out["release_year"] <= y_max))]

    if directors:
        out = out[out["music_director"].isin(directors)]

    if singers:
        pattern = "|".join([s.replace(".", r"\.") for s in singers])
        out = out[out["singers"].fillna("").str.contains(pattern, case=False, regex=True)]

    if genres:
        out = out[out["genre"].isin(genres)]

    return out


def decade_summary(df: pd.DataFrame) -> pd.DataFrame:
    """Summarize songs, directors, albums, and average duration by decade."""
    valid = df.dropna(subset=["decade"]).copy()
    if valid.empty:
        return pd.DataFrame(columns=["decade", "song_count", "album_count", "director_count", "avg_duration_min"])
    res = (
        valid.groupby("decade", as_index=False)
        .agg(
            song_count=("song_id", "count"),
            album_count=("album_name", "nunique"),
            director_count=("music_director", "nunique"),
            avg_duration_min=("duration_minutes", "mean"),
        )
        .sort_values("decade")
    )
    res["avg_duration_min"] = res["avg_duration_min"].round(2)
    return res


def genre_intelligence_summary(df: pd.DataFrame) -> pd.DataFrame:
    """Compute consistent genre-level metrics without mixing broad genres and subgenres."""
    if df.empty:
        return pd.DataFrame(
            columns=["genre", "song_count", "share_pct", "avg_duration_min", "director_count", "subgenre_count"]
        )
    valid = df.copy()
    valid["genre_clean"] = valid["genre"].fillna("Unspecified")
    grouped = (
        valid.groupby("genre_clean", as_index=False)
        .agg(
            song_count=("song_id", "count"),
            avg_duration_min=("duration_minutes", "mean"),
            director_count=("music_director", "nunique"),
            subgenre_count=("subgenre", "nunique"),
        )
        .rename(columns={"genre_clean": "genre"})
        .sort_values("song_count", ascending=False)
    )
    total = grouped["song_count"].sum()
    grouped["share_pct"] = (grouped["song_count"] / total * 100).round(2) if total else 0.0
    grouped["avg_duration_min"] = grouped["avg_duration_min"].round(2)
    return grouped
