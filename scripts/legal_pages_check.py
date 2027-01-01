#!/usr/bin/env python3
"""Legal pages + changed-page link check for RestockRally branch build."""
import os, re, sys, json, urllib.request
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
LEGAL = [
    "/privacy/", "/terms/", "/disclaimer/", "/copyright/", "/image-policy/",
    "/affiliate-disclosure/", "/corrections/", "/sources-ethics/", "/about/", "/contact/",
]
KEY = [
    "/", "/releases/", "/restocks/", "/news/",
    "/news/air-jordan-3-not-nice-list-if4396-001-november-21/",
    "/shoes/air-jordan-6-white-infrared/",
]

class Links(HTMLParser):
    def __init__(self):
        super().__init__(); self.hrefs=[]; self.imgs=[]
    def handle_starttag(self, tag, attrs):
        d=dict(attrs)
        if tag=="a" and "href" in d: self.hrefs.append(d["href"])
        if tag=="img" and "src" in d: self.imgs.append(d["src"])

def resolve(base, href):
    if href.startswith("#") or href.startswith("mailto:") or href.startswith("javascript:"): return None
    if href.startswith("http://") or href.startswith("https://"): return ("ext", href)
    if href.startswith("/"): return ("local", href.split("#")[0].split("?")[0])
    # relative
    from urllib.parse import urljoin
    return ("local", urljoin(base, href).split("#")[0].split("?")[0])

def local_exists(path):
    if not path or path == "/": path = "/"
    p = path.rstrip("/")
    candidates = [
        DOCS / p.strip("/") / "index.html" if p else DOCS / "index.html",
        DOCS / p.strip("/"),
        DOCS / path.lstrip("/"),
    ]
    if path == "/": candidates = [DOCS / "index.html"]
    return any(c.exists() for c in candidates)

results = {"legal_pages": [], "link_checks": [], "live_diff_notes": []}
ok = True

for path in LEGAL:
    fp = DOCS / path.strip("/") / "index.html"
    row = {"path": path, "exists": fp.exists(), "checks": []}
    if not fp.exists():
        ok = False; row["checks"].append("missing file"); results["legal_pages"].append(row); continue
    html = fp.read_text(encoding="utf-8")
    text = re.sub(r"<[^>]+>", " ", html)
    if "Joshua Israel Ventures LLC" not in html and path not in ("/corrections/", "/contact/"):
        row["checks"].append("LLC operator name missing")
    if path == "/affiliate-disclosure/":
        if "plain" not in text.lower() and "not" not in text.lower():
            row["checks"].append("current affiliate status unclear")
        if "commission" not in text.lower():
            row["checks"].append("commission disclosure missing")
    if path == "/privacy/":
        if "Accept" not in html and "consent" not in text.lower():
            row["checks"].append("consent language missing")
        if "AdSense" in html and "does not currently show ads" not in text and "does not show ads" not in text:
            row["checks"].append("privacy still implies active AdSense while ads.txt empty")
        if "Global Privacy Control" not in html and "GPC" not in html:
            row["checks"].append("GPC mention missing")
    if path == "/image-policy/":
        if "third-party" not in text.lower():
            row["checks"].append("third-party photo prohibition missing")
        if "logo" not in text.lower():
            row["checks"].append("brand logo prohibition missing")
    if path == "/sources-ethics/":
        for lab in ("Announced", "Reported", "Rumored"):
            if lab not in html:
                row["checks"].append(f"claim label {lab} missing")
    if not row["checks"]:
        row["checks"].append("no finding")
    else:
        ok = False
    results["legal_pages"].append(row)

for path in LEGAL + KEY:
    fp = DOCS / ("index.html" if path == "/" else path.strip("/") + "/index.html")
    if not fp.exists():
        results["link_checks"].append({"path": path, "error": "missing"}); ok = False; continue
    html = fp.read_text(encoding="utf-8")
    parser = Links(); parser.feed(html)
    broken = []
    for href in parser.hrefs:
        r = resolve(path, href)
        if not r: continue
        kind, target = r
        if kind == "local" and not local_exists(target):
            # allow .xml and .html files
            if not (DOCS / target.lstrip("/")).exists():
                broken.append(target)
    for src in parser.imgs:
        r = resolve(path, src)
        if r and r[0] == "local" and not (DOCS / r[1].lstrip("/")).exists():
            broken.append(r[1])
    # claim / affiliate presence on key product pages
    notes = []
    if path.startswith("/shoes/") or path == "/releases/" or path.startswith("/news/"):
        if "affiliate-disclosure" not in html:
            notes.append("affiliate disclosure link missing"); ok = False
        if "claim-chip" not in html and path != "/news/":
            notes.append("claim label chip missing"); ok = False
    results["link_checks"].append({
        "path": path,
        "broken_local": sorted(set(broken))[:20],
        "notes": notes or ["no finding"],
    })
    if broken:
        ok = False

# Live vs repo note (light fetch)
try:
    live = urllib.request.urlopen("https://restockrally.com/", timeout=20).read().decode("utf-8", "ignore")
    if "gtag/js?id=" in live and "analytics_storage:'granted'" in live.replace(" ", ""):
        results["live_diff_notes"].append("LIVE loads gtag.js with analytics granted outside EEA before Accept — ahead/different from this branch's conservative gate; port required on deploy.")
    if "larry-june" in live or "kaws-air-jordan" in live:
        results["live_diff_notes"].append("LIVE homepage/news references stories not in this repo checkout (live-only content).")
    if "cloudflareinsights" in live:
        results["live_diff_notes"].append("LIVE embeds Cloudflare beacon unconditionally in HTML footer.")
except Exception as ex:
    results["live_diff_notes"].append(f"live fetch failed: {ex}")

out = ROOT / "tests" / "legal-pages-results.json"
out.parent.mkdir(exist_ok=True)
out.write_text(json.dumps(results, indent=2))
print(json.dumps(results, indent=2))
sys.exit(0 if ok else 1)
