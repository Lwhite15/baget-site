#!/usr/bin/env python3
"""Builds Baget's public website: home, compare, "what is an AI personal shopper", the weekly "Found this week"
pages, plus sitemap.xml, robots.txt and llms.txt.

    SITE_URL=https://baget.app python3 build.py      # default: the GitHub Pages address

Weekly data lives in data/found/YYYY-MM-DD.json (written by .github/workflows/weekly.yml from Baget's public
"found" feed: product facts only). support/, privacy/ and terms/ are hand-written pages and are left as they are.
Links between pages are relative, so the site works unchanged on its own domain; only SITE_URL (used for
canonical links, the sitemap and share previews) needs to change.
"""
import datetime as dt
import glob
import html
import json
import os
import re

SITE = os.environ.get("SITE_URL", "https://shopbaget.com").rstrip("/")
APP_STORE = "https://apps.apple.com/us/app/id6820232083"
PLAY_STORE = "https://play.google.com/store/apps/details?id=app.baget"
APP_ID = "6820232083"
GO = "https://mzefxjyqiqgsblrsbrit.supabase.co/functions/v1/go?l={id}&s=site"
SOCIAL = ["https://www.instagram.com/shopbaget", "https://www.tiktok.com/@shopbaget"]
EMAIL = "bagetsupport@gmail.com"
ONE_LINER = ("Baget is an AI personal shopper app for iPhone and Android. You tell it what you're into, and a team of AI scouts "
             "searches stores across the web, learns your taste from every like and pass, and brings you things you'll "
             "love, including ones you didn't know to look for.")
CATS = {"sneakers": "Sneakers", "apparel": "Clothing", "fragrance": "Fragrance", "watches": "Watches",
        "accessories": "Accessories", "furniture": "Home & furniture", "collectibles": "Collectibles"}
UUID = re.compile(r"^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$", re.I)
TODAY = dt.date.today()
e = html.escape


# ---------------------------------------------------------------- page frame

def rel(path_from: str, target: str) -> str:
    """Relative link from one page (e.g. 'found/2026-12-07/') to another ('compare/', '' for home, 'assets/x.css')."""
    depth = path_from.count("/")
    return "../" * depth + target if (depth or target) else "./"


def load_videos():
    try:
        return [v for v in json.load(open("data/videos.json")) if v.get("video_id") and v.get("page")]
    except Exception:
        return []


VIDEOS = load_videos()


def videos_html(path):
    """Baget's own TikToks and Reels assigned to this page (data/videos.json), as the platforms' official embeds."""
    mine = [v for v in VIDEOS if v["page"] == path]
    if not mine:
        return ""
    cells, scripts = [], set()
    for v in mine:
        if v.get("platform") == "tiktok":
            cells.append(f'<blockquote class="tiktok-embed" cite="{e(v["full"])}" data-video-id="{e(v["video_id"])}" '
                         f'style="max-width:325px;min-width:280px;margin:0"><section><a href="{e(v["full"])}">Watch on TikTok</a></section></blockquote>')
            scripts.add("https://www.tiktok.com/embed.js")
        elif v.get("platform") == "instagram":
            cells.append(f'<blockquote class="instagram-media" data-instgrm-permalink="{e(v["full"])}" data-instgrm-version="14" '
                         f'style="max-width:325px;min-width:280px;margin:0"><a href="{e(v["full"])}">Watch on Instagram</a></blockquote>')
            scripts.add("https://www.instagram.com/embed.js")
        elif v.get("platform") == "youtube":
            cells.append(f'<iframe width="315" height="560" src="https://www.youtube-nocookie.com/embed/{e(v["video_id"])}" '
                         f'title="{e(v.get("title") or "Baget on YouTube")}" loading="lazy" allowfullscreen style="border:0;border-radius:12px"></iframe>')
    js = "".join(f'<script async src="{u}"></script>' for u in sorted(scripts))
    return (f'<h2>See Baget\'s scouts at work</h2><div class="videos">{"".join(cells)}</div>{js}')


def page(path, title, desc, body, ld=None, og_type="website"):
    r = lambda t: rel(path, t)
    vids = videos_html(path)
    if vids and "</section>" in body:
        i = body.rindex("</section>")
        body = body[:i] + vids + "\n" + body[i:]
    canon = f"{SITE}/{path}"
    lds = "".join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in (ld or []))
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{canon}">
<meta name="apple-itunes-app" content="app-id={APP_ID}, app-argument={e(canon)}">
<meta property="og:type" content="{og_type}"><meta property="og:site_name" content="Baget">
<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{canon}"><meta property="og:image" content="{SITE}/assets/og.png">
<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:image" content="{SITE}/assets/og.png">
<link rel="icon" type="image/png" href="{r('assets/favicon.png')}"><link rel="apple-touch-icon" href="{r('assets/apple-touch-icon.png')}">
<link rel="stylesheet" href="{r('assets/site.css')}">
<link rel="alternate" type="application/atom+xml" title="Baget: found this week" href="{SITE}/found/feed.xml">
{lds}</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="top"><div class="wrap">
<a class="brand" href="{r('')}"><img src="{r('assets/favicon.png')}" alt="" width="28" height="28">Baget</a>
<nav aria-label="Main"><a href="{r('gifts/')}">Gift guides</a><a href="{r('found/')}">Found this week</a><a href="{r('compare/')}">Compare</a><a href="{r('support/')}">Support</a>
<a class="cta small" href="{r('')}#get">Get the app</a></nav>
</div></header>
<main id="main" tabindex="-1">
{body}
</main>
<footer><div class="wrap">
<p><strong>Baget</strong> · AI personal shopper for iPhone and Android (US) · <a href="{APP_STORE}">App Store</a> · <a href="{PLAY_STORE}">Google Play</a> · <a href="{SOCIAL[0]}">Instagram</a> · <a href="{SOCIAL[1]}">TikTok</a></p>
<p><a href="{r('ai-personal-shopper/')}">What is an AI personal shopper?</a> · <a href="{r('compare/')}">Baget vs. other ways to shop</a> · <a href="{r('found/')}">Found this week</a> · <a href="{r('gifts/')}">Gift guides</a> · <a href="{r('press/')}">Press</a> · <a href="{r('support/')}">Support</a> · <a href="{r('privacy/')}">Privacy</a> · <a href="{r('terms/')}">Terms</a> · <a href="{r('accessibility/')}">Accessibility</a></p>
<p>AI finders: <a href="{r('ai-perfume-finder/')}">Perfume</a> · <a href="{r('ai-sneaker-finder/')}">Sneakers</a> · <a href="{r('ai-watch-finder/')}">Watches</a> · <a href="{r('ai-fashion-stylist/')}">Clothing</a> · <a href="{r('ai-vintage-furniture-finder/')}">Furniture</a> · <a href="{r('ai-gift-finder/')}">Gifts</a></p>
<p class="fine">Baget may earn a commission when you buy through links in the app or on this site, at no extra cost to you. As an Amazon Associate, Baget earns from qualifying purchases.</p>
<p class="fine">© {TODAY.year} Larry White · <a href="mailto:{EMAIL}">{EMAIL}</a></p>
</div></footer>
</body></html>
"""


def cta(path, text="Get it on the App Store"):
    return f'<p class="ctarow"><a class="cta" href="{APP_STORE}">{e(text)}</a><a class="cta alt" href="{PLAY_STORE}">Get it on Google Play</a><span class="note">iPhone and Android · US · Free, with optional Pro</span></p>'


ORG = {"@context": "https://schema.org", "@type": "Organization", "name": "Baget", "url": SITE + "/",
       "logo": SITE + "/assets/icon-512.png", "email": EMAIL, "sameAs": SOCIAL + [APP_STORE, PLAY_STORE]}
APP = {"@context": "https://schema.org", "@type": "MobileApplication", "name": "Baget: AI Personal Shopper",
       "alternateName": "Baget", "operatingSystem": "iOS, Android", "applicationCategory": "ShoppingApplication",
       "description": ONE_LINER, "url": SITE + "/", "downloadUrl": APP_STORE, "installUrl": APP_STORE,
       "image": SITE + "/assets/icon-512.png", "screenshot": [SITE + f"/assets/app-{n}.webp" for n in ("today", "finds", "describe", "find", "texts", "scouts")],
       "offers": [{"@type": "Offer", "price": "0", "priceCurrency": "USD", "name": "Free"},
                  {"@type": "Offer", "price": "9.99", "priceCurrency": "USD", "name": "Baget Pro, monthly"},
                  {"@type": "Offer", "price": "99.99", "priceCurrency": "USD", "name": "Baget Pro, yearly"}],
       "publisher": {"@type": "Organization", "name": "Baget", "url": SITE + "/"}}


def faq_ld(qas):
    return {"@context": "https://schema.org", "@type": "FAQPage",
            "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": re.sub("<[^>]+>", "", a)}} for q, a in qas]}


def faq_html(qas):
    return "".join(f'<details><summary><h3>{e(q)}</h3></summary><p>{a}</p></details>' for q, a in qas)


def crumbs(items):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList",
            "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": f"{SITE}/{p}"} for i, (n, p) in enumerate(items)]}


# ---------------------------------------------------------------- home

HOME_FAQ = [
    ("What is Baget?", ONE_LINER),
    ("What is an AI personal shopper?",
     "An AI personal shopper is software that shops on your behalf: it learns what you like, looks across many stores "
     "for things that fit, and brings you a short list of picks with the reasons they suit you. Baget does this with "
     "AI \"scouts\", each focused on something you're into."),
    ("How is Baget different from searching Google or Amazon?",
     "Search only works when you already know what to type. Baget's scouts keep looking on their own, across official "
     "stores, big retailers, resale sites and small boutiques, and bring you things that match your taste, including "
     "brands and products you'd never have searched for."),
    ("How do Baget's scouts learn my taste?",
     "You start with a quick pick of what you're into. After that, every like and pass teaches your scouts: brands, "
     "styles, colors, notes and price range. You can also chat with a scout (\"more like this\", \"nothing over $200\") "
     "or show it photos of things you love."),
    ("What can Baget find?",
     "Almost anything you're into: fragrance, sneakers, clothing, watches, bags and accessories, furniture and home "
     "decor, collectibles and trading cards, tech, gifts, and hobbies like fishing, camping or bike gear. Each scout "
     "hunts one interest."),
    ("Does Baget buy things for me?",
     "No. Baget links you to the store's own product page and you always check out yourself, so you stay in control of "
     "every purchase."),
    ("Is Baget free?",
     "Yes. Free includes 2 scouts that hunt once a day. Baget Pro ($9.99 a month or $99.99 a year) gives you up to 5 "
     "scouts that hunt around the clock, with more searches and more stores on every hunt."),
    ("Is Baget on Android?",
     "Yes. Baget is on Google Play for Android and the App Store for iPhone, in the US. It's free, with the same scouts on both."),
    ("How does Baget make money?",
     "From Baget Pro subscriptions, and from affiliate commissions when you buy through some links, at no extra cost "
     "to you. Stores can't pay to be shown to you, and Baget doesn't sell your data."),
]


def home():
    path = ""
    shots = "".join(f'<figure><img src="assets/app-{n}.webp" alt="{e(a)}" width="600" height="1304" loading="lazy">'
                    f'<figcaption>{e(c)}</figcaption></figure>'
                    for n, a, c in [("describe", "Setting up Baget: two boxes where you describe your taste, one for smoky perfume and one for mid-century furniture",
                                     "Say what you're into, in your own words"),
                                    ("finds", "Finds in Baget: a Baltic watch from the Watch Desk scout, with its price, store and a short description",
                                     "Finds arrive with a photo, price and store"),
                                    ("texts", "Messages from Baget's scouts about new watches, sneakers and fragrances",
                                     "Your scouts message you when something's good"),
                                    ("scouts", "Three scouts in Baget: Scent Hunter, Sneaker Scout and Watch Desk",
                                     "A scout for each thing you love")])
    body = f"""
<section class="hero scanhero"><div class="wrap">
<h1>An AI personal shopper that learns your taste and finds things you'll love</h1>
<figure class="scan" id="scan">
<p class="you" aria-live="polite"><span>“Smells like a forest after rain. Nothing sweet.”</span></p>
<div class="stage"><canvas aria-hidden="true"></canvas><img src="assets/scan-forest.webp" alt="Hermann à mes côtés perfume by Etat Libre d'Orange" width="1000" height="1000" fetchpriority="high" draggable="false"></div>
<div class="got"><b>Hermann à mes côtés</b><span>Etat Libre d'Orange · $195 at Ministry of Scent</span><p>It's like walking through a damp forest right after a storm.</p></div>
<div class="picks" hidden></div>
<figcaption class="note">Real finds from Baget's scouts, December 2026. Prices can change.</figcaption>
</figure>
<div class="say"><p class="lead">Tell Baget what you're into. AI scouts search stores across the web, learn from every like and pass, and bring you picks worth your time, each with the reason it suits you. Free on iPhone and Android.</p>
{cta(path)}
</div>
</div></section>
<script src="assets/scan.js" defer></script>

<section class="wrap"><h2>How Baget works</h2>
<ol class="steps">
<li><strong>Tell it what you're into.</strong> Describe your taste in your own words, like smoky perfume or mid-century furniture. Each one becomes a scout.</li>
<li><strong>Scouts hunt and learn.</strong> They look through official stores, big retailers, resale sites and small boutiques, and every like and pass sharpens what they bring back.</li>
<li><strong>You decide.</strong> Each find comes with a real photo, the price, the store and why it fits you. Tap through to the store's own page and check out yourself.</li>
</ol></section>

<section class="wrap"><h2>Why people use it</h2>
<div class="cards">
<div><h3>Finds what you wouldn't search for</h3><p>Ask for a fresh, citrusy fragrance under $100 and a scout might come back with Bon Parfumeur's 004 Gin, from a small shop you'd never have checked.</p></div>
<div><h3>Learns from one tap</h3><p>Pass on a find and say what was off: the product, the brand or the price. Your next picks change, and you can see what each scout has learned.</p></div>
<div><h3>Tells you why</h3><p>"Roasted chestnut, clove and vanilla with a real smoky edge." Every find says why it fits you and who the brand is.</p></div>
<div><h3>A second opinion before you buy</h3><p>Send a find to a friend and get their yes or no before you check out.</p></div>
</div></section>

<section class="wrap"><h2>What Baget can find</h2>
<p>Fragrance and niche perfume · sneakers · clothing and streetwear · watches · bags and accessories · furniture and home decor · collectibles and trading cards · tech and gadgets · gifts · hobby gear for fishing, camping, cycling and golf. If you're into it, a scout can hunt it.</p>
<p>Curious what scouts are turning up? See <a href="found/">Found this week</a>.</p></section>

<section class="shots"><div class="wrap strip">{shots}</div></section>

<section class="wrap"><h2>Free and Pro</h2>
<div class="cards two">
<div><h3>Free</h3><p>2 scouts that hunt once a day, in a window you choose. Every find explained, friends, and your For You feed.</p></div>
<div><h3>Baget Pro · $9.99/month or $99.99/year</h3><p>Up to 5 scouts that hunt around the clock, with twice as many searches and more stores on every hunt.</p></div>
</div></section>

<section class="wrap faq"><h2>Questions</h2>{faq_html(HOME_FAQ)}</section>

<section class="wrap end" id="get"><h2>Get your own scouts</h2><p>Free on iPhone and Android. Pick what you're into and your scouts start hunting.</p>{cta(path)}</section>
"""
    return page(path, "Baget: AI Personal Shopper for iPhone and Android",
                "Baget is an AI personal shopper: AI scouts learn your taste and find things you'll love across the web, "
                "including ones you didn't know to look for. Free on iPhone and Android.",
                body, [ORG, APP, faq_ld(HOME_FAQ)])


# ---------------------------------------------------------------- compare

def compare():
    path = "compare/"
    rows = [
        ("Baget", "Yes: scouts keep hunting on their own", "Yes, from every like and pass", "Yes, that's the point",
         "The store's own page; you check out"),
        ("Search engines and marketplaces (Google Shopping, Amazon)", "No: you search when you think of it",
         "Partly, from your history on that site", "Sometimes, as recommendations", "That site or its sellers"),
        ("Price trackers (Keepa, CamelCamelCamel, Honey)", "Yes, for products you've already chosen",
         "No", "No", "The store"),
        ("AI chat assistants (ChatGPT, Gemini)", "Mostly when you ask", "Partly, if memory is on",
         "When you ask for ideas", "Links to stores"),
        ("Inspiration apps (Pinterest, Instagram saves)", "No", "Yes, for inspiration",
         "Yes, though often without a store or price", "Varies"),
    ]
    table = "".join(f"<tr><th scope=row>{e(a)}</th><td>{e(b)}</td><td>{e(c)}</td><td>{e(d)}</td><td>{e(x)}</td></tr>" for a, b, c, d, x in rows)
    qas = [
        ("Is Baget a price tracker?",
         "No. A price tracker watches a product you've already picked. Baget is an AI personal shopper: it learns your "
         "taste and finds things you haven't picked yet. It can keep an eye on something you've liked, but discovery "
         "comes first."),
        ("Can I use Baget with other shopping tools?",
         "Yes. Baget always sends you to the store's own page, so it works alongside whatever you already use to "
         "compare prices or check out."),
    ]
    body = f"""
<section class="wrap article">
<p class="eyebrow"><a href="../">Baget</a> › Compare</p>
<h1>Baget vs. other ways to find things you'll love</h1>
<p class="lead">Most shopping tools wait for you: you search, you set an alert on something you've already chosen, or you ask a chatbot. Baget works the other way around. AI scouts that know your taste keep looking on their own and bring you things, including ones you didn't know to search for.</p>
<div class="tablewrap"><table>
<thead><tr><th></th><th>Keeps looking without you</th><th>Learns your taste over time</th><th>Shows things you didn't search for</th><th>Where you buy</th></tr></thead>
<tbody>{table}</tbody></table></div>
<h2>When to use which</h2>
<p><strong>Use search</strong> when you know exactly what you want and just need a store. <strong>Use a price tracker</strong> when you've picked a product and are waiting for a better price. <strong>Ask a chat assistant</strong> for a one-off answer or gift idea. <strong>Use inspiration apps</strong> to collect a mood.</p>
<p><strong>Use Baget</strong> when you want someone with your taste to keep looking for you: new brands in a style you love, the right vintage piece, a scent like the one you wear but different, or a gift that fits the person.</p>
<h2>Questions</h2>{faq_html(qas)}
{cta(path)}
</section>"""
    return page(path, "Baget vs. Google, price trackers, ChatGPT and Pinterest | Baget",
                "How Baget, an AI personal shopper, compares with search, price trackers, AI chat assistants and "
                "inspiration apps, and when to use each.", body,
                [ORG, faq_ld(qas), crumbs([("Baget", ""), ("Compare", path)])], "article")


# ---------------------------------------------------------------- what is an AI personal shopper

def explainer():
    path = "ai-personal-shopper/"
    qas = [
        ("Is an AI personal shopper the same as a price tracker?",
         "No. A price tracker watches products you've already chosen. An AI personal shopper finds products for you, "
         "based on your taste, including ones you didn't know existed."),
        ("Does an AI personal shopper buy things automatically?",
         "Some can, but Baget doesn't: it links you to the store's own page and you check out yourself."),
        ("What's the best AI personal shopper app?",
         "It depends on what you shop for. Look for one that learns from your feedback, covers many stores rather than "
         "one marketplace, explains its picks, and leaves buying to you. Baget is built around all four."),
    ]
    body = f"""
<section class="wrap article">
<p class="eyebrow"><a href="../">Baget</a> › Guide</p>
<h1>What is an AI personal shopper?</h1>
<p class="lead">An AI personal shopper is software that shops on your behalf: it learns what you like, looks across many stores for things that fit, and brings you a short list of picks with the reasons they suit you. Unlike search, it doesn't need you to know what to type, and unlike a price tracker, it finds things you haven't chosen yet.</p>
<h2>How an AI personal shopper works</h2>
<ol class="steps">
<li><strong>It learns your taste.</strong> From what you say you're into, the brands and styles you pick, and above all from what you like and pass on.</li>
<li><strong>It looks for you.</strong> It searches stores, brands' own sites and resale shops, then filters for fit: style, size, budget and what you already have.</li>
<li><strong>It brings back a few good picks.</strong> Each with why it suits you, so you can decide quickly.</li>
<li><strong>It gets better.</strong> Every reaction sharpens the next round.</li>
</ol>
<h2>What makes a good one</h2>
<ul>
<li><strong>It learns from feedback,</strong> not just a one-time quiz.</li>
<li><strong>It covers many stores,</strong> not one marketplace's catalog.</li>
<li><strong>It explains its picks,</strong> so you learn what you like too.</li>
<li><strong>It leaves buying to you,</strong> on the store's own page.</li>
<li><strong>It's clear about money:</strong> how it's paid, and that stores can't pay to be shown to you.</li>
</ul>
<h2>How Baget does it</h2>
<p>{e(ONE_LINER)} Each scout focuses on one interest, from niche fragrance to mid-century lamps to fishing gear, and you can chat with it to steer it ("more like this", "nothing over $200"). See <a href="../compare/">how Baget compares</a> with search, price trackers and chat assistants, or <a href="../found/">what scouts found this week</a>.</p>
<h2>Questions</h2>{faq_html(qas)}
{cta(path)}
</section>"""
    art = {"@context": "https://schema.org", "@type": "Article", "headline": "What is an AI personal shopper?",
           "description": "What an AI personal shopper is, how it works, and what makes a good one.",
           "author": {"@type": "Organization", "name": "Baget"}, "publisher": {"@type": "Organization", "name": "Baget", "logo": {"@type": "ImageObject", "url": SITE + "/assets/icon-512.png"}},
           "mainEntityOfPage": f"{SITE}/{path}", "image": SITE + "/assets/og.png", "dateModified": TODAY.isoformat()}
    return page(path, "What is an AI personal shopper? How it works | Baget",
                "An AI personal shopper learns your taste, looks across many stores and brings you a few picks with "
                "why they suit you. How it works, what makes a good one, and how Baget does it.",
                body, [art, faq_ld(qas), crumbs([("Baget", ""), ("What is an AI personal shopper?", path)])], "article")


# ---------------------------------------------------------------- found this week

def load_weeks():
    weeks = []
    for f in sorted(glob.glob("data/found/*.json"), reverse=True):
        day = os.path.basename(f)[:-5]
        try:
            d = json.load(open(f))
            end = dt.date.fromisoformat(day)
        except Exception:
            continue
        cats = [c for c in d.get("categories", []) if c.get("category") in CATS and c.get("items")]
        if cats:
            weeks.append((end, int(d.get("days", 7)), cats))
    return weeks


def span(end, days):
    start = end - dt.timedelta(days=days)
    last = end - dt.timedelta(days=1)
    if start.month == last.month:
        return f"{start:%B} {start.day}–{last.day}, {last.year}"
    return f"{start:%B} {start.day} – {last:%B} {last.day}, {last.year}"


def _tidy(t):
    """Store titles in all caps ("AIR BAKIN HIGH SP") read as shouting; give them normal casing."""
    return t.title() if t.isupper() and len(t) >= 4 else t


def proof_line(it):
    """First-hand detail for one pick: how many scouts found it and how often people saved it."""
    n, saves = int(it.get("scouts") or 0), int(it.get("saves") or 0)
    bits = []
    if n:
        bits.append("Found by 1 scout" if n == 1 else f"Found by {n} scouts")
    if saves:
        bits.append("saved once" if saves == 1 else f"saved {saves} times")
    return " · ".join(bits)


def item_html(it, detail=False):
    title, brand = _tidy((it.get("title") or "").strip()), _tidy((it.get("brand") or "").strip())
    store = re.sub(r"^www\.", "", it.get("store") or "")
    shown = title if (not brand or title.lower().startswith(brand.lower())) else f"{brand} {title}"
    link = GO.format(id=it["id"]) if UUID.match(str(it.get("id", ""))) else None
    name = f'<a href="{e(link)}" rel="sponsored nofollow">{e(shown)}</a>' if link else e(shown)
    if detail:
        about, proof = (it.get("about") or "").strip(), proof_line(it)
        extra = (f'<span class="about">{e(about)}</span>' if about else "") + (f'<span class="proof">{e(proof)}</span>' if proof else "")
        return f'<li>{name}<span class="store">{e(store)}</span>{extra}</li>', shown
    return f'<li>{name}<span class="store">{e(store)}</span></li>', shown


def week_body(end, days, cats, path, latest):
    n = sum(len(c["items"]) for c in cats)
    labels = [CATS[c["category"]].lower() for c in cats]
    joined = ", ".join(labels[:-1]) + " and " + labels[-1] if len(labels) > 1 else labels[0]
    sections, names = [], []
    for c in cats:
        lis = []
        for it in c["items"]:
            h, nm = item_html(it); lis.append(h); names.append(nm)
        sections.append(f'<h2 id="{c["category"]}">{e(CATS[c["category"]])}</h2><ol class="found">{"".join(lis)}</ol>')
    title = f"Found this week: {span(end, days)}"
    body = f"""
<section class="wrap article">
<p class="eyebrow"><a href="{rel(path, '')}">Baget</a> › <a href="{rel(path, 'found/')}">Found this week</a>{'' if latest else ' › ' + e(span(end, days))}</p>
<h1>{e('What Baget’s scouts found this week' if latest else title)}</h1>
<p class="lead">Every day, Baget's AI scouts look through official stores, boutiques and resale sites for the people they work for. Here is a sample of what they turned up between {e(span(end, days))}: {n} products across {e(joined)}. It's what real scouts found, not paid placement.</p>
<p class="note">Prices and stock change quickly, so check the store. Want picks chosen for your own taste? <a href="{APP_STORE}">Get Baget</a>.</p>
{''.join(sections)}
{cta(path, 'Get scouts that hunt for your taste')}
</section>"""
    ld = {"@context": "https://schema.org", "@type": "ItemList", "name": title, "numberOfItems": len(names),
          "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": nm} for i, nm in enumerate(names)]}
    return body, ld, title, n, joined


def found_pages():
    weeks = load_weeks()
    out = {}
    if not weeks:
        body = f"""<section class="wrap article"><p class="eyebrow"><a href="../">Baget</a> › Found this week</p>
<h1>What Baget's scouts found this week</h1><p class="lead">A weekly sample of what Baget's AI scouts turn up across the web. The first list is on its way.</p>{cta('found/')}</section>"""
        out["found/"] = page("found/", "Found this week | Baget", "A weekly sample of what Baget's AI scouts find across the web.", body, [ORG])
        return out, []
    for i, (end, days, cats) in enumerate(weeks):
        p = f"found/{end.isoformat()}/"
        body, ld, title, n, joined = week_body(end, days, cats, p, False)
        out[p] = page(p, f"{title} | Baget", f"{n} products Baget's AI scouts found across {joined}, {span(end, days)}.",
                      body, [ld, crumbs([("Baget", ""), ("Found this week", "found/"), (span(end, days), p)])], "article")
    end, days, cats = weeks[0]
    body, ld, title, n, joined = week_body(end, days, cats, "found/", True)
    past = "".join(f'<li><a href="{w.isoformat()}/">{e(span(w, d))}</a></li>' for w, d, _ in weeks)
    body = body.replace("</section>", f'<h2>Past weeks</h2><ul class="past">{past}</ul></section>', 1)
    out["found/"] = page("found/", f"Found this week ({span(end, days)}) | Baget",
                         f"What Baget's AI scouts found this week: {n} products across {joined}.",
                         body, [ld, crumbs([("Baget", ""), ("Found this week", "found/")])], "article")
    return out, weeks


# ---------------------------------------------------------------- gift guides (holiday season)

GUIDES = {
    "sneakerheads": ("gifts-for-sneakerheads", "Gifts for sneakerheads",
                     "Sneaker gift ideas for the sneakerhead on your list: classic runners, retros and everyday pairs Baget's AI scouts found at real stores this month.",
                     "Shopping for someone who already owns more sneakers than you can count? These are pairs Baget's scouts turned up for real sneaker fans this month, from retro runners to grails, at official stores, boutiques and resale shops.",
                     "Sizes matter: if you don't know theirs, check a pair they wear, or pick a style that runs true to size. Many stores offer gift receipts and easy exchanges in December."),
    "fragrance-under-100": ("fragrance-gifts-under-100", "Fragrance gifts under $100",
                            "Perfume and cologne gift ideas under $100: niche houses, discovery sets and travel sprays Baget's AI scouts found this month.",
                            "Fragrance is a personal gift, which is why these come from scouts that hunt for people's actual taste. All of them were listed for under $100 when a scout found them, from indie houses to discovery sets.",
                            "Not sure of their taste? A discovery set or travel spray is a safe start: they can try several scents and find the one they love."),
    "under-50": ("gifts-under-50", "Gifts under $50",
                 "Good gift ideas under $50 across sneakers, clothing and fragrance, found by Baget's AI scouts at real stores this month.",
                 "A great gift doesn't have to cost much. Everything here was listed for under $50 when Baget's scouts found it: sneakers, clothing and fragrance people actually liked.",
                 "Prices change quickly, especially in December, so check the store's page for today's price."),
    "style": ("gifts-for-the-stylish", "Gifts for the stylish one",
              "Clothing and accessories gift ideas for the person with great taste, from streetwear to outdoor gear, found by Baget's AI scouts this month.",
              "For the friend who always looks put together: clothing and accessories Baget's scouts found for people who care about style, from streetwear labels to technical outerwear.",
              "If you're unsure of their size, accessories like gloves, hats and bags are an easy win."),
    "watch-lovers": ("gifts-for-watch-lovers", "Gifts for watch lovers",
                     "Watch gift ideas for the watch lover on your list: heritage divers, chronographs and everyday automatics found by Baget's AI scouts.",
                     "Watches are a gift people keep for years. These are pieces Baget's scouts found for real watch fans this month, from affordable automatics to heritage divers and pre-owned classics.",
                     "For pre-owned watches, buy from sellers that offer authentication and a return window."),
    "home": ("home-gifts", "Home and decor gifts",
             "Home and decor gift ideas, from statement furniture to lighting, found by Baget's AI scouts this month.",
             "Pieces for the person who's always rearranging their place: furniture and decor Baget's scouts found this month.",
             "For bigger pieces, check delivery dates before you order."),
}
GIFTS_FAQ = [
    ("How can AI help me find a gift?",
     "Tell an AI personal shopper who the gift is for and what they're into. Baget creates a gift scout that searches "
     "stores across the web and brings back a short list of ideas with why each one fits, so you aren't scrolling "
     "endless \"top 50 gifts\" lists."),
    ("Where do these gift ideas come from?",
     "From Baget's AI scouts. They hunt every day for the people they work for, and these pages show products their "
     "scouts found in the last 30 days. No store paid to be here."),
    ("Are the prices current?",
     "Prices and stock change quickly in December. The price ranges were right when a scout found each product, so "
     "always check the store's page before you buy."),
]


def _words(t):
    return {w for w in re.findall(r"[a-z0-9]+", t.lower()) if len(w) > 1 and w not in {"the", "and", "for", "men", "mens", "women", "womens", "shoes", "shoe", "sneakers", "sneaker", "free", "shipping", "watch", "eau", "de", "parfum"}}


def dedupe(items, keep=12):
    """Drops near-duplicates (the same model from two stores, or two listings of one product)."""
    out, seen = [], []
    for it in items:
        w = _words(it.get("title") or "")
        if not w or any(len(w & s) / max(1, min(len(w), len(s))) >= 0.6 for s in seen):
            continue
        out.append(it); seen.append(w)
        if len(out) >= keep:
            break
    return out


def load_gifts():
    try:
        d = json.load(open("data/gifts.json"))
    except Exception:
        return []
    out = []
    for g in d.get("guides", []):
        if g.get("key") in GUIDES:
            items = dedupe(g.get("items") or [])
            if len(items) >= 6:
                out.append((g["key"], items, {k: g.get(k) for k in ("scouts", "stores", "products")}))
    return out


def gift_pages():
    guides = load_gifts()
    if not guides:
        return {}, []
    out, paths = {}, []
    for key, items, st in guides:
        slug, h1, desc, lead, tip = GUIDES[key]
        p = f"gifts/{slug}/"
        lis, names = [], []
        for it in items:
            h, nm = item_html(it, detail=True); lis.append(h); names.append(nm)
        others = "".join(f'<li><a href="../{GUIDES[k][0]}/">{e(GUIDES[k][1])}</a></li>' for k, _, _ in guides if k != key)
        stat = ""
        if st.get("scouts") and st.get("stores") and st.get("products"):
            stat = (f'<p class="proofbar"><strong>{int(st["scouts"])}</strong> scouts · <strong>{int(st["stores"])}</strong> stores · '
                    f'<strong>{int(st["products"]):,}</strong> products they found in the last 30 days, narrowed to these {len(items)}</p>')
        body = f"""
<section class="wrap article">
<p class="eyebrow"><a href="../../">Baget</a> › <a href="../">Gift guides</a> › {e(h1)}</p>
<h1>{e(h1)}: {TODAY.year} holiday picks</h1>
<p class="lead">{e(lead)}</p>
{stat}
<ol class="found">{''.join(lis)}</ol>
<h2>How these picks were made</h2>
<p>Every product here was found by a Baget scout hunting for a real person's taste, not pulled from a press release or a
store's bestseller list. We count how many scouts found each product and how often people saved it, keep one listing per
product and no more than two per brand, and leave out anything sold out. The short notes are Baget's own descriptions
of each product. No store paid to be on this page; some links are affiliate links, which can earn Baget a small
commission at no cost to you.</p>
<p class="note">{e(tip)} Picks change as scouts find new things; last updated {TODAY:%B} {TODAY.day}, {TODAY.year}.</p>
<h2>Want ideas picked for one person?</h2>
<p>Tell Baget who you're shopping for and what they love, and a gift scout hunts stores everywhere for things they'll like, with why each one fits. Free on iPhone and Android.</p>
{cta(p, 'Start a gift scout in Baget')}
<h2>More gift guides</h2><ul class="past">{others}</ul>
</section>"""
        ld = {"@context": "https://schema.org", "@type": "ItemList", "name": f"{h1} ({TODAY.year})", "numberOfItems": len(names),
              "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": nm} for i, nm in enumerate(names)]}
        out[p] = page(p, f"{h1} ({TODAY.year}): ideas found by AI scouts | Baget", desc, body,
                      [ld, crumbs([("Baget", ""), ("Gift guides", "gifts/"), (h1, p)])], "article")
        paths.append(p)
    cards = "".join(f'<div><h3><a href="{GUIDES[k][0]}/">{e(GUIDES[k][1])}</a></h3><p>{e(GUIDES[k][2].split(":")[0])}.</p></div>' for k, _, _ in guides)
    body = f"""
<section class="wrap article">
<p class="eyebrow"><a href="../">Baget</a> › Gift guides</p>
<h1>Holiday gift ideas {TODAY.year}, found by AI scouts</h1>
<p class="lead">Gift guides built from what Baget's AI scouts actually found at real stores in the last 30 days, not paid placements or recycled lists. Pick the person you're shopping for.</p>
<div class="cards">{cards}</div>
<h2>Shopping for someone specific?</h2>
<p>Gift guides are a starting point. In Baget, you can tell a scout who the gift is for, what they're into and your budget, and it hunts for ideas that fit them. See also: <a href="../ai-gift-finder/">how an AI gift finder works</a>.</p>
{cta('gifts/', 'Start a gift scout in Baget')}
<h2>Questions</h2>{faq_html(GIFTS_FAQ)}
</section>"""
    out["gifts/"] = page("gifts/", f"Holiday gift ideas {TODAY.year}, found by AI scouts | Baget",
                         "Holiday gift guides built from what Baget's AI scouts found at real stores this month: sneakers, fragrance, watches, style and gifts under $50.",
                         body, [faq_ld(GIFTS_FAQ), crumbs([("Baget", ""), ("Gift guides", "gifts/")])], "article")
    return out, ["gifts/"] + paths


# ---------------------------------------------------------------- AI finder pages

FINDERS = {
    "ai-perfume-finder/": dict(
        h1="AI perfume finder", what="fragrance", cat="fragrance", gift="fragrance-under-100",
        title="AI perfume finder: discover fragrances you'll love | Baget",
        desc="Baget's AI perfume finder learns the notes and houses you like and finds fragrances that fit, from niche houses to discovery sets.",
        lead="An AI perfume finder learns the notes, houses and moods you like, then searches perfume shops, niche houses and big retailers for fragrances that fit, including ones you'd never have smelled in a department store.",
        looks=["Notes and accords you love or avoid (vanilla, oud, citrus, musk)", "Houses you trust and similar niche ones you haven't tried",
               "Concentration and size: eau de parfum, extrait, travel sprays, discovery sets", "Your budget per bottle"],
        qas=[("Can AI really pick a perfume for me?", "It can't smell, but it can learn your taste from the scents you already love and the ones you pass on, and match notes, houses and styles across thousands of products. You decide what to sample."),
             ("Does Baget find niche fragrance?", "Yes. Scouts search niche houses' own sites and specialist shops as well as big retailers, which is where many people find their next favorite."),
             ("Is it a dupe finder?", "Baget isn't built around dupes, but you can tell your scout to look for affordable alternatives to a scent you love.")]),
    "ai-sneaker-finder/": dict(
        h1="AI sneaker finder", what="sneakers", cat="sneakers", gift="sneakerheads",
        title="AI sneaker finder: find shoes by style, size or photo | Baget",
        desc="Baget's AI sneaker finder learns the silhouettes, brands and colorways you like, from your likes or photos of pairs you love, and finds shoes in your size across stores and resale sites.",
        lead="An AI sneaker finder learns the silhouettes, brands and colorways you like and searches official stores, boutiques and resale sites for pairs in your size, including models you didn't know to look for.",
        looks=["Silhouettes you wear (runners, retros, skate, trail)", "Brands and collabs you follow, and similar ones", "Your size, so it skips pairs that aren't available in it", "Colorways and materials you like or avoid", "Photos of pairs you love: add them to your scout's taste board and it hunts for that look"],
        qas=[("Can I find shoes from a photo?", "Yes, by style. Add photos of pairs you love to your scout's taste board and Baget reads the look (silhouette, colors, materials) and hunts for shoes like them. It isn't a reverse image search for one exact listing; it finds pairs that match the style, in your size."),
             ("Is Baget a sneaker bot or release tracker?", "No. Baget doesn't auto-buy or race for drops. It's a personal shopper that learns your style and finds pairs you'll like, then you buy on the store's page."),
             ("Does it check my size?", "Yes. Tell your scout your size and it prefers pairs listed in it, where the store shows sizes."),
             ("Which stores does it search?", "Brand stores, sneaker boutiques, big retailers and resale sites across the US web.")]),
    "ai-watch-finder/": dict(
        h1="AI watch finder", what="watches", cat="watches", gift="watch-lovers",
        title="AI watch finder: find your next watch | Baget",
        desc="Baget's AI watch finder learns the styles, sizes and brands you like and finds new and pre-owned watches that fit your taste and budget.",
        lead="An AI watch finder learns the styles, case sizes and brands you like and searches authorized dealers, brand boutiques and pre-owned specialists for watches that fit your taste and budget.",
        looks=["Style: divers, chronographs, dress, field, GMT", "Case size and materials you prefer", "Movements: automatic, quartz, solar", "New and pre-owned, within your budget"],
        qas=[("Does Baget find pre-owned watches?", "Yes. Scouts look at pre-owned specialists as well as authorized dealers and brand stores. Buy pre-owned from sellers with authentication and returns."),
             ("Can I set a budget?", "Yes. Tell your scout your range, or say \"nothing over $1,000\" in chat, and it keeps to it."),
             ("Does it cover microbrands?", "Yes. Scouts search independent and microbrand stores too.")]),
    "ai-gift-finder/": dict(
        h1="AI gift finder", what="gifts", cat=None, gift=None,
        title="AI gift finder: gift ideas based on their interests | Baget",
        desc="Find gifts based on someone's interests: Baget's AI gift finder takes who you're shopping for, what they're into and your budget, and finds gift ideas across stores.",
        lead="An AI gift finder helps you find gifts based on someone's interests. It takes who you're shopping for, what they're into and your budget, then searches stores across the web for gift ideas that suit that person, each with why it fits.",
        looks=["Who it's for and what they love", "Your budget", "Things that suit their style, not generic best-seller lists", "Ideas from small shops as well as big retailers"],
        qas=[("How do I find gifts based on someone's interests?", "Start a gift scout in Baget and describe the person: what they're into, their style, and your budget. The scout hunts stores for things that fit those interests and says why each idea suits them."),
             ("How do I find a gift with AI?", "In Baget, start a gift scout: say who it's for, what they like and your budget. It hunts and brings back a short list of ideas with why each one fits."),
             ("Can it use a friend's taste?", "Yes. If a friend uses Baget and shares their taste, you can see gift ideas based on what they like."),
             ("Is it free?", "Yes. Baget is free on iPhone and Android with 2 scouts.")]),
    "ai-fashion-stylist/": dict(
        h1="AI fashion stylist", what="clothing", cat="apparel", gift="style",
        title="AI fashion stylist and clothing finder | Baget",
        desc="Baget works like an AI stylist for shopping: it learns your style, sizes and brands and finds clothing you'll like across stores.",
        lead="Baget works like an AI stylist for shopping: it learns your style, sizes and favorite brands from what you like and pass on, then finds clothing across brand stores, boutiques and resale sites that suits you.",
        looks=["Your style: streetwear, workwear, minimal, outdoor, vintage", "Brands you love and similar labels you don't know yet", "Your sizes and fit preferences", "What you already own, so it doesn't repeat it"],
        qas=[("Does Baget plan outfits?", "Its focus is finding pieces you'll like, with why each one suits your style, rather than planning outfits from your closet."),
             ("Does it find vintage and resale?", "Yes. Scouts search resale and vintage shops as well as new."),
             ("Can it shop for women's and men's clothing?", "Yes. Tell Baget who you shop for during setup.")]),
    "ai-vintage-furniture-finder/": dict(
        h1="AI vintage furniture finder", what="furniture", cat="furniture", gift="home",
        title="AI vintage and furniture finder | Baget",
        desc="Baget's AI scouts learn your design taste and find furniture and decor, from mid-century pieces to modern lighting, across stores and resale sites.",
        lead="Baget's scouts learn your design taste, from mid-century to modern, and search furniture stores, design shops and resale sites for pieces that fit your space and budget.",
        looks=["Eras and styles: mid-century, Scandinavian, modern, industrial", "Designers and makers you like", "Materials and colors", "New and vintage, within your budget"],
        qas=[("Does it search resale sites?", "Yes. Scouts look across resale and vintage shops as well as new furniture stores."),
             ("Can I show it a photo of something I like?", "Yes. Share photos with your scout and it learns the style from them."),
             ("Does it handle delivery?", "No. You buy on the store's own page, so delivery is through the store.")]),
}


def finder_pages(weeks, gifts):
    gift_items = {k: v for k, v, _ in gifts}
    out = {}
    for p, f in FINDERS.items():
        sample = []
        if f["gift"] and f["gift"] in gift_items:
            sample = gift_items[f["gift"]][:6]
        elif f["cat"] and weeks:
            for c in weeks[0][2]:
                if c["category"] == f["cat"]:
                    sample = dedupe(c["items"], 6)
        found = ""
        if sample:
            lis = "".join(item_html(it)[0] for it in sample)
            found = f'<h2>Recent {e(f["what"])} finds</h2><p>A few things Baget\'s scouts found for real people recently:</p><ol class="found">{lis}</ol>'
        if f["gift"] and f["gift"] in gift_items:
            found += f'<p>More: <a href="../gifts/{GUIDES[f["gift"]][0]}/">{e(GUIDES[f["gift"]][1])}</a>.</p>'
        if p == "ai-gift-finder/" and gifts:
            found = '<h2>Gift guides</h2><ul class="past">' + "".join(f'<li><a href="../gifts/{GUIDES[k][0]}/">{e(GUIDES[k][1])}</a></li>' for k, _, _ in gifts) + "</ul>"
        looks = "".join(f"<li>{e(x)}</li>" for x in f["looks"])
        body = f"""
<section class="wrap article">
<p class="eyebrow"><a href="../">Baget</a> › {e(f['h1'])}</p>
<h1>{e(f['h1'])}</h1>
<p class="lead">{e(f['lead'])}</p>
<h2>How it works in Baget</h2>
<ol class="steps">
<li><strong>Tell it what you're into.</strong> Pick a few things you like, or describe it in your own words.</li>
<li><strong>A scout hunts for you.</strong> It searches stores across the web every day.</li>
<li><strong>You like or pass.</strong> Each reaction teaches it your taste, so the next picks are sharper.</li>
<li><strong>You buy on the store's page.</strong> Baget never checks out for you.</li>
</ol>
<h2>What your scout looks at</h2><ul>{looks}</ul>
{found}
{cta(p)}
<h2>Questions</h2>{faq_html(f['qas'])}
<p class="note">Related: <a href="../ai-personal-shopper/">What is an AI personal shopper?</a> · <a href="../compare/">How Baget compares</a></p>
</section>"""
        out[p] = page(p, f["title"], f["desc"], body, [APP, faq_ld(f["qas"]), crumbs([("Baget", ""), (f["h1"], p)])], "article")
    return out


# ---------------------------------------------------------------- press

def accessibility_page():
    p = "accessibility/"
    body = f"""
<section class="wrap article">
<p class="eyebrow"><a href="../">Baget</a> › Accessibility</p>
<h1>Accessibility</h1>
<p class="lead">We want everyone to be able to use Baget and this website, including people who use a screen reader, keyboard, zoom or other assistive technology.</p>
<h2>What we do</h2>
<ul>
<li>We aim to meet the Web Content Accessibility Guidelines (WCAG) 2.2 at level AA.</li>
<li>Every page declares its language, uses real headings and landmarks, and has a "Skip to content" link.</li>
<li>Images have text descriptions; decorative ones are hidden from screen readers.</li>
<li>Text and buttons meet AA color contrast, and every link and button shows a visible outline when you move to it with the keyboard.</li>
<li>Pages work when zoomed to 200% and don't block pinch-zoom.</li>
<li>In the Baget app we're working through the same standards for VoiceOver on iPhone and TalkBack on Android.</li>
</ul>
<h2>Tell us about a problem</h2>
<p>If something on this site or in the app is hard to use with your setup, email <a href="mailto:{EMAIL}">{EMAIL}</a> with the page or screen and what happened. We'll reply and work on a fix as quickly as we can. If you need something from the site in another format, ask and we'll send it.</p>
<p class="fine">Last reviewed {TODAY.strftime("%B %-d, %Y")}.</p>
</section>"""
    return {p: page(p, "Accessibility | Baget", "How Baget makes its website and app usable for everyone, and how to report an accessibility problem.", body)}


def add_page():
    """Where a friend's invite lands (shopbaget.com/add/?u=their-username). The username is only read in the browser."""
    p = "add/"
    body = f"""
<section class="wrap article invite">
<h1 id="who">A friend wants to compare taste with you</h1>
<p class="lead">Baget is an AI personal shopper. Add each other to see how close your taste is and send each other finds.</p>
<h2>1. Get Baget</h2>
<p class="ctarow"><a class="cta" id="ios" href="{APP_STORE}">App Store</a><a class="cta" id="play" href="{PLAY_STORE}">Google Play</a><span class="note">Free · US</span></p>
<div id="step2" hidden>
<h2>2. Add your friend</h2>
<p>Once you're signed in to Baget, come back to this page and tap:</p>
<p class="ctarow"><a class="cta" id="open" href="baget://add"></a></p>
<p class="note">If Baget opens but doesn't ask you to add them, go to Friends, tap "Add by username" and enter <strong id="name"></strong>. <button type="button" id="copy" class="linkbtn">Copy username</button></p>
</div>
<p id="desk" class="note" hidden>On a computer? Open this link on your phone.</p>
</section>
<script>
(() => {{
  const $ = (id) => document.getElementById(id), ua = navigator.userAgent;
  const android = /Android/i.test(ua), ios = /iPhone|iPad|iPod/i.test(ua) || (/Macintosh/.test(ua) && navigator.maxTouchPoints > 1);
  if (android) $("ios").remove(); else if (ios) $("play").remove(); else $("desk").hidden = false;
  const u = (new URLSearchParams(location.search).get("u") || "").trim().replace(/^@/, "").toLowerCase();
  if (!/^[a-z0-9._]{{3,24}}$/.test(u)) return;
  $("who").textContent = "@" + u + " wants to compare taste with you";
  $("open").textContent = "Add @" + u; $("open").href = "baget://add?u=" + encodeURIComponent(u);
  $("name").textContent = "@" + u; $("step2").hidden = false;
  $("copy").onclick = async () => {{ try {{ await navigator.clipboard.writeText("@" + u); $("copy").textContent = "Copied"; }} catch {{ $("copy").textContent = "@" + u; }} }};
}})();
</script>"""
    h = page(p, "Add your friend on Baget", "Compare taste with your friend and send each other finds on Baget, the AI personal shopper.", body)
    # Not a page to search for. And Safari's "Open" banner has to carry the friend's username into the app.
    banner = f'<meta name="apple-itunes-app" content="app-id={APP_ID}, app-argument={SITE}/{p}">'
    assert banner in h
    return {p: h.replace(banner, f"""<meta name="robots" content="noindex">
<script>(() => {{ const m = document.createElement("meta"); m.name = "apple-itunes-app"; m.content = "app-id={APP_ID}, app-argument=" + location.origin + "/add/" + location.search.replace(/,/g, ""); document.head.append(m); }})();</script>""")}


def vote_page():
    """Where "Should I get this?" links land (shopbaget.com/v/?c=code). Everything is filled in by assets/vote.js."""
    no = """<svg aria-hidden="true" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round"><path d="M6 6l12 12M18 6L6 18"/></svg>"""
    yes = """<svg aria-hidden="true" width="24" height="24" viewBox="0 0 24 24" fill="currentColor"><path d="M12 20.5C5 15.6 2.5 12.2 2.5 8.6 2.5 5.9 4.6 4 7.1 4c1.900 0 3.700 1 4.900 2.800C13.200 5 15 4 16.900 4c2.500 0 4.600 1.900 4.600 4.600 0 3.600-2.500 7-9.500 11.900z"/></svg>"""
    return {"v/": f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Should I get this? | Baget</title>
<meta name="description" content="Your friend wants a second opinion. One tap, no app, no sign-up.">
<meta name="robots" content="noindex"><meta name="referrer" content="no-referrer">
<meta property="og:type" content="website"><meta property="og:site_name" content="Baget"><meta property="og:title" content="Should I get this?">
<meta property="og:description" content="Tap to vote. No app, no sign-up."><meta property="og:image" content="{SITE}/assets/og-vote.png">
<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta name="twitter:card" content="summary_large_image">
<link rel="icon" type="image/png" href="../assets/favicon.png"><link rel="stylesheet" href="../assets/site.css"><link rel="stylesheet" href="../assets/vote.css"></head>
<body><main class="vote">
<section id="load"><div class="middle"><p role="status">Loading…</p></div></section>
<section id="ask" hidden>
<div class="who"><div class="dot" id="dot" aria-hidden="true"></div><div><p><span data-name></span> wants to know</p><h1>Should I get this?</h1></div></div>
<div class="photo"><img id="pic" alt=""></div>
<div class="facts"><h2 id="title"></h2><p class="price" id="price"></p><p class="about" id="about"></p></div>
<div class="pair"><button type="button" class="no" id="no">{no}Pass</button><button type="button" class="yes" id="yes">{yes}Get it</button></div>
<p class="hint" id="hint" role="status">One tap. No app, no sign-up.</p>
</section>
<section id="after" class="after" hidden>
<div class="done"><img id="small" alt=""><div><h1>Your vote is in</h1><p><span id="said"></span> <button type="button" class="linkbtn" id="change" style="display:inline;min-height:0;padding:0;font-weight:400;font-size:15px;border-radius:0">Change it</button></p></div></div>
<form id="form"><label class="sr" for="name">Your first name</label><input id="name" maxlength="24" autocomplete="given-name" placeholder="Your first name (optional)">
<div><label class="sr" id="whylabel" for="why">Say why</label><input id="why" maxlength="140" autocomplete="off"><button class="no" id="send">Send</button></div></form>
<p id="sent" role="status" hidden>Sent to <span data-name></span>.</p>
<div class="card" id="play" hidden><h2>How close is your taste to <span data-name></span>'s?</h2><p>Pass or like <span id="count">7</span> more finds and see your match.</p>
<div class="fan" aria-hidden="true"><div><img id="fan1" alt=""></div><div><img id="fan2" alt=""></div></div>
<button type="button" id="go" disabled>See our match</button></div>
<div class="card" id="plain" hidden><h2>Want someone hunting for you?</h2><p>Tell Baget what you're into. Its scouts search the web and bring you things you'll love.</p><a class="btn" data-get href="{SITE}/">Get Baget free</a></div>
<p class="get" id="getline">Want scouts of your own? <a data-get href="{SITE}/">Get Baget free</a></p>
</section>
<section id="game" hidden>
<div class="who"><div><p id="nth"></p><h1>Pass or like?</h1></div></div>
<div class="photo"><img id="gpic" alt=""></div>
<div class="facts" aria-live="polite"><h2 id="gtitle"></h2><p class="price" id="gprice"></p></div>
<div class="pair" style="padding-bottom:28px"><button type="button" class="no" id="gno">{no}Pass</button><button type="button" class="yes" id="gyes">{yes}Like</button></div>
</section>
<section id="result" class="after" hidden>
<div class="card" style="justify-content:center"><h2>You and <span data-name></span></h2><p class="big" id="pct" role="status"></p><p id="agreed"></p><p>Baget learns your taste the same way, then scouts the web for you.</p><a class="btn" data-get href="{SITE}/">Get Baget free</a></div>
</section>
<section id="gone" hidden><div class="middle"><h1>This vote is closed</h1><p>Links last 7 days. Ask your friend to send a new one.</p><a class="btn yes" href="{SITE}/">See what Baget does</a></div></section>
<section id="oops" hidden><div class="middle"><h1>That didn't load</h1><p>Check your connection and try again.</p><button type="button" class="yes" id="retry">Try again</button></div></section>
</main><noscript><p style="padding:20px">This page needs JavaScript to count your vote.</p></noscript>
<script src="../assets/vote.js"></script></body></html>
"""}


def press_page():
    p = "press/"
    shots = "".join(f'<a href="../assets/app-{n}.webp"><img src="../assets/app-{n}.webp" alt="Baget screenshot: {n}" width="180" loading="lazy"></a> ' for n in ("today", "finds", "describe", "find", "texts", "scouts"))
    body = f"""
<section class="wrap article">
<p class="eyebrow"><a href="../">Baget</a> › Press</p>
<h1>Press and creators</h1>
<p class="lead">{e(ONE_LINER)}</p>
<h2>Quick facts</h2>
<ul>
<li><strong>What it is:</strong> an AI personal shopper app. AI "scouts" learn each person's taste and find things they'll love, including brands and products they didn't know to look for.</li>
<li><strong>Not:</strong> a price tracker, a drop bot or a marketplace. Baget links to each store's own page and people check out themselves.</li>
<li><strong>Covers:</strong> fragrance, sneakers, clothing, watches, accessories, home and furniture, collectibles, gifts and hobby gear.</li>
<li><strong>Platform:</strong> iPhone, on the App Store in the US since November 2026, and Android, on Google Play in the US since December 2026. <a href="{PLAY_STORE}">Google Play page</a>.</li>
<li><strong>Price:</strong> free with 2 scouts; Baget Pro is $9.99 a month or $99.99 a year.</li>
<li><strong>Made by:</strong> Larry White, an independent developer.</li>
<li><strong>Privacy:</strong> no ads, stores can't pay to be shown, and Baget doesn't sell data. <a href="../privacy/">Privacy policy</a>.</li>
</ul>
<h2>Logo and screenshots</h2>
<p><a href="../assets/icon-512.png"><img src="../assets/icon-512.png" alt="Baget app icon" width="96" height="96"></a></p>
<p>{shots}</p>
<p class="note">Free to use in coverage of Baget. Please don't alter the icon.</p>
<h2>Contact</h2>
<p>Interviews, review access or creator partnerships: <a href="mailto:{EMAIL}">{EMAIL}</a> · Instagram and TikTok <a href="{SOCIAL[0]}">@shopbaget</a></p>
{cta(p)}
</section>"""
    return {p: page(p, "Press and creators | Baget", "Press kit for Baget, the AI personal shopper app: quick facts, logo, screenshots and contact.",
                    body, [ORG, crumbs([("Baget", ""), ("Press", p)])])}


# ---------------------------------------------------------------- sitemap, robots, llms.txt

def sitemap(paths):
    urls = "".join(f"<url><loc>{SITE}/{p}</loc><lastmod>{m}</lastmod></url>" for p, m in paths)
    return f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>\n'


ROBOTS = """# Search engines and AI answer engines are welcome to read and cite this site.
User-agent: *
Allow: /

User-agent: GPTBot
Allow: /
User-agent: OAI-SearchBot
Allow: /
User-agent: ChatGPT-User
Allow: /
User-agent: PerplexityBot
Allow: /
User-agent: ClaudeBot
Allow: /
User-agent: Claude-SearchBot
Allow: /
User-agent: Google-Extended
Allow: /
User-agent: Applebot-Extended
Allow: /
User-agent: Bingbot
Allow: /

Sitemap: {site}/sitemap.xml
"""


def llms_head():
    return f"# Baget\n\n> {ONE_LINER}\n"


def llms(weeks):
    latest = f"- [Found this week]({SITE}/found/): a weekly sample of what Baget's scouts found ({span(weeks[0][0], weeks[0][1])})\n" if weeks else ""
    return f"""# Baget

> {ONE_LINER}

Baget is an AI personal shopper, not a search engine or a price tracker: its scouts learn each person's taste from
likes and passes and bring them things they'll love, including brands and products they didn't know to look for.
It covers fragrance, sneakers, clothing, watches, accessories, furniture and home, collectibles, tech, gifts and
hobby gear. Baget links to each store's own product page and people always check out themselves.

- Platforms (US): iPhone, on the App Store: {APP_STORE}. Android, on Google Play: {PLAY_STORE}
- Price: free with 2 scouts; Baget Pro is $9.99/month or $99.99/year for up to 5 scouts that hunt around the clock.
- Money: Pro subscriptions and affiliate commissions; stores can't pay to be shown, and Baget doesn't sell user data.
- Contact: {EMAIL} · Instagram and TikTok: @shopbaget

## Pages
- [Home]({SITE}/): what Baget is, how it works, pricing and FAQ
- [What is an AI personal shopper?]({SITE}/ai-personal-shopper/)
- [Baget vs. search, price trackers, chat assistants and inspiration apps]({SITE}/compare/)
{latest}- [Holiday gift guides]({SITE}/gifts/): gift ideas built from what scouts found in the last 30 days
- AI finders: [perfume]({SITE}/ai-perfume-finder/), [sneakers]({SITE}/ai-sneaker-finder/), [watches]({SITE}/ai-watch-finder/), [clothing]({SITE}/ai-fashion-stylist/), [furniture]({SITE}/ai-vintage-furniture-finder/), [gifts]({SITE}/ai-gift-finder/)
- [Press kit]({SITE}/press/)
- [Support]({SITE}/support/)
- [Privacy policy]({SITE}/privacy/)
- [Terms of service]({SITE}/terms/)
- [Full text of this site]({SITE}/llms-full.txt)
- [Weekly feed]({SITE}/found/feed.xml)
"""


def atom(weeks):
    """A feed of the weekly lists, so feed readers and crawlers pick up each new week."""
    now = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    entries = ""
    for end, days, cats in weeks[:20]:
        url = f"{SITE}/found/{end.isoformat()}/"
        n = sum(len(c["items"]) for c in cats)
        labels = ", ".join(CATS[c["category"]].lower() for c in cats)
        sample = "; ".join(item_html(it)[1] for c in cats for it in c["items"][:2])
        entries += (f"<entry><title>{e('Found this week: ' + span(end, days))}</title><link href=\"{url}\"/><id>{url}</id>"
                    f"<updated>{end.isoformat()}T13:00:00Z</updated>"
                    f"<summary>{e(f'{n} products Baget scouts found across {labels}, including {sample}.')}</summary></entry>")
    return (f'<?xml version="1.0" encoding="utf-8"?>\n<feed xmlns="http://www.w3.org/2005/Atom"><title>Baget: found this week</title>'
            f'<subtitle>A weekly sample of what Baget\'s AI scouts find across the web.</subtitle>'
            f'<link href="{SITE}/found/"/><link rel="self" href="{SITE}/found/feed.xml"/><id>{SITE}/found/</id>'
            f'<updated>{now}</updated><author><name>Baget</name></author>{entries}</feed>\n')


def llms_full(pages):
    """Every page's text in one plain file, for AI tools that read a site in one go."""
    out = [llms_head()]
    for p, h in pages.items():
        if p in ("add/", "v/"):
            continue
        body = re.sub(r"(?s)<(script|style|header|footer)\b[^>]*>.*?</(script|style|header|footer)>", " ", h)
        body = re.sub(r"(?s)<[^>]+>", " ", body)
        body = html.unescape(re.sub(r"[ \t]+", " ", body))
        body = "\n".join(l.strip() for l in body.splitlines() if l.strip())
        out.append(f"\n\n---\n\n# {SITE}/{p}\n\n{body}")
    return "".join(out) + "\n"


def main():
    pages = {"": home(), "compare/": compare(), "ai-personal-shopper/": explainer()}
    fp, weeks = found_pages()
    pages.update(fp)
    gp, gift_paths = gift_pages()
    pages.update(gp)
    pages.update(finder_pages(weeks, load_gifts()))
    pages.update(press_page())
    pages.update(accessibility_page())
    pages.update(add_page())
    pages.update(vote_page())
    for p, h in pages.items():
        os.makedirs(p or ".", exist_ok=True)
        open(os.path.join(p, "index.html"), "w").write(h)
    today = TODAY.isoformat()
    week_day = weeks[0][0].isoformat() if weeks else today
    entries = [("", today), ("ai-personal-shopper/", today), ("compare/", today), ("found/", week_day)]
    entries += [(p, today) for p in gift_paths]
    entries += [(p, today) for p in FINDERS]
    entries += [(f"found/{w.isoformat()}/", w.isoformat()) for w, _, _ in weeks]
    entries += [("press/", today), ("support/", today), ("privacy/", today), ("terms/", today), ("accessibility/", today)]
    open("sitemap.xml", "w").write(sitemap(entries))
    open("robots.txt", "w").write(ROBOTS.format(site=SITE))
    open("llms.txt", "w").write(llms(weeks))
    open("llms-full.txt", "w").write(llms_full(pages))
    if weeks:
        open("found/feed.xml", "w").write(atom(weeks))
    print(f"built {len(pages)} pages for {SITE} ({len(weeks)} weekly lists, {len(gift_paths)} gift pages)")


if __name__ == "__main__":
    main()
