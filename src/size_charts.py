"""Official Nike, adidas and New Balance size charts for the /size-converter/ tool.
Figures were copied from the brand pages listed in SOURCES and checked on CHECKED.
"""
import json, os, html

CHECKED = "2026-12-23"
CHECKED_LABEL = "December 23, 2026"
DATA_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "size_chart_data.json")
CHARTS = json.load(open(DATA_PATH, encoding="utf-8"))
SOURCES = [
    ("Men's Footwear Size Chart", "https://www.nike.com/size-fit/mens-footwear", "Nike"),
    ("Women's Footwear Size Chart", "https://www.nike.com/size-fit/womens-footwear", "Nike"),
    ("Kids' Footwear Size Chart", "https://www.nike.com/size-fit/kids-footwear", "Nike"),
    ("How To Measure Your Shoe Size and Foot Size at Home", "https://www.nike.com/a/how-to-measure-foot-size", "Nike"),
    ("Men's and women's adidas footwear sizing", "https://www.adidas.com/us/help/size_charts/men-shoes", "adidas"),
    ("adidas women's shoes size chart", "https://www.adidas.com/us/help/size_charts/women-shoes", "adidas"),
    ("adidas kids' shoes size chart", "https://www.adidas.com/us/help/size_charts/kids-shoes", "adidas"),
    ("Wide running shoes FAQ, including 2E, 4E, D and 2D width labels", "https://www.adidas.com/us/wide-running-shoes", "adidas"),
    ("NB Size Guide, men's, women's and kids' footwear", "https://www.newbalance.co.id/size-guide-new-balance-footwear", "New Balance"),
    ("Women's printable sizing tool", "https://www.newbalance.com/on/demandware.static/-/Library-Sites-NBUS-NBCA/default/dwc8bbcac1/pdf/Womens_Printable_Sizing_Tool.pdf", "New Balance"),
    ("What shoe widths does New Balance offer?", "https://newbalanceau.zendesk.com/hc/en-us/articles/360034646272-What-shoe-widths-does-New-Balance-offer", "New Balance Australia"),
]
WIDTHS = {
    "nike": {
        "men": "Many Nike styles come in regular, wide and extra wide. Nike says wide shoes have about 1/4 inch (6.35 mm) more girth in the toe box than regular width, and extra wide shoes have about 1/2 inch (1.27 cm) more. A wide pair keeps the same length.",
        "women": "Many Nike styles come in regular, wide and extra wide. Nike says wide shoes have about 1/4 inch (6.35 mm) more girth in the toe box than regular width, and extra wide shoes have about 1/2 inch (1.27 cm) more. Width is not the same on men's and women's lasts, so a converted size can match length without matching width.",
        "kids": "Nike's kids' chart is a length chart. Check the product page for any wide kids' listing before you buy.",
    },
    "adidas": {
        "men": "adidas sells selected styles in wide and extra wide. On adidas US, men's wide is labeled 2E and extra wide is labeled 4E. Wide pairs keep the same length and add room across the forefoot.",
        "women": "adidas sells selected styles in wide and extra wide. On adidas US, women's wide is labeled D and extra wide is labeled 2D. Wide pairs keep the same length and add room across the forefoot.",
        "kids": "Some adidas kids' styles, including the Racer TR23, are listed in wide. Check the product page; kids' width labels are not the same as the adult 2E and D labels.",
    },
    "newbalance": {
        "men": "New Balance men's standard width is D. B is narrow, 2E is wide, 4E is extra wide, and some models add 2A or 6E. The letter after the size is the width.",
        "women": "New Balance women's standard width is B. 2A is narrow, D is wide and 2E is extra wide. A women's D is not the same as a men's D.",
        "kids": "New Balance kids' widths use M for standard, W for wide and XW for extra wide.",
    },
}
BRAND_LABEL = {"nike": "Nike", "adidas": "adidas", "newbalance": "New Balance"}
CAT_LABEL = {"men": "Men's", "women": "Women's", "kids": "Kids/GS"}

def rows_for(brand, cat):
    return CHARTS[brand][cat]

def pick_row(rows, cm):
    """Return the chart row for a measured length. If the foot sits between two listed lengths, size up."""
    if not rows:
        return None, "missing"
    if cm + 1e-9 < rows[0]["cm"]:
        return rows[0], "short"
    for row in rows:
        if row["cm"] + 1e-9 >= cm:
            note = "between" if row["cm"] - cm > 0.05 else "match"
            return row, note
    return rows[-1], "long"

def find_size(rows, size):
    want = str(size).strip().lower().replace(" ", "")
    for row in rows:
        got = str(row["size"]).strip().lower().replace(" ", "")
        if got == want:
            return row
    return None

def convert_cm(cm, cat):
    out = {}
    for brand in ("nike", "adidas", "newbalance"):
        row, note = pick_row(rows_for(brand, cat), cm)
        out[brand] = {"row": row, "note": note, "width": WIDTHS[brand][cat]}
    return out

def cm_from_known(brand, cat, size):
    row = find_size(rows_for(brand, cat), size)
    return None if not row else row["cm"]

def fmt_cm(n):
    if abs(n - round(n)) < 1e-9:
        return str(int(round(n)))
    return ("%.1f" % n).rstrip("0").rstrip(".")

def row_bits(brand, cat, row):
    bits = [f"US {row['size']}"]
    if row.get("uk"): bits.append(f"UK {row['uk']}")
    if row.get("eu"): bits.append(f"EU {row['eu']}")
    if brand == "nike" and row.get("box_cm"):
        bits.append(f"box CM/JP {row['box_cm']}")
    if brand == "adidas" and row.get("jp"):
        bits.append(f"JP {row['jp']}")
    bits.append(f"chart length {fmt_cm(row['cm'])} cm")
    if cat == "men" and row.get("women"):
        bits.append(f"same length as women's {row['women']} on this chart")
    if cat == "women" and row.get("men"):
        bits.append(f"same length as men's {row['men']} on this chart")
    return bits

def worked_example_html():
    cm = 27.1
    result = convert_cm(cm, "men")
    items = []
    for brand in ("nike", "adidas", "newbalance"):
        row = result[brand]["row"]
        note = result[brand]["note"]
        extra = " The measured foot sits between two listed lengths, so the chart size is the next size up." if note == "between" else ""
        items.append(f"<li><strong>{BRAND_LABEL[brand]}:</strong> {html.escape(', '.join(row_bits(brand, 'men', row)))}.{extra}</li>")
    return f"""<h2 id="worked-example">Worked example, without the calculator</h2>
<p>Suppose the longer foot measures 27.1 cm, which is 10 11/16 inches. That is a men's measurement. Here is how the three charts read on {CHECKED_LABEL}.</p>
<ul>{''.join(items)}</ul>
<p>Nike lists men's 10 at a foot length of 27.1 cm, and the CM/JP figure on that Nike box is 28. adidas also lists men's 10 at 27.1 cm heel to toe. New Balance lists men's 9 at 27 cm and men's 9.5 at 27.5 cm, so 27.1 cm sits between those two rows and the larger size is 9.5. At this length, a US 10 on Nike or adidas lines up with New Balance 9.5.</p>"""

def sources_html():
    items = "".join(
        f'<li><a href="{html.escape(u)}">{html.escape(t)}</a> <span class="source-meta">{html.escape(p)}, {CHECKED_LABEL}</span></li>'
        for t, u, p in SOURCES
    )
    return f'<section class="sources" aria-labelledby="sh"><h2 id="sh">Sources</h2><ol>{items}</ol></section>'

def static_table(brand, cat, limit=12):
    rows = rows_for(brand, cat)
    # show a useful slice around common sizes
    if cat == "men":
        show = [r for r in rows if r["cm"] >= 25 and r["cm"] <= 30][:limit] or rows[:limit]
    elif cat == "women":
        show = [r for r in rows if r["cm"] >= 23 and r["cm"] <= 28][:limit] or rows[:limit]
    else:
        show = [r for r in rows if r["cm"] >= 20 and r["cm"] <= 25][:limit] or rows[:limit]
    head = "<tr><th>US</th><th>Chart length</th><th>UK</th><th>EU</th>"
    if brand == "nike":
        head += "<th>Box CM/JP</th>"
    head += "</tr>"
    body = []
    for r in show:
        tds = f"<td>{html.escape(str(r['size']))}</td><td>{fmt_cm(r['cm'])} cm</td><td>{html.escape(str(r.get('uk') or '—'))}</td><td>{html.escape(str(r.get('eu') or '—'))}</td>"
        if brand == "nike":
            tds += f"<td>{html.escape(str(r.get('box_cm') or '—'))}</td>"
        body.append(f"<tr>{tds}</tr>")
    return f'<div class="table-wrap"><table class="sc-table"><thead>{head}</thead><tbody>{"".join(body)}</tbody></table></div>'

def page_body():
    data = json.dumps({"charts": CHARTS, "widths": WIDTHS, "checked": CHECKED, "checkedLabel": CHECKED_LABEL}, separators=(",", ":"))
    return f"""<article class="tool-page">
<p class="story-kicker"><span class="chip">Tool</span> Charts checked <time datetime="{CHECKED}">{CHECKED_LABEL}</time></p>
<h1>Sneaker size converter</h1>
<p class="dek">Measure the longer foot, or start from a size you already know, then compare Nike, adidas and New Balance on each brand's own chart. The CM printed on a Nike box is not the same number as foot length.</p>
<p>Individual models still vary in fit. Use this page for length, then read the fit notes on the product page and try the pair on when you can. Jordan Brand uses Nike's charts.</p>

<form class="size-tool" id="size-tool" action="/size-converter/" method="get">
<fieldset>
<legend>Sizing category</legend>
<div class="choice-row">
<label><input type="radio" name="cat" value="men" checked> Men's</label>
<label><input type="radio" name="cat" value="women"> Women's</label>
<label><input type="radio" name="cat" value="kids"> Kids/GS</label>
</div>
</fieldset>
<fieldset>
<legend>What you know</legend>
<div class="choice-row">
<label><input type="radio" name="mode" value="length" checked> Longer foot length</label>
<label><input type="radio" name="mode" value="known"> A size I already wear</label>
</div>
</fieldset>
<div id="length-fields" class="tool-grid">
<p><label for="foot-cm">Longer foot length in cm</label><input id="foot-cm" name="cm" type="number" inputmode="decimal" min="8" max="40" step="0.1" placeholder="27.1"></p>
<p><label for="foot-in">Or in inches</label><input id="foot-in" name="inch" type="number" inputmode="decimal" min="3" max="16" step="0.1" placeholder="10.7"></p>
</div>
<div id="known-fields" class="tool-grid" hidden>
<p><label for="known-brand">Brand of the size you know</label>
<select id="known-brand" name="brand"><option value="nike">Nike</option><option value="adidas">adidas</option><option value="newbalance">New Balance</option></select></p>
<p><label for="known-size">That brand's US size</label><input id="known-size" name="size" type="text" autocomplete="off" placeholder="10, 8.5, 6Y or 4k"></p>
</div>
<p class="tool-actions"><button type="submit" class="buy-btn">Compare sizes</button>
<button type="button" class="buy-btn secondary" id="save-size">Save this size on this device</button>
<button type="button" class="buy-btn secondary" id="copy-card">Copy conversion card</button>
<button type="button" class="buy-btn secondary" id="share-card">Share conversion card</button></p>
<p id="saved-note" class="small" hidden></p>
<p id="tool-status" class="small" role="status" aria-live="polite"></p>
</form>
<noscript><p>The live comparison needs JavaScript. The worked example and chart slices below still show how Nike, adidas and New Balance line up.</p></noscript>

<section id="results" class="size-results" hidden aria-live="polite"></section>
<section id="share-preview" class="share-card" hidden>
<h2>Conversion card</h2>
<pre id="share-text"></pre>
</section>

{worked_example_html()}

<h2>How to measure</h2>
<p>Nike's measuring guide, last updated 21 October 2026, says to measure at the end of the day, wear the socks you will wear with the shoes, stand on paper on a hard floor, and record heel to longest toe. Measure both feet and use the longer number. If that number falls between two sizes, Nike says to size up. adidas says to measure heel to toe at the end of the day. New Balance says to measure in the late afternoon and to choose the larger size if you are between sizes or one foot is bigger.</p>
<p>This converter follows that size-up rule for all three brands. adidas also says a tight fit can mean going one size down and a loose fit can mean going one size up, so treat a between-size adidas result as a starting point, not a fitting.</p>

<h2>Foot length is not the CM on a Nike box</h2>
<p>Nike prints this warning on its men's and women's charts: the CM size displayed on shoe boxes and labels is different than Foot Length (cm). A men's Nike 10, for example, is listed at 27.1 cm of foot length, while the CM/JP figure on that size is 28. Match a measured foot to the Foot Length row, then read the US size and the box CM. A box marked 27 is a different size from a 27 cm foot.</p>
<p>adidas lists heel-to-toe length in centimeters on its own chart, and New Balance lists length in centimeters as well. Those centimeter columns are still brand-specific. A 27 cm foot is not the same US size on every chart.</p>

<h2>Width is a separate choice</h2>
<p>Length tells you the size number. Width tells you whether that size has room across the ball of the foot. Nike, adidas and New Balance each publish width options, and the letters do not mean the same thing from brand to brand or from men's to women's. Limited pairs often come in one standard width only, so check the size run on the release page.</p>
<ul>
<li><strong>Nike:</strong> {html.escape(WIDTHS['nike']['men'])}</li>
<li><strong>adidas:</strong> {html.escape(WIDTHS['adidas']['men'])} {html.escape(WIDTHS['adidas']['women'])}</li>
<li><strong>New Balance:</strong> {html.escape(WIDTHS['newbalance']['men'])} {html.escape(WIDTHS['newbalance']['women'])} {html.escape(WIDTHS['newbalance']['kids'])}</li>
</ul>

<h2>Kids and grade school</h2>
<p>Kids/GS covers Nike C and Y sizes, adidas k and youth sizes, and New Balance infant and kids' sizes. Nike's kids' chart maps 7Y to men's 7 and women's 8.5. adidas youth sizing uses the same US numbers as its adult chart at the overlapping lengths, with 4 matching 22.1 cm. New Balance kids' numbering starts over after 13.5, so a kids' 4 is a different length from an infant 4. Grade school listings on Nike and Jordan are usually the Y sizes.</p>

<h2>Chart slices used by this tool</h2>
<p>These rows are copied from the brand charts checked on {CHECKED_LABEL}. The calculator uses the full charts, including sizes outside these slices.</p>
<h3>Nike men's</h3>
{static_table("nike","men")}
<h3>adidas men's</h3>
{static_table("adidas","men")}
<h3>New Balance men's and unisex</h3>
{static_table("newbalance","men")}
<p>Women's and kids' rows follow the same idea: look up length on that brand's women's or kids' chart, then read across. Nike's women's chart lists foot length in centimeters through women's 16. Larger women's sizes stay on Nike's chart without a published centimeter figure, so this tool stops at the last centimeter row.</p>

<h2>Saved sizes and sharing</h2>
<p>Save this size on this device stores the category, the measurement or known size, and the comparison in this browser only. RestockRally does not receive that saved size. Copy conversion card puts a plain-text card on the clipboard. Share uses the phone or browser share sheet when one is available, and otherwise copies the same card. A shared link can reopen the converter with the same measurement.</p>
<p>Related reading: <a href="/news/nike-sizing-by-model/">Nike sizing by model</a>, <a href="/news/adidas-shoe-size-chart-us-uk-eu/">adidas shoe size chart</a>, <a href="/news/new-balance-shoe-widths-explained/">New Balance widths</a> and <a href="/news/nike-kids-shoe-sizes-c-and-y-explained/">Nike kids' C and Y sizes</a>.</p>
{sources_html()}
</article>
<script type="application/json" id="size-chart-data">{data}</script>
<script src="/assets/size-converter.js" defer></script>"""
