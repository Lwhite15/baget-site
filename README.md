# Baget website (shopbaget.com)

The website for [Baget](https://shopbaget.com), an AI personal shopper that learns your taste and finds things you'll love.
Get the app on the [App Store](https://apps.apple.com/us/app/id6820232083) or
[Google Play](https://play.google.com/store/apps/details?id=app.baget).

## Working on the site

Served by GitHub Pages at https://shopbaget.com (domain at Cloudflare, DNS only).

- `build.py` writes every page except `support/` and `privacy/` (hand-written): home, `compare/`,
  `ai-personal-shopper/`, the weekly `found/` pages, `sitemap.xml`, `robots.txt` and `llms.txt`.
  Edit the text in `build.py`, then run `python3 build.py` and commit the output.
- `data/found/` holds one product list per week, saved every Monday by `.github/workflows/weekly.yml` from Baget's
  public "found" feed (product facts only; never who found what).
- Moving to a custom domain: add a `CNAME` file with the domain, set it in the repo's Pages settings, change the
  `SITE` default in `build.py` (or set `SITE_URL`), rebuild, and update the App Store marketing/support URLs.
  `robots.txt` and `llms.txt` only take effect at a domain's root, so they start working after the move.
