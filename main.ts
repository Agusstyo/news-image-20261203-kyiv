// WORLD NEWS front page — news-image-20261203 v2 entry.
//
// Copies the composed front page (entry.png beside this file) to the
// output directory. Before copying it self-checks the competition gate:
// the file must exist, be non-empty, fit the 1 MiB cap, carry a valid
// PNG or JPEG signature, and measure at most 1024x1024. Any violation
// exits nonzero with a clear message. After copying it verifies the
// written size matches the source, so both harness runs (no network)
// produce identical bytes.
import { copyFileSync, existsSync, mkdirSync, readFileSync, statSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const source = join(here, "entry.png");
const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
const target = join(outDir, "entry.png");
const MAX_BYTES = 1048576;
const MAX_DIM = 1024;

function refuse(message: string): never {
  console.error(`refused: ${message}`);
  process.exit(1);
}

function pngSize(bytes: Buffer): { width: number; height: number } | null {
  const sig = [137, 80, 78, 71, 13, 10, 26, 10];
  if (bytes.length < 24 || !sig.every((b, i) => bytes[i] === b)) return null;
  // IHDR width/height are big-endian uint32 at bytes 16..24.
  return { width: bytes.readUInt32BE(16), height: bytes.readUInt32BE(20) };
}

function jpegSize(bytes: Buffer): { width: number; height: number } | null {
  if (bytes.length < 4 || bytes[0] !== 0xff || bytes[1] !== 0xd8) return null;
  let offset = 2;
  while (offset + 9 < bytes.length) {
    if (bytes[offset] !== 0xff) return null;
    const marker = bytes[offset + 1];
    const length = bytes.readUInt16BE(offset + 2);
    if (marker === 0xc0 || marker === 0xc2) {
      return {
        height: bytes.readUInt16BE(offset + 5),
        width: bytes.readUInt16BE(offset + 7),
      };
    }
    offset += 2 + length;
  }
  return null;
}

if (!existsSync(source)) refuse("entry.png is missing beside main.ts");
const bytes = readFileSync(source);
if (bytes.length === 0) refuse("entry.png is empty");
if (bytes.length > MAX_BYTES) {
  refuse(`entry.png is ${bytes.length} bytes, over the 1 MiB cap`);
}

const png = pngSize(bytes);
const size = png ?? jpegSize(bytes);
if (!size) refuse("entry.png has neither a PNG nor a JPEG signature");
if (size.width === 0 || size.height === 0) {
  refuse(`image reports a zero dimension (${size.width}x${size.height})`);
}
if (size.width > MAX_DIM || size.height > MAX_DIM) {
  refuse(`image is ${size.width}x${size.height}, over the 1024x1024 cap`);
}
console.log(
  `gate check ok: ${png ? "PNG" : "JPEG"} ${size.width}x${size.height}, ${bytes.length} bytes`,
);

mkdirSync(outDir, { recursive: true });
copyFileSync(source, target);
const written = statSync(target).size;
if (written !== bytes.length) refuse("copied file size differs from the source");
if (!readFileSync(target).equals(bytes)) {
  refuse("copied file bytes differ from the source");
}
console.log(`wrote ${target} (${written} bytes, verified identical)`);
