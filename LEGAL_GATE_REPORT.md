# Legal gate report — restockrally.com (2027-01-01)

Branch: `legal-gate-2027-01` (draft PR only; do not merge or deploy without Joshua approval).

## Overlapping open PRs (at review start)

| PR | Title | Head | Overlap |
|---|---|---|---|
| #55 | Fill the empty release calendar and update the restock log | `cursor/upcoming-calendar-restocks-66d6` | Calendar/price content |
| #54 | Add a Nike, adidas and New Balance size converter | `cursor/size-converter-tool-9abe` | Low |
| #53 | Expand thin pages and add sourced sneaker guides | `cursor/content-quality-adsense-d5f5` | Content/AdSense narrative |
| #52 | Load GA4 with Consent Mode v2 so visits are counted | `cursor/ga4-consent-mode-v2-a91b` | **Consent — live already differs; this PR is more conservative** |
| #51 | Age passed drop stories and correct the Doggy Runner lede | `cursor/drop-post-lifecycle-2247` | News labeling |
| #50 | News 22 Nov 2026: three X-sourced release stories + legal-gate fix | `news-2026-11-22` | Legal gate / news |

## Live vs repo

Live Cloudflare Pages is **ahead of / different from** this repo checkout:

- Live HTML loads `gtag.js` immediately and sets `analytics_storage` granted outside a hard-coded EEA/UK/CH region list; US first-load hits Google Analytics and sets `_ga` cookies before Accept (confirmed in Playwright).
- Live privacy (fetched 2027-01-01) says analytics loads on every visit / cookieless pings in EEA — not matching the conservative branch target.
- Live embeds Cloudflare beacon in the footer unconditionally.
- Live news includes assets/stories not in this checkout (e.g. Whitaker `-960.webp`, related thumbs for later articles such as Larry June / KAWS). **Fix must be ported to whatever publishes live-only daily news.**

## Issue table

| domain | exact URL | observed issue | priority | current evidence | fix made | test results | unresolved / owner |
|---|---|---|---|---|---|---|---|
| restockrally.com | sitewide media under `/assets/news/*` | Focus: sneaker product photos / brand logos without a commercial licence | P0 | 64 news JPGs in `src/static/assets/news`; each claims AI ownership in `src/content_rights.json`; sampled images show **no Nike/Jordan/adidas logos**; no brand logo files except RestockRally `/assets/logo.svg` | Kept AI stand-ins with stronger captions + image-policy; held orphan docs-only `.webp` under `_legal_hold/`; fixed Whitaker hero to rights-listed `.jpg`; `LEGAL_HOLD_UNRECORDED_MEDIA` withholds unrecorded heroes; gate checks article `image` field | Build: 0 held; license-manifest 71 rows | Counsel review of product-silhouette likeness / AI ownership claims — **counsel**; live-only webp/stories need same hold when ported — **Joshua / publisher** |
| restockrally.com | `/assets/news/*-320.webp`, `*-960.webp` (docs/live) | Unrecorded resized webp variants served / referenced without `content_rights.json` entries | P0 | Gate previously held Whitaker page for unrecorded webps; files only under `docs/` | Copied to `_legal_hold/assets/news/` with README; removed from publish path by rebuild from `src/static`; Whitaker image path corrected in `articles.py` | legal_gate after rebuild: 174 files, 0 held | Confirm live Pages tree drops orphans on next approved deploy — **Joshua** |
| restockrally.com | Brand logo marks (Nike, Jordan, adidas, etc.) | Risk of unlicensed brand logos | P0 | Filesystem scan: no brand logo assets in `src/static` | `LEGAL_HOLD_BRAND_LOGOS` documented; image-policy/copyright state logos are not published | Scan row in license-manifest | **no finding** for logo files in repo; trademark word marks in text remain nominative use — counsel if needed |
| restockrally.com | `/releases/`, `/shoes/*`, `/restocks/`, `/news/*` | Release dates/prices lacked Announced / Reported / Rumored labels; many calendar rows cite SoleInsider only (30/54 Reported) | P0 | `data.py` RELEASES source hosts: soleinsider.com 30, nike.com 23, adidas.com 1 | Build injects claim chips from source host; shoe/restock/news pages + sources-ethics updated; disclosure that retailer page controls | legal_pages_check: claim chips present on shoe + news sample; **no finding** on link breakage | Primary-source re-verification with timestamped live brand pages for the 30 Reported rows — **Joshua / desk**; not re-fetched this sprint (robots/light requests) |
| restockrally.com | `/affiliate-disclosure/`, news + shoe pages | Affiliate disclosure page existed; article-level disclosure missing | P0 | Footer link only; 0/94 news pages had inline disclosure before fix; no `tag=` / `amzn.to` affiliate params found in article bodies | Stronger disclosure page (plain links today); on-page disclosure on news, shoes, calendar, restocks | legal_pages_check notes: **no finding** on checked pages | If affiliate network enabled later, label links before go-live — **Joshua** |
| restockrally.com | Live `/` and branch `/` | Consent: live loads GA+CF before Accept (US); branch previously gated GA but always loaded CF beacon | P0 | Playwright live/US before: gtag + beacon + collect + `_ga` cookies; local branch before: zero tracking | `consent.js`: GA + CF only after Accept; GPC treated as reject; equal Accept/Reject; Cookie choices withdraw; `page_location` origin+pathname; privacy text aligned; ads remain detached (`ads.txt` empty) | Local US/EEA-like/GPC: 0 tracking before consent / after reject / with GPC; Accept loads gtag+beacon. Live still fails until deploy | Certified CMP if personalized ads return in EEA/UK/CH — **Joshua**; port live publisher to this consent.js — **Joshua** |
| restockrally.com | `/privacy/` | Repo privacy previously described AdSense while ads detached; live privacy differed again | P1 | Repo AdSense sections vs empty `ads.txt`; live “No ads are shown” | Privacy rewritten to match branch behavior (1 Jan 2027) | legal_pages_check privacy: **no finding** | Keep in sync when live publisher regenerates pages — **Joshua** |
| restockrally.com | Home, `/releases/`, sample news, privacy, affiliate-disclosure | WCAG automated target | P1 | axe-core wcag2/21/22 aa on 5 pages | No code changes required beyond consent focus order | **no finding** (0 violations on scanned pages; not a conformance guarantee) | Manual keyboard/screenreader pass — **qualified engineer** |
| restockrally.com | Legal inventory pages | Presence of terms/privacy/disclaimer/copyright/image-policy/affiliate/corrections/sources-ethics/about/contact | P1 | All present under `docs/` after build | LLC named; claim labels on sources-ethics; affiliate status current | legal_pages_check: **no finding** per page | DMCA process counsel review — **counsel** |
| restockrally.com | Live-only news not in repo | Daily generation elsewhere | monitor | Live Whitaker page + later stories | Repo-side fixes only; documented for port | N/A | Port holds/labels/disclosures into live publisher — **Joshua** |

## Tests actually run

| Test | Command / method | Result |
|---|---|---|
| Build + legal_gate | `python3 src/build.py` | 116 pages; legal_gate 174 files, **0 held** |
| Consent (Playwright) | `node scripts/consent_test.mjs` vs local `docs/` + live | Local: pass (zero nonessential hits before consent / after reject / GPC). Live: fail (gtag+beacon+collect before Accept). Real geo-IP **not** simulated. |
| Accessibility | `node scripts/a11y_scan.mjs` (axe-core) | Home, releases, sample news, privacy, affiliate-disclosure: **0 violations** |
| Legal pages + links | `python3 scripts/legal_pages_check.py` | Legal pages **no finding**; broken local links **no finding** on sampled URLs |
| License manifest | `license-manifest.csv` | 71 rows (64 news + logo + 5 held webps + brand-logo scan) |

Artifacts: `tests/consent-results.json`, `tests/a11y-results.json`, `tests/legal-pages-results.json`.

## What remains unverified

- Commercial enforceability of “AI-generated, owned outright” claims (no third-party licence instrument reviewed).
- Live brand/retailer page re-check for every date/price on 2027-01-01 (light requests only; SoleInsider-backed rows stay **Reported**).
- Live-only generated articles and assets outside this git tree.
- Google-certified CMP (needed only if personalized ads return in EEA/UK/CH).
- Manual WCAG / screenreader verification.

This report does **not** claim zero risk or legal compliance.
