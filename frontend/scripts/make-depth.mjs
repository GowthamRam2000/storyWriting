#!/usr/bin/env node
// Work out what stands in front in every cover and empire painting, so a
// story's opening can move and light it in layers (components/reader/LivingPainting.tsx).
// Needs a Mac. Run after make-covers.mjs, then redeploy. Only missing files are
// made; add --force after repainting. A picture without one simply stays flat.
// With --api the pictures on every story page are done too (images/scenes, read
// by sceneFile in lib/stories.ts).
//
//   node scripts/make-depth.mjs [--api https://<backend host>] [--force]
//
// Each <picture>-front.webp is two greys side by side: the crisp outline of
// what is in front, then the same shape spread and softened, used as depth.
// Each empire painting also gets <picture>-cut.webp: that outline as real
// transparency, for the phone home's CSS mask, since Safari ignores grey ones.
import { execFileSync } from "node:child_process";
import { existsSync, mkdirSync, mkdtempSync, readFileSync, readdirSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import sharp from "sharp";

const WIDTH = 300;
const HERE = dirname(fileURLToPath(import.meta.url));
const IMAGES = join(HERE, "../public/images");
const force = process.argv.includes("--force");
const api = process.argv.includes("--api") ? process.argv[process.argv.indexOf("--api") + 1]?.replace(/\/$/, "") : null;
/** Depth is soft, so a page picture needs far fewer pixels than a cover seen full size. */
const SCENE_WIDTH = 200;
const PAGE = /\/images\/(?:stories\/)?([\w-]+)\/([\w-]+)\/(?:pages\/|page-)(\d+)\.jpg(?:\?|$)/;
const work = mkdtempSync(join(tmpdir(), "depth-"));
process.on("exit", () => rmSync(work, { recursive: true, force: true }));

async function get(url) {
  for (let tries = 0; ; tries++) {
    const res = await fetch(url, { signal: AbortSignal.timeout(90_000) }).catch(() => null);
    if (res?.ok) return res;
    // The live service lists only a few whole empires an hour. Asking again sooner uses up the readers' share.
    if (tries === 3 || (res && res.status < 500)) throw new Error(`${res?.status ?? "no answer"} for ${new URL(url).pathname}`);
    await new Promise((r) => setTimeout(r, 5000));
  }
}

async function scenes() {
  if (!api) return [];
  const wanted = [];
  for (const { id } of (await (await get(`${api}/api/v1/empires?limit=200`)).json()).items) {
    const listed = await get(`${api}/api/v1/empires/${id}`).catch((e) => console.warn(`run again in an hour: ${e.message}`));
    if (!listed) continue;
    const { stories } = await listed.json();
    for (const { imageUrl } of stories.flatMap((s) => s.pages ?? [])) {
      const [, empire, story, page] = imageUrl?.match(PAGE) ?? [];
      const to = page && join(IMAGES, "scenes", empire, `${story}-${page}.webp`);
      if (to && (force || !existsSync(to))) wanted.push({ url: imageUrl, to, from: join(work, `${story}-${page}.jpg`), width: SCENE_WIDTH });
    }
  }
  const queue = [...wanted];
  const got = [];
  await Promise.all(
    Array.from({ length: 4 }, async () => {
      for (let job = queue.shift(); job; job = queue.shift()) {
        try {
          // A picture that ships with the site has a path, not an address.
          const own = job.url.startsWith("/") ? join(IMAGES, "..", job.url) : null;
          const picture = own ? readFileSync(own) : Buffer.from(await (await get(job.url)).arrayBuffer());
          await sharp(picture).resize({ width: 720 }).jpeg({ quality: 88 }).toFile(job.from);
          mkdirSync(dirname(job.to), { recursive: true });
          got.push(job);
          // Leaves the readers most of what the service allows each minute.
          if (!own) await new Promise((r) => setTimeout(r, 400));
        } catch (e) {
          console.warn(`left flat: ${e.message}`);
        }
      }
    }),
  );
  return got;
}

const EMPIRES = join(IMAGES, "empires");

async function makeCuts() {
  for (const f of readdirSync(EMPIRES).filter((f) => f.endsWith("-front.webp"))) {
    const to = join(EMPIRES, f.replace(/-front\.webp$/, "-cut.webp"));
    if (existsSync(to) && !force) continue;
    const { width, height } = await sharp(join(EMPIRES, f)).metadata();
    const size = { width: width / 2, height };
    const outline = await sharp(join(EMPIRES, f)).extract({ left: 0, top: 0, ...size }).greyscale().raw().toBuffer();
    await sharp({ create: { ...size, channels: 3, background: "#000" } })
      .joinChannel(outline, { raw: { ...size, channels: 1 } })
      .webp({ quality: 70, alphaQuality: 80, effort: 6 })
      .toFile(to);
  }
}

const pictures = [
  ...readdirSync(join(IMAGES, "covers"), { recursive: true })
    .filter((f) => f.endsWith("-960.webp"))
    .map((f) => ({ from: join(IMAGES, "covers", f), to: join(IMAGES, "covers", f.replace(/-960\.webp$/, "-front.webp")) })),
  ...readdirSync(join(IMAGES, "empires"))
    .filter((f) => f.endsWith(".jpg"))
    .map((f) => ({ from: join(IMAGES, "empires", f), to: join(IMAGES, "empires", f.replace(/\.jpg$/, "-front.webp")) })),
].filter((p) => force || !existsSync(p.to));
pictures.push(...(await scenes()));
if (!pictures.length) {
  await makeCuts();
  console.log("Every picture has its depth already.");
  process.exit(0);
}

let found = 0;
const jobs = pictures.map((p, i) => ({ ...p, mask: join(work, `${i}.png`) }));
const list = join(work, "list.txt");
writeFileSync(list, jobs.map((j) => `${j.from}\t${j.mask}`).join("\n"));
execFileSync("swift", [join(HERE, "subject-mask.swift"), list], { stdio: ["ignore", "ignore", "inherit"] });

for (const { from, to, mask, width: wide = WIDTH } of jobs) {
  const { width, height } = await sharp(from).metadata();
  const size = { width: wide, height: Math.round((wide * height) / width) };
  // Nothing found: an all-black file, so the page never asks for one that is missing.
  const seen = existsSync(mask);
  if (seen) found++;
  const outline = await (seen
    ? sharp(mask).resize({ ...size, fit: "fill" })
    : sharp({ create: { ...size, channels: 3, background: "#000" } })
  ).greyscale().png().toBuffer();
  // Spread first: the stretching at the edge of a moving figure then falls on the background, not on the face.
  const spread = await sharp(outline).blur((6 * wide) / WIDTH).linear(4, 0).png().toBuffer();
  const depth = await sharp(spread).blur((7 * wide) / WIDTH).png().toBuffer();
  await sharp({ create: { width: wide * 2, height: size.height, channels: 3, background: "#000" } })
    .composite([{ input: outline, left: 0, top: 0 }, { input: depth, left: wide, top: 0 }])
    .greyscale()
    .webp({ quality: 70, effort: 6 })
    .toFile(to);
}
console.log(`${pictures.length} written; something stands in front in ${found} of them`);

await makeCuts();
