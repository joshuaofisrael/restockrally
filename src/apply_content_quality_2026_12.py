#!/usr/bin/env python3
"""Apply 21 Dec 2026 content quality edits to docs/ without a full rebuild.

Live restockrally.com is newer than this repo. This script edits and adds
output files in place. It does not wipe docs/.
"""
import html, json, os, re, datetime
from guides_evergreen_2026_12 import GUIDES_DEC
from trust_pages_2026_12 import ABOUT, EDITORIAL, CONTACT_INTRO, PRIVACY_EXTRA, PRIVACY_CLOSE

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DOCS = os.path.join(ROOT, "docs")
U = "https://restockrally.com"
N = "RestockRally"
TODAY = "2026-12-21"
e = html.escape

CHROME_SRC = open(os.path.join(DOCS, "about", "index.html"), encoding="utf-8").read()
HEAD_TMPL = CHROME_SRC.split("<body>")[0]
BODY_TAIL = "<footer" + CHROME_SRC.split("<footer", 1)[1]

MERGED_NEWS = {
    "air-jordan-11-green-screen-november-14-2026": "/news/air-jordan-11-green-screen-where-to-buy/",
    "air-jordan-6-white-infrared-november-7-2026": "/news/air-jordan-6-white-infrared-november-7/",
    "air-jordan-4-bred-november-27-2026": "/news/air-jordan-4-bred-2026-where-to-buy/",
    "new-balance-990v7-kool-grey": "/news/new-balance-990v7-kool-grey-november-6-2026/",
    "kobe-8-protro-shanghai-fireworks-november-11-2026": "/news/kobe-8-protro-shanghai-fireworks-snkrs/",
}

SHOE_DEST = {
    "adidas-anthony-edwards-3-lucid-pink": "/news/adidas-ae-3-lucid-pink-where-to-buy/",
    "air-jordan-11-green-screen": "/news/air-jordan-11-green-screen-where-to-buy/",
    "air-jordan-11-lapis-womens": "/news/air-jordan-releases-november-2026/",
    "air-jordan-11-magic-ball-womens": "/news/womens-air-jordan-11-magic-ball-november-11-2026/",
    "air-jordan-11-mcs-cleat-space-jam": "/news/nike-air-max-foamdome-eggplant-jordan-11-mcs-space-jam-november-5-2026/",
    "air-jordan-14-forest-green": "/news/air-jordan-14-forest-green-october-31-2026/",
    "air-jordan-3-fireside-womens": "/news/air-jordan-3-fireside-where-to-buy-october-30-2026/",
    "air-jordan-3-lola-bunny-gs": "/news/air-jordan-releases-november-2026/",
    "air-jordan-3-not-nice": "/news/air-jordan-3-not-nice-list-if4396-001-november-21/",
    "air-jordan-4-light-army": "/news/sneaker-releases-october-27-31-2026/",
    "air-jordan-4-og-bred": "/news/air-jordan-4-bred-2026-where-to-buy/",
    "air-jordan-6-white-infrared": "/news/air-jordan-6-white-infrared-november-7/",
    "converse-shai-001-lace-up-flare": "/news/converse-shai-001-lace-up-flare-october-29-2026/",
    "kobe-dunk-low-protro-anthracite-and-sundial": "/news/kobe-3-low-protro-mamba-eterno-kobe-dunk-low-october-30-2026/",
    "menace-x-adidas-adistar-control-5-heat-signature": "/news/sneaker-releases-october-27-31-2026/",
    "new-balance-990v7-made-in-usa": "/news/new-balance-990v7-kool-grey-november-6-2026/",
    "nike-air-bakin-varsity-royal": "/releases/",
    "nike-air-foamposite-one-phantom": "/news/nike-air-foamposite-releases-november-2026/",
    "nike-air-foamposite-pro-dr-doom": "/news/nike-air-foamposite-releases-november-2026/",
    "nike-air-foamposite-pro-fsu": "/news/nike-air-foamposite-releases-november-2026/",
    "nike-air-foamposite-pro-lsu": "/news/nike-air-foamposite-releases-november-2026/",
    "nike-air-foamposite-pro-mummy-duck": "/news/nike-foamposite-pro-mummy-duck-november-3-release/",
    "nike-air-foamposite-pro-ohio-state": "/news/nike-air-foamposite-releases-november-2026/",
    "nike-air-force-1-low-premium-what-the-la": "/news/nike-air-force-1-low-premium-what-the-la-november-5-2026/",
    "nike-air-max-90-medium-olive-and-sequoia": "/releases/",
    "nike-air-max-90-sp-black": "/releases/",
    "nike-air-max-95-big-bubble-cacao-wow-and-black": "/news/nike-air-max-95-big-bubble-acg-november-10/",
    "nike-air-max-97-coppin-state-university": "/news/nike-air-max-97-hbcu-marching-band-pack-october-30-2026/",
    "nike-air-max-97-mississippi-valley-state-university": "/news/nike-air-max-97-hbcu-marching-band-pack-october-30-2026/",
    "nike-air-max-97-north-carolina-a-t": "/news/nike-air-max-97-hbcu-marching-band-pack-october-30-2026/",
    "nike-air-max-dolce-leather-black-and-natural-womens": "/news/nike-blazy-tie-dye-womens-air-max-dolce-leather-november-4-2026/",
    "nike-air-max-ecstasy-plus-triple-black": "/news/sneaker-releases-october-28-29-2026/",
    "nike-air-max-foamdome-eggplant": "/news/nike-air-max-foamdome-eggplant-jordan-11-mcs-space-jam-november-5-2026/",
    "nike-blazy-tie-dye": "/news/nike-blazy-tie-dye-womens-air-max-dolce-leather-november-4-2026/",
    "nike-book-2-chromaflair": "/releases/",
    "nike-book-2-oogie-boogie": "/news/sneaker-releases-october-27-31-2026/",
    "nike-caitlin-1-jinx": "/news/sneaker-releases-october-27-31-2026/",
    "nike-first-sight-shadow-cream-womens": "/news/sneaker-releases-october-28-29-2026/",
    "nike-ja-4-code-red": "/releases/",
    "nike-kd-19-aunt-pearl": "/releases/",
    "nike-kd-19-slim-reaper": "/news/sneaker-releases-october-27-31-2026/",
    "nike-kobe-3-low-protro-black": "/news/sneaker-releases-november-1-7-2026/",
    "nike-kobe-3-low-protro-mamba-eterno": "/news/kobe-3-low-protro-mamba-eterno-kobe-dunk-low-october-30-2026/",
    "nike-kobe-8-protro-shanghai-fireworks": "/news/kobe-8-protro-shanghai-fireworks-snkrs/",
    "nike-lebron-24-storm-drain": "/news/sneaker-releases-october-27-31-2026/",
    "nike-lebron-xxiv-stars": "/news/nike-lebron-xxiv-stars-november-17-2026/",
    "nike-mind-002-flyknit-black-and-anthracite": "/news/nike-mind-002-flyknit-black-anthracite-november-10/",
    "nike-sb-dunk-low-champagne": "/releases/",
    "nocturnal-x-nike-sb-air-force-1-low": "/news/sneaker-releases-october-27-31-2026/",
    "one-block-down-x-nike-air-max-95-big-bubble-lux": "/news/one-block-down-nike-air-max-95-big-bubble-lux-november-6-2026/",
    "pharrell-x-adidas-adistar-jellyfish": "/news/pharrell-adidas-virginia-adistar-jellyfish-kh6728-sneakersnstuff-november-21/",
    "union-x-nike-dunk-low-bamboo": "/releases/",
    "victor-wembanyama-x-nike-gt-cut-4-state-of-liberty": "/news/sneaker-releases-november-1-7-2026/",
    "wales-bonner-karintha-bw-army-black-pony": "/news/adidas-wales-bonner-fw26-october-29-2026/",
}

EXPAND = {
"news/asics-gel-teremoa-ii-1203b091-001-november-17/index.html": """
<h2>What changed after launch day</h2>
<p>The 17 November note was a launch morning story. Just Drops still lists the Gel Teremoa II 1203B091-001 at $250, with the date taken from the ASICS site and marked unchanged since 14 November. On a check dated 20 December, Just Drops said the pair was in stock at ASICS for $250 and at Slam Jam for $255, and that 15 of 18 tracked sizes were still listed. That is a stock snapshot, not a promise that your size is there.</p>
<p>Slam Jam selling about seven hours before the brand hour is the useful detail for anyone who missed 11:00 AM ET. A boutique can open early. It can also price a dollar or two off the brand page. Confirm the code 1203B091-001 on the shop page before you pay, because other Gel Teremoa II colorways exist and a nearby listing is not this pair.</p>
<p>Just Drops also showed a lowest GOAT ask of $259 on 20 December, nine dollars over the $250 retail. Asks are not sales. If ASICS still has your size, retail is the cleaner buy. If you are looking at resale, read <a href="/news/how-to-check-sneakers-before-you-buy/">how to check a pair before you buy</a> and <a href="/news/sneaker-resale-fees-stockx-goat-ebay/">what the platforms charge</a>.</p>
<p>ASICS is not Nike. There is no SNKRS Draw on this listing. Just Drops calls the ASICS sale first come, first served. That means the size run is the clock. Our <a href="/news/how-sneaker-drops-and-raffles-work/">drop morning guide</a> separates that from a raffle.</p>
""",
"news/nike-lebron-xxiv-stars-november-17-2026/index.html": """
<h2>What Nike actually changed on the 24th shoe</h2>
<p>Nike's <a href="https://www.nike.com/a/lebron-24-release">LeBron XXIV release note</a>, last updated 20 October 2026, is more specific than a colorway blurb. The upper is a new KingKnit, built with LeBron James, based on FlyKnit, with a tighter weave near the laces and a more open weave lower down. Nike basketball footwear director Dorian Pickens said KingKnit was meant to create a formed to foot feeling and let air move through the shoe.</p>
<p>Underfoot, Nike says the XXIV keeps the low profile React idea from the LeBron XXIII and drops it closer to the floor. The midfoot shank is described as lightweight carbon fiber, replacing the XXIII's more built up external frame. Nike also cites a slimmed sole and a widely spaced indoor court tread that wraps the medial side for cuts.</p>
<p>The "lightest LeBron" line has a footnote worth reading. Nike bases it on a men's US size 9 of launch style IO8204-400, compared with LeBron 1 through 23, and says weight can change with size, colorway, materials and manufacturing. If you wear a 14, do not treat the size 9 claim as your pair's weight.</p>
<p>Nike says the number 24 is the shoe count, not a jersey LeBron wore. Stars is polarized blue with black, gold and Racer Blue. Later pairs Nike previewed were brushed metallic silver, all yellow, a rose tone, and a multicolor Chinese New Year style. Those were previews, not a second confirmed US date on that page.</p>
<p>Nike lists Nike.com and select retailers from 17 November at $180, with regional price differences. Check the size chart before you order. Our <a href="/news/nike-adidas-new-balance-sizing-compared/">sizing comparison</a> is the place to start if you usually buy adidas or New Balance.</p>
""",
"news/october-2026-sneaker-restocks-nike-mind-air-bakin/index.html": """
<h2>Why these three restocks were easy to miss</h2>
<p>None of these returns was a SNKRS Draw with a countdown on the Upcoming feed. Sole Retriever said the Mind restock ran through the Nike App and Nike.com on 15 October as Let Everyone Order. That is a different door from SNKRS. If you only watch the SNKRS app, you can miss a Nike.com restock of a $95 slide.</p>
<p>The Mind prices in that report were not one number. Mind 001 in Black, Solar Red and Work Blue was listed at $95. Mind 002 Work Blue was listed at $145. A restock headline that says "Nike Mind" without the model can send you to the wrong product page.</p>
<p>CartTactic's Air Bakin note is narrower. It is one Foot Locker online restock, style IQ5365-600, men's sizes, $170, on the night of 22 October. That is not a Nike.com restock and not a promise of store stock. Foot Locker inventory is its own pool. Our <a href="/news/how-restocks-work-at-nike-foot-locker-and-finish-line/">Nike, Foot Locker and Finish Line restock guide</a> is the longer version of that split.</p>
<p>NJ.com's 7 October Phenomena story named black and a cacao wow color at $155. A restock can add a color that was not in the first run. Check the product name on the Nike page, not just the model nickname.</p>
<p>October is over. These pairs may have sold through again. The page stays up as a sourced log of what came back, where, and who reported it. Current entries sit on the <a href="/restocks/">restocks log</a>. For the habit of catching the next one, read <a href="/news/what-is-a-sneaker-restock-and-how-to-catch-one/">what a restock is</a>.</p>
""",
"news/nike-air-foamposite-releases-november-2026/index.html": """
<h2>Two Mummy Duck codes, two prices</h2>
<p>The November calendar listed more than one Foamposite Pro with a Mummy Duck name. SoleInsider had IZ7806-001 on 3 November at $230, and JA5895-001 on 16 November at $240. Those are different style codes. A shopper who searches the nickname can land on the later pair and think the price jumped. Match the code on the box to the code on the listing. Our <a href="/style-codes/">style code index</a> is the lookup.</p>
<p>The 3 November pair has its own story, <a href="/news/nike-foamposite-pro-mummy-duck-november-3-release/">Foamposite Pro Mummy Duck</a>, including the Just Drops note that the day used a SNKRS LEO launch. The month page is the map. The single pair page is the closer read.</p>
<h2>College pairs moved, and they were not cheap</h2>
<p>FSU, LSU and Ohio State were listed at $250 each on 5 November. SoleInsider said the FSU date moved from 1 November and Ohio State moved up from 1 January. Date moves are normal on this model. A January rumor and a November listing can both have been true at different times. The retailer page on the morning of the drop is the one that counts.</p>
<p>The Air Max Foamdome Eggplant at $265 shared 5 November with the college Foamposites. If you wanted both, that was two checkouts, not one cart with a theme. The Foamdome has its own <a href="/news/nike-air-max-foamdome-eggplant-jordan-11-mcs-space-jam-november-5-2026/">release story</a>.</p>
<p>Phantom on 13 November and Dr. Doom on 27 November closed the month at $240. Foamposite sizing is its own problem. The shell does not stretch like mesh. Use Nike's chart and your measured length, not a hopeful half size down. See <a href="/news/nike-sizing-by-model/">Nike sizing</a>.</p>
""",
"news/air-jordan-3-fireside-where-to-buy-october-30-2026/index.html": """
<h2>A women's exclusive with a moved date</h2>
<p>Just Drops listed CK9246-200 as a women's Air Jordan 3, Velvet Brown, Light British Tan, Rust Pink and Pearl White, at $205. The same tracker said Nike moved the US date from 3 October to 30 October. A moved date is why old calendar screenshots still circulate. If a post still says 3 October, it is stale.</p>
<p>Just Drops tracked 29 retailers, 23 first come and 3 raffles. Those raffle counts are the tracker's tally, not a raffle we confirmed on each shop page. We only list a raffle on our raffles page after we open the shop's own terms. Enter on the shop site. Do not pay a stranger to "hold a slot."</p>
<p>Drop Agenda named Lapstone and Hammer, Sneaker Politics and Extra Butter as stockists. Boutique stock is small. A first come boutique can sell out while SNKRS is still in a LEO window, or the other way around. Check both if you want the pair.</p>
<p>Women's sizing is not men's sizing. Nike says women's sizes run 1.5 above men's for the same foot. A buyer who usually shops men's Jordans should not guess. Measure, then use Nike's women's chart. The longer note is in <a href="/news/nike-sizing-by-model/">Nike sizing by model</a>.</p>
<p>The date has passed. This page stays as the where to buy record for that morning. Later restocks, if any, belong on the <a href="/restocks/">restocks log</a> with a new source.</p>
""",
"news/nike-kobe-9-em-low-protro-philippines-november-18/index.html": """
<h2>2014 colorway, 2026 tooling</h2>
<p>SneakerFiles tied the Philippines colorway to a 2014 release and to basketball courts and banig weaving. Sneaker Bar Detroit said the November 2026 pair is the first return, now on Protro tooling, with adult sizes through SNKRS and selected retailers and grade school sizes expected. Those are reporter notes. The buy page still has to show IO6262-600.</p>
<p>Just Drops listed a 10:00 AM ET start, $200, Laser Crimson, Obsidian and Silver, and a Let Everyone Order launch on SNKRS. LEO is not a Draw. You are not waiting for a random email the next day. You are trying to check out while sizes last. If the page is a Line or a Draw instead, the product page will say so. Our <a href="/news/how-sneaker-drops-and-raffles-work/">drop morning guide</a> is the method check.</p>
<p>Just Drops showed a Flight Club ask of $277 on 15 November, $77 over retail. That is a pre release ask. It is not a completed sale, and it is not a reason to skip the SNKRS window. After fees, a $277 ask is more than $277 out of pocket. See <a href="/news/sneaker-resale-fees-stockx-goat-ebay/">resale fees</a>.</p>
<p>Kobe Protros sit next to other Kobe returns this autumn, including the <a href="/news/kobe-8-protro-shanghai-fireworks-snkrs/">Kobe 8 Shanghai Fireworks</a> and the <a href="/news/nike-kobe-halo-protro-kobe-2-high-kobe-7-kobe-4-5-6-confirmed/">Halo pack note</a>. Different codes, different days. Do not mix IO6262-600 with a Shanghai Fireworks listing.</p>
""",
"news/asap-rocky-puma-suede-94-navy-november-12/index.html": """
<h2>PUMA named the channels. Sneaker News named the price.</h2>
<p>PUMA's media hub post said the Suede 94 in distressed navy would be available worldwide at PUMA.com, PUMA stores and select accounts. It did not print a US dollar price. Sneaker News listed style 408735-04 at $120. If a checkout shows a different number, stop and match the style code. A Rocky Suede in another color is another SKU.</p>
<p>PUMA described a raw edge padded tongue, a gum sole, a gold lace keeper and custom branding. Rocky said the washed effect was meant to look worn in. Sneaker News added a grey Formstrip and a white midsole. Highsnobiety mentioned a custom box. Those are design notes, not a size chart. PUMA sizing is not Nike sizing. Use PUMA's own chart on the product page.</p>
<p>The same announcement brought back a No. 1 logo tee and hoodie. Apparel drops can sell through on a different clock from the shoe. If you wanted both, check both product pages.</p>
<p>Worldwide availability does not mean every US shop got the pair at 10 a.m. Eastern. PUMA said select accounts. A boutique can raffle a PUMA collab even when PUMA.com is first come. Read the shop page. Our <a href="/news/how-online-sneaker-raffles-work/">raffle guide</a> covers shop draws. For a later check on authenticity if you missed retail, use <a href="/news/how-to-check-sneakers-before-you-buy/">the buying check</a>.</p>
""",
"news/new-balance-abzorb-1890-altitude-blue-black-november-13/index.html": """
<h2>A flat $392 ask is a thin market, not a settled price</h2>
<p>claqa's 7 November check listed the Abzorb 1890 Altitude Blue Black at $392 in every size, against $180 retail. A flat ask across sizes usually means few sellers, not a discovered market price. Once pairs ship, asks can fall or jump. Treat $392 as what someone hoped to get that day.</p>
<p>The same Friday also carried Air Max 90s, the KD 19 Aunt Pearl and a GT Cut. A busy day splits attention. It does not change the $180 retail on the New Balance pair. If New Balance or a stockist still has your size, that is the number that matters.</p>
<p>New Balance fit is width as well as length. A 1890 in standard D can feel tight if you usually need 2E. Read <a href="/news/new-balance-shoe-widths-explained/">New Balance widths</a> before you pay a premium for a size you cannot return easily.</p>
<p>Resale fees sit on top of the ask. A $392 listing on StockX or GOAT is not $392 at your door. The fee math is in <a href="/news/sneaker-resale-fees-stockx-goat-ebay/">the resale fees guide</a>. The same week, the Air Max 90 Triple Black was listed under its $165 retail, which is a useful contrast: not every hyped Friday pair holds a premium.</p>
<p>Later 1890 coverage includes the <a href="/news/up-there-new-balance-1890-lace-shroud-november-21/">Up There lace shroud pair</a>. Different shop, different date, different code. Do not mix the two.</p>
""",
"news/sneaker-releases-october-27-31-2026/index.html": """
<h2>How to read a week like this one</h2>
<p>Five days, five brands, and more than one launch method. SoleInsider's October calendar is a date list. It does not tell you whether Tuesday's Menace adidas or Wednesday's Air Max Ecstasy Plus was a raffle or a first come sale. Open the shop page for the method. Our <a href="/news/how-sneaker-drops-and-raffles-work/">drop morning guide</a> is the decoder.</p>
<p>Friday 30 October was the pile up: women's Air Jordan 3 Fireside at $205, Book 2 Oogie Boogie at $155, Caitlin 1 Jinx at $150, KD 19 Slim Reaper at $165, and the Kobe Mamba Eterno pack. SoleInsider said the Caitlin 1 and KD 19 dates had already moved from 23 October. If you planned the month around the old Friday, you needed the updated calendar, not a screenshot.</p>
<p>Saturday's Air Jordan 4 Light Army at $220 was described by House of Heat as an EU exclusive. A US buyer who only reads the date can waste a morning. Regional pairs need a regional check.</p>
<p>The week also carried Wales Bonner adidas and the Converse SHAI 001 on 29 October. Those have their own stories. This roundup is the week map. Use the <a href="/releases/">calendar</a> for the rows, and the brand hubs for <a href="/brands/jordan/">Jordan</a> and <a href="/brands/nike/">Nike</a>.</p>
""",
"news/sneaker-releases-october-28-29-2026/index.html": """
<h2>Two different Wednesdays and Thursdays</h2>
<p>Just Drops listed both Air Max Ecstasy Plus colorways for 10 AM ET on SNKRS as Let Everyone Order. LEO means the size run is the limit. Sneaker News called the pair the start of an Air Max 2000 retro and rebrand. That is a model note. The buy decision is still the code, the price and the method on the product page.</p>
<p>Thursday stacked college Air Force 1s at $125, Wales Bonner adidas, the Alphafly 4 at $280 and the Made in USA 992 at $199.99. Those are not one launch. adidas, New Balance and Nike do not share a cart. A person chasing the 992 and a Wales Bonner Gazelle needed two checkouts and two size charts. See <a href="/news/nike-adidas-new-balance-sizing-compared/">the sizing comparison</a>.</p>
<p>Sneaker News also flagged restocks that day: Air Max Goadome Black Pony Hair and adidas Adizero Adios Pro Evo 3. A restock is not a first release. It can still sell out. The <a href="/restocks/">restocks log</a> is the running list.</p>
<p>This page is a two day brief from 28 October. It is not a live stock check. Later stories cover individual pairs in more depth, including <a href="/news/adidas-wales-bonner-fw26-october-29-2026/">Wales Bonner FW26</a> and <a href="/news/converse-shai-001-lace-up-flare-october-29-2026/">SHAI 001 Flare</a>.</p>
""",
"news/kobe-8-protro-shanghai-fireworks-snkrs/index.html": """
<h2>What the SNKRS page actually listed</h2>
<p>The 11 November SNKRS page for IO6259-800 showed $200 and a US commerce start of 15:23 UTC, which is 10:23 a.m. ET. That odd minute is worth noticing. Not every Nike launch is a round 10:00. If you set an alarm for 10:00 and the Line opened at 10:23, you were early. If you arrived at 10:30, you were late. Read the product page clock in your own time zone.</p>
<p>Nike said the Laser Orange and Safety Orange colorway first appeared in 2013 and returns as a Protro, with artwork meant to look like fireworks. The Protro note listed a React insert, a synthetic upper and traction for cuts. Those are Nike's lines from the launch page, not a wear test.</p>
<p>An earlier calendar story on this pair is now folded into this page, because two thin notes on the same SKU help nobody. The style code is the join. If a listing says Shanghai Fireworks and a different code, it is a different shoe.</p>
<p>Kobe Protros this season also include the <a href="/news/nike-kobe-9-em-low-protro-philippines-november-18/">Kobe 9 Philippines</a> and the <a href="/news/nike-kobe-10-protro-duke-pe-jw6581-001-holiday-2026/">Kobe 10 Duke PE</a>. Check sizing on Nike's chart. A basketball last is not a 990.</p>
""",
"news/air-jordan-11-green-screen-where-to-buy/index.html": """
<h2>Lucky Green, Space Jam, and a second price on the same page</h2>
<p>Nike's SNKRS listing tied the colorway to the green screens in Space Jam and described Lucky Green across the AJ11 shape, with dimensional textures. The style code is IQ5700-900. The page showed $255 on the main listing and a second listing at $200. Nike did not spell out which sizes sat on the cheaper line. Open the size selector. Do not assume the $200 figure is a grade school price unless the page says so.</p>
<p>The earlier short note that only restated the date and the $255 price now points here. This page is the where to buy record: SNKRS, the code, the two prices on that page, and the shops named before launch.</p>
<p>Space Jam product around the same season includes the AJ11 Space Jam return in December and the AJ11 MCS cleat. Different codes. Green Screen is IQ5700-900. Match the code on the box when the pair arrives. See <a href="/news/how-to-check-a-nike-box-label-for-authenticity/">how to read a Nike box label</a>.</p>
""",
"news/air-jordan-4-bred-2026-where-to-buy/index.html": """
<h2>What Nike's Bred page says about the shoe</h2>
<p>Nike's <a href="https://www.nike.com/launch/t/air-jordan-4-bred">SNKRS page</a> calls this the original Bred launch colorway from 1989 and says the shape, fit and feel were remastered to the original specs. It describes a nubuck upper, Fire Red and Cement Grey accents, Nike Air heel branding, a Jordan Flight tongue label and visible Nike Air. SKU IX8180-001, $230.</p>
<p>Footwear News noted that a previous Remastered version had swapped Durabuck for leather, and that this release returns toward the original materials. That is a reporter's comparison. The buy page is still Nike's.</p>
<p>27 November 2026 was the Friday after Thanksgiving. Holiday weekends change shop hours and shipping cutoffs. A raffle that closes Wednesday night is already over by Friday morning. Check each shop's close time, not just the release date.</p>
<p>The short November 27 calendar note now points here so the date, the Nike copy and the where to buy list live on one page.</p>
""",
"news/new-balance-990v7-kool-grey-november-6-2026/index.html": """
<h2>Why this 990 is not just another grey runner</h2>
<p>Gear Patrol and Complex both treated 6 November as the first new 990 since the 990v6 in 2022. Gear Patrol listed tumbled leather on the tongue and heel tab, a dual density FuelCell midsole with Encap and CR in the heel, and a TPU shank. New Balance told Gear Patrol the FuelCell foam is softer than the v6. Those are product notes from named reporting, not a wear test by this desk.</p>
<p>Made in USA, in New Balance's wording as reported by Gear Patrol, means at least 70 percent of the shoe's value is domestic. That is a sourcing claim, not a fit claim. Width still matters. Many 990s are sold in more than one width. Read <a href="/news/new-balance-shoe-widths-explained/">New Balance widths</a> before you order a D because that is what you wear in Nike.</p>
<p>A shorter Kool Grey note now points here. One page should carry the date, the $200 price, U990GR7, the construction notes and the raffle warning about prices that did not match $200.</p>
""",
}

HUB_INTROS = {
"brands/index.html": """<p>Nike, Jordan, adidas and New Balance do not launch the same way. Nike and Jordan put many limited pairs on SNKRS as a Draw or a Line. adidas uses CONFIRMED for raffles, queues and invites. New Balance mixes its own site with boutique drops, and it actually sells width as a choice on many models. This index is the door to those four hubs. Each hub lists the stories we have sourced, the guides that match that brand's checkout, and any upcoming dates still on our calendar.</p>
<p>If you only buy one label, start on that hub and ignore the rest. If you buy across brands, use the <a href="/releases/">release calendar</a> for dates and the <a href="/guides/">guides</a> for method. Style codes for pairs on the calendar sit in the <a href="/style-codes/">style code index</a>. We add a brand hub when we have enough sourced stories to make the page useful. We do not spin up empty brand pages for a single rumor.</p>
<p>A hub is an index, not a live stock check. If a hub card and a retailer page disagree, the retailer page wins. Dates move. Prices move. The stories keep their source links so you can see what we relied on.</p>""",
"raffles/index.html": """<p>A raffle is a chance to buy at retail, not a hold on a pair. Nike's SNKRS Draw is one version: a timed window, one entry, charged only if you win. Shop raffles are another: END., Foot Locker and adidas CONFIRMED each publish their own entry rules, and those rules do not match. This page lists a raffle only after we open the retailer's own terms. An empty list means we have not confirmed an open raffle, not that nobody is running one.</p>
<p>Read the method before you enter. A Draw does not reward the fastest click. A Line does. A shop raffle may close the night before the public release date. Our guides cover <a href="/news/how-sneaker-drops-and-raffles-work/">how drops and raffles work</a>, <a href="/news/how-nike-snkrs-draw-and-line-launches-work/">SNKRS Draw and Line</a>, <a href="/news/how-online-sneaker-raffles-work/">shop raffles</a> and <a href="/news/adidas-confirmed-app-raffle-queue-invite/">CONFIRMED</a>.</p>
<p>Never pay a fee to enter a retailer raffle. Never enter through a link in a social ad. Type the shop address yourself. If you lose, the next honest steps are a restock, another retailer, or a resale listing that goes through a platform check. Those paths are in the guides, not in a stranger's DM.</p>""",
"restocks/index.html": """<p>A restock is a pair coming back after the first run sold through. Nike might put it on Nike.com as Let Everyone Order. Foot Locker might get a separate online refill. A boutique might never announce it. This log only records restocks we can tie to a named report, with the place, the date and the source. Stock moves by the minute. Open the shop as soon as you see an entry.</p>
<p>Restocks are easy to miss because they often skip the SNKRS Upcoming feed. The October Mind refill, for example, was reported on the Nike App and Nike.com, not as a Draw. If you only watch SNKRS, you will miss that door. Read <a href="/news/what-is-a-sneaker-restock-and-how-to-catch-one/">what a restock is</a> and <a href="/news/how-restocks-work-at-nike-foot-locker-and-finish-line/">how restocks differ by retailer</a>.</p>
<p>We do not list a restock from a rumor screenshot. If the report is wrong, tell us through the <a href="/contact/">contact form</a> and include the shop link. Upcoming first releases stay on the <a href="/releases/">calendar</a>. This page is for pairs that already had a first run.</p>""",
"releases/index.html": """<p>This calendar is a sourced date list, not a shop. Each row has a date, a brand, a style code and a retail price from the source named on that pair's story. Filter by brand, date and price when a week is crowded. A row is a pointer. The retailer page is where you see the launch method, the size run and whether your country is included.</p>
<p>Dates move. A pair listed for Friday can slide a week, and a regional exclusive can sit on a US calendar by mistake. If a row and a SNKRS page disagree, trust SNKRS. We correct the calendar when a source we already cited changes, and we note material fixes on the story.</p>
<p>Use the calendar with the guides. A date without a method is how people miss a raffle that closed the night before. Start with <a href="/news/how-sneaker-drops-and-raffles-work/">how drops and raffles work</a>, then the brand hub for the label you buy. Codes on this list are also in the <a href="/style-codes/">style code index</a>.</p>""",
"guides/index.html": """<p>These guides stay up after a drop sells out. They cover the jobs that repeat: how a Draw differs from a Line, how a shop raffle charges a winner, how Nike, adidas and New Balance size charts disagree, and what StockX, GOAT and eBay take when a pair sells. Each guide links the brand or platform page it relies on. Fees and Draw rules change. The updated date on a guide is the day we last checked those pages.</p>
<p>Start with the job you have today. Launch morning: <a href="/news/how-sneaker-drops-and-raffles-work/">drops and raffles</a>. A used or resale listing: <a href="/news/how-to-check-sneakers-before-you-buy/">checking a pair</a> and <a href="/news/sneaker-resale-fees-stockx-goat-ebay/">resale fees</a>. A size you are unsure about: <a href="/news/nike-adidas-new-balance-sizing-compared/">the three brand comparison</a>. Brand hubs sit under <a href="/brands/">brands</a> if you only buy one label.</p>""",
"news/index.html": """<p>This is the news list, newest first. Stories cover a dated release, a restock or a launch method we can source. Each story names its sources at the bottom. We do not run rumor roundups without a page we can link. If a date moves, the story is the place we correct it.</p>
<p>For dates, use the <a href="/releases/">calendar</a>. For method, use the <a href="/guides/">guides</a>. For one label, use the brand hubs. Older weekly briefs stay up as a record of what calendars said that week. They are not live stock checks.</p>""",
"style-codes/index.html": """<p>A style code is the identifier Nike, Jordan and other brands print on the box label and the size tag. This table lists every code on our sourced calendar, with the shoe name, brand, date and US retail price. Search a code if you have the box in hand. Search a name if you only remember the colorway nickname.</p>
<p>Codes are easy to mistype. Nike and Jordan usually use six characters, a dash and three digits. adidas and New Balance use their own article numbers. If a resale listing shows a code that is not on the brand page, stop. Our guides on <a href="/news/nike-style-code-lookup/">looking up a Nike code</a> and <a href="/news/how-to-check-a-nike-box-label-for-authenticity/">reading a box label</a> cover the checks. A code on this page is only as current as the calendar row it came from.</p>""",
"brands/nike/index.html": """<p>Nike launches many limited pairs on SNKRS. A Draw is a random pick after a timed window. A Line works like a queue. Exclusive Access is an invite, not a public drop. Nike.com and the Nike App also restock pairs that never appear as a SNKRS Draw. This hub collects our Nike dates, the guides that match those doors, and every Nike story we have sourced.</p>
<p>Start with the launch method on the product page. Then check sizing on Nike's own chart, not a forum rule. Kids' pairs use C and Y labels. The CM figure on a Nike box is not your foot length. Those notes live in <a href="/news/nike-sizing-by-model/">Nike sizing</a>, <a href="/news/nike-kids-shoe-sizes-c-and-y-explained/">kids' sizes</a> and <a href="/news/how-to-check-a-nike-box-label-for-authenticity/">box labels</a>.</p>
<p>Jordan stories sit on the <a href="/brands/jordan/">Jordan hub</a>, even though many Jordans also launch on SNKRS. Kobe, LeBron, Dunk and Air Max notes stay here. If a Nike row on the calendar and a SNKRS page disagree, the SNKRS page wins.</p>""",
"brands/jordan/index.html": """<p>Jordan Brand retros and new models usually launch on Nike SNKRS and at partner shops. A holiday AJ4 and a women's AJ11 can share a month and still use different methods. This hub collects our Jordan dates, the SNKRS and raffle guides that apply, and every Jordan story we have sourced.</p>
<p>Read the style code. A Space Jam nickname can cover an AJ11, a cleat and a colorway with a different SKU. The code is the join. Family sizing is its own trap: grade school and preschool pairs are not men's sizes. Use Nike's kids' chart for GS and PS, and the men's or women's chart for adult pairs.</p>
<p>Black Friday and holiday weekends change shop hours. A raffle can close before the public date. Check each stockist's page. Nike's SNKRS page is the source for a SNKRS launch. A boutique raffle is real only on that boutique's site.</p>""",
"brands/adidas/index.html": """<p>adidas sells many inline pairs on adidas.com and puts limited collaborations on CONFIRMED as a Draw, a Queue or an Invite. Boutiques add their own raffles. This hub collects our adidas dates, the CONFIRMED and sizing guides, and every adidas story we have sourced.</p>
<p>adidas US men's sizes are not Nike men's sizes. The adidas chart uses its own heel to toe lengths, and UK sizes sit half a size under US men's on that chart. Women's adidas sizing is a separate column. Use <a href="/news/adidas-shoe-size-chart-us-uk-eu/">the adidas chart</a> before a CONFIRMED entry, because a won raffle is a bad time to discover you guessed.</p>
<p>Collaborations can land at one shop before adidas.com. A price gap between two US shops is a fact about those shops, not a brand price, unless adidas.com shows the same number. Match the article number. Pharrell Jellyfish codes, for example, are not interchangeable.</p>""",
"brands/new-balance/index.html": """<p>New Balance sells many models in more than one width, and its collaborations often launch at boutiques as well as on newbalance.com. This hub collects our New Balance dates, the width guide, and every New Balance story we have sourced. An empty upcoming list means we have no sourced future date on the calendar, not that the brand is quiet.</p>
<p>Length and width are separate choices. A US 10 in D is not the same fit as a US 10 in 2E. Measure heel to toe, then pick the letter. Our <a href="/news/new-balance-shoe-widths-explained/">width guide</a> copies the published letters and the centimeter rows. Do not carry a Nike size across without checking New Balance's chart. US men's 9 is not the same centimeter length at every brand.</p>
<p>Made in USA pairs, including the 990 line, have their own price band and their own stockists. A boutique raffle for a 990 is common. Confirm it on the shop page. Grey colorways are easy to mix up. Match the style code, such as U990GR7 for the 990v7 Kool Grey launch pair.</p>""",
}

STATIC_EXPAND = {
"corrections/index.html": """<p>If a date, price, style code or launch method on RestockRally is wrong, tell us. Use the <a href="/contact/">contact form</a>. Include the page URL, the line that looks wrong, and a link to the brand or retailer page that shows the correct fact. A screenshot of a shop page helps. A rumor does not.</p>
<p>We fix factual errors on the article. If the error changed a date, a price or a code, we add a short note on the story so a reader who saw the old line can see the fix. Small typos that do not change a fact may be fixed without a note.</p>
<p>We cannot correct a retailer's page. If SNKRS and our story disagree, we check the SNKRS page and update our story if we were wrong. If the retailer later changes a date, that is a new fact, and we update when we see it.</p>
<p>Guides that quote fees or Draw rules get the same treatment. If StockX changes a seller rate, the worked example is wrong until we edit it. Send the official fee page if you spot a stale number.</p>
<p>See the <a href="/editorial-policy/">editorial policy</a> for how we source stories, and <a href="/about/">About</a> for how the desk works.</p>""",
"sources-ethics/index.html": """<p>Every fact should link to a named source in the sentence or in the source list. We prefer the brand's own product and launch pages, then credited calendars and reporting. We write in our own words, quote briefly with attribution, and report a company announcement as what the company says. We do not invent quotes, prices or dates.</p>
<p>Social posts can start a story. They do not finish one. If a post is marked as an ad, we say so. If a tracker shows a resale ask, we say it is an ask, not a sale.</p>
<p>Story pictures are illustrations made for this site. Each one carries a short caption and a <a href="/image-policy/">Source</a> link. They are not product photos. We do not use third party photographs.</p>
<p>The longer rules, including corrections and independence, are on the <a href="/editorial-policy/">editorial policy</a>. Tips and corrections go through the <a href="/contact/">contact form</a>.</p>""",
"image-policy/index.html": """<p>Pictures on RestockRally are illustrations made for this site. They are not photographs of the shoe, the drop or a real person. We do not use third party product photos, even when a brand press image would look sharper. A drawing of a generic runner is a mood picture. It is not evidence of a colorway.</p>
<p>Under each picture we print a short caption and a small Source link. That Source link opens this page. We do not stamp a loud label across the image. The caption describes what you are looking at. This page explains where the pictures come from.</p>
<p>If a picture is wrong for a story, we replace it. If you think a picture copies someone else's work, use the <a href="/copyright/">copyright page</a> and the contact form. Alt text describes the scene for readers who do not see the image. It does not claim the picture is the product.</p>
<p>News stories still need sources for dates, prices and codes. A picture never carries those facts. Read the story and the retailer page.</p>""",
"disclaimer/index.html": """<p>RestockRally publishes news and explainers about sneaker releases, restocks and raffles. It is general information. It is not a shop, and it is not personal buying, legal, tax or investment advice. Dates, prices, sizes and stock come from cited sources and can change. Confirm on the retailer page before you pay.</p>
<p>We are independent. We are not affiliated with Nike, Jordan Brand, adidas, New Balance or any shop we name. Product names belong to their owners and are used to identify the pairs people are trying to buy.</p>
<p>Resale fee examples are arithmetic on published rates. They are not a recommendation to sell. Authenticity notes explain what brands and platforms say they check. They are not a certificate for a pair in a photo.</p>
<p>Where to buy links go to third party sites we do not control. Their stock, shipping and returns are theirs. See the <a href="/terms/">terms</a> and the <a href="/editorial-policy/">editorial policy</a>.</p>""",
"affiliate-disclosure/index.html": """<p>RestockRally may earn a commission if a retailer link later becomes an affiliate link, at no extra cost to you. Right now the where to buy links on this site are plain links to official retailers. If a link becomes an affiliate link, this page and the link label will say so.</p>
<p>Commission does not decide what we cover or how we order a calendar. A pair does not get a story because a shop pays. A pair does not get buried because a shop does not. Coverage follows sources, not payouts.</p>
<p>We do not sell shoes. We do not take your card for a sneaker order. A click that leaves this site is a visit to the retailer, under that retailer's terms. Read the price and the style code on that page before you buy.</p>
<p>Advertising, if it is added later, will be labelled. Ads would not pick headlines. See the <a href="/editorial-policy/">editorial policy</a> and the <a href="/privacy/">privacy policy</a>.</p>""",
"copyright/index.html": """<p>We write original text. Story pictures are illustrations made for this site. Each picture has a caption and a <a href="/image-policy/">Source</a> link. They are not product photographs, and we do not use third party photos.</p>
<p>Brand names and product names belong to their owners. We use them to identify shoes. That use is not a claim of partnership.</p>
<p>If you believe material on RestockRally infringes your copyright, send a notice through the <a href="/contact/">contact form</a> with your contact details, the work you say is infringed, the URL of the material, a statement that you believe in good faith the use is not authorized, a statement that the notice is accurate and that you are the owner or authorized to act, and your signature.</p>
<p>We remove material promptly on a valid notice and may restore it on a valid counter notice. Questions about a factual error, rather than copyright, belong on the <a href="/corrections/">corrections page</a>.</p>""",
"terms/index.html": """<p>By using RestockRally you agree to these terms. Content is general news and information. Release dates, prices and stock change. The retailer page controls. We are not a retailer and we do not sell, hold or ship products.</p>
<h2>Information only</h2>
<p>Stories and guides explain what brands and shops have published. They are not a promise that a pair will be in stock in your size. A raffle entry on another site is governed by that site's rules, not by these terms.</p>
<h2>Third party links</h2>
<p>We link to retailers, brands and reporters we do not control. We are not responsible for their content, offers, shipping or returns.</p>
<h2>Limitation of liability</h2>
<p>To the fullest extent permitted by law, the site is provided as is, without warranties. We are not liable for loss arising from its use, including a missed release or a purchase decision.</p>
<h2>Intellectual property</h2>
<p>Brand names and product names belong to their owners and are used only to identify products. See the <a href="/copyright/">copyright page</a>.</p>
<h2>Changes</h2>
<p>We may update these terms. The date below shows the latest version. Last updated 21 December 2026.</p>""",
}


def page_html(title, desc, path, body, image=None, article=False):
    t = f"{title} | {N}" if path != "/" else f"{N}"
    card = "summary_large_image" if image else "summary"
    ogimg = f'<meta property="og:image" content="{U}{image}">' if image else ""
    ogtype = "article" if article else "website"
    head = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="msvalidate.01" content="942EB99DB458637348E2ADBDEBDAA7AE"><meta name="google-site-verification" content="yr_LGWTZQkMtmgVMZ06vvjH0z6koBE1xThzfKLo-d1U">
<title>{e(t)}</title><meta name="description" content="{e(desc[:155])}"><link rel="canonical" href="{U}{path}">
<meta name="robots" content="index,follow,max-image-preview:large"><meta property="og:site_name" content="{N}"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc[:155])}"><meta property="og:url" content="{U}{path}"><meta property="og:type" content="{ogtype}">{ogimg}<meta name="twitter:card" content="{card}">
<link rel="icon" href="/assets/logo.svg" type="image/svg+xml"><link rel="stylesheet" href="/assets/site.css"><link rel="alternate" type="application/rss+xml" href="/feed.xml" title="{N}">
<script>window.__rrGaId="G-LE2DZJFW6R";window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}gtag('consent','default',{{ad_storage:'denied',ad_user_data:'denied',ad_personalization:'denied',analytics_storage:'denied',functionality_storage:'denied',personalization_storage:'denied',security_storage:'granted',wait_for_update:500}});</script><script defer src="/consent.js"></script>
"""
    crumbs = [{"@type":"ListItem","position":1,"name":"Home","item":U+"/"}]
    parts = [p for p in path.strip("/").split("/") if p]
    acc = ""
    for i,p in enumerate(parts):
        acc += "/"+p
        crumbs.append({"@type":"ListItem","position":i+2,"name": title if i==len(parts)-1 else p.replace("-"," ").title(),"item":U+acc+"/"})
    ld = [{"@type":"NewsMediaOrganization","@id":U+"/#org","name":N,"url":U+"/","logo":{"@type":"ImageObject","url":U+"/assets/logo.svg"},"parentOrganization":{"@type":"Organization","name":"Joshua Israel Ventures LLC"}}]
    if article:
        ld.append({"@type":"NewsArticle","headline":title,"description":desc,"datePublished":TODAY+"T12:00:00Z","dateModified":TODAY+"T12:00:00Z","mainEntityOfPage":U+path,"author":{"@type":"Organization","name":N+" desk","url":U+"/about/"},"publisher":{"@id":U+"/#org"}})
        if image: ld[-1]["image"]=U+image
    ld.append({"@type":"BreadcrumbList","itemListElement":crumbs})
    head += f'<script type="application/ld+json">{json.dumps({"@context":"https://schema.org","@graph":ld})}</script></head>'
    header = CHROME_SRC.split("<body>",1)[1].split("<main",1)[0]
    footer = BODY_TAIL
    if 'href="/editorial-policy/"' not in footer:
        footer = footer.replace('<li><a href="/sources-ethics/">Sources &amp; Ethics</a></li>',
                                '<li><a href="/sources-ethics/">Sources &amp; Ethics</a></li><li><a href="/editorial-policy/">Editorial policy</a></li>')
    return head + "<body>" + header + f'<main id="main" tabindex="-1"><div class="wrap">{body}</div></main>\n' + footer


def write_page(path, title, desc, body, image=None, article=False):
    d = os.path.join(DOCS, path.strip("/"))
    os.makedirs(d, exist_ok=True)
    open(os.path.join(d, "index.html"), "w", encoding="utf-8").write(page_html(title, desc, path, body, image, article))


def redirect_html(src, dest, source_url):
    title = "This page has moved"
    body = f'<article class="page-body"><h1>This page has moved</h1><p>The old release card was folded into a fuller page. Continue to <a href="{e(dest)}">{e(dest)}</a>.</p><p class="small">Source for the pair: <a href="{e(source_url)}">{e(source_url)}</a>.</p></article>'
    html_out = page_html(title, "This page has moved to a fuller RestockRally story.", src, body)
    html_out = html_out.replace(f'<link rel="canonical" href="{U}{src}">', f'<link rel="canonical" href="{U}{dest}">')
    html_out = html_out.replace('<meta name="robots" content="index,follow,max-image-preview:large">',
                                f'<meta name="robots" content="index,follow,max-image-preview:large"><meta http-equiv="refresh" content="0;url={e(dest)}">')
    return html_out


def insert_before_sources(path, extra):
    raw = open(path, encoding="utf-8").read()
    if extra.strip()[:40] in raw:
        return
    if '<section class="sources"' in raw:
        raw = raw.replace('<section class="sources"', extra + '<section class="sources"', 1)
    elif "</article>" in raw:
        raw = raw.replace("</article>", extra + "</article>", 1)
    else:
        raw = raw.replace("</div></main>", extra + "</div></main>", 1)
    raw = raw.replace("Last updated <time", "Last updated <time", 1)
    open(path, "w", encoding="utf-8").write(raw)


def replace_main_article(path, inner):
    raw = open(path, encoding="utf-8").read()
    raw = re.sub(r'(<main id="main" tabindex="-1"><div class="wrap">).*?(</div></main>)',
                 r'\1' + inner + r'\2', raw, count=1, flags=re.S)
    open(path, "w", encoding="utf-8").write(raw)


def add_footer_link():
    for root, dirs, files in os.walk(DOCS):
        for f in files:
            if f != "index.html" and f != "404.html":
                continue
            p = os.path.join(root, f)
            raw = open(p, encoding="utf-8").read()
            if 'href="/editorial-policy/"' in raw:
                continue
            raw = raw.replace('<li><a href="/sources-ethics/">Sources &amp; Ethics</a></li>',
                              '<li><a href="/sources-ethics/">Sources &amp; Ethics</a></li><li><a href="/editorial-policy/">Editorial policy</a></li>')
            open(p, "w", encoding="utf-8").write(raw)


def rewrite_shoe_links():
    for root, dirs, files in os.walk(DOCS):
        for f in files:
            if not f.endswith(".html"):
                continue
            p = os.path.join(root, f)
            raw = open(p, encoding="utf-8").read()
            new = raw
            for slug, dest in SHOE_DEST.items():
                new = new.replace(f'href="/shoes/{slug}/"', f'href="{dest}"')
            for slug, dest in MERGED_NEWS.items():
                new = new.replace(f'href="/news/{slug}/"', f'href="{dest}"')
            if new != raw:
                open(p, "w", encoding="utf-8").write(new)


def update_sitemap(extra_paths):
    sm_path = os.path.join(DOCS, "sitemap.xml")
    raw = open(sm_path, encoding="utf-8").read()
    # drop merged and shoe urls
    def keep(m):
        loc = m.group(1)
        for slug in MERGED_NEWS:
            if loc.endswith(f"/news/{slug}/"):
                return ""
        if "/shoes/" in loc:
            return ""
        return m.group(0)
    raw = re.sub(r"<url><loc>(.*?)</loc><lastmod>.*?</lastmod></url>", keep, raw)
    for path in extra_paths:
        loc = U + path
        if loc not in raw:
            raw = raw.replace("</urlset>", f"<url><loc>{loc}</loc><lastmod>{TODAY}</lastmod></url></urlset>")
        else:
            raw = re.sub(rf"(<loc>{re.escape(loc)}</loc><lastmod>)(.*?)(</lastmod>)", rf"\g<1>{TODAY}\3", raw)
    # bump lastmod on edited hubs and trust pages
    for path in ["/","/about/","/contact/","/privacy/","/guides/","/news/","/releases/","/restocks/","/raffles/","/brands/","/brands/nike/","/brands/jordan/","/brands/adidas/","/brands/new-balance/","/style-codes/","/corrections/","/sources-ethics/","/image-policy/","/disclaimer/","/copyright/","/terms/","/affiliate-disclosure/","/editorial-policy/"]:
        loc = U + path
        if loc in raw:
            raw = re.sub(rf"(<loc>{re.escape(loc)}</loc><lastmod>)(.*?)(</lastmod>)", rf"\g<1>{TODAY}\3", raw)
    for rel in EXPAND:
        loc = U + "/" + rel.replace("index.html","").replace("\\","/")
        if not loc.endswith("/"):
            loc += "/"
        # rel is news/slug/index.html
        slugpath = "/" + rel[: -len("index.html")]
        loc = U + slugpath
        if loc in raw:
            raw = re.sub(rf"(<loc>{re.escape(loc)}</loc><lastmod>)(.*?)(</lastmod>)", rf"\g<1>{TODAY}\3", raw)
    open(sm_path, "w", encoding="utf-8").write(raw)


def write_redirects_file():
    lines = []
    for slug, dest in MERGED_NEWS.items():
        lines.append(f"/news/{slug}/ {dest} 301")
        lines.append(f"/news/{slug} {dest} 301")
    for slug, dest in SHOE_DEST.items():
        lines.append(f"/shoes/{slug}/ {dest} 301")
        lines.append(f"/shoes/{slug} {dest} 301")
    open(os.path.join(DOCS, "_redirects"), "w", encoding="utf-8").write("\n".join(lines) + "\n")


def main():
    # new guides
    for a in GUIDES_DEC:
        srcs = "".join(f'<li><a href="{e(u)}">{e(t)}</a> <span class="source-meta">{e(p)}, {e(d)}</span></li>' for t,u,p,d in a["sources"])
        fig = f'<figure class="story-figure"><img src="{e(a["image"])}" alt="{e(a["image_alt"])}" width="1280" height="720"><figcaption>{e(a["title"])}. <a class="src" href="/image-policy/">Source</a></figcaption></figure>'
        related = '<aside class="background-reads" aria-label="Related guides"><h2>Related reading</h2><ul><li><a href="/guides/">All sneaker guides</a></li><li><a href="/news/how-online-sneaker-raffles-work/">How online sneaker raffles work</a></li><li><a href="/news/how-nike-snkrs-draw-and-line-launches-work/">How SNKRS Draw and Line launches work</a></li><li><a href="/news/nike-sizing-by-model/">Nike sizing by model</a></li><li><a href="/releases/">Release calendar</a></li></ul></aside>'
        body = f'''<article class="story-page"><header class="article-head"><p class="story-kicker"><span class="chip">Guides</span> <time datetime="{TODAY}">{TODAY}</time></p><h1>{e(a["title"])}</h1><p class="byline">By the {N} desk</p><p class="dek">{e(a["description"])}</p><p class="last-updated">Last updated <time datetime="{TODAY}">{TODAY}</time></p></header>
{fig}<div class="prose">{a["body"]}</div><section class="sources" aria-labelledby="sh"><h2 id="sh">Sources</h2><ol>{srcs}</ol></section>{related}</article>'''
        write_page(f"/news/{a['slug']}/", a["title"], a["description"], body, a["image"], article=True)

    # trust pages
    write_page("/about/", "About "+N, "Who RestockRally is for, how stories are researched, and how pages are updated.",
               f'<article class="page-body"><h1>About {N}</h1>{ABOUT}</article>')
    write_page("/editorial-policy/", "Editorial policy", "How RestockRally sources, corrects and labels sneaker news.",
               f'<article class="page-body"><h1>Editorial policy</h1>{EDITORIAL}</article>')

    # contact: keep the form byte-identical
    contact = open(os.path.join(DOCS, "contact", "index.html"), encoding="utf-8").read()
    form = re.search(r'(<form class="contact-form".*?</form>\s*<p class="small">.*?</p><script src="/assets/contact.js" defer></script>)', contact, re.S).group(1)
    write_page("/contact/", "Contact Us", "Contact the RestockRally desk with tips, corrections or questions.",
               f'<article class="page-body"><h1>Contact Us</h1>{CONTACT_INTRO}{form}</article>')

    privacy = open(os.path.join(DOCS, "privacy", "index.html"), encoding="utf-8").read()
    # keep existing privacy legal text, add intro and close
    m = re.search(r'<article class="page-body">(.*?)</article>', privacy, re.S)
    inner = m.group(1)
    if "What we do not collect" not in inner:
        inner = inner.replace("<h1>Privacy Policy</h1>", "<h1>Privacy Policy</h1>" + PRIVACY_EXTRA, 1)
        inner = inner.replace('<p class="legal-line">', PRIVACY_CLOSE + '<p class="legal-line">', 1)
        inner = inner.replace("Last updated November 5, 2026.", "Last updated 21 December 2026.")
    write_page("/privacy/", "Privacy Policy", "How RestockRally handles your data, including Google Analytics 4 and advertising cookies.",
               f'<article class="page-body">{inner}</article>', article=False)
    # restore legal line if write_page stripped it - inner already has it

    for rel, extra in EXPAND.items():
        insert_before_sources(os.path.join(DOCS, rel), extra)

    for rel, extra in STATIC_EXPAND.items():
        p = os.path.join(DOCS, rel)
        raw = open(p, encoding="utf-8").read()
        if extra.strip()[:30] not in raw:
            raw = raw.replace("</article>", extra + "</article>", 1)
            open(p, "w", encoding="utf-8").write(raw)

    for rel, intro in HUB_INTROS.items():
        p = os.path.join(DOCS, rel)
        raw = open(p, encoding="utf-8").read()
        if intro.strip()[:40] in raw:
            continue
        # replace first dek or insert after h1
        if '<p class="dek">' in raw or "<p class='dek'>" in raw:
            raw = re.sub(r"<p class=['\"]dek['\"]>.*?</p>", intro, raw, count=1, flags=re.S)
        else:
            raw = re.sub(r"(<h1>.*?</h1>)", r"\1" + intro, raw, count=1, flags=re.S)
        open(p, "w", encoding="utf-8").write(raw)

    # add new guides to guides hub
    gpath = os.path.join(DOCS, "guides", "index.html")
    graw = open(gpath, encoding="utf-8").read()
    cards = ""
    for a in GUIDES_DEC:
        cards += f'<li class="story-card"><h3><a href="/news/{a["slug"]}/">{e(a["title"])}</a></h3><p>{e(a["description"])}</p></li>'
    if GUIDES_DEC[0]["slug"] not in graw:
        graw = graw.replace("<h2 class='section-title'>Raffles, draws and drops</h2><ul class='story-grid'>",
                            "<h2 class='section-title'>Raffles, draws and drops</h2><ul class='story-grid'>" + cards, 1)
        # also add authenticity and fees into later groups if present
        open(gpath, "w", encoding="utf-8").write(graw)

    # redirects: GitHub Pages needs HTML; _redirects is for hosts that read it
    redirects = {}
    for slug, dest in MERGED_NEWS.items():
        redirects[f"news/{slug}/index.html"] = (f"/news/{slug}/", dest)
    for slug, dest in SHOE_DEST.items():
        redirects[f"shoes/{slug}/index.html"] = (f"/shoes/{slug}/", dest)
    for rel, (src, dest) in redirects.items():
        p = os.path.join(DOCS, rel)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        open(p, "w", encoding="utf-8").write(redirect_html(src, dest, "https://www.nike.com/launch"))

    rewrite_shoe_links()
    add_footer_link()
    write_redirects_file()
    extra = ["/editorial-policy/"] + [f"/news/{a['slug']}/" for a in GUIDES_DEC]
    update_sitemap(extra)
    print("applied", len(GUIDES_DEC), "guides", len(EXPAND), "expansions", len(redirects), "redirects")

if __name__ == "__main__":
    main()
