import json
import time
import urllib.parse
import urllib.request

UA = "GopiTamilMusicAnalytics/1.0 (gopi.analytics.project@gmail.com)"
artists = [
    "Ilaiyaraaja",
    "A. R. Rahman",
    "Anirudh Ravichander",
    "Yuvan Shankar Raja",
    "Harris Jayaraj",
    "G. V. Prakash Kumar",
    "Santhosh Narayanan",
    "Vidyasagar",
    "Deva",
    "D. Imman",
]

for a in artists:
    url = "https://musicbrainz.org/ws/2/recording?query=" + urllib.parse.quote(f'artist:"{a}"') + "&limit=1&fmt=json"
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=15) as r:
            d = json.loads(r.read())
            print(f"{a}: {d.get('count')} recordings")
    except Exception as e:
        print(f"{a}: ERROR {e}")
    time.sleep(1.2)
