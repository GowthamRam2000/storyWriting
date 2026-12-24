#!/usr/bin/env node
// Screenshot a route at several widths with an isolated headless Chromium and
// report layout problems (horizontal overflow, console errors, failed requests).
// Safe to run from parallel agents: each run launches its own browser.
//
//   node scripts/ui-shot.mjs --url /empires/ --widths 360,1280,740x360 --out /tmp/shots [--full] [--wait "main a"]
import { chromium } from "playwright";
import { mkdirSync } from "node:fs";
import { join } from "node:path";

const args = Object.fromEntries(
  process.argv.slice(2).reduce((acc, cur, i, all) => {
    if (cur.startsWith("--")) acc.push([cur.slice(2), all[i + 1]?.startsWith("--") || all[i + 1] === undefined ? "true" : all[i + 1]]);
    return acc;
  }, []),
);

const base = args.base || "http://localhost:3000";
const url = new URL(args.url || "/", base).toString();
// Entries are a width ("1280") or width×height ("740x360" for a landscape phone).
const sizes = (args.widths || "360,390,768,1280,1600,1920,2560,740x360").split(",").map((s) => {
  const [w, h] = s.toLowerCase().split("x").map(Number);
  return { width: w, height: h || (w < 768 ? 812 : 900) };
});
const out = args.out || "/tmp/ui-shots";
const full = args.full === "true";
const waitFor = args.wait && args.wait !== "true" ? args.wait : null;
const slug = (args.name || new URL(url).pathname.replace(/[^a-z0-9]+/gi, "-").replace(/^-|-$/g, "") || "home");

mkdirSync(out, { recursive: true });
const browser = await chromium.launch();
const report = [];

for (const { width, height } of sizes) {
  const context = await browser.newContext({
    viewport: { width, height },
    deviceScaleFactor: 1,
    reducedMotion: args.motion === "full" ? "no-preference" : "reduce",
  });
  const page = await context.newPage();
  const consoleErrors = [];
  const failed = [];
  page.on("console", (m) => m.type() === "error" && consoleErrors.push(m.text().slice(0, 200)));
  page.on("requestfailed", (r) => failed.push(`${r.failure()?.errorText} ${r.url().slice(0, 120)}`));

  await page.goto(url, { waitUntil: "domcontentloaded", timeout: 60000 });
  if (waitFor) await page.waitForSelector(waitFor, { timeout: 45000 }).catch(() => consoleErrors.push(`wait timeout: ${waitFor}`));
  await page.waitForLoadState("networkidle", { timeout: 20000 }).catch(() => {});
  await page.waitForTimeout(700);

  const overflow = await page.evaluate(() => {
    const vw = document.documentElement.clientWidth;
    const offenders = [...document.querySelectorAll("body *")]
      .filter((el) => {
        const r = el.getBoundingClientRect();
        return r.right > vw + 1 && getComputedStyle(el).position !== "fixed";
      })
      .slice(0, 5)
      .map((el) => `${el.tagName.toLowerCase()}.${String(el.className).slice(0, 60)}`);
    return { scrollWidth: document.documentElement.scrollWidth, vw, offenders };
  });

  const file = join(out, `${slug}-${width}x${height}.jpg`);
  await page.screenshot({ path: file, fullPage: full, type: "jpeg", quality: 80 });
  report.push({
    size: `${width}x${height}`,
    file,
    horizontalOverflow: overflow.scrollWidth > overflow.vw,
    overflowOffenders: overflow.scrollWidth > overflow.vw ? overflow.offenders : [],
    consoleErrors: consoleErrors.slice(0, 8),
    failedRequests: failed.slice(0, 8),
  });
  await context.close();
}

await browser.close();
console.log(JSON.stringify(report, null, 2));
