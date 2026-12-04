// news-image-20261203 v7 entry program.
//
// The entry is one 1024x1024 front-page image (entry.png) composed by
// compose_v7.py: 45 stories for Thursday 3 December 2026, 23 of them
// pictured cards. This program checks the image against the
// competition limits (whole PNG or JPEG, at most 1 MiB and 1024x1024)
// and copies it byte-for-byte to the output directory. The harness
// runs the program twice and both runs must write identical bytes, so
// the copy is a plain read/write with no re-encoding, and the written
// file is re-read and compared before success is reported.
import { existsSync, mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import { createHash } from "node:crypto";

const BYTE_LIMIT = 1024 * 1024;
const EDGE_LIMIT = 1024;

function refuse(reason: string): never {
  console.error(`v7 gate: ${reason}`);
  process.exit(1);
}

type Frame = { width: number; height: number; kind: string };

// PNG: eight-byte signature, then IHDR must be the first chunk; the
// frame size sits at fixed offsets inside IHDR. A whole PNG also ends
// with an IEND chunk, checked here by its type bytes near the tail.
function pngFrame(buf: Buffer): Frame | null {
  const sig = [0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a];
  if (buf.length < 33) return null;
  for (let i = 0; i < sig.length; i++) {
    if (buf[i] !== sig[i]) return null;
  }
  if (buf.toString("ascii", 12, 16) !== "IHDR") return null;
  if (buf.readUInt32BE(8) < 13) return null;
  const tail = buf.toString("ascii", Math.max(0, buf.length - 12));
  if (!tail.includes("IEND")) return null;
  return {
    width: buf.readUInt32BE(16),
    height: buf.readUInt32BE(20),
    kind: "PNG",
  };
}

// JPEG: walk segments from the SOI marker until a start-of-frame
// segment (SOF0..SOF15 except DHT, JPG and DAC) carries the size.
function jpegFrame(buf: Buffer): Frame | null {
  if (buf.length < 4 || buf[0] !== 0xff || buf[1] !== 0xd8) return null;
  let at = 2;
  while (at + 9 < buf.length) {
    if (buf[at] !== 0xff) return null;
    const marker = buf[at + 1];
    const isFrame =
      marker >= 0xc0 && marker <= 0xcf &&
      marker !== 0xc4 && marker !== 0xc8 && marker !== 0xcc;
    if (isFrame) {
      return {
        height: buf.readUInt16BE(at + 5),
        width: buf.readUInt16BE(at + 7),
        kind: "JPEG",
      };
    }
    if (marker === 0xd9 || marker === 0xda) return null;
    at += 2 + buf.readUInt16BE(at + 2);
  }
  return null;
}

function loadEntry(): { bytes: Buffer; frame: Frame } {
  const here = dirname(fileURLToPath(import.meta.url));
  const source = join(here, "entry.png");
  if (!existsSync(source)) refuse(`entry.png missing beside main.ts (${source})`);
  const bytes = readFileSync(source);
  if (bytes.length === 0) refuse("entry.png is empty");
  if (bytes.length > BYTE_LIMIT) {
    refuse(`entry.png is ${bytes.length} bytes; the limit is ${BYTE_LIMIT}`);
  }
  const frame = pngFrame(bytes) ?? jpegFrame(bytes);
  if (!frame) refuse("entry.png is neither a whole PNG nor a JPEG with a readable frame");
  if (frame.width < 1 || frame.height < 1) {
    refuse(`entry.png frame is ${frame.width}x${frame.height}`);
  }
  if (frame.width > EDGE_LIMIT || frame.height > EDGE_LIMIT) {
    refuse(
      `entry.png is ${frame.width}x${frame.height}; ` +
      `the limit is ${EDGE_LIMIT}x${EDGE_LIMIT}`
    );
  }
  return { bytes, frame };
}

function main(): void {
  const { bytes, frame } = loadEntry();
  const outDir = process.env.MAKEFUN_OUTPUT_DIR || "/output";
  mkdirSync(outDir, { recursive: true });
  const dest = join(outDir, "entry.png");
  writeFileSync(dest, bytes);

  const written = readFileSync(dest);
  if (!written.equals(bytes)) refuse("output copy differs from entry.png");

  const digest = createHash("sha256").update(bytes).digest("hex");
  console.log(
    `v7 gate ok: ${frame.kind} ${frame.width}x${frame.height}, ` +
    `${bytes.length} bytes, sha256 ${digest} -> ${dest}`
  );
}

main();
