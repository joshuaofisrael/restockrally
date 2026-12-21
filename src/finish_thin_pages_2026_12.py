#!/usr/bin/env python3
"""Second pass: lift remaining indexable pages over ~500 words and list new guides."""
import os, re, html

DOCS = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "docs"))
e = html.escape

FIG = {
"restocks": ('/assets/news/snkrs-vs-retailers.jpg', 'A phone and a pair of unbranded sneakers on a wooden bench, no logos or readable text', 'Restock notes belong with the shop that actually has stock.'),
"raffles": ('/assets/news/how-online-sneaker-raffles-work.jpg', 'Line of people seen from behind queuing outside a shop at dawn, no logos or readable text', 'A raffle is a chance to buy, not a held pair.'),
"brands": ('/assets/news/release-week-nov-3-7-inline.jpg', 'Several unbranded sneakers in assorted colors lined up on a concrete shelf, no logos or readable text', 'Brand hubs group sourced stories. They are not live stock checks.'),
"contact": None,
}

BLOCKS = {
"corrections/index.html": """
<figure class="story-figure"><img src="/assets/news/shipping-delays-mail-order-rule.jpg" alt="A desk with printed notes, a closed notebook and a phone, no logos or readable text" width="1280" height="720"><figcaption>Corrections start with the page URL and a source. <a class="src" href="/image-policy/">Source</a></figcaption></figure>
<p>If a date, price, style code or launch method on RestockRally is wrong, tell us. Use the <a href="/contact/">contact form</a>. Include the page URL, the line that looks wrong, and a link to the brand or retailer page that shows the correct fact. A screenshot of a shop page helps. A rumor does not.</p>
<p>We fix factual errors on the article. If the error changed a date, a price or a code, we add a short note on the story so a reader who saw the old line can see the fix. Small typos that do not change a fact may be fixed without a note.</p>
<p>We cannot correct a retailer's page. If SNKRS and our story disagree, we check the SNKRS page and update our story if we were wrong. If the retailer later changes a date, that is a new fact, and we update when we see it.</p>
<p>Guides that quote fees or Draw rules get the same treatment. If StockX changes a seller rate, the worked example is wrong until we edit it. Send the official fee page if you spot a stale number.</p>
<p>A correction is not a request to take a story down because a drop sold out. Sold out is news. A wrong code is an error. We treat those differently.</p>
<p>If you represent a brand or a shop and a product page of yours has moved, send the new URL. Dead source links get replaced when we can find the live page. If the live page no longer supports the claim, we change the claim.</p>
<p>See the <a href="/editorial-policy/">editorial policy</a> for how we source stories, and <a href="/about/">About</a> for how the desk works. Privacy questions about a message you sent belong on the <a href="/privacy/">privacy policy</a>.</p>
""",
"sources-ethics/index.html": """
<figure class="story-figure"><img src="/assets/news/snkrs-draw-line.jpg" alt="People waiting in a loose queue outside a shop at first light, no logos or readable text" width="1280" height="720"><figcaption>Sourcing starts with the page that sells the pair. <a class="src" href="/image-policy/">Source</a></figcaption></figure>
<p>Every fact should link to a named source in the sentence or in the source list. We prefer the brand's own product and launch pages, then credited calendars and reporting. We write in our own words, quote briefly with attribution, and report a company announcement as what the company says. We do not invent quotes, prices or dates.</p>
<p>Social posts can start a story. They do not finish one. If a post is marked as an ad, we say so. If a tracker shows a resale ask, we say it is an ask, not a sale. A calendar that still shows an old date is a fact about that calendar.</p>
<p>When two sources disagree, we print both or we leave the claim out. We do not average two prices into a third number. We do not guess a materials list because a photo looks like suede.</p>
<p>Story pictures are illustrations made for this site. Each one carries a short caption and a <a href="/image-policy/">Source</a> link. They are not product photos. We do not use third party photographs.</p>
<p>We do not publish a raffle on the raffles page until we have opened the retailer's own terms. A tracker that counts raffles is a lead, not a confirmation.</p>
<p>The longer rules, including corrections and independence, are on the <a href="/editorial-policy/">editorial policy</a>. Tips and corrections go through the <a href="/contact/">contact form</a>. Fee guides cite StockX, GOAT and eBay help pages and should be rechecked when those pages change.</p>
""",
"image-policy/index.html": """
<figure class="story-figure"><img src="/assets/news/how-stockx-and-goat-verify-sneakers.jpg" alt="Unbranded running shoes on a stack of plain shoe boxes, no logos or readable text" width="1280" height="720"><figcaption>Illustrations are not product photos. <a class="src" href="/image-policy/">Source</a></figcaption></figure>
<p>Pictures on RestockRally are illustrations made for this site. They are not photographs of the shoe, the drop or a real person. We do not use third party product photos, even when a brand press image would look sharper. A drawing of a generic runner is a mood picture. It is not evidence of a colorway.</p>
<p>Under each picture we print a short caption and a small Source link. That Source link opens this page. We do not stamp a loud label across the image. The caption describes what you are looking at. This page explains where the pictures come from.</p>
<p>Alt text describes the scene for readers who do not see the image. It does not claim the picture is the product. Next read thumbnails are the same illustrations, shown small, and they follow the same rule.</p>
<p>If a picture is wrong for a story, we replace it. If you think a picture copies someone else's work, use the <a href="/copyright/">copyright page</a> and the contact form.</p>
<p>News stories still need sources for dates, prices and codes. A picture never carries those facts. Read the story and the retailer page. The <a href="/editorial-policy/">editorial policy</a> repeats this rule for the desk.</p>
<p>We keep pictures free of logos and readable text on purpose. A fake swoosh on an illustration would look like a product shot. Readers should not have to guess.</p>
""",
"copyright/index.html": """
<figure class="story-figure"><img src="/assets/news/release-week-nov-3-7.jpg" alt="A closed cardboard shoebox and a phone on a wooden bench in morning light" width="1280" height="720"><figcaption>Original text and original illustrations. <a class="src" href="/image-policy/">Source</a></figcaption></figure>
<p>We write original text. Story pictures are illustrations made for this site. Each picture has a caption and a <a href="/image-policy/">Source</a> link. They are not product photographs, and we do not use third party photos.</p>
<p>Brand names and product names belong to their owners. We use them to identify shoes. That use is not a claim of partnership, and it is not permission to copy a brand's photography.</p>
<p>You may quote a short passage from a RestockRally story if you name the site and link the page. Do not republish a full article. Do not scrape the calendar and present it as your own reporting.</p>
<p>If you believe material on RestockRally infringes your copyright, send a notice through the <a href="/contact/">contact form</a> with your contact details, the work you say is infringed, the URL of the material, a statement that you believe in good faith the use is not authorized, a statement that the notice is accurate and that you are the owner or authorized to act, and your signature.</p>
<p>We remove material promptly on a valid notice and may restore it on a valid counter notice. Questions about a factual error, rather than copyright, belong on the <a href="/corrections/">corrections page</a>.</p>
<p>Style codes, dates and retail prices are facts. Our sentences around those facts are ours. A shop's product copy is theirs, which is why we link it instead of pasting it.</p>
""",
"affiliate-disclosure/index.html": """
<figure class="story-figure"><img src="/assets/news/snkrs-vs-retailers.jpg" alt="A phone and a pair of unbranded sneakers on a wooden bench, no logos or readable text" width="1280" height="720"><figcaption>Where to buy links currently go straight to the retailer. <a class="src" href="/image-policy/">Source</a></figcaption></figure>
<p>RestockRally may earn a commission if a retailer link later becomes an affiliate link, at no extra cost to you. Right now the where to buy links on this site are plain links to official retailers. If a link becomes an affiliate link, this page and the link label will say so.</p>
<p>Commission does not decide what we cover or how we order a calendar. A pair does not get a story because a shop pays. A pair does not get buried because a shop does not. Coverage follows sources, not payouts.</p>
<p>We do not sell shoes. We do not take your card for a sneaker order. A click that leaves this site is a visit to the retailer, under that retailer's terms. Read the price and the style code on that page before you buy.</p>
<p>A plain link can still send you to a shop that later changes its price. That is the shop's page, not a RestockRally checkout. We do not add tracking parameters to those retailer links today.</p>
<p>Advertising, if it is added later, will be labelled. Ads would not pick headlines. See the <a href="/editorial-policy/">editorial policy</a> and the <a href="/privacy/">privacy policy</a>. Questions go through the <a href="/contact/">contact form</a>.</p>
<p>If you spot a where to buy link that no longer opens the official product, send the story URL. A dead shop link is a correction, not an affiliate issue.</p>
""",
"disclaimer/index.html": """
<figure class="story-figure"><img src="/assets/news/shipping-delays-mail-order-rule.jpg" alt="A desk with printed notes, a closed notebook and a phone, no logos or readable text" width="1280" height="720"><figcaption>Confirm dates and prices on the retailer page. <a class="src" href="/image-policy/">Source</a></figcaption></figure>
<p>RestockRally publishes news and explainers about sneaker releases, restocks and raffles. It is general information. It is not a shop, and it is not personal buying advice. Dates, prices, sizes and stock come from cited sources and can change. Confirm on the retailer page before you pay.</p>
<p>We are independent. We are not affiliated with Nike, Jordan Brand, adidas, New Balance or any shop we name. Product names belong to their owners and are used to identify the pairs people are trying to buy.</p>
<p>Resale fee examples are arithmetic on published rates. They are not a recommendation to sell. Authenticity notes explain what brands and platforms say they check. They are not a certificate for a pair in a photo.</p>
<p>A calendar row is a pointer. It is not a hold on inventory. A raffle we have not confirmed is not listed, even if a screenshot is circulating.</p>
<p>Where to buy links go to third party sites we do not control. Their stock, shipping and returns are theirs. See the <a href="/terms/">terms</a> and the <a href="/editorial-policy/">editorial policy</a>. If we printed a fact wrong, use <a href="/corrections/">corrections</a>.</p>
<p>Nothing on this site is a promise that you will win a Draw, catch a restock, or sell a pair for more than you paid.</p>
""",
"terms/index.html": """
<figure class="story-figure"><img src="/assets/news/release-week-nov-3-7-inline.jpg" alt="Several unbranded sneakers lined up on a concrete shelf, no logos or readable text" width="1280" height="720"><figcaption>The site explains drops. It does not sell them. <a class="src" href="/image-policy/">Source</a></figcaption></figure>
<p>These terms sit next to the stories. They do not replace a retailer's terms of sale. If you win a SNKRS Draw, Nike's rules govern that order. If you buy from a boutique, that shop's rules govern. RestockRally is the desk that pointed you there.</p>
<p>You may read and share links to our pages. Do not scrape the site and republish full articles. Short quotes with a link are fine. See the <a href="/copyright/">copyright page</a>.</p>
<p>We may update these terms. Continued use after a change means you accept the new version. Material changes will show a new date on this page. Last updated 21 December 2026.</p>
<p>Questions about these terms go through the <a href="/contact/">contact form</a>. Privacy questions belong on the <a href="/privacy/">privacy policy</a>. Sourcing questions belong on the <a href="/editorial-policy/">editorial policy</a>.</p>
<p>If a story and these terms ever seem to disagree about a retailer order, the retailer wins. We do not take payment, hold stock, or enter raffles for readers.</p>
""",
}

HUB_MORE = {
"brands/index.html": """
<figure class="story-figure"><img src="/assets/news/release-week-nov-3-7-inline.jpg" alt="Several unbranded sneakers in assorted colors lined up on a concrete shelf, no logos or readable text" width="1280" height="720"><figcaption>Four brand hubs, four different checkouts. <a class="src" href="/image-policy/">Source</a></figcaption></figure>
<p>Use the Nike hub for SNKRS, Kobe, LeBron, Dunk and Air Max stories. Use the Jordan hub for retros and family sizing. Use the adidas hub for CONFIRMED and collaborations. Use the New Balance hub for widths and boutique 990 drops. Puma, ASICS, Reebok and Converse stories still appear in news and on the calendar. They do not yet have their own hub, because a hub with one story is a thin page.</p>
<p>Each hub intro is written for that brand's checkout, not copied from this index. If you are comparing sizes across brands, skip the hubs and open <a href="/news/nike-adidas-new-balance-sizing-compared/">the sizing comparison</a>.</p>
""",
"raffles/index.html": """
<figure class="story-figure"><img src="/assets/news/how-online-sneaker-raffles-work.jpg" alt="Line of people seen from behind queuing outside a shop at dawn, no logos or readable text" width="1280" height="720"><figcaption>Confirm a raffle on the shop's own page. <a class="src" href="/image-policy/">Source</a></figcaption></figure>
<p>Nike's Draw help page says you need a Member profile, a saved card, and one entry per product. Size cannot be changed after you submit. Results come within 24 hours. That is Nike's rule, not a shop rule. A boutique raffle can close the night before and charge winners on its own clock.</p>
<p>If this page is empty, check the product page anyway. Some pairs sell first come and never open a raffle. Some shops run a raffle we have not confirmed. We would rather list nothing than list a form we have not opened.</p>
<p>After a loss, do not pay a stranger who claims they can still get the pair at retail. Read <a href="/news/how-to-spot-a-fake-sneaker-release-ad-or-raffle/">how to spot a fake raffle</a>.</p>
""",
"restocks/index.html": """
<figure class="story-figure"><img src="/assets/news/snkrs-vs-retailers.jpg" alt="A phone and a pair of unbranded sneakers on a wooden bench, no logos or readable text" width="1280" height="720"><figcaption>A restock is only as current as the shop page. <a class="src" href="/image-policy/">Source</a></figcaption></figure>
<p>The log below is historical. An October entry does not mean the pair is in stock today. Open the retailer. If the size is gone, the entry is still a record of what came back and who reported it.</p>
<p>Prices on the log are the retail prices named in the report. A later sale price is a different fact. Resale asks are not restocks. Those belong in stories that say they are asks.</p>
<p>If you see a pair back in stock and we have not logged it, send the shop link through the contact form. We will add it only if the shop page or a named report supports it.</p>
""",
"contact/index.html": """
<p>Please write in English if you can, and keep the note short. One URL per correction is easier to check than a long thread. If several pages share the same wrong code, list each URL.</p>
<p>We do not offer phone support. We do not take tips by social DM, because those accounts are easy to fake. The form is the only door we publish.</p>
<p>If your note is about a missed drop, we can still correct a wrong time on our page. We cannot get you the pair. If your note is about a fake shop, include the web address. We will not click a payment link.</p>
""",
}

NEWS_CARDS = [
("how-sneaker-drops-and-raffles-work", "How sneaker drops and raffles work on launch morning", "Draws, lines, raffles and first come sales are different jobs. Here is what Nike, adidas and shops actually publish, and what to do in the hour before a pair goes live."),
("how-to-check-sneakers-before-you-buy", "How to check a pair of sneakers before you buy", "Photos and a confident seller are not a check. Here is what brand pages, box labels and platform inspections can actually tell you, and where a home inspection stops."),
("sneaker-resale-fees-stockx-goat-ebay", "Sneaker resale fees on StockX, GOAT and eBay, with worked examples", "Seller fees are not one number. StockX, GOAT and eBay publish different cuts, minimums and cash out rules. Here is how to read those pages before you list a pair."),
("nike-adidas-new-balance-sizing-compared", "Nike, adidas and New Balance sizing compared", "The three brands do not share one size chart. Here is how Nike, adidas and New Balance tell you to measure, convert and handle a foot that sits between sizes."),
]


def insert_before_article_end(path, block, marker):
    raw = open(path, encoding="utf-8").read()
    if marker in raw:
        return
    if "</article>" in raw:
        raw = raw.replace("</article>", block + "</article>", 1)
    else:
        raw = raw.replace("</div></main>", block + "</div></main>", 1)
    open(path, "w", encoding="utf-8").write(raw)


def main():
    for rel, block in BLOCKS.items():
        insert_before_article_end(os.path.join(DOCS, rel), block, block.strip()[20:60])
    for rel, block in HUB_MORE.items():
        insert_before_article_end(os.path.join(DOCS, rel), block, block.strip()[20:60])
    # news index cards
    npath = os.path.join(DOCS, "news", "index.html")
    raw = open(npath, encoding="utf-8").read()
    if "how-sneaker-drops-and-raffles-work" not in raw:
        cards = "".join(
            f'<li class="story-card"><p class="story-kicker"><span class="chip">Guides</span> <time datetime="2026-12-21">December 21, 2026</time></p><h3><a href="/news/{slug}/">{e(title)}</a></h3><p>{e(desc)}</p></li>'
            for slug, title, desc in NEWS_CARDS
        )
        raw = raw.replace("<ul class='story-grid'>", "<ul class='story-grid'>" + cards, 1)
        open(npath, "w", encoding="utf-8").write(raw)
    print("finished thin pages")

if __name__ == "__main__":
    main()
