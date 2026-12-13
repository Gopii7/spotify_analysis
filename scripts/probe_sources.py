"""Probe Wikidata SPARQL and MusicBrainz API for Tamil music metadata."""
import json
import urllib.parse
import urllib.request


def test_wikidata():
    query = """
    SELECT ?song ?songLabel ?songTaLabel ?filmLabel ?composerLabel ?performerLabel ?lyricistLabel ?pubDate ?duration WHERE {
      {
        ?song wdt:P31/wdt:P279* wd:Q7366;
              wdt:P407 wd:Q5885.
      } UNION {
        ?song wdt:P31/wdt:P279* wd:Q7366;
              wdt:P361 ?film.
        ?film wdt:P364 wd:Q5885.
      }
      OPTIONAL { ?song wdt:P361 ?film. }
      OPTIONAL { ?song wdt:P86 ?composer. }
      OPTIONAL { ?song wdt:P175 ?performer. }
      OPTIONAL { ?song wdt:P676 ?lyricist. }
      OPTIONAL { ?song wdt:P577 ?pubDate. }
      OPTIONAL { ?song wdt:P2047 ?duration. }
      OPTIONAL { ?song rdfs:label ?songTaLabel. FILTER(LANG(?songTaLabel) = "ta") }
      SERVICE wikibase:label { bd:serviceParam wikibase:language "en,ta". }
    } LIMIT 25
    """
    url = "https://query.wikidata.org/sparql?format=json&query=" + urllib.parse.quote(query)
    req = urllib.request.Request(url, headers={"User-Agent": "GopiTamilMusicAnalytics/1.0 (https://github.com/gopi-analytics)"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    bindings = data["results"]["bindings"]
    print(f"Wikidata sample rows: {len(bindings)}")
    for row in bindings[:5]:
        print({k: v["value"] for k, v in row.items()})


def test_musicbrainz():
    url = "https://musicbrainz.org/ws/2/recording?query=tag:tamil&limit=10&fmt=json"
    req = urllib.request.Request(url, headers={"User-Agent": "GopiTamilMusicAnalytics/1.0 (https://github.com/gopi-analytics)"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    print(f"MusicBrainz tag:tamil total count: {data.get('count')}")
    for rec in data.get("recordings", [])[:3]:
        print(rec.get("id"), rec.get("title"), rec.get("length"), [a.get("name") for a in rec.get("artist-credit", [])])


if __name__ == "__main__":
    test_wikidata()
    test_musicbrainz()
