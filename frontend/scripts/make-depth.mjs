#!/usr/bin/env node
// Work out what stands in front in every cover and empire painting, so a
// story's opening can move and light it in layers (components/reader/LivingPainting.tsx).
// Needs a Mac. Run after make-covers.mjs, then redeploy. Only missing files are
// made; add --force after repainting. A picture without one simply stays flat.
//
//   node scripts/make-depth.mjs [--force]
//
// Each <picture>-front.webp is two greys side by side: the crisp outline of
// what is in front, then the same shape spread and softened, used as depth.
// Each empire painting also gets <picture>-cut.webp: that outline as real
// transparency, for the phone home's CSS mask, since Safari ignores grey ones.
import { execFileSync } from "node:child_process";
import { existsSync, mkdtempSync, readdirSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import sharp from "sharp";

const WIDTH = 300;
const HERE = dirname(fileURLToPath(import.meta.url));
const IMAGES = join(HERE, "../public/images");
const force = process.argv.includes("--force");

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
if (!pictures.length) {
  await makeCuts();
  console.log("Every picture has its depth already.");
  process.exit(0);
}

const work = mkdtempSync(join(tmpdir(), "depth-"));
let found = 0;
try {
  const jobs = pictures.map((p, i) => ({ ...p, mask: join(work, `${i}.png`) }));
  const list = join(work, "list.txt");
  writeFileSync(list, jobs.map((j) => `${j.from}\t${j.mask}`).join("\n"));
  execFileSync("swift", [join(HERE, "subject-mask.swift"), list], { stdio: ["ignore", "ignore", "inherit"] });

  for (const { from, to, mask } of jobs) {
    const { width, height } = await sharp(from).metadata();
    const size = { width: WIDTH, height: Math.round((WIDTH * height) / width) };
    // Nothing found: an all-black file, so the page never asks for one that is missing.
    const seen = existsSync(mask);
    if (seen) found++;
    const outline = await (seen
      ? sharp(mask).resize({ ...size, fit: "fill" })
      : sharp({ create: { ...size, channels: 3, background: "#000" } })
    ).greyscale().png().toBuffer();
    // Spread first: the stretching at the edge of a moving figure then falls on the background, not on the face.
    const spread = await sharp(outline).blur(6).linear(4, 0).png().toBuffer();
    const depth = await sharp(spread).blur(7).png().toBuffer();
    await sharp({ create: { width: WIDTH * 2, height: size.height, channels: 3, background: "#000" } })
      .composite([{ input: outline, left: 0, top: 0 }, { input: depth, left: WIDTH, top: 0 }])
      .greyscale()
      .webp({ quality: 70, effort: 6 })
      .toFile(to);
  }
} finally {
  rmSync(work, { recursive: true });
}
console.log(`${pictures.length} written; something stands in front in ${found} of them`);

await makeCuts();
