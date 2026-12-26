import json
import urllib.parse
import urllib.request
from pathlib import Path

out_dir = Path(r"C:\Users\rysla\Desktop\Проекты\Harry Potter\Hogwarts_1_20_1\assets_raw\museum_portraits")
out_dir.mkdir(parents=True, exist_ok=True)

queries = [
    ("portrait", "portrait oil painting Rembrandt Rubens Dutch Baroque 17th century", 26),
    ("scene", "romantic landscape castle moonlight forest owl oil painting", 8),
]
saved = []
seen = set()

for tag, q, limit in queries:
    params = urllib.parse.urlencode({
        "q": q,
        "query[term][is_public_domain]": "true",
        "fields": "id,title,image_id,date_end,artwork_type_title",
        "limit": limit * 3,
    })
    url = "https://api.artic.edu/api/v1/artworks/search?" + params
    req = urllib.request.Request(url, headers={"User-Agent": "Hogwarts1to1/1.0"})
    with urllib.request.urlopen(req, timeout=15) as r:
        data = json.loads(r.read().decode())
    got = 0
    for item in data.get("data", []):
        if got >= limit:
            break
        iid = item.get("image_id")
        if not iid or iid in seen:
            continue
        if item.get("artwork_type_title") != "Painting":
            continue
        yr = item.get("date_end") or 2000
        if yr > 1890 or yr < 1400:
            continue
        seen.add(iid)
        img_url = f"https://www.artic.edu/iiif/2/{iid}/full/384,/0/default.jpg"
        oid = item["id"]
        fname = out_dir / f"{tag}_{oid}.jpg"
        try:
            if not fname.exists():
                ireq = urllib.request.Request(img_url, headers={"User-Agent": "Hogwarts1to1/1.0"})
                with urllib.request.urlopen(ireq, timeout=15) as r2:
                    fname.write_bytes(r2.read())
            saved.append((fname.name, (item.get("title") or "")[:44], yr))
            got += 1
        except Exception:
            continue

print(f"Downloaded {len(saved)} CC0 museum paintings:")
for s in saved:
    print(" ", s)
