#!/usr/bin/env python3
"""Attach freely licensed Wikimedia Commons photos to news/news.json.

Each item may carry "photo_query": an English Commons search phrase for a
generic file photo (a building, a place, an object — never a person).
For each such item without a photo, the first landscape result with a free
license is downloaded as img/<id>.jpg (960px thumbnail) and recorded with
credit, license and page. Items with no usable result keep the illustration.

Usage: python3 -I news/tools/photos.py news   (path to the news folder)
Needs network access to commons.wikimedia.org and upload.wikimedia.org.
Wikimedia rate-limits hard (HTTP 429): the script waits and retries slowly.
"""
import io, json, os, re, sys, time, urllib.parse, urllib.request

UA = {"User-Agent": "tate-yomi-news/1.0 (personal news page)"}
FREE = re.compile(r"^(CC0|Public domain|PD|CC BY(-SA)? [0-9.]+)", re.I)
API = "https://commons.wikimedia.org/w/api.php?"


def get(url, tries=6):
    for t in range(tries):
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60).read()
        except Exception as e:  # 429s are common; back off
            print("  retry:", str(e)[:80], flush=True)
            time.sleep(30 * (t + 1))
    raise RuntimeError("gave up: " + url[:120])


def search(q):
    u = API + urllib.parse.urlencode({
        "action": "query", "format": "json", "generator": "search",
        "gsrnamespace": 6, "gsrsearch": q + " filetype:bitmap", "gsrlimit": 8,
        "prop": "imageinfo", "iiprop": "url|extmetadata|size", "iiurlwidth": 960})
    pages = json.loads(get(u)).get("query", {}).get("pages", {})
    for p in sorted(pages.values(), key=lambda p: p.get("index", 99)):
        ii = p["imageinfo"][0]; m = ii["extmetadata"]
        lic = m.get("LicenseShortName", {}).get("value", "")
        if not FREE.match(lic) or ii["width"] < ii["height"] * 1.1 or ii["width"] < 800:
            continue
        art = re.sub(r"\s+", " ", re.sub("<[^>]+>", "", m.get("Artist", {}).get("value", ""))).strip()
        return ii, lic, art[:60] or "Wikimedia Commons"
    return None


def main(folder):
    from PIL import Image
    path = os.path.join(folder, "news.json")
    data = json.load(open(path))
    os.makedirs(os.path.join(folder, "img"), exist_ok=True)
    for it in data["items"]:
        q = it.get("photo_query")
        if not q or it.get("photo"):
            continue
        print(it["id"], "<-", q, flush=True)
        try:
            hit = search(q)
            if not hit:
                print("  no free landscape photo"); continue
            ii, lic, art = hit
            url = ii["thumburl"].replace("https://thumb.wikimedia.org/", "https://upload.wikimedia.org/").split("?")[0]
            im = Image.open(io.BytesIO(get(url))).convert("RGB")
            im.thumbnail((1000, 1000))
            im.save(os.path.join(folder, "img", it["id"] + ".jpg"), quality=74, optimize=True, progressive=True)
            it["photo"] = {"src": f"img/{it['id']}.jpg", "credit": art, "license": lic,
                           "page": ii["descriptionurl"], "alt": it.get("photo_alt", "")}
            json.dump(data, open(path, "w"), ensure_ascii=False, indent=1)
            print("  ok:", art, "/", lic, flush=True)
        except RuntimeError as e:
            print("  skipped:", e)
        time.sleep(12)
    # drop images no item uses any more
    used = {it["photo"]["src"] for it in data["items"] if it.get("photo")}
    for f in os.listdir(os.path.join(folder, "img")):
        if "img/" + f not in used:
            os.remove(os.path.join(folder, "img", f))
    json.dump(data, open(path, "w"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "news")
