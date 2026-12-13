# GOPI – TAMIL MUSIC ANALYTICS

> **Tamil Music Intelligence & Data Analytics Platform**  
> *Explore Tamil Music Through Data.*

**Creator:** Gopi  
**Brand:** GOPI ANALYTICS

---

## Overview

**GOPI – TAMIL MUSIC ANALYTICS** is an original Python, SQL, Machine Learning, and Streamlit analytics platform built to explore Tamil film and independent music catalogs across decades, composers, playback singers, albums, genres, and acoustic characteristics.

### Key Features

- **8-Page Interactive Dark-Mode Dashboard** (`Streamlit` + `Plotly` + custom dark-charcoal CSS with music-green `#1DB954` and cyan `#00E5FF` accents)
- **SQL & Pandas Analytics Engine** (`SQLite` in-memory SQL queries + vectorized Pandas aggregations)
- **Machine Learning Intelligence** (`Scikit-learn` StandardScaler, K-Means genre clustering, PCA 2D projection, and Cosine Similarity across music directors)
- **Interactive Data Explorer & CSV Export** (multi-attribute search and filtering with one-click CSV download)
- **Jupyter EDA Notebook** (`notebooks/tamil_music_eda.ipynb`)

---

## Dataset & Data Provenance

The dataset is stored at `data/tamil_music_dataset.csv` and targets **5,200+ records** with strict separation between verified metadata and simulated analytical fields:

1. **Verified Public Metadata (`source` = `Wikidata` or `MusicBrainz`)**  
   Collected via public, legally reusable metadata APIs (Wikidata SPARQL and MusicBrainz API). Incomplete upstream fields (e.g., lyricist, Tamil script title, record label) are preserved as missing values (`NaN`) rather than fabricated.
2. **Synthetic Demonstration Records (`source` = `Synthetic Demonstration`)**  
   Clearly labelled with `[Synthetic]` titles and `metadata_status = "Synthetic (Demonstration Only)"` to provide 5,000+ records for scale testing and ML demonstration without inventing real-world artist-song claims.
3. **Simulated Audio Characteristics (`characteristics_status` = `Simulated Estimate (Not Measured Audio)`)**  
   Fields such as `danceability`, `energy`, `acousticness`, `instrumentalness`, `tempo`, `valence`, and `popularity_score` are simulated analytical estimates for statistical and clustering demonstrations. **No real-world Spotify streaming counts are fabricated.**

---

## Technology Stack

- **Language:** Python 3.13
- **Data Processing & SQL:** Pandas, NumPy, SQLite (`sqlite3`)
- **Visualization:** Plotly, Matplotlib, Seaborn
- **Dashboard Framework:** Streamlit
- **Machine Learning:** Scikit-learn
- **Notebooks & Testing:** Jupyter Notebook, Pytest

---

## Project Structure

```text
Gopi-Tamil-Music-Analytics/
├── app.py
├── pages/
│   ├── 1_Overview.py
│   ├── 2_Song_Analytics.py
│   ├── 3_Artist_Analytics.py
│   ├── 4_Album_Analytics.py
│   ├── 5_Music_Characteristics.py
│   ├── 6_Release_Trends.py
│   ├── 7_Data_Explorer.py
│   └── 8_About.py
├── src/
│   ├── data_loader.py
│   ├── data_cleaner.py
│   ├── analytics.py
│   ├── artist_analysis.py
│   ├── music_analysis.py
│   ├── chart_utils.py
│   └── ui_shell.py
├── data/
│   └── tamil_music_dataset.csv
├── notebooks/
│   └── tamil_music_eda.ipynb
├── assets/
│   ├── css/theme.css
│   └── images/
├── reports/
├── tests/
│   └── test_analytics.py
├── requirements.txt
├── README.md
└── .gitignore
```

---

## Setup & Execution

### 1. Activate Virtual Environment & Install Dependencies

```powershell
cd Gopi-Tamil-Music-Analytics
.venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Build / Refresh the Dataset (Optional — pre-built in `data/`)

```powershell
python scripts/build_tamil_dataset.py
```

### 3. Run the Streamlit Dashboard

```powershell
streamlit run app.py
```

### 4. Run Automated Tests

```powershell
pytest -v
```

### 5. Launch Exploratory Notebook

```powershell
jupyter notebook notebooks/tamil_music_eda.ipynb
```

---

## Limitations

- Public metadata coverage varies across eras and composers; missing values are intentionally retained.
- Simulated audio characteristics and `popularity_score` must not be interpreted as real-world streaming metrics or measured audio DSP outputs.
