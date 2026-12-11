"""Fills in data/videos.json: for each share link (tiktok.com/t/..., a full TikTok link, or a YouTube Shorts link) it
looks up the full video address, title, creator and thumbnail via the platform's public oEmbed endpoint. Runs in
GitHub Actions (the platforms block most other places). Entries already resolved are left alone."""
import json, os, re, sys, urllib.parse, urllib.request

P = "data/videos.json"
UA = {"User-Agent": "Mozilla/5.0 (compatible; BagetSite/1.0; +https://shopbaget.com)"}


def get(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.geturl(), r.read().decode("utf-8", "replace")


def resolve(v):
    url = v["url"].strip()
    if "tiktok.com" in url:
        final, _ = get(url) if "/video/" not in url else (url, "")
        m = re.search(r"tiktok\.com/@([^/?#]+)/video/(\d+)", final)
        if not m:
            raise ValueError(f"no video id in {final}")
        full = f"https://www.tiktok.com/@{m.group(1)}/video/{m.group(2)}"
        _, body = get("https://www.tiktok.com/oembed?url=" + urllib.parse.quote(full, safe=""))
        o = json.loads(body)
        print("oembed:", {k: (str(x)[:80]) for k, x in o.items() if k != "html"})
        v.update(platform="tiktok", full=full, video_id=m.group(2), author=o.get("author_unique_id") or m.group(1),
                 title=(o.get("title") or "").strip(), thumb=o.get("thumbnail_url"))
    elif "youtu" in url:
        m = re.search(r"(?:shorts/|v=|youtu\.be/)([\w-]{11})", url)
        if not m:
            raise ValueError(f"no video id in {url}")
        full = f"https://www.youtube.com/shorts/{m.group(1)}"
        _, body = get("https://www.youtube.com/oembed?format=json&url=" + urllib.parse.quote(full, safe=""))
        o = json.loads(body)
        v.update(platform="youtube", full=full, video_id=m.group(1), author=o.get("author_name"),
                 title=(o.get("title") or "").strip(), thumb=o.get("thumbnail_url"))
    else:
        raise ValueError(f"unsupported link {url}")
    # Platform thumbnail links expire, so keep our own copy (used for the poster image and VideoObject markup).
    if v.get("thumb"):
        os.makedirs("assets/video", exist_ok=True)
        path = f"assets/video/{v['platform']}-{v['video_id']}.jpg"
        req = urllib.request.Request(v["thumb"], headers=UA)
        with urllib.request.urlopen(req, timeout=30) as r, open(path, "wb") as f:
            f.write(r.read())
        v["poster"] = path


def main():
    try:
        vids = json.load(open(P))
    except FileNotFoundError:
        vids = []
    bad = 0
    for v in vids:
        if v.get("video_id"):
            continue
        try:
            resolve(v)
            print(f"resolved {v['url']} -> {v['full']} | @{v.get('author')} | {v.get('title')!r}")
        except Exception as ex:  # keep going; the build skips unresolved entries
            bad += 1
            print(f"::warning::couldn't resolve {v.get('url')}: {ex}")
    json.dump(vids, open(P, "w"), indent=2, ensure_ascii=False)
    open(P, "a").write("\n")
    return 0 if not bad else 0


if __name__ == "__main__":
    sys.exit(main())
