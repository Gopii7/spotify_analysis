# Testing Report — GOPI – TAMIL MUSIC INTELLIGENCE

**Date:** 2026-12-13  
**Project:** `Gopi-Tamil-Music-Analytics` (`GOPI – TAMIL MUSIC INTELLIGENCE`)  
**Creator:** Gopi

---

## 1. Automated Test Suite (`pytest` + `AppTest`)

Command executed:
```powershell
cd Gopi-Tamil-Music-Analytics
.venv\Scripts\python.exe -m pytest -v
```

Results (**21 passed in 12.52s**):
- **9 unit & analytical tests** (`tests/test_analytics.py`): dataset scale (`5,200` rows), schema validation, missing metadata handling, artist/song/genre/year filtering, SQLite SQL queries, artist similarity, K-Means + PCA clustering, decade summaries, genre intelligence, head-to-head director & singer comparisons, content-based Cosine Similarity recommendations, and Tamil Unicode preservation.
- **12 Streamlit `AppTest` integration tests** (`tests/test_pages_apptest.py`): verified all **10 pages** (`home.py`, `music_explorer.py`, `evolution.py`, `artist_intelligence.py`, `singer_analytics.py`, `genre_intelligence.py`, `music_characteristics.py`, `similar_songs.py`, `data_explorer.py`, `about.py`) render without exceptions, plus Global Search, Interactive Table toggle, and Data Explorer CSV export.

---

## 2. Live Browser Verification (`http://localhost:8501`)

Verified in headless browser at `1440x900` across Home, Global Search, Music Explorer, Artist Intelligence, Similar Songs, and Data Explorer:
- **Design System:** `#080B10` primary background, `#101720` secondary background, `#151F29` cards, `#16D68A` emerald accent, `#00C9D8` cyan analytical highlights, and `Noto Sans Tamil` Unicode rendering.
- **Layout & Card Integrity:** Unoccluded top bar (`Global Search` + `Decade` filter), uniform `108px` KPI cards, clean song cards (`0` raw HTML `<pre>/<code>` blocks, `0` literal `nan` strings), and `0` browser console errors.
- **Interactive Features:** Global Search dynamically updated active counts (`5,200` -> `877` for `"Rahman"`), head-to-head composer comparisons rendered cleanly, content-based Similar Songs displayed match percentages and explanations, and Data Explorer CSV download returned HTTP `200 OK`.
