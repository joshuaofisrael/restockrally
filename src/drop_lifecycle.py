"""Age drop announcements when the site is built.

A story that says a drop is today, tonight, or out now keeps that tense through
the drop date in America/New_York. After that date the build rewrites the
title, the lede and the matching sentences into the past, and adds a checked
on line. It does not invent a sellout time, leftover stock, or a raffle result.

Forty five days after the drop, a short announcement with no durable value and
a known canonical page leaves the news index. The public URL returns 301 to
that page. The full story is kept as an archive page. Guides, and any story
flagged durable, stay in the index. The October 28 and 29 roundup is only a
passed date list, so it redirects at 30 days, the start of the 30 to 60 day
window.
"""
import datetime
import re
from zoneinfo import ZoneInfo

ET = ZoneInfo("America/New_York")
DEFAULT_ARCHIVE_AFTER = 45
# Pure "today and tomorrow" roundup. Past the 30 day side of the window.
SLUG_RULES = {
    "sneaker-releases-october-28-29-2026": {"canonical": "/releases/", "archive_after": 30},
}
# Hand written past tense for the flagged 5 December story. Applied only after
# the drop date, so a build on that morning still shows the original wording.
WHEN_PASSED = {
    "unheardof-adidas-adistar-control-5-doggy-runner-december-5-cincinnati-185-piggyback-shock-drop": {
        "title": 'UNheardof\'s "Doggy Runner" dropped on December 5, and Sole Retriever had reported a 1,350 pair Piggy fusion shock drop',
        "description": 'UNheardof x adidas Adistar Control 5 "Doggy Runner" (LA8971, LB1661, LB1664) was scheduled for December 5 at 11 AM ET in Cincinnati and online, at $185. Sole Retriever reported a 1,350 pair Piggy fusion for the Cincinnati shop only. No sellout time is confirmed here.',
    },
}
_MONTHS = {
    "january": 1, "february": 2, "march": 3, "april": 4, "may": 5, "june": 6,
    "july": 7, "august": 8, "september": 9, "october": 10, "november": 11, "december": 12,
    "jan": 1, "feb": 2, "mar": 3, "apr": 4, "jun": 6, "jul": 7, "aug": 8,
    "sep": 9, "sept": 9, "oct": 10, "nov": 11, "dec": 12,
}
_MON = "|".join(sorted(_MONTHS, key=len, reverse=True))
_RX_MD = re.compile(rf"\b({_MON})\.?\s+(\d{{1,2}})(?:st|nd|rd|th)?(?:,)?(?:\s+(20\d{{2}}))?", re.I)
_RX_DM = re.compile(rf"\b(\d{{1,2}})(?:st|nd|rd|th)?\s+({_MON})\.?(?:\s+(20\d{{2}}))?", re.I)
_RX_CODE = re.compile(r"\b(?=[A-Z0-9]*[A-Z])[A-Z0-9]{2,12}-\d{3}\b")
_CUES = re.compile(
    r"\b(today|tonight|this morning|out now|just went live|restocking today)\b",
    re.I,
)
_EXACT = (
    (
        "If you miss it, the Black and British Tan pairs are due on SNKRS and at selected Nike retailers on 20 November; the Green pair is not part of that wider release.",
        "If you missed that window, the Black and British Tan pairs were also due on SNKRS and at selected Nike retailers on 20 November. The Green pair was not part of that wider release.",
    ),
    (
        " is updated through the morning, so look there for any late changes to the store list.",
        " was the place to check for late changes to the store list.",
    ),
    (
        "RestockRally will update this page if the store list changes.",
        "We have not confirmed a later store list.",
    ),
)


def _today(now):
    if now.tzinfo is None:
        now = now.replace(tzinfo=datetime.timezone.utc)
    return now.astimezone(ET).date()


def _when(d):
    return d.strftime("%B %-d")


def _patterns(when):
    return (
        (re.compile(r"\breleases today and tomorrow\b", re.I), "releases on these dates"),
        (re.compile(r"\bare scheduled to release today,"), "were scheduled to release on"),
        (re.compile(r"\bscheduled to release today,"), "scheduled to release on"),
        (re.compile(r"\bgoes on sale today,"), "went on sale on"),
        (re.compile(r"\bis restocking today,"), "restocked on"),
        (re.compile(r"\brestocking today,"), "restocked on"),
        (re.compile(r"\bis out today,"), "came out on"),
        (re.compile(r"\bdrops today on\b"), f"dropped {when} on"),
        (re.compile(r"\blaunches today on\b"), f"launched {when} on"),
        (re.compile(r"\breleases today on\b"), f"released {when} on"),
        (re.compile(r"\breleases today,"), "released on"),
        (re.compile(r"\bdrops today,"), "dropped on"),
        (re.compile(r"\blaunches today,"), "launched on"),
        (re.compile(r"\blands today,"), "landed on"),
        (re.compile(r"\breleases today\b"), f"released on {when}"),
        (re.compile(r"\bdrops today\b"), f"dropped on {when}"),
        (re.compile(r"\blaunches today\b"), f"launched on {when}"),
        (re.compile(r"\blands today\b"), f"landed on {when}"),
        (re.compile(r"\blands at\b"), "landed at"),
        (re.compile(r"\bis back today\b"), f"came back on {when}"),
        (re.compile(r"\bjust went live\b"), "went live"),
        (re.compile(r"\bis out now\b"), f"went on sale on {when}"),
        (re.compile(r"\btoday page\b"), "daily page for that morning"),
        (re.compile(r"\bAlso out today\b"), "Also out that day"),
        (re.compile(r"\bToday's drop is on\b"), "That morning's sale was on"),
        (re.compile(r"\bhits ([^.<]{1,40}?) today\b"), f"hit \\1 on {when}"),
        (re.compile(r"\btoday\."), f"on {when}."),
        (re.compile(r" today,"), " on"),
    )


def _visible(html):
    return re.sub(r"<[^>]+>", " ", html or "")


def _first_paragraph(body):
    m = re.search(r"<p>(.*?)</p>", body or "", re.S)
    return _visible(m.group(1)) if m else ""


def _cue_text(a):
    return " ".join((a.get("title") or "", a.get("description") or "", _first_paragraph(a.get("body") or "")))


def _drop_date(a):
    raw = a.get("drop_on") or a.get("date")
    return datetime.date.fromisoformat(raw[:10])


def _resolve(month, day, year, anchor):
    if year:
        try:
            return datetime.date(int(year), month, int(day))
        except ValueError:
            return None
    for y in (anchor.year, anchor.year + 1, anchor.year - 1):
        try:
            d = datetime.date(y, month, int(day))
        except ValueError:
            continue
        if abs((d - anchor).days) <= 200:
            return d
    return None


def future_dates(text, anchor, today):
    found = []
    for rx, mi, di, yi in ((_RX_MD, 1, 2, 3), (_RX_DM, 2, 1, 3)):
        for m in rx.finditer(text or ""):
            month = _MONTHS[m.group(mi).lower().rstrip(".")]
            d = _resolve(month, m.group(di), m.group(yi), anchor)
            if d and d > today:
                found.append(d)
    return found


def _age_text(text, when):
    if not text:
        return text
    parts = re.split(r'("[^"]*"|“[^”]*”)', text)
    patterns = _patterns(when)
    out = []
    for i, part in enumerate(parts):
        if i % 2 == 1:
            out.append(part)
            continue
        for old, new in _EXACT:
            part = part.replace(old, new)
        for rx, repl in patterns:
            part = rx.sub(repl, part)
        out.append(part)
    return "".join(out)


def _age_html(html, when):
    if not html:
        return html
    parts = re.split(r"(<[^>]+>)", html)
    for i, part in enumerate(parts):
        if part.startswith("<"):
            continue
        parts[i] = _age_text(part, when)
    return "".join(parts)


def _banner(today, pending):
    stamp = today.strftime("%B %-d, %Y")
    if pending:
        lead = "The first date in this story has passed. A later date in the story is still ahead."
    else:
        lead = "The date in this story has passed."
    return (
        f'<p class="drop-status">Status checked {stamp}. {lead} '
        "We have not confirmed a sellout time, leftover pairs, or raffle results.</p>"
    )


def _codes(text):
    return set(_RX_CODE.findall(text or ""))


def _canonical(a, text, shoe_by_sku):
    rules = SLUG_RULES.get(a["slug"], {})
    if a.get("canonical"):
        return a["canonical"]
    if rules.get("canonical"):
        return rules["canonical"]
    codes = _codes(text)
    hits = []
    for code in codes:
        slug = (shoe_by_sku or {}).get(code.upper())
        if slug:
            hits.append(slug)
    if len(codes) == 1 and len(hits) == 1:
        return f"/shoes/{hits[0]}/"
    return None


def _qualifies(a):
    if a.get("lifecycle") == "off" or a.get("category") == "Guides":
        return False
    if a.get("drop_on"):
        return True
    return bool(_CUES.search(_cue_text(a)))


def apply_drop_lifecycle(articles, now, shoe_slugs=None, shoe_by_sku=None):
    """Return (live, retired, notes).

    retired items are dicts with article, redirect, and path.
    shoe_slugs is the set of /shoes/<slug>/ pages this build will emit.
    shoe_by_sku maps a style code to a shoe slug.
    """
    today = _today(now)
    shoe_slugs = shoe_slugs or set()
    live, retired, notes = [], [], []
    for a in articles:
        if not _qualifies(a):
            live.append(a)
            continue
        drop = _drop_date(a)
        if drop >= today:
            live.append(a)
            continue
        b = dict(a)
        when = _when(drop)
        b["title"] = _age_text(b.get("title") or "", when).replace("hand-repaired", "hand repaired")
        b["description"] = _age_text(b.get("description") or "", when)
        body = _age_html(b.get("body") or "", when)
        passed = WHEN_PASSED.get(b["slug"])
        if passed:
            if passed.get("title"):
                b["title"] = passed["title"]
            if passed.get("description"):
                b["description"] = passed["description"]
            if b["slug"].startswith("unheardof-adidas-adistar-control-5-doggy-runner"):
                body = re.sub(r"<h2>What to watch</h2>\s*<p>.*?</p>", "", body, count=1, flags=re.S)
        visible = " ".join((b["title"], b["description"], _visible(body)))
        pending = future_dates(visible, drop, today)
        if "drop-status" not in body:
            body = _banner(today, bool(pending)) + body
        b["body"] = body
        b["updated"] = today.isoformat()
        rules = SLUG_RULES.get(b["slug"], {})
        archive_after = int(b.get("archive_after") or rules.get("archive_after") or DEFAULT_ARCHIVE_AFTER)
        age = (today - drop).days
        target = _canonical(b, visible, shoe_by_sku)
        durable = bool(b.get("durable"))
        can_redirect = bool(target) and (target == "/releases/" or target.strip("/").split("/")[-1] in shoe_slugs or target.rstrip("/").split("/")[-1] in shoe_slugs)
        # /releases/ is not a shoe slug. can_redirect handles it above.
        if target and target.rstrip("/") == "/releases":
            can_redirect = True
        elif target and target.startswith("/shoes/"):
            slug = target.strip("/").split("/")[-1]
            can_redirect = slug in shoe_slugs
        else:
            can_redirect = False
        if (not durable) and (not pending) and age >= archive_after and can_redirect:
            retired.append({"article": b, "redirect": target, "path": f"/news/{b['slug']}/"})
            notes.append((b["slug"], "redirect", target, b["title"]))
        else:
            why = "kept"
            if durable:
                why = "kept, durable"
            elif pending:
                why = "kept, later date still ahead"
            elif not can_redirect:
                why = "kept, no canonical page yet"
            elif age < archive_after:
                why = f"kept, archive after {archive_after} days ({age} so far)"
            live.append(b)
            notes.append((b["slug"], why, target or "", b["title"]))
    return live, retired, notes


def _assert_clean(label, text):
    for ch in ("-", "–", "—"):
        if ch in text:
            raise SystemExit(f"{label} contains {ch!r}: {text}")


def _self_check():
    asof = datetime.datetime(2026, 12, 6, 18, 0, tzinfo=datetime.timezone.utc)
    doggy = {
        "slug": "unheardof-adidas-adistar-control-5-doggy-runner-december-5-cincinnati-185-piggyback-shock-drop",
        "title": "UNheardof’s “Doggy Runner” drops today, and there’s a 1,350 pair shock drop fusing it with the Piggy",
        "description": 'UNheardof x adidas Adistar Control 5 "Doggy Runner" pack (LA8971, LB1661, LB1664) releases December 5 at 11 AM ET in Cincinnati and online, $185. Sole Retriever reports a 1,350-pair Piggyback fusion in store.',
        "date": "2026-12-05",
        "drop_on": "2026-12-05",
        "durable": True,
        "category": "Release Dates",
        "body": "<p>House of Heat posted an unboxing.</p><h2>What to watch</h2><p>Whether the fusion pair gets any online allocation. If it stays in store only, expect resale prices to jump quickly after the Cincinnati line clears.</p>",
        "sources": [("House of Heat", "https://houseofheat.co/adidas/unheardof-adistar-control-5-doggy-runner-otto", "House of Heat", "2026-12-04")],
    }
    morning = datetime.datetime(2026, 12, 5, 15, 0, tzinfo=datetime.timezone.utc)
    live, retired, notes = apply_drop_lifecycle([doggy], morning)
    assert live[0]["title"].startswith("UNheardof") and "drops today" in live[0]["title"], live[0]["title"]
    assert not retired
    live, retired, notes = apply_drop_lifecycle([doggy], asof)
    assert not retired
    assert "drops today" not in live[0]["title"]
    assert "dropped on December 5" in live[0]["title"]
    assert "resale prices" not in live[0]["body"]
    assert "Status checked December 6, 2026" in live[0]["body"]
    _assert_clean("doggy title", live[0]["title"])
    _assert_clean("doggy dek", live[0]["description"])
    banner = re.search(r'class="drop-status">(.*?)</p>', live[0]["body"]).group(1)
    _assert_clean("banner", banner)
    # Quoted present tense stays quoted.
    quoted = {"slug": "q", "title": 'Pair drops today', "description": "d", "date": "2026-11-12", "category": "Nike",
              "body": '<p>He said "drops today" and the pair drops today at noon.</p>'}
    live, _, _ = apply_drop_lifecycle([quoted], asof)
    assert '"drops today"' in live[0]["body"]
    assert "dropped on November 12 at noon" in live[0]["body"]
    # Not yet 45 days, and no canonical: stay up, past tense.
    tatum = {"slug": "jordan-tatum-5-south-beach-november-12", "title": 'Jordan Tatum 5 "South Beach" drops today at 10 a.m. ET for $135',
             "description": "Listed for Thursday.", "date": "2026-11-12", "category": "Jordan", "body": "<p>The pair drops today at 10 a.m. ET.</p>"}
    live, retired, notes = apply_drop_lifecycle([tatum], asof)
    assert not retired
    assert live[0]["title"] == 'Jordan Tatum 5 "South Beach" dropped on November 12 at 10 a.m. ET for $135'
    _assert_clean("tatum title", live[0]["title"])
    # Roundup past 30 days redirects to the calendar.
    rnd = {"slug": "sneaker-releases-october-28-29-2026", "title": "Sneaker releases today and tomorrow: October 28 and 29, 2026",
           "description": "Two days of releases.", "date": "2026-10-28", "category": "Release Dates", "body": "<p>Wednesday is the busy day.</p>"}
    live, retired, notes = apply_drop_lifecycle([rnd], asof, shoe_slugs=set())
    assert not live or live[0]["slug"] != rnd["slug"]
    assert retired and retired[0]["redirect"] == "/releases/"
    assert "today" not in retired[0]["article"]["title"].lower()
    # A later date blocks the redirect.
    mixed = {"slug": "paisa", "title": "It hits skate shops today", "description": "SNKRS follows on December 8.",
             "date": "2026-12-04", "category": "Nike", "body": "<p>It hits skate shops today. SNKRS follows on December 8.</p>"}
    live, retired, _ = apply_drop_lifecycle([mixed], asof)
    assert not retired and live[0]["slug"] == "paisa"
    assert "hit skate shops on December 4" in live[0]["title"]
    assert "December 8" in live[0]["body"]
    assert "still ahead" in live[0]["body"]
    # Future drop is left alone.
    ahead = {"slug": "future", "title": "Pair drops today", "date": "2026-12-20", "drop_on": "2026-12-20",
             "category": "Nike", "description": "Soon.", "body": "<p>It drops today.</p>"}
    live, retired, _ = apply_drop_lifecycle([ahead], asof)
    assert live[0]["title"] == "Pair drops today" and not retired
    print("drop_lifecycle self check ok")


if __name__ == "__main__":
    _self_check()
