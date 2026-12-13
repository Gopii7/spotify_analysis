"""Data validation and cleaning utilities for GOPI - TAMIL MUSIC ANALYTICS."""

from __future__ import annotations

import pandas as pd

REQUIRED_COLUMNS = [
    "song_id",
    "song_name_english",
    "song_name_tamil",
    "movie_name",
    "album_name",
    "primary_artist",
    "music_director",
    "singers",
    "lyricist",
    "release_year",
    "language",
    "genre",
    "subgenre",
    "duration_seconds",
    "label",
    "source",
    "popularity_score",
    "danceability",
    "energy",
    "acousticness",
    "instrumentalness",
    "tempo",
    "valence",
]

NUMERIC_COLUMNS = [
    "duration_seconds",
    "popularity_score",
    "danceability",
    "energy",
    "acousticness",
    "instrumentalness",
    "tempo",
    "valence",
]


def validate_schema(df: pd.DataFrame) -> None:
    """Validate that required dataset columns are present."""
    missing = [col for col in REQUIRED_COLUMNS if col not in df.columns]
    if missing:
        raise ValueError(f"Missing required columns: {missing}")


def clean_tamil_music_data(df: pd.DataFrame) -> pd.DataFrame:
    """Clean types, normalize text fields, and derive analytical helper columns."""
    cleaned = df.copy()

    # Strip whitespace in string columns while preserving NaN
    str_cols = [
        "song_id",
        "song_name_english",
        "song_name_tamil",
        "movie_name",
        "album_name",
        "primary_artist",
        "music_director",
        "singers",
        "lyricist",
        "language",
        "genre",
        "subgenre",
        "label",
        "source",
    ]
    for col in str_cols:
        if col in cleaned.columns:
            cleaned[col] = cleaned[col].apply(
                lambda x: x.strip() if isinstance(x, str) and x.strip() else pd.NA
            )

    # Numeric coercions
    cleaned["release_year"] = pd.to_numeric(cleaned["release_year"], errors="coerce").astype("Int64")
    for col in NUMERIC_COLUMNS:
        if col in cleaned.columns:
            cleaned[col] = pd.to_numeric(cleaned[col], errors="coerce")

    # Derived helper columns
    cleaned["duration_minutes"] = (cleaned["duration_seconds"] / 60.0).round(2)
    cleaned["decade"] = cleaned["release_year"].apply(
        lambda y: f"{(int(y) // 10) * 10}s" if pd.notna(y) else pd.NA
    )
    cleaned["is_synthetic"] = cleaned["source"].fillna("").str.contains("Synthetic", case=False)

    if "metadata_status" not in cleaned.columns:
        cleaned["metadata_status"] = cleaned["is_synthetic"].map(
            {True: "Synthetic (Demonstration Only)", False: "Verified Public Metadata"}
        )
    if "characteristics_status" not in cleaned.columns:
        cleaned["characteristics_status"] = "Simulated Estimate (Not Measured Audio)"

    return cleaned


def split_singers(singers_series: pd.Series) -> pd.Series:
    """Explode comma-separated singer lists into individual singer names."""
    valid = singers_series.dropna().astype(str)
    exploded = valid.str.split(",").explode().str.strip()
    return exploded[exploded != ""]
