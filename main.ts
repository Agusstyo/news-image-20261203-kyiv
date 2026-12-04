// news-image-20261203 v5 gate.
//
// The entry is a single 1024x1024 front-page image (entry.png) composed by
// compose_v5.py. This program validates that image against the competition
// limits and copies it byte-for-byte into the output directory. It runs
// twice under the harness; both runs must produce identical bytes, so the
// copy is a plain read/write with no re-encoding.
import { existsSync, mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import { createHash } from "node:crypto";

const MAX_BYTES = 1024 * 1024;
const MAX_EDGE = 1024;

function fail(reason: string): never {
  console.error(`v5 gate: ${reason}`);
  process.exit(1);
}

type Dimensions = { width: number; height: number; format: string };

// Walk the PNG chunk list: verify the signature, then read width/height
// from the IHDR chunk that must come first.
function pngDimensions(buf: Buffer): Dimensions | null {
  const signature = [137, 80, 78, 71, 13, 10, 26, 10];
  if (buf.length < 33) return null;
  for (let i = 0; i < signature.length; i++) {
    if (buf[i] !== signature[i]) return null;
  }
  const ihdrLength = buf.readUInt32BE(8);
  const ihdrType = buf.toString("ascii", 12, 16);
  if (ihdrType !== "IHDR" || ihdrLength < 13) return null;
  return {
    width: buf.readUInt32BE(16),
    height: buf.readUInt32BE(20),
    format: "PNG",
  };
}

// Scan JPEG segments for a start-of-frame marker carrying the frame size.
function jpegDimensions(buf: Buffer): Dimensions | null {
  if (buf.length < 4 || buf[0] !== 0xff || buf[1] !== 0xd8) return null;
  let offset = 2;
  while (offset + 9 < buf.length) {
    if (buf[offset] !== 0xff) return null;
    const marker = buf[offset + 1];
    const isFrame =
      marker >= 0xc0 && marker <= 0xcf &&
      marker !== 0xc4 && marker !== 0xc8 && marker !== 0xcc;
    if (isFrame) {
      return {
        height: buf.readUInt16BE(offset + 5),
        width: buf.readUInt16BE(offset + 7),
        format: "JPEG",
      };
    }
    offset += 2 + buf.readUInt16BE(offset + 2);
  }
  return null;
}

function loadEntry(): { data: Buffer; dims: Dimensions } {
  const here = dirname(fileURLToPath(import.meta.url));
  const source = join(here, "entry.png");
  if (!existsSync(source)) fail(`entry.png missing beside main.ts (${source})`);
  const data = readFileSync(source);
  if (data.length === 0) fail("entry.png is empty");
  if (data.length > MAX_BYTES) {
    fail(`entry.png is ${data.length} bytes; the limit is ${MAX_BYTES}`);
  }
  const dims = pngDimensions(data) ?? jpegDimensions(data);
  if (!dims) fail("entry.png is neither a valid PNG nor a valid JPEG");
  if (dims.width > MAX_EDGE || dims.height > MAX_EDGE) {
    fail(`entry.png is ${dims.width}x${dims.height}; the limit is ${MAX_EDGE}x${MAX_EDGE}`);
  }
  return { data, dims };
}

function main(): void {
  const { data, dims } = loadEntry();
  const outDir = process.env.MAKEFUN_OUTPUT_DIR || "/output";
  mkdirSync(outDir, { recursive: true });
  const dest = join(outDir, "entry.png");
  writeFileSync(dest, data);

  const written = readFileSync(dest);
  if (!written.equals(data)) fail("output copy differs from entry.png");

  const digest = createHash("sha256").update(data).digest("hex");
  console.log(
    `v5 gate ok: ${dims.format} ${dims.width}x${dims.height}, ` +
    `${data.length} bytes, sha256 ${digest} -> ${dest}`
  );
}

main();
