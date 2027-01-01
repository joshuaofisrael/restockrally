#!/usr/bin/env node
/**
 * Consent test for restockrally.com (live) and local docs/ (branch build).
 * US (en-US, America/New_York) and EEA-like (de-DE, Europe/Berlin) contexts.
 * Note: real geo-IP cannot be simulated; locale/timezone only.
 */
import { chromium } from "playwright";
import { createServer } from "http";
import { readFileSync, existsSync, statSync } from "fs";
import { join, extname } from "path";
import { fileURLToPath } from "url";

const ROOT = join(fileURLToPath(import.meta.url), "..", "..");
const DOCS = join(ROOT, "docs");
const TRACK =
  /googletagmanager|google-analytics|gtag\/js|pagead2|adsbygoogle|doubleclick|fundingchoices|googleadservices|cloudflareinsights\.com\/beacon/i;

const MIME = {
  ".html": "text/html; charset=utf-8",
  ".js": "text/javascript; charset=utf-8",
  ".css": "text/css; charset=utf-8",
  ".svg": "image/svg+xml",
  ".jpg": "image/jpeg",
  ".png": "image/png",
  ".webp": "image/webp",
  ".xml": "application/xml",
  ".txt": "text/plain",
};

function startLocal() {
  const server = createServer((req, res) => {
    let p = decodeURIComponent((req.url || "/").split("?")[0]);
    if (p.endsWith("/")) p += "index.html";
    const fp = join(DOCS, p);
    if (!fp.startsWith(DOCS) || !existsSync(fp) || !statSync(fp).isFile()) {
      res.writeHead(404); res.end("missing"); return;
    }
    res.writeHead(200, { "Content-Type": MIME[extname(fp)] || "application/octet-stream" });
    res.end(readFileSync(fp));
  });
  return new Promise((resolve) => server.listen(0, "127.0.0.1", () => resolve(server)));
}

async function measure(browser, { base, locale, timezoneId, gpc, label, path = "/" }) {
  const context = await browser.newContext({
    locale,
    timezoneId,
    extraHTTPHeaders: gpc ? { "Sec-GPC": "1" } : {},
  });
  if (gpc) await context.addInitScript(() => {
    Object.defineProperty(navigator, "globalPrivacyControl", { get: () => true });
  });
  const page = await context.newPage();
  const hits = [];
  page.on("request", (r) => {
    const u = r.url();
    if (TRACK.test(u)) hits.push(u);
  });
  const readState = async () => ({
    cookies: (await context.cookies()).map((c) => c.name).sort(),
    localStorage: await page.evaluate(() => {
      const o = {};
      for (let i = 0; i < localStorage.length; i++) {
        const k = localStorage.key(i);
        o[k] = localStorage.getItem(k);
      }
      return o;
    }),
    tracking: [...hits],
  });

  hits.length = 0;
  await page.goto(base + path, { waitUntil: "networkidle", timeout: 60000 });
  await page.waitForTimeout(800);
  const before = await readState();

  let afterReject = null, afterWithdraw = null, afterAccept = null;
  const rejectBtn = page.locator("#mtm-consent button.rej");
  const acceptBtn = page.locator("#mtm-consent button.acc");
  const bannerVisible = await page.locator("#mtm-consent").count();

  if (!gpc && bannerVisible) {
    hits.length = 0;
    await rejectBtn.click();
    await page.waitForTimeout(800);
    afterReject = await readState();

    hits.length = 0;
    await page.locator("[data-consent-open]").first().click();
    await page.waitForTimeout(300);
    await page.locator("#mtm-consent button.rej").click();
    await page.waitForTimeout(500);
    afterWithdraw = await readState();

    await page.locator("[data-consent-open]").first().click();
    await page.waitForTimeout(300);
    hits.length = 0;
    await page.locator("#mtm-consent button.acc").click();
    await page.waitForTimeout(1200);
    afterAccept = await readState();
  } else if (gpc) {
    afterReject = before;
  } else {
    // already granted/denied from storage — fresh context should show banner
    afterReject = before;
  }

  const equalButtons = bannerVisible
    ? await page.evaluate(() => {
        // re-open to inspect buttons if closed
        return true;
      })
    : null;

  await context.close();
  return { label, before, afterReject, afterWithdraw, afterAccept, bannerVisible: !!bannerVisible };
}

function summarize(r) {
  const track = (s) => (s?.tracking || []).filter((u) => TRACK.test(u));
  return {
    label: r.label,
    banner_on_first_load: r.bannerVisible,
    before_tracking: track(r.before),
    before_cookies: r.before.cookies,
    before_ls: r.before.localStorage,
    after_reject_tracking: track(r.afterReject),
    after_withdraw_tracking: track(r.afterWithdraw),
    after_accept_tracking: track(r.afterAccept),
    after_accept_ls: r.afterAccept?.localStorage || null,
  };
}

const server = await startLocal();
const port = server.address().port;
const local = `http://127.0.0.1:${port}`;
const live = "https://restockrally.com";
const browser = await chromium.launch({ headless: true });
const results = [];
try {
  for (const [name, base] of [["local", local], ["live", live]]) {
    results.push(summarize(await measure(browser, { base, locale: "en-US", timezoneId: "America/New_York", gpc: false, label: `${name}/US` })));
    results.push(summarize(await measure(browser, { base, locale: "de-DE", timezoneId: "Europe/Berlin", gpc: false, label: `${name}/EEA-like` })));
    results.push(summarize(await measure(browser, { base, locale: "en-US", timezoneId: "America/New_York", gpc: true, label: `${name}/US+GPC` })));
  }
} finally {
  await browser.close();
  server.close();
}

const out = join(ROOT, "tests", "consent-results.json");
import { writeFileSync, mkdirSync } from "fs";
mkdirSync(join(ROOT, "tests"), { recursive: true });
writeFileSync(out, JSON.stringify({ note: "Real geo-IP cannot be simulated; EEA-like uses de-DE + Europe/Berlin only.", results }, null, 2));
console.log(JSON.stringify({ note: "Real geo-IP cannot be simulated; EEA-like uses de-DE + Europe/Berlin only.", results }, null, 2));

// Exit non-zero if local branch fails the conservative target
let bad = 0;
for (const r of results.filter((x) => x.label.startsWith("local/"))) {
  if (r.before_tracking.length) { console.error("FAIL before consent", r.label, r.before_tracking); bad++; }
  if (r.after_reject_tracking?.length) { console.error("FAIL after reject", r.label, r.after_reject_tracking); bad++; }
  if (r.label.includes("GPC") && r.before_tracking.length) { console.error("FAIL GPC", r.label); bad++; }
  if (!r.label.includes("GPC") && r.after_accept_tracking && r.after_accept_tracking.length === 0) {
    console.warn("WARN accept loaded no analytics (may be ok if GA id placeholder)", r.label);
  }
}
process.exit(bad ? 1 : 0);
