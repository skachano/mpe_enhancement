// Zero-dependency Node.js PNG decoder & 4-neighbor province adjacency extractor
// Runs inside mpe_enhancement-web-1 on /app/public/data/provinces.png (9216x4608 8-bit RGB).

import fs from 'node:fs';
import zlib from 'node:zlib';

const PNG_PATH = '/app/public/data/provinces.png';
const PROVS_JSON = '/app/public/data/provinces.json';
const OUT_PATH = '/app/public/data/_raw_png_adjacency.json';

function paeth(a, b, c) {
  const p = a + b - c;
  const pa = Math.abs(p - a);
  const pb = Math.abs(p - b);
  const pc = Math.abs(p - c);
  if (pa <= pb && pa <= pc) return a;
  if (pb <= pc) return b;
  return c;
}

function decodeRgbPng(buf) {
  // Verify PNG signature
  if (buf[0] !== 0x89 || buf[1] !== 0x50 || buf[2] !== 0x4e || buf[3] !== 0x47) {
    throw new Error('Not a valid PNG file');
  }
  let pos = 8;
  let width = 0;
  let height = 0;
  let bitDepth = 0;
  let colorType = 0;
  const idatChunks = [];

  while (pos < buf.length) {
    const length = buf.readUInt32BE(pos);
    const type = buf.toString('ascii', pos + 4, pos + 8);
    const dataStart = pos + 8;
    const dataEnd = dataStart + length;
    if (type === 'IHDR') {
      width = buf.readUInt32BE(dataStart);
      height = buf.readUInt32BE(dataStart + 4);
      bitDepth = buf[dataStart + 8];
      colorType = buf[dataStart + 9];
    } else if (type === 'IDAT') {
      idatChunks.push(buf.subarray(dataStart, dataEnd));
    } else if (type === 'IEND') {
      break;
    }
    pos = dataEnd + 4;
  }

  if (bitDepth !== 8 || colorType !== 2) {
    throw new Error(`Expected 8-bit RGB PNG (bitDepth=8, colorType=2), got (${bitDepth}, ${colorType})`);
  }

  const raw = zlib.inflateSync(Buffer.concat(idatChunks));
  const bpp = 3;
  const stride = width * bpp;
  const pixels = new Uint8Array(width * height * bpp);

  for (let y = 0; y < height; y++) {
    const filter = raw[y * (stride + 1)];
    const srcOff = y * (stride + 1) + 1;
    const dstOff = y * stride;
    const prevOff = (y - 1) * stride;

    if (filter === 0) {
      pixels.set(raw.subarray(srcOff, srcOff + stride), dstOff);
    } else if (filter === 1) {
      for (let i = 0; i < stride; i++) {
        const left = i >= bpp ? pixels[dstOff + i - bpp] : 0;
        pixels[dstOff + i] = (raw[srcOff + i] + left) & 0xff;
      }
    } else if (filter === 2) {
      for (let i = 0; i < stride; i++) {
        const up = y > 0 ? pixels[prevOff + i] : 0;
        pixels[dstOff + i] = (raw[srcOff + i] + up) & 0xff;
      }
    } else if (filter === 3) {
      for (let i = 0; i < stride; i++) {
        const left = i >= bpp ? pixels[dstOff + i - bpp] : 0;
        const up = y > 0 ? pixels[prevOff + i] : 0;
        pixels[dstOff + i] = (raw[srcOff + i] + ((left + up) >> 1)) & 0xff;
      }
    } else if (filter === 4) {
      for (let i = 0; i < stride; i++) {
        const left = i >= bpp ? pixels[dstOff + i - bpp] : 0;
        const up = y > 0 ? pixels[prevOff + i] : 0;
        const upLeft = y > 0 && i >= bpp ? pixels[prevOff + i - bpp] : 0;
        pixels[dstOff + i] = (raw[srcOff + i] + paeth(left, up, upLeft)) & 0xff;
      }
    } else {
      throw new Error(`Unsupported PNG filter ${filter} at row ${y}`);
    }
  }

  return { width, height, pixels };
}

console.time('extract_png_adjacency');
const provData = JSON.parse(fs.readFileSync(PROVS_JSON, 'utf8'));
const rgbLookup = new Int32Array(1 << 24);
for (const [r, g, b, pid] of provData.rgbToId) {
  rgbLookup[(r << 16) | (g << 8) | b] = pid;
}

const landableMask = new Uint8Array(32768);
for (const [pidStr, rec] of Object.entries(provData.provinces)) {
  const pid = Number(pidStr);
  if (pid > 0 && pid < 32768 && rec.l === 1) {
    landableMask[pid] = 1;
  }
}

const { width, height, pixels } = decodeRgbPng(fs.readFileSync(PNG_PATH));
const grid = new Uint16Array(width * height);
const sumX = new Float64Array(32768);
const sumY = new Float64Array(32768);
const area = new Uint32Array(32768);
const coastal = new Uint8Array(32768);

for (let y = 0; y < height; y++) {
  const rowBase = y * width;
  let p = rowBase * 3;
  for (let x = 0; x < width; x++) {
    const rgb = (pixels[p] << 16) | (pixels[p + 1] << 8) | pixels[p + 2];
    p += 3;
    const pid = rgbLookup[rgb];
    grid[rowBase + x] = pid;
    if (pid > 0 && pid < 32768) {
      sumX[pid] += x;
      sumY[pid] += y;
      area[pid] += 1;
    }
  }
}

// 4-neighbor adjacency among landable provinces + coastal detection
const adj = Array.from({ length: 32768 }, () => new Set());

for (let y = 0; y < height; y++) {
  const rowBase = y * width;
  for (let x = 0; x < width; x++) {
    const idx = rowBase + x;
    const a = grid[idx];
    if (a === 0) continue;
    const aLand = landableMask[a] === 1;

    if (x + 1 < width) {
      const b = grid[idx + 1];
      if (b !== a && b > 0) {
        const bLand = landableMask[b] === 1;
        if (aLand && bLand) {
          adj[a].add(b);
          adj[b].add(a);
        } else if (aLand && !bLand) {
          coastal[a] = 1;
        } else if (!aLand && bLand) {
          coastal[b] = 1;
        }
      }
    }

    if (y + 1 < height) {
      const b = grid[idx + width];
      if (b !== a && b > 0) {
        const bLand = landableMask[b] === 1;
        if (aLand && bLand) {
          adj[a].add(b);
          adj[b].add(a);
        } else if (aLand && !bLand) {
          coastal[a] = 1;
        } else if (!aLand && bLand) {
          coastal[b] = 1;
        }
      }
    }
  }
}

const out = { width, height, provinces: {} };
for (let pid = 1; pid < 32768; pid++) {
  if (landableMask[pid] !== 1) continue;
  const px = area[pid];
  out.provinces[pid] = {
    x: px > 0 ? Number((sumX[pid] / px / width).toFixed(5)) : null,
    y: px > 0 ? Number((sumY[pid] / px / height).toFixed(5)) : null,
    area_px: px,
    coastal: coastal[pid] === 1,
    neighbors: Array.from(adj[pid]).sort((u, v) => u - v),
  };
}

fs.writeFileSync(OUT_PATH, JSON.stringify(out));
console.timeEnd('extract_png_adjacency');
console.log(`Extracted ${Object.keys(out.provinces).length} landable provinces -> ${OUT_PATH}`);
