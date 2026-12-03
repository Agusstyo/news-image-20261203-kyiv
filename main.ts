// Kyiv Embassy Strike — news-image-20261203 entry.
// Copies the poster beside this file to the output directory and
// self-checks the competition gate limits before finishing.
import { copyFileSync, existsSync, mkdirSync, readFileSync, statSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const source = join(here, "entry.png");
const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
const target = join(outDir, "entry.png");

function refuse(message: string): never {
  console.error(`refused: ${message}`);
  process.exit(1);
}

if (!existsSync(source)) refuse("entry.png is missing beside main.ts");
const bytes = readFileSync(source);
if (bytes.length === 0) refuse("entry.png is empty");
if (bytes.length > 1048576) refuse(`entry.png is ${bytes.length} bytes, over the 1 MiB cap`);

// PNG gate check: signature, then IHDR width/height at bytes 16..24.
const PNG_SIG = [137, 80, 78, 71, 13, 10, 26, 10];
if (bytes.length < 24 || !PNG_SIG.every((b, i) => bytes[i] === b)) {
  refuse("entry.png does not start with a PNG signature");
}
const width = bytes.readUInt32BE(16);
const height = bytes.readUInt32BE(20);
if (width > 1024 || height > 1024) refuse(`image is ${width}x${height}, over the 1024x1024 cap`);
console.log(`gate check ok: ${width}x${height}, ${bytes.length} bytes`);

mkdirSync(outDir, { recursive: true });
copyFileSync(source, target);
const written = statSync(target).size;
if (written !== bytes.length) refuse("copied file size differs from the source");
console.log(`wrote ${target} (${written} bytes)`);
