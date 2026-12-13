"""Generate the exploratory data analysis notebook notebooks/tamil_music_eda.ipynb."""

from __future__ import annotations

from pathlib import Path

import nbformat as nbf

NB_PATH = Path(__file__).resolve().parent.parent / "notebooks" / "tamil_music_eda.ipynb"


def build_notebook() -> None:
    nb = nbf.v4.new_notebook()
    cells = [
        nbf.v4.new_markdown_cell(
            "# GOPI – TAMIL MUSIC ANALYTICS: Exploratory Data Analysis\n\n"
            "**Creator:** Gopi  \n"
            "**Brand:** GOPI ANALYTICS  \n"
            "**Tagline:** *Explore Tamil Music Through Data.*\n\n"
            "This notebook performs exploratory data analysis (EDA), SQL aggregation, statistical correlation, "
            "artist similarity, and K-Means genre clustering on `data/tamil_music_dataset.csv`."
        ),
        nbf.v4.new_code_cell(
            "import sys\n"
            "from pathlib import Path\n"
            "sys.path.append(str(Path('..').resolve()))\n\n"
            "import pandas as pd\n"
            "import numpy as np\n"
            "import matplotlib.pyplot as plt\n"
            "import seaborn as sns\n\n"
            "from src.data_loader import load_dataset, run_sql_query\n"
            "from src.analytics import compute_kpis, genre_distribution, release_year_trends\n"
            "from src.artist_analysis import top_music_directors, top_singers, compute_artist_similarity\n"
            "from src.music_analysis import characteristics_correlation, cluster_songs_by_characteristics\n"
            "from src.chart_utils import apply_matplotlib_dark_theme\n\n"
            "apply_matplotlib_dark_theme()\n"
            "df = load_dataset('../data/tamil_music_dataset.csv')\n"
            "print('Dataset shape:', df.shape)\n"
            "df.head(5)"
        ),
        nbf.v4.new_markdown_cell("## 1. Data Provenance & Missing Value Audit"),
        nbf.v4.new_code_cell(
            "print(df['source'].value_counts(dropna=False))\n"
            "print('\\nMissing values per column:')\n"
            "print(df.isna().sum()[df.isna().sum() > 0])"
        ),
        nbf.v4.new_markdown_cell("## 2. SQL-Powered Genre & Release Year Overview"),
        nbf.v4.new_code_cell(
            "sql_genres = run_sql_query(\n"
            "    df,\n"
            "    'SELECT genre, COUNT(*) AS songs, ROUND(AVG(duration_seconds), 1) AS avg_dur '\n"
            "    'FROM tamil_songs GROUP BY genre ORDER BY songs DESC'\n"
            ")\n"
            "sql_genres"
        ),
        nbf.v4.new_code_cell(
            "fig, axes = plt.subplots(1, 2, figsize=(14, 5))\n"
            "sns.barplot(data=sql_genres, y='genre', x='songs', ax=axes[0], color='#1DB954')\n"
            "axes[0].set_title('Songs by Genre')\n\n"
            "yr_df = release_year_trends(df)\n"
            "axes[1].plot(yr_df['release_year'], yr_df['song_count'], color='#00E5FF', linewidth=2)\n"
            "axes[1].set_title('Songs Released by Year')\n"
            "plt.tight_layout()\n"
            "plt.show()"
        ),
        nbf.v4.new_markdown_cell("## 3. Music Directors, Singers & Similarity Matrix"),
        nbf.v4.new_code_cell(
            "print('Top Music Directors:')\n"
            "display(top_music_directors(df, top_n=10))\n"
            "print('Top Singers:')\n"
            "display(top_singers(df, top_n=10))"
        ),
        nbf.v4.new_code_cell(
            "sim = compute_artist_similarity(df, min_songs=10)\n"
            "plt.figure(figsize=(10, 7))\n"
            "sns.heatmap(sim, annot=True, fmt='.2f', cmap='viridis')\n"
            "plt.title('Music Director Cosine Similarity (Simulated Feature Profiles)')\n"
            "plt.tight_layout()\n"
            "plt.show()"
        ),
        nbf.v4.new_markdown_cell(
            "## 4. Simulated Music Characteristics Correlation & K-Means Clustering\n"
            "*Note: Audio characteristics are simulated estimates for analytical demonstration.*"
        ),
        nbf.v4.new_code_cell(
            "corr = characteristics_correlation(df)\n"
            "plt.figure(figsize=(9, 7))\n"
            "sns.heatmap(corr, annot=True, fmt='.2f', cmap='coolwarm', center=0)\n"
            "plt.title('Correlation Matrix of Simulated Audio Characteristics')\n"
            "plt.tight_layout()\n"
            "plt.show()"
        ),
        nbf.v4.new_code_cell(
            "clustered, summary = cluster_songs_by_characteristics(df, n_clusters=4)\n"
            "display(summary)\n"
            "plt.figure(figsize=(9, 6))\n"
            "sample = clustered.sample(min(1500, len(clustered)), random_state=42)\n"
            "sns.scatterplot(data=sample, x='pca_1', y='pca_2', hue='cluster', alpha=0.7)\n"
            "plt.title('K-Means Clusters in PCA Space')\n"
            "plt.tight_layout()\n"
            "plt.show()"
        ),
    ]
    nb["cells"] = cells
    NB_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(NB_PATH, "w", encoding="utf-8") as f:
        nbf.write(nb, f)
    print(f"Created notebook at {NB_PATH}")


if __name__ == "__main__":
    build_notebook()
