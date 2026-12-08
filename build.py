#!/usr/bin/env python3
"""Builds Baget's public website: home, compare, "what is an AI personal shopper", the weekly "Found this week"
pages, plus sitemap.xml, robots.txt and llms.txt.

    SITE_URL=https://baget.app python3 build.py      # default: the GitHub Pages address

Weekly data lives in data/found/YYYY-MM-DD.json (written by .github/workflows/weekly.yml from Baget's public
"found" feed: product facts only). support/ and privacy/ are hand-written pages and are left as they are.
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
APP_ID = "6820232083"
GO = "https://mzefxjyqiqgsblrsbrit.supabase.co/functions/v1/go?l={id}&s=site"
SOCIAL = ["https://www.instagram.com/shopbaget", "https://www.tiktok.com/@shopbaget"]
EMAIL = "bagetsupport@gmail.com"
ONE_LINER = ("Baget is an AI personal shopper app for iPhone. You tell it what you're into, and a team of AI scouts "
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


def page(path, title, desc, body, ld=None, og_type="website"):
    r = lambda t: rel(path, t)
    canon = f"{SITE}/{path}"
    lds = "".join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in (ld or []))
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{canon}">
<meta name="apple-itunes-app" content="app-id={APP_ID}">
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
<header class="top"><div class="wrap">
<a class="brand" href="{r('')}"><img src="{r('assets/favicon.png')}" alt="" width="28" height="28">Baget</a>
<nav><a href="{r('found/')}">Found this week</a><a href="{r('compare/')}">Compare</a><a href="{r('support/')}">Support</a>
<a class="cta small" href="{APP_STORE}">Get the app</a></nav>
</div></header>
<main>
{body}
</main>
<footer><div class="wrap">
<p><strong>Baget</strong> · AI personal shopper for iPhone (US) · <a href="{APP_STORE}">App Store</a> · <a href="{SOCIAL[0]}">Instagram</a> · <a href="{SOCIAL[1]}">TikTok</a></p>
<p><a href="{r('ai-personal-shopper/')}">What is an AI personal shopper?</a> · <a href="{r('compare/')}">Baget vs. other ways to shop</a> · <a href="{r('found/')}">Found this week</a> · <a href="{r('support/')}">Support</a> · <a href="{r('privacy/')}">Privacy</a></p>
<p class="fine">Baget may earn a commission when you buy through links in the app or on this site, at no extra cost to you. As an Amazon Associate, Baget earns from qualifying purchases.</p>
<p class="fine">© {TODAY.year} Larry White · <a href="mailto:{EMAIL}">{EMAIL}</a></p>
</div></footer>
</body></html>
"""


def cta(path, text="Download Baget free on the App Store"):
    return f'<p class="ctarow"><a class="cta" href="{APP_STORE}">{e(text)}</a><span class="note">iPhone · US · Free, with optional Pro</span></p>'


ORG = {"@context": "https://schema.org", "@type": "Organization", "name": "Baget", "url": SITE + "/",
       "logo": SITE + "/assets/icon-512.png", "email": EMAIL, "sameAs": SOCIAL + [APP_STORE]}
APP = {"@context": "https://schema.org", "@type": "MobileApplication", "name": "Baget: AI Personal Shopper",
       "alternateName": "Baget", "operatingSystem": "iOS", "applicationCategory": "ShoppingApplication",
       "description": ONE_LINER, "url": SITE + "/", "downloadUrl": APP_STORE, "installUrl": APP_STORE,
       "image": SITE + "/assets/icon-512.png", "screenshot": [SITE + f"/assets/shot-{n}.webp" for n in ("today", "finds", "swipe", "scouts")],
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
     "Baget is on the App Store for iPhone in the US today. The Android version is in testing."),
    ("How does Baget make money?",
     "From Baget Pro subscriptions, and from affiliate commissions when you buy through some links, at no extra cost "
     "to you. Stores can't pay to be shown to you, and Baget doesn't sell your data."),
]


def home():
    path = ""
    shots = "".join(f'<figure><img src="assets/shot-{n}.webp" alt="{e(a)}" width="600" height="1304" loading="lazy"></figure>'
                    for n, a in [("today", "Baget's Today screen with a scout's pick and a match score"),
                                 ("finds", "Finds from a fragrance scout, each with why it fits"),
                                 ("swipe", "Swiping to teach scouts your taste"),
                                 ("scouts", "A scout's taste profile: what it has learned you like")])
    body = f"""
<section class="hero"><div class="wrap two">
<div>
<p class="eyebrow">AI personal shopper for iPhone</p>
<h1>Baget finds things you'll love, including ones you didn't know to look for</h1>
<p class="lead">Tell Baget what you're into. A team of AI scouts searches stores across the web, learns your taste from every like and pass, and brings you picks worth your time, each with the reason it suits you.</p>
{cta(path)}
</div>
<figure class="phone"><img src="assets/shot-today.webp" alt="Baget's Today screen: a scout's pick for Maya, a Seiko field watch with a 99% match" width="600" height="1304"></figure>
</div></section>

<section class="wrap"><h2>How Baget works</h2>
<ol class="steps">
<li><strong>Tell it what you're into.</strong> Pick an interest or two, like fragrance, vintage furniture or fishing gear. Each one becomes a scout.</li>
<li><strong>Scouts hunt and learn.</strong> They look through official stores, big retailers, resale sites and small boutiques, and every like and pass sharpens what they bring back.</li>
<li><strong>You decide.</strong> Each find comes with a real photo, the price, the store and why it fits you. Tap through to the store's own page and check out yourself.</li>
</ol></section>

<section class="wrap"><h2>Why people use it</h2>
<div class="cards">
<div><h3>Discovery, not search</h3><p>Search only finds what you already know to type. Baget brings you brands and pieces you'd never have looked up, picked for your taste.</p></div>
<div><h3>It learns you</h3><p>Brands, styles, colors, scent notes, sizes and budget: your scouts get sharper with every reaction, and you can see what they've learned.</p></div>
<div><h3>Every pick explained</h3><p>No need to be an expert. Each find says who the brand is and why it suits you; for fragrance, what it smells like and when to wear it.</p></div>
<div><h3>Shop with friends</h3><p>Add friends, share finds and get a second opinion before you buy.</p></div>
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

<section class="wrap end"><h2>Get your own scouts</h2><p>Free on iPhone. Pick what you're into and your scouts start hunting.</p>{cta(path)}</section>
"""
    return page(path, "Baget: AI Personal Shopper for iPhone",
                "Baget is an AI personal shopper: AI scouts learn your taste and find things you'll love across the web, "
                "including ones you didn't know to look for. Free on iPhone.",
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


def item_html(it):
    title, brand = (it.get("title") or "").strip(), (it.get("brand") or "").strip()
    store = re.sub(r"^www\.", "", it.get("store") or "")
    shown = title if (not brand or title.lower().startswith(brand.lower())) else f"{brand} {title}"
    link = GO.format(id=it["id"]) if UUID.match(str(it.get("id", ""))) else None
    name = f'<a href="{e(link)}" rel="sponsored nofollow">{e(shown)}</a>' if link else e(shown)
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

- Platform: iPhone (US), on the App Store: {APP_STORE}. Android is in testing.
- Price: free with 2 scouts; Baget Pro is $9.99/month or $99.99/year for up to 5 scouts that hunt around the clock.
- Money: Pro subscriptions and affiliate commissions; stores can't pay to be shown, and Baget doesn't sell user data.
- Contact: {EMAIL} · Instagram and TikTok: @shopbaget

## Pages
- [Home]({SITE}/): what Baget is, how it works, pricing and FAQ
- [What is an AI personal shopper?]({SITE}/ai-personal-shopper/)
- [Baget vs. search, price trackers, chat assistants and inspiration apps]({SITE}/compare/)
{latest}- [Support]({SITE}/support/)
- [Privacy policy]({SITE}/privacy/)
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
    for p, h in pages.items():
        os.makedirs(p or ".", exist_ok=True)
        open(os.path.join(p, "index.html"), "w").write(h)
    today = TODAY.isoformat()
    week_day = weeks[0][0].isoformat() if weeks else today
    entries = [("", today), ("ai-personal-shopper/", today), ("compare/", today), ("found/", week_day)]
    entries += [(f"found/{w.isoformat()}/", w.isoformat()) for w, _, _ in weeks]
    entries += [("support/", today), ("privacy/", today)]
    open("sitemap.xml", "w").write(sitemap(entries))
    open("robots.txt", "w").write(ROBOTS.format(site=SITE))
    open("llms.txt", "w").write(llms(weeks))
    open("llms-full.txt", "w").write(llms_full(pages))
    if weeks:
        open("found/feed.xml", "w").write(atom(weeks))
    print(f"built {len(pages)} pages for {SITE} ({len(weeks)} weekly lists)")


if __name__ == "__main__":
    main()
