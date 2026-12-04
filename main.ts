// Gate for news-image-20261203 v4: validate entry.png and copy it to the
// output directory byte-for-byte. Any violation exits nonzero with a message.
import { readFileSync, writeFileSync, mkdirSync, existsSync } from "node:fs";
import { join, dirname } from "node:path";
import { fileURLToPath } from "node:url";
import { createHash } from "node:crypto";

const MAX_BYTES = 1024 * 1024; // 1 MiB
const MAX_DIM = 1024;

function fail(msg: string): never {
  console.error(`GATE FAIL: ${msg}`);
  process.exit(1);
}

function pngSize(buf: Buffer): { w: number; h: number } | null {
  const sig = [0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a];
  if (buf.length < 24 || !sig.every((b, i) => buf[i] === b)) return null;
  if (buf.toString("ascii", 12, 16) !== "IHDR") return null;
  return { w: buf.readUInt32BE(16), h: buf.readUInt32BE(20) };
}

function jpegSize(buf: Buffer): { w: number; h: number } | null {
  if (buf.length < 4 || buf[0] !== 0xff || buf[1] !== 0xd8) return null;
  let off = 2;
  while (off + 9 < buf.length) {
    if (buf[off] !== 0xff) return null;
    const marker = buf[off + 1];
    if (marker >= 0xc0 && marker <= 0xcf && marker !== 0xc4 && marker !== 0xc8 && marker !== 0xcc) {
      return { h: buf.readUInt16BE(off + 5), w: buf.readUInt16BE(off + 7) };
    }
    off += 2 + buf.readUInt16BE(off + 2);
  }
  return null;
}

function main(): void {
  const here = dirname(fileURLToPath(import.meta.url));
  const src = join(here, "entry.png");
  if (!existsSync(src)) fail(`entry.png not found at ${src}`);

  const data = readFileSync(src);
  if (data.length === 0) fail("entry.png is empty");
  if (data.length > MAX_BYTES) {
    fail(`entry.png is ${data.length} bytes, over the 1 MiB cap (${MAX_BYTES})`);
  }

  const size = pngSize(data) ?? jpegSize(data);
  if (!size) fail("entry.png has no valid PNG or JPEG signature/header");
  if (size.w > MAX_DIM || size.h > MAX_DIM) {
    fail(`entry.png is ${size.w}x${size.h}, over the ${MAX_DIM}x${MAX_DIM} limit`);
  }

  const outDir = process.env.MAKEFUN_OUTPUT_DIR || "/output";
  mkdirSync(outDir, { recursive: true });
  const dest = join(outDir, "entry.png");
  writeFileSync(dest, data);

  const copied = readFileSync(dest);
  if (!copied.equals(data)) fail("copied output differs from entry.png bytes");

  const sha256 = createHash("sha256").update(data).digest("hex");
  console.log(
    `GATE PASS: entry.png ${size.w}x${size.h}, ${data.length} bytes, sha256 ${sha256} -> ${dest} (verified identical)`
  );
}

main();
