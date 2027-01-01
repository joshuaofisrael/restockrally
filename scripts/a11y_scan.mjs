#!/usr/bin/env node
import { chromium } from "playwright";
import { createServer } from "http";
import { readFileSync, existsSync, statSync, writeFileSync, mkdirSync } from "fs";
import { join, extname } from "path";
import { fileURLToPath } from "url";
import { createRequire } from "module";

const require = createRequire(import.meta.url);
const axeSource = readFileSync(require.resolve("axe-core/axe.min.js"), "utf8");
const ROOT = join(fileURLToPath(import.meta.url), "..", "..");
const DOCS = join(ROOT, "docs");
const MIME = { ".html": "text/html; charset=utf-8", ".js": "text/javascript", ".css": "text/css", ".svg": "image/svg+xml", ".jpg": "image/jpeg", ".png": "image/png", ".xml": "application/xml", ".txt": "text/plain" };

function startLocal() {
  const server = createServer((req, res) => {
    let p = decodeURIComponent((req.url || "/").split("?")[0]);
    if (p.endsWith("/")) p += "index.html";
    const fp = join(DOCS, p);
    if (!fp.startsWith(DOCS) || !existsSync(fp) || !statSync(fp).isFile()) { res.writeHead(404); res.end("missing"); return; }
    res.writeHead(200, { "Content-Type": MIME[extname(fp)] || "application/octet-stream" });
    res.end(readFileSync(fp));
  });
  return new Promise((resolve) => server.listen(0, "127.0.0.1", () => resolve(server)));
}

const pages = ["/", "/releases/", "/news/air-jordan-3-not-nice-list-if4396-001-november-21/", "/privacy/", "/affiliate-disclosure/"];
const server = await startLocal();
const base = `http://127.0.0.1:${server.address().port}`;
const browser = await chromium.launch({ headless: true });
const out = [];
try {
  for (const path of pages) {
    const page = await browser.newPage();
    await page.goto(base + path, { waitUntil: "domcontentloaded", timeout: 60000 });
    await page.addScriptTag({ content: axeSource });
    const results = await page.evaluate(async () => await axe.run(document, { runOnly: ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa"] }));
    out.push({
      path,
      violations: results.violations.map((v) => ({
        id: v.id,
        impact: v.impact,
        help: v.help,
        nodes: v.nodes.length,
        sample: v.nodes.slice(0, 3).map((n) => n.target),
      })),
      passes: results.passes.length,
      incomplete: results.incomplete.length,
    });
    await page.close();
  }
} finally {
  await browser.close();
  server.close();
}
mkdirSync(join(ROOT, "tests"), { recursive: true });
writeFileSync(join(ROOT, "tests", "a11y-results.json"), JSON.stringify(out, null, 2));
console.log(JSON.stringify(out, null, 2));
const serious = out.flatMap((p) => p.violations.filter((v) => ["critical", "serious"].includes(v.impact)).map((v) => ({ path: p.path, ...v })));
if (serious.length) {
  console.error("Serious/critical a11y violations:", serious.length);
  process.exit(1);
}
console.error("a11y: no critical/serious violations on scanned pages");
