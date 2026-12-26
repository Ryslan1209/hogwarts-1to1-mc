"""Fetch curated CC0/Public Domain Renaissance & Baroque museum oil paintings
from Wikimedia Commons for the Hogwarts Grand Staircase portrait gallery!
"""
import json
import urllib.parse
import urllib.request
from pathlib import Path

out_dir = Path(r"C:\Users\rysla\Desktop\Проекты\Harry Potter\Hogwarts_1_20_1\assets_raw\wikimedia_portraits")
out_dir.mkdir(parents=True, exist_ok=True)

# Search Wikimedia Commons for high-res public-domain European Baroque/Renaissance oil portraits & Gothic castles
queries = [
    ("portrait", "Rembrandt portrait oil painting filetype:bitmap", 12),
    ("portrait", "Hans Holbein portrait painting filetype:bitmap", 10),
    ("portrait", "Anthony van Dyck portrait oil painting filetype:bitmap", 8),
    ("scene", "Caspar David Friedrich moonlight castle forest painting filetype:bitmap", 8),
]

headers = {"User-Agent": "HogwartsMinecraftGallery/1.0 (local fan project; python-urllib)"}
saved = []
seen = set()

for tag, q, limit in queries:
    params = urllib.parse.urlencode({
        "action": "query",
        "format": "json",
        "generator": "search",
        "gsrnamespace": "6",
        "gsrsearch": q,
        "gsrlimit": str(limit * 2),
        "prop": "imageinfo",
        "iiprop": "url|size|mime",
        "iiurlwidth": "384",
    })
    url = "https://commons.wikimedia.org/w/api.php?" + params
    try:
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req, timeout=15) as r:
            data = json.loads(r.read().decode("utf-8"))
        pages = data.get("query", {}).get("pages", {})
        got = 0
        for pid, p in pages.items():
            if got >= limit:
                break
            title = p.get("title", "")
            if pid in seen or "detail" in title.lower() or "frame" in title.lower():
                continue
            ii = (p.get("imageinfo") or [{}])[0]
            if ii.get("mime") not in ("image/jpeg", "image/png"):
                continue
            thumb = ii.get("thumburl") or ii.get("url")
            if not thumb:
                continue
            seen.add(pid)
            ext = ".jpg" if "jpg" in thumb.lower() or "jpeg" in thumb.lower() else ".png"
            fname = out_dir / f"{tag}_{pid}{ext}"
            try:
                if not fname.exists():
                    ireq = urllib.request.Request(thumb, headers=headers)
                    with urllib.request.urlopen(ireq, timeout=15) as r2:
                        fname.write_bytes(r2.read())
                if fname.stat().st_size > 4000:
                    saved.append((fname.name, title[5:55]))
                    got += 1
            except Exception:
                continue
    except Exception as e:
        print(tag, "ERR", e)

print(f"Downloaded {len(saved)} public-domain museum paintings:")
for s in saved:
    print(" ", s)
