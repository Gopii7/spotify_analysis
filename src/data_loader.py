"""Dataset loading and SQLite query engine for GOPI - TAMIL MUSIC ANALYTICS."""

from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Any

import pandas as pd

from src.data_cleaner import clean_tamil_music_data, validate_schema

DEFAULT_DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "tamil_music_dataset.csv"


def load_raw_dataset(path: str | Path | None = None) -> pd.DataFrame:
    """Load the raw Tamil music CSV dataset."""
    csv_path = Path(path) if path else DEFAULT_DATA_PATH
    if not csv_path.exists():
        raise FileNotFoundError(f"Dataset not found at {csv_path}")
    return pd.read_csv(csv_path, encoding="utf-8-sig")


def load_dataset(path: str | Path | None = None) -> pd.DataFrame:
    """Load, validate, and clean the Tamil music dataset."""
    raw_df = load_raw_dataset(path)
    validate_schema(raw_df)
    return clean_tamil_music_data(raw_df)


def create_sqlite_connection(df: pd.DataFrame) -> sqlite3.Connection:
    """Load the cleaned DataFrame into an in-memory SQLite database for SQL analytics."""
    conn = sqlite3.connect(":memory:", check_same_thread=False)
    df.to_sql("tamil_songs", conn, if_exists="replace", index=False)
    return conn


def run_sql_query(df: pd.DataFrame, query: str, params: tuple[Any, ...] = ()) -> pd.DataFrame:
    """Execute a read-only SQL query against the tamil_songs table."""
    with create_sqlite_connection(df) as conn:
        return pd.read_sql_query(query, conn, params=params)
