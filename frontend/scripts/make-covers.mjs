#!/usr/bin/env node
// Write small WebP copies of every story cover to public/images/covers, so the
// story arc never waits for a multi-megabyte painting to be resized on request.
// Run after publishing stories, then redeploy. Only missing covers are made;
// add --force after repainting a cover. Names must match coverFile in lib/stories.ts.
//
//   node scripts/make-covers.mjs --api https://<backend host> [--force]
import { existsSync } from "node:fs";
import { mkdir, readFile } from "node:fs/promises";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import sharp from "sharp";

const WIDTHS = [640, 960];
const PUBLIC = join(dirname(fileURLToPath(import.meta.url)), "../public");
const COVER = /\/images\/(?:stories\/)?([\w-]+)\/([\w-]+)\/(?:pages\/|page-)(\d+)\.jpg(?:\?|$)/;

const args = process.argv.slice(2);
const api = args[args.indexOf("--api") + 1];
const force = args.includes("--force");
if (!args.includes("--api") || !/^https?:\/\//.test(api ?? "")) {
  console.error("Usage: node scripts/make-covers.mjs --api https://<backend host> [--force]");
  process.exit(1);
}

const root = `${api.replace(/\/$/, "")}/api/v1`;

async function get(url) {
  const res = await fetch(url, { signal: AbortSignal.timeout(90_000) });
  if (!res.ok) throw new Error(`${res.status} ${url}`);
  return res;
}
// Signed links in older stories expire; the backend can still reach the same painting.
const fetchArt = ({ src, proxy }) => get(src).catch(() => get(`${root}${proxy}`));
const json = async (path) => (await get(`${root}${path}`)).json();

const jobs = [];
let unpainted = 0;
for (const empire of (await json("/empires?limit=200")).items) {
  for (const story of (await json(`/empires/${empire.id}?summary=true`)).stories) {
    const src = story.coverImageUrl;
    if (!src) {
      unpainted++;
      continue;
    }
    const match = src.match(COVER);
    if (!match) {
      console.warn(`skipped, unknown address: ${src.split("?")[0]}`);
      continue;
    }
    const base = join(PUBLIC, "images/covers", match[1], `${match[2]}-${match[3]}`);
    const widths = WIDTHS.filter((w) => force || !existsSync(`${base}-${w}.webp`));
    if (widths.length) jobs.push({ src, base, widths, proxy: `/images/${match[1]}/${match[2]}/pages/${match[3]}.jpg` });
  }
}

const total = jobs.length;
let failed = 0;
async function work() {
  for (let job = jobs.shift(); job; job = jobs.shift()) {
    try {
      const art = job.src.startsWith("/")
        ? await readFile(join(PUBLIC, job.src))
        : Buffer.from(await (await fetchArt(job)).arrayBuffer());
      await mkdir(dirname(job.base), { recursive: true });
      for (const width of job.widths) {
        await sharp(art).rotate().resize({ width, withoutEnlargement: true }).webp({ quality: width === 640 ? 72 : 64, effort: 6 }).toFile(`${job.base}-${width}.webp`);
      }
    } catch (error) {
      failed++;
      console.error(`failed: ${job.src.split("?")[0]}: ${error.message.split("?")[0]}`);
    }
  }
}
await Promise.all(Array.from({ length: 4 }, work));
console.log(`${total - failed} covers written, ${failed} failed, ${unpainted} stories have no art yet`);
process.exit(failed ? 1 : 0);
