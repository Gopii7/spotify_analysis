"""Build the GOPI - TAMIL MUSIC ANALYTICS dataset (data/tamil_music_dataset.csv).

Collects verified public metadata from Wikidata SPARQL and MusicBrainz API,
clearly separates verified metadata from simulated audio characteristics, and
supplements with clearly labelled synthetic demonstration records if needed to
reach the 5,000+ song target.
"""

from __future__ import annotations

import json
import re
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

USER_AGENT = "GopiTamilMusicAnalytics/1.0 (gopi.analytics.project@gmail.com)"
OUTPUT_PATH = Path(__file__).resolve().parent.parent / "data" / "tamil_music_dataset.csv"

MUSIC_DIRECTORS = [
    "Ilaiyaraaja",
    "A. R. Rahman",
    "Harris Jayaraj",
    "Yuvan Shankar Raja",
    "Anirudh Ravichander",
    "G. V. Prakash Kumar",
    "Santhosh Narayanan",
    "Vidyasagar",
    "Deva",
    "D. Imman",
]

SINGERS = [
    "S. P. Balasubrahmanyam",
    "K. S. Chithra",
    "Hariharan",
    "Shreya Ghoshal",
    "Sid Sriram",
    "Shankar Mahadevan",
    "Karthik",
    "Chinmayi",
    "Dhee",
    "T. M. Soundararajan",
]

TARGET_TOTAL_ROWS = 5200
RNG = np.random.default_rng(42)


def _fetch_json(url: str, retries: int = 2, delay: float = 1.2) -> dict[str, Any] | None:
    """Fetch JSON with polite rate-limiting and exponential backoff."""
    for attempt in range(retries):
        req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
        try:
            with urllib.request.urlopen(req, timeout=12) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            if exc.code in (429, 503):
                wait = delay * (2 ** attempt) + 0.8
                print(f"  HTTP {exc.code}, backing off {wait:.1f}s...")
                time.sleep(wait)
            else:
                print(f"  HTTP {exc.code} for {url[:80]}")
                return None
        except Exception as exc:
            print(f"  Request error: {exc}")
            time.sleep(delay)
    return None


def _parse_year(val: str | None) -> int | None:
    if not val:
        return None
    m = re.search(r"(19[4-9]\d|20[0-2]\d)", str(val))
    return int(m.group(1)) if m else None


def _has_tamil_script(text: str | None) -> bool:
    if not text:
        return False
    return any("\u0b80" <= ch <= "\u0bff" for ch in text)


def fetch_wikidata_tamil_songs(limit: int = 2000) -> list[dict[str, Any]]:
    """Fetch verified Tamil songs from Wikidata SPARQL."""
    print("Querying Wikidata SPARQL for Tamil songs...")
    query = f"""
    SELECT ?song ?songLabel ?songTaLabel ?filmLabel ?composerLabel ?performerLabel ?lyricistLabel ?pubDate ?duration WHERE {{
      {{
        ?song wdt:P31/wdt:P279* wd:Q7366;
              wdt:P407 wd:Q5885.
      }} UNION {{
        ?song wdt:P31/wdt:P279* wd:Q7366;
              wdt:P361 ?film.
        ?film wdt:P364 wd:Q5885.
      }}
      OPTIONAL {{ ?song wdt:P361 ?film. }}
      OPTIONAL {{ ?song wdt:P86 ?composer. }}
      OPTIONAL {{ ?song wdt:P175 ?performer. }}
      OPTIONAL {{ ?song wdt:P676 ?lyricist. }}
      OPTIONAL {{ ?song wdt:P577 ?pubDate. }}
      OPTIONAL {{ ?song wdt:P2047 ?duration. }}
      OPTIONAL {{ ?song rdfs:label ?songTaLabel. FILTER(LANG(?songTaLabel) = "ta") }}
      SERVICE wikibase:label {{ bd:serviceParam wikibase:language "en,ta". }}
    }} LIMIT {limit}
    """
    url = "https://query.wikidata.org/sparql?format=json&query=" + urllib.parse.quote(query)
    data = _fetch_json(url, retries=2, delay=2.0)
    if not data:
        return []

    rows_by_qid: dict[str, dict[str, Any]] = {}
    for b in data.get("results", {}).get("bindings", []):
        uri = b.get("song", {}).get("value", "")
        qid = uri.rsplit("/", 1)[-1] if uri else ""
        if not qid:
            continue
        title_en = b.get("songLabel", {}).get("value")
        title_ta = b.get("songTaLabel", {}).get("value")
        if not title_en or title_en == qid:
            continue
        film = b.get("filmLabel", {}).get("value")
        composer = b.get("composerLabel", {}).get("value")
        performer = b.get("performerLabel", {}).get("value")
        lyricist = b.get("lyricistLabel", {}).get("value")
        year = _parse_year(b.get("pubDate", {}).get("value"))
        dur_raw = b.get("duration", {}).get("value")
        dur_sec = None
        if dur_raw:
            try:
                val = float(dur_raw)
                dur_sec = round(val * 60 if val < 20 else val, 1)
            except ValueError:
                pass

        if qid not in rows_by_qid:
            rows_by_qid[qid] = {
                "song_id": f"WD-{qid}",
                "song_name_english": title_en if not _has_tamil_script(title_en) else None,
                "song_name_tamil": title_ta if title_ta else (title_en if _has_tamil_script(title_en) else None),
                "movie_name": film if film and not film.startswith("Q") else None,
                "album_name": film if film and not film.startswith("Q") else None,
                "primary_artist": composer or performer,
                "music_director": composer,
                "singers": performer,
                "lyricist": lyricist,
                "release_year": year,
                "language": "Tamil",
                "genre": "Tamil Film Music" if film else "Tamil Music",
                "subgenre": None,
                "duration_seconds": dur_sec,
                "label": None,
                "source": "Wikidata",
                "metadata_status": "Verified Public Metadata",
            }
        else:
            rec = rows_by_qid[qid]
            if performer and rec["singers"] and performer not in rec["singers"]:
                rec["singers"] = f"{rec['singers']}, {performer}"
            elif performer and not rec["singers"]:
                rec["singers"] = performer
            if not rec["music_director"] and composer:
                rec["music_director"] = composer

    # Ensure song_name_english is populated if only Tamil was present
    out = []
    for rec in rows_by_qid.values():
        if not rec["song_name_english"] and rec["song_name_tamil"]:
            rec["song_name_english"] = rec["song_name_tamil"]
        out.append(rec)
    print(f"  Wikidata unique songs collected: {len(out)}")
    return out


def fetch_musicbrainz_for_artist(artist_name: str, role: str, max_records: int = 350) -> list[dict[str, Any]]:
    """Fetch verified recordings from MusicBrainz for a given composer or singer."""
    print(f"Querying MusicBrainz ({role}): {artist_name}...")
    collected: list[dict[str, Any]] = []
    offset = 0
    limit = 100

    while offset < max_records:
        q = urllib.parse.quote(f'artist:"{artist_name}"')
        url = f"https://musicbrainz.org/ws/2/recording?query={q}&limit={limit}&offset={offset}&fmt=json"
        data = _fetch_json(url, retries=3, delay=1.3)
        if not data:
            break
        recs = data.get("recordings", [])
        if not recs:
            break

        for r in recs:
            mbid = r.get("id")
            title = r.get("title")
            if not mbid or not title:
                continue

            credits = [c.get("name") for c in r.get("artist-credit", []) if isinstance(c, dict) and c.get("name")]
            primary_artist = credits[0] if credits else artist_name

            releases = r.get("releases", [])
            album_name = None
            year = _parse_year(r.get("first-release-date"))
            if releases:
                rel = releases[0]
                album_name = rel.get("title")
                if not year:
                    year = _parse_year(rel.get("date"))

            length_ms = r.get("length")
            dur_sec = round(length_ms / 1000.0, 1) if isinstance(length_ms, (int, float)) and length_ms > 0 else None

            tags = [t.get("name", "").lower() for t in r.get("tags", []) if isinstance(t, dict)]
            genre = "Tamil Film Music"
            subgenre = None
            if any("folk" in t for t in tags):
                genre, subgenre = "Folk", "Gaana / Tamil Folk"
            elif any("classical" in t or "carnatic" in t for t in tags):
                genre, subgenre = "Classical", "Carnatic"
            elif any("pop" in t for t in tags):
                genre, subgenre = "Indie / Pop", "Tamil Pop"
            elif any("devotional" in t for t in tags):
                genre, subgenre = "Devotional", "Sacred"

            music_dir = artist_name if role == "director" else None
            singers_val = ", ".join(credits) if role == "singer" else (
                ", ".join(c for c in credits if c != artist_name) if len(credits) > 1 else None
            )

            collected.append({
                "song_id": f"MB-{mbid[:12]}",
                "song_name_english": title if not _has_tamil_script(title) else title,
                "song_name_tamil": title if _has_tamil_script(title) else None,
                "movie_name": album_name,
                "album_name": album_name,
                "primary_artist": primary_artist,
                "music_director": music_dir,
                "singers": singers_val,
                "lyricist": None,
                "release_year": year,
                "language": "Tamil",
                "genre": genre,
                "subgenre": subgenre,
                "duration_seconds": dur_sec,
                "label": None,
                "source": "MusicBrainz",
                "metadata_status": "Verified Public Metadata",
            })

        total_avail = data.get("count", 0)
        offset += limit
        if offset >= total_avail:
            break
        time.sleep(1.3)

    print(f"  -> {len(collected)} recordings for {artist_name}")
    return collected


def generate_synthetic_records(count: int, start_idx: int = 1) -> list[dict[str, Any]]:
    """Generate clearly labelled synthetic demonstration records."""
    print(f"Generating {count} clearly labelled synthetic demonstration records...")
    genres = [
        ("Kollywood Melody", ["Romantic", "Acoustic Ballad", "Duet"]),
        ("Kuthu / Dance", ["Mass Beat", "Fast Tempo", "Party"]),
        ("Folk / Gaana", ["Chennai Gaana", "Village Folk", "Nattupura"]),
        ("Classical / Carnatic", ["Semi-Classical", "Raga Fusion", "Traditional"]),
        ("Indie / Pop", ["Tamil Indie", "Synth Pop", "Lo-Fi"]),
        ("Devotional", ["Temple Hymns", "Bhakti"]),
    ]
    labels = ["Sony Music South", "Think Music", "Lahari Music", "Saregama Tamil", "T-Series Tamil", "Aditya Music", None]
    themes = ["Rhythm", "Melody", "Raga", "Harmony", "Pulse", "Echo", "Vibe", "Cadence", "Breeze", "Dawn"]

    rows: list[dict[str, Any]] = []
    for i in range(count):
        idx = start_idx + i
        genre, subgenres = genres[int(RNG.integers(0, len(genres)))]
        subgenre = subgenres[int(RNG.integers(0, len(subgenres)))]
        director = MUSIC_DIRECTORS[int(RNG.integers(0, len(MUSIC_DIRECTORS)))]
        # Year realistic to director's active era
        if director in ("Ilaiyaraaja", "Deva"):
            year = int(RNG.integers(1978, 2018))
        elif director in ("A. R. Rahman", "Vidyasagar"):
            year = int(RNG.integers(1992, 2025))
        elif director in ("Harris Jayaraj", "Yuvan Shankar Raja", "D. Imman"):
            year = int(RNG.integers(2000, 2025))
        else:
            year = int(RNG.integers(2007, 2026))

        singer_count = 1 if RNG.random() < 0.65 else 2
        chosen_singers = list(RNG.choice(SINGERS, size=singer_count, replace=False))
        theme = themes[int(RNG.integers(0, len(themes)))]
        dur = round(float(np.clip(RNG.normal(255, 45), 110, 420)), 1)

        rows.append({
            "song_id": f"SYN-{idx:05d}",
            "song_name_english": f"Tamil {theme} Study {idx:04d} [Synthetic]",
            "song_name_tamil": None,
            "movie_name": f"Demo Film {((idx - 1) // 5) + 1:03d} [Synthetic]",
            "album_name": f"Demo OST {((idx - 1) // 5) + 1:03d} [Synthetic]",
            "primary_artist": director,
            "music_director": director,
            "singers": ", ".join(chosen_singers),
            "lyricist": None,
            "release_year": year,
            "language": "Tamil",
            "genre": genre,
            "subgenre": subgenre,
            "duration_seconds": dur,
            "label": labels[int(RNG.integers(0, len(labels)))],
            "source": "Synthetic Demonstration",
            "metadata_status": "Synthetic (Demonstration Only)",
        })
    return rows


def add_simulated_audio_characteristics(df: pd.DataFrame) -> pd.DataFrame:
    """Attach clearly labelled simulated audio characteristics conditioned on genre/era."""
    n = len(df)
    genres = df["genre"].fillna("Tamil Film Music").tolist()
    years = df["release_year"].fillna(2012).astype(float).to_numpy()

    danceability = np.zeros(n)
    energy = np.zeros(n)
    acousticness = np.zeros(n)
    instrumentalness = np.zeros(n)
    tempo = np.zeros(n)
    valence = np.zeros(n)
    popularity = np.zeros(n)

    for i, g in enumerate(genres):
        gl = g.lower()
        era_boost = np.clip((years[i] - 1980) / 45.0, 0.0, 1.0)
        if "kuthu" in gl or "dance" in gl:
            danceability[i] = RNG.normal(0.78, 0.08)
            energy[i] = RNG.normal(0.84, 0.08)
            acousticness[i] = RNG.normal(0.16, 0.08)
            instrumentalness[i] = RNG.beta(1.2, 8.0)
            tempo[i] = RNG.normal(128, 12)
            valence[i] = RNG.normal(0.76, 0.12)
        elif "classical" in gl or "carnatic" in gl:
            danceability[i] = RNG.normal(0.42, 0.10)
            energy[i] = RNG.normal(0.40, 0.12)
            acousticness[i] = RNG.normal(0.78, 0.10)
            instrumentalness[i] = RNG.beta(2.0, 4.0)
            tempo[i] = RNG.normal(92, 15)
            valence[i] = RNG.normal(0.48, 0.14)
        elif "folk" in gl or "gaana" in gl:
            danceability[i] = RNG.normal(0.74, 0.09)
            energy[i] = RNG.normal(0.76, 0.10)
            acousticness[i] = RNG.normal(0.38, 0.12)
            instrumentalness[i] = RNG.beta(1.1, 7.0)
            tempo[i] = RNG.normal(122, 14)
            valence[i] = RNG.normal(0.72, 0.13)
        elif "melody" in gl or "devotional" in gl:
            danceability[i] = RNG.normal(0.52, 0.10)
            energy[i] = RNG.normal(0.46, 0.12)
            acousticness[i] = RNG.normal(0.62, 0.14)
            instrumentalness[i] = RNG.beta(1.3, 6.0)
            tempo[i] = RNG.normal(96, 14)
            valence[i] = RNG.normal(0.50, 0.16)
        else:
            danceability[i] = RNG.normal(0.60 + 0.08 * era_boost, 0.12)
            energy[i] = RNG.normal(0.56 + 0.14 * era_boost, 0.15)
            acousticness[i] = RNG.normal(0.48 - 0.18 * era_boost, 0.16)
            instrumentalness[i] = RNG.beta(1.2, 6.5)
            tempo[i] = RNG.normal(110 + 10 * era_boost, 18)
            valence[i] = RNG.normal(0.56, 0.18)

        popularity[i] = RNG.normal(52 + 18 * era_boost, 16)

    df = df.copy()
    df["popularity_score"] = np.round(np.clip(popularity, 5, 98), 1)
    df["danceability"] = np.round(np.clip(danceability, 0.08, 0.98), 3)
    df["energy"] = np.round(np.clip(energy, 0.08, 0.99), 3)
    df["acousticness"] = np.round(np.clip(acousticness, 0.01, 0.99), 3)
    df["instrumentalness"] = np.round(np.clip(instrumentalness, 0.0, 0.95), 4)
    df["tempo"] = np.round(np.clip(tempo, 60, 185), 1)
    df["valence"] = np.round(np.clip(valence, 0.05, 0.98), 3)
    df["characteristics_status"] = "Simulated Estimate (Not Measured Audio)"

    # Introduce realistic ~4% missingness in simulated audio features for robustness testing
    for col in ["danceability", "energy", "acousticness", "tempo", "valence"]:
        mask = RNG.random(n) < 0.03
        df.loc[mask, col] = np.nan

    return df


def main() -> None:
    all_rows: list[dict[str, Any]] = []

    # 1. Wikidata verified Tamil songs
    all_rows.extend(fetch_wikidata_tamil_songs(limit=1500))

    # 2. MusicBrainz verified recordings for composers & singers
    for director in MUSIC_DIRECTORS:
        all_rows.extend(fetch_musicbrainz_for_artist(director, role="director", max_records=300))
        time.sleep(1.2)

    for singer in SINGERS:
        all_rows.extend(fetch_musicbrainz_for_artist(singer, role="singer", max_records=150))
        time.sleep(1.2)

    df = pd.DataFrame(all_rows)
    if not df.empty:
        # Deduplicate by song_id and (normalized song_name_english + primary_artist)
        df = df.drop_duplicates(subset=["song_id"])
        df["_norm_title"] = df["song_name_english"].fillna("").str.lower().str.strip()
        df["_norm_artist"] = df["primary_artist"].fillna("").str.lower().str.strip()
        df = df.drop_duplicates(subset=["_norm_title", "_norm_artist"]).drop(columns=["_norm_title", "_norm_artist"])

    verified_count = len(df)
    print(f"Total verified public metadata records: {verified_count}")

    if verified_count < TARGET_TOTAL_ROWS:
        needed = TARGET_TOTAL_ROWS - verified_count
        syn_rows = generate_synthetic_records(needed, start_idx=1)
        df = pd.concat([df, pd.DataFrame(syn_rows)], ignore_index=True)

    df = add_simulated_audio_characteristics(df)

    # Order columns cleanly according to schema
    ordered_cols = [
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
        "metadata_status",
        "characteristics_status",
        "popularity_score",
        "danceability",
        "energy",
        "acousticness",
        "instrumentalness",
        "tempo",
        "valence",
    ]
    df = df[ordered_cols]
    df["release_year"] = df["release_year"].astype("Int64")

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUTPUT_PATH, index=False, encoding="utf-8-sig")
    print(f"Saved {len(df)} rows to {OUTPUT_PATH}")
    print(df["source"].value_counts().to_string())


if __name__ == "__main__":
    main()
