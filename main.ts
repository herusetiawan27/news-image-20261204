// main.ts — entry program for news-image-20261204.
// Copies the bundled front-page image (entry.png, 1024x1024, < 1 MiB)
// to /output/entry.png. No network access, no randomness: two runs
// write identical bytes. The image itself is the entry: a newspaper
// front page summing up Friday 4 December 2026 — González returns
// to Venezuela, Yoon's sentence cut to 23 years, markets slide as
// bitcoin sinks, plus Germany/Serbia/EU briefs.
import { copyFileSync, existsSync, mkdirSync, readFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const folder = dirname(fileURLToPath(import.meta.url));
const source = join(folder, "entry.png");
const target = "/output/entry.png";

if (!existsSync(source)) throw new Error("entry.png missing");

function checkImage(data: Buffer): { width: number; height: number } {
  const pngMagic = Buffer.from([137, 80, 78, 71, 13, 10, 26, 10]);
  if (data.length > 1048576) throw new Error("entry.png over 1 MiB");
  if (!data.subarray(0, 8).equals(pngMagic)) throw new Error("not a PNG");
  if (data.subarray(12, 16).toString("ascii") !== "IHDR") {
    throw new Error("first chunk is not IHDR");
  }
  const width = data.readUInt32BE(16);
  const height = data.readUInt32BE(20);
  if (width !== 1024 || height !== 1024) {
    throw new Error(`size ${width}x${height}, expected 1024x1024`);
  }
  return { width, height };
}

const data = readFileSync(source);
const { width, height } = checkImage(data);

mkdirSync("/output", { recursive: true });
copyFileSync(source, target);
const written = readFileSync(target);
if (!written.equals(data)) throw new Error("copy differs from source");
console.log(`copied: ${target} (${data.length} bytes, ${width}x${height})`);
