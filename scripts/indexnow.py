"""Tells IndexNow (Bing, Yandex and others) which pages changed. Reads the sitemap; with --since-day=YYYY-MM-DD only
sends pages whose lastmod is that day or later. The key is public by design (it's also served at /<key>.txt)."""
import json, re, sys, urllib.request
KEY = "eb0a4be35c574c469f9ebf047ea4844c"
HOST = "shopbaget.com"
sm = open("sitemap.xml").read()
urls = re.findall(r"<url><loc>([^<]+)</loc><lastmod>([^<]+)</lastmod></url>", sm)
since = next((a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith("--since-day=")), None)
pick = [u for u, d in urls if not since or d >= since]
if not pick:
    print("Nothing to send."); sys.exit(0)
body = json.dumps({"host": HOST, "key": KEY, "keyLocation": f"https://{HOST}/{KEY}.txt", "urlList": pick}).encode()
req = urllib.request.Request("https://api.indexnow.org/indexnow", data=body, headers={"Content-Type": "application/json; charset=utf-8"})
try:
    with urllib.request.urlopen(req, timeout=30) as r:
        print(f"::notice::IndexNow {r.status}: sent {len(pick)} pages")
except urllib.error.HTTPError as e:
    print(f"::warning::IndexNow {e.code}: {e.read()[:200]!r}")
