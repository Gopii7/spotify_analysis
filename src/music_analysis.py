"""Music characteristics correlation and genre-based clustering analytics."""

from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.preprocessing import OneHotEncoder, StandardScaler

AUDIO_FEATURE_COLS = [
    "danceability",
    "energy",
    "acousticness",
    "instrumentalness",
    "tempo",
    "valence",
]


def characteristics_summary(df: pd.DataFrame) -> pd.DataFrame:
    """Return descriptive statistics for simulated music characteristics."""
    cols = [c for c in AUDIO_FEATURE_COLS + ["popularity_score", "duration_seconds"] if c in df.columns]
    if df.empty or not cols:
        return pd.DataFrame()
    return df[cols].describe().T.round(3)


def characteristics_correlation(df: pd.DataFrame) -> pd.DataFrame:
    """Compute Pearson correlation matrix among music characteristics."""
    cols = [c for c in AUDIO_FEATURE_COLS + ["duration_seconds", "popularity_score"] if c in df.columns]
    valid = df[cols].dropna()
    if len(valid) < 3:
        return pd.DataFrame()
    return valid.corr().round(3)


def cluster_songs_by_characteristics(
    df: pd.DataFrame, n_clusters: int = 4, random_state: int = 42
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Perform K-Means clustering and PCA 2D projection on music characteristics.

    Returns (clustered_songs_df, cluster_centers_df).
    """
    cols = [c for c in AUDIO_FEATURE_COLS if c in df.columns]
    valid = df.dropna(subset=cols).copy()
    if len(valid) < max(n_clusters * 2, 10):
        return pd.DataFrame(), pd.DataFrame()

    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(valid[cols].values)

    kmeans = KMeans(n_clusters=n_clusters, random_state=random_state, n_init=10)
    valid["cluster"] = [f"Cluster {c + 1}" for c in kmeans.fit_predict(X_scaled)]

    pca = PCA(n_components=2, random_state=random_state)
    coords = pca.fit_transform(X_scaled)
    valid["pca_1"] = coords[:, 0].round(3)
    valid["pca_2"] = coords[:, 1].round(3)

    summary = (
        valid.groupby("cluster", as_index=False)[cols]
        .mean()
        .round(3)
    )
    summary["song_count"] = valid.groupby("cluster")["song_id"].count().values
    return valid, summary


def recommend_similar_songs(df: pd.DataFrame, song_id: str, top_n: int = 8) -> pd.DataFrame:
    """Content-based song recommendations using Cosine Similarity.

    Combines categorical features (genre, music_director, primary_singer) with
    scaled numerical features (tempo, energy, danceability) and explains each match.
    """
    if df.empty or song_id not in set(df["song_id"]):
        return pd.DataFrame()

    work = df.copy().reset_index(drop=True)
    work["_primary_singer"] = (
        work["singers"].fillna("Unknown").astype(str).str.split(",").str[0].str.strip()
    )
    work["_genre"] = work["genre"].fillna("Unknown").astype(str)
    work["_director"] = work["music_director"].fillna("Unknown").astype(str)

    num_cols = ["tempo", "energy", "danceability"]
    num_df = work[num_cols].copy()
    for c in num_cols:
        num_df[c] = num_df[c].fillna(num_df[c].median())

    num_scaled = StandardScaler().fit_transform(num_df.values) * 1.0
    cat_encoded = OneHotEncoder(sparse_output=False, handle_unknown="ignore").fit_transform(
        work[["_genre", "_director", "_primary_singer"]].values
    ) * 1.25

    features = np.hstack([cat_encoded, num_scaled])
    target_idx = int(work.index[work["song_id"] == song_id][0])
    sims = cosine_similarity(features[target_idx : target_idx + 1], features).ravel()

    work["similarity_score"] = np.round(sims * 100, 1)
    candidates = work[work["song_id"] != song_id].sort_values("similarity_score", ascending=False).head(top_n).copy()

    target_row = work.iloc[target_idx]
    reasons: list[str] = []
    for _, row in candidates.iterrows():
        parts = []
        if row["_genre"] != "Unknown" and row["_genre"] == target_row["_genre"]:
            parts.append(f"Same genre ({row['_genre']})")
        if row["_director"] != "Unknown" and row["_director"] == target_row["_director"]:
            parts.append(f"Same music director ({row['_director']})")
        if row["_primary_singer"] != "Unknown" and row["_primary_singer"] == target_row["_primary_singer"]:
            parts.append(f"Same singer ({row['_primary_singer']})")
        if not parts:
            parts.append("Close tempo, energy & danceability profile")
        else:
            parts.append("similar tempo/energy/danceability")
        reasons.append(" • ".join(parts))

    candidates["recommendation_reason"] = reasons
    return candidates.drop(columns=["_primary_singer", "_genre", "_director"])
