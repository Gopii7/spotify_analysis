"""Artist, music director, singer, collaboration, and similarity analytics."""

from __future__ import annotations

import pandas as pd
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.preprocessing import StandardScaler

from src.data_cleaner import split_singers


def top_music_directors(df: pd.DataFrame, top_n: int = 15) -> pd.DataFrame:
    """Rank music directors by song count, album count, and active year span."""
    valid = df.dropna(subset=["music_director"])
    if valid.empty:
        return pd.DataFrame(
            columns=["music_director", "song_count", "album_count", "first_year", "last_year", "avg_duration_min"]
        )
    res = (
        valid.groupby("music_director", as_index=False)
        .agg(
            song_count=("song_id", "count"),
            album_count=("album_name", "nunique"),
            first_year=("release_year", "min"),
            last_year=("release_year", "max"),
            avg_duration_min=("duration_minutes", "mean"),
        )
        .sort_values("song_count", ascending=False)
        .head(top_n)
    )
    res["avg_duration_min"] = res["avg_duration_min"].round(2)
    return res


def top_singers(df: pd.DataFrame, top_n: int = 15) -> pd.DataFrame:
    """Rank individual singers by credited song appearances."""
    singers = split_singers(df["singers"])
    if singers.empty:
        return pd.DataFrame(columns=["singer", "song_count"])
    counts = singers.value_counts().head(top_n).reset_index()
    counts.columns = ["singer", "song_count"]
    return counts


def director_singer_collaborations(df: pd.DataFrame, top_n: int = 20) -> pd.DataFrame:
    """Compute top (music_director, singer) collaboration pairs."""
    valid = df.dropna(subset=["music_director", "singers"]).copy()
    if valid.empty:
        return pd.DataFrame(columns=["music_director", "singer", "collaboration_count"])
    valid["singer"] = valid["singers"].astype(str).str.split(",")
    exploded = valid.explode("singer")
    exploded["singer"] = exploded["singer"].str.strip()
    exploded = exploded[exploded["singer"] != ""]
    if exploded.empty:
        return pd.DataFrame(columns=["music_director", "singer", "collaboration_count"])
    pairs = (
        exploded.groupby(["music_director", "singer"], as_index=False)["song_id"]
        .count()
        .rename(columns={"song_id": "collaboration_count"})
        .sort_values("collaboration_count", ascending=False)
        .head(top_n)
    )
    return pairs


def director_activity_by_year(df: pd.DataFrame, top_n_directors: int = 8) -> pd.DataFrame:
    """Track release counts by year for the top N music directors."""
    valid = df.dropna(subset=["music_director", "release_year"])
    if valid.empty:
        return pd.DataFrame(columns=["release_year", "music_director", "song_count"])
    top_dirs = valid["music_director"].value_counts().head(top_n_directors).index.tolist()
    sub = valid[valid["music_director"].isin(top_dirs)]
    return (
        sub.groupby(["release_year", "music_director"], as_index=False)["song_id"]
        .count()
        .rename(columns={"song_id": "song_count"})
        .sort_values("release_year")
    )


def compute_artist_similarity(df: pd.DataFrame, min_songs: int = 10) -> pd.DataFrame:
    """Compute pairwise cosine similarity across music directors using feature profiles.

    Uses simulated audio characteristics and duration to compare stylistic profiles.
    """
    feature_cols = [
        "danceability",
        "energy",
        "acousticness",
        "instrumentalness",
        "tempo",
        "valence",
        "duration_seconds",
    ]
    valid = df.dropna(subset=["music_director"]).copy()
    counts = valid["music_director"].value_counts()
    eligible = counts[counts >= min_songs].index.tolist()
    if len(eligible) < 2:
        return pd.DataFrame()

    profiles = (
        valid[valid["music_director"].isin(eligible)]
        .groupby("music_director")[feature_cols]
        .mean()
        .dropna()
    )
    if len(profiles) < 2:
        return pd.DataFrame()

    scaled = StandardScaler().fit_transform(profiles.values)
    sim_matrix = cosine_similarity(scaled)
    return pd.DataFrame(sim_matrix, index=profiles.index, columns=profiles.index).round(3)


def _summarize_director(df: pd.DataFrame, director: str) -> dict:
    sub = df[df["music_director"] == director]
    years = sub["release_year"].dropna()
    top_genre = sub["genre"].dropna().mode().iloc[0] if not sub["genre"].dropna().empty else "N/A"
    sgs = split_singers(sub["singers"])
    top_singer = sgs.value_counts().index[0] if not sgs.empty else "N/A"
    avg_dur = sub["duration_minutes"].dropna().mean()
    return {
        "music_director": director,
        "song_count": int(len(sub)),
        "album_count": int(sub["album_name"].dropna().nunique()),
        "year_span": f"{int(years.min())}–{int(years.max())}" if not years.empty else "N/A",
        "top_genre": top_genre,
        "top_collaborator": top_singer,
        "avg_duration_min": round(float(avg_dur), 2) if pd.notna(avg_dur) else None,
    }


def compare_two_music_directors(
    df: pd.DataFrame, dir_a: str, dir_b: str, verified_only: bool = True
) -> tuple[dict, dict, pd.DataFrame]:
    """Compare two music directors head-to-head and return decade breakdown."""
    scope = df[~df["is_synthetic"]] if (verified_only and "is_synthetic" in df.columns) else df
    stats_a = _summarize_director(scope, dir_a)
    stats_b = _summarize_director(scope, dir_b)

    dec_df = (
        scope[scope["music_director"].isin([dir_a, dir_b])]
        .dropna(subset=["decade"])
        .groupby(["decade", "music_director"], as_index=False)["song_id"]
        .count()
        .rename(columns={"song_id": "song_count"})
        .sort_values("decade")
    )
    return stats_a, stats_b, dec_df


def _summarize_singer(df: pd.DataFrame, singer: str) -> dict:
    pattern = rf"(?:^|,\s*){singer.replace('.', r'\.')}(?:\s*,|$)"
    sub = df[df["singers"].fillna("").str.contains(pattern, case=False, regex=True)]
    years = sub["release_year"].dropna()
    top_genre = sub["genre"].dropna().mode().iloc[0] if not sub["genre"].dropna().empty else "N/A"
    dirs = sub["music_director"].dropna()
    top_dir = dirs.value_counts().index[0] if not dirs.empty else "N/A"
    avg_dur = sub["duration_minutes"].dropna().mean()
    return {
        "singer": singer,
        "song_count": int(len(sub)),
        "album_count": int(sub["album_name"].dropna().nunique()),
        "year_span": f"{int(years.min())}–{int(years.max())}" if not years.empty else "N/A",
        "top_genre": top_genre,
        "top_director": top_dir,
        "avg_duration_min": round(float(avg_dur), 2) if pd.notna(avg_dur) else None,
    }


def compare_two_singers(
    df: pd.DataFrame, singer_a: str, singer_b: str, verified_only: bool = True
) -> tuple[dict, dict, pd.DataFrame]:
    """Compare two singers head-to-head and return decade breakdown."""
    scope = df[~df["is_synthetic"]] if (verified_only and "is_synthetic" in df.columns) else df
    stats_a = _summarize_singer(scope, singer_a)
    stats_b = _summarize_singer(scope, singer_b)

    rows = []
    for s_name in (singer_a, singer_b):
        pat = rf"(?:^|,\s*){s_name.replace('.', r'\.')}(?:\s*,|$)"
        sub = scope[scope["singers"].fillna("").str.contains(pat, case=False, regex=True)].dropna(subset=["decade"])
        if not sub.empty:
            grp = sub.groupby("decade", as_index=False)["song_id"].count().rename(columns={"song_id": "song_count"})
            grp["singer"] = s_name
            rows.append(grp)
    dec_df = pd.concat(rows, ignore_index=True).sort_values("decade") if rows else pd.DataFrame(columns=["decade", "song_count", "singer"])
    return stats_a, stats_b, dec_df
