import { copyFileSync, existsSync, mkdirSync, readFileSync, statSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const REPO_DIR = dirname(fileURLToPath(import.meta.url));
const SOURCE_PATH = join(REPO_DIR, "entry.png");
const OUT_DIR = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
const TARGET_PATH = join(OUT_DIR, "entry.png");

const PNG_MAGIC = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);
const MAX_BYTES = 1024 * 1024;
const MAX_SIDE = 1024;

if (!existsSync(SOURCE_PATH)) {
  throw new Error(`source image missing: ${SOURCE_PATH}`);
}

const bytes = readFileSync(SOURCE_PATH);

if (bytes.length < 24 || !bytes.subarray(0, 8).equals(PNG_MAGIC)) {
  throw new Error("entry.png is not a PNG file");
}
if (bytes.length > MAX_BYTES) {
  throw new Error(`entry.png is ${bytes.length} bytes, over the 1 MiB cap`);
}

const width = bytes.readUInt32BE(16);
const height = bytes.readUInt32BE(20);
if (width > MAX_SIDE || height > MAX_SIDE) {
  throw new Error(`entry.png is ${width}x${height}, over the 1024x1024 cap`);
}

mkdirSync(OUT_DIR, { recursive: true });
copyFileSync(SOURCE_PATH, TARGET_PATH);

const copied = readFileSync(TARGET_PATH);
if (!copied.equals(bytes)) {
  throw new Error("copied entry.png does not match the source bytes");
}

const written = statSync(TARGET_PATH);
console.log(`entry.png ${width}x${height} ${written.size} bytes -> ${TARGET_PATH}`);
