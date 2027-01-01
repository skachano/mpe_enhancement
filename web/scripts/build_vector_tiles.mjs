/**
 * Build topology-preserving vector tiles (/app/public/data/provinces.pmtiles)
 * from /app/public/data/provinces.png (9216x4608 8-bit RGB) and provinces.json.
 *
 * Output layers in PMTiles v3 (gzipped MVT, zoom 0..7):
 * - "provinces": Polygon/MultiPolygon for every landable province (feature.id = pid)
 * - "borders":   LineString shared boundary arcs between regions (a < b, 0 = water/impassable)
 *                with precomputed same-group flags for O(1) GPU styling per map mode.
 *
 * Runs inside mpe_enhancement-web-1:
 *   node scripts/build_vector_tiles.mjs
 */

import fs from 'node:fs';
import zlib from 'node:zlib';
import geojsonvt from 'geojson-vt';
import vtpbf from 'vt-pbf';

const PNG_PATH = '/app/public/data/provinces.png';
const PROVS_JSON = '/app/public/data/provinces.json';
const OUT_PMTILES = '/app/public/data/provinces.pmtiles';
const OUT_CENTROIDS = '/app/public/data/centroids.json';

const MIN_ZOOM = 0;
const MAX_ZOOM = 6;
const EXTENT = 4096;
const DP_TOLERANCE = 1.6; // pixels at 9216x4608 (smooths pixel staircases while preserving shape)

// ── 1. Zero-dependency 8-bit RGB PNG decoder ────────────────────────────────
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
    throw new Error(`Expected 8-bit RGB PNG, got (${bitDepth}, ${colorType})`);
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

// ── 2. Exact 2:1 Web Mercator projection (zero vertical distortion) ─────────
// Maps pixel x in [0, W] -> lon in [-180, 180]
// Maps pixel y in [0, H] -> mercY in [+0.5, -0.5] -> lat in [+66.513, -66.513]
function pxToLonLat(x, y, width, height) {
  const lon = (x / width) * 360 - 180;
  const mercY = 0.5 - y / height;
  const lat = (2 * Math.atan(Math.exp(mercY * Math.PI)) - Math.PI / 2) * (180 / Math.PI);
  return [Number(lon.toFixed(6)), Number(lat.toFixed(6))];
}

// ── 3. Iterative Douglas-Peucker simplification (pixel coordinates) ─────────
function simplifyArc(pts, tol) {
  const n = pts.length;
  if (n <= 2 || tol <= 0) return pts;
  const tolSq = tol * tol;
  const keep = new Uint8Array(n);
  keep[0] = 1;
  keep[n - 1] = 1;

  // Check if closed loop: preserve at least a midpoint so loop doesn't collapse to 2 pts
  const isClosed = pts[0][0] === pts[n - 1][0] && pts[0][1] === pts[n - 1][1];
  const stack = [];
  if (isClosed && n >= 4) {
    const mid = n >> 1;
    keep[mid] = 1;
    stack.push([0, mid], [mid, n - 1]);
  } else {
    stack.push([0, n - 1]);
  }

  while (stack.length > 0) {
    const [start, end] = stack.pop();
    if (end - start <= 1) continue;
    const ax = pts[start][0];
    const ay = pts[start][1];
    const dx = pts[end][0] - ax;
    const dy = pts[end][1] - ay;
    const lenSq = dx * dx + dy * dy;

    let maxDistSq = -1;
    let maxIdx = -1;
    for (let i = start + 1; i < end; i++) {
      const px = pts[i][0] - ax;
      const py = pts[i][1] - ay;
      let distSq;
      if (lenSq === 0) {
        distSq = px * px + py * py;
      } else {
        let t = (px * dx + py * dy) / lenSq;
        if (t < 0) t = 0;
        else if (t > 1) t = 1;
        const rx = px - t * dx;
        const ry = py - t * dy;
        distSq = rx * rx + ry * ry;
      }
      if (distSq > maxDistSq) {
        maxDistSq = distSq;
        maxIdx = i;
      }
    }

    if (maxDistSq > tolSq && maxIdx !== -1) {
      keep[maxIdx] = 1;
      stack.push([start, maxIdx], [maxIdx, end]);
    }
  }

  const out = [];
  for (let i = 0; i < n; i++) {
    if (keep[i]) out.push(pts[i]);
  }
  return out;
}

// ── 4. Signed polygon area (pixel space, y-down) ────────────────────────────
function signedArea(ring) {
  let a = 0;
  for (let i = 0, j = ring.length - 1; i < ring.length; j = i++) {
    a += (ring[j][0] + ring[i][0]) * (ring[j][1] - ring[i][1]);
  }
  return a * 0.5;
}

function pointInRing(px, py, ring) {
  let inside = false;
  for (let i = 0, j = ring.length - 1; i < ring.length; j = i++) {
    const xi = ring[i][0];
    const yi = ring[i][1];
    const xj = ring[j][0];
    const yj = ring[j][1];
    const intersect =
      yi > py !== yj > py && px < ((xj - xi) * (py - yi)) / (yj - yi) + xi;
    if (intersect) inside = !inside;
  }
  return inside;
}

// ── 5. PMTiles v3 writer (RFC-compliant, Hilbert curve tile IDs) ────────────
function writeVarint(val, out) {
  let v = BigInt(val);
  while (v >= 0x80n) {
    out.push(Number((v & 0x7fn) | 0x80n));
    v >>= 7n;
  }
  out.push(Number(v));
}

const TZ_VALUES = [
  0n, 1n, 5n, 21n, 85n, 341n, 1365n, 5461n, 21845n, 87381n,
  349525n, 1398101n, 5592405n, 22369621n, 89478485n, 357913941n,
];

function rotateHilbert(n, x, y, rx, ry) {
  if (ry === 0) {
    if (rx === 1) {
      x = n - 1 - x;
      y = n - 1 - y;
    }
    return [y, x];
  }
  return [x, y];
}

function zxyToTileId(z, x, y) {
  if (z === 0) return 0n;
  const base = TZ_VALUES[z];
  let n = 1 << z;
  let d = 0n;
  let cx = x;
  let cy = y;
  for (let s = n >> 1; s > 0; s >>= 1) {
    const rx = (cx & s) > 0 ? 1 : 0;
    const ry = (cy & s) > 0 ? 1 : 0;
    d += BigInt(s) * BigInt(s) * BigInt((3 * rx) ^ ry);
    [cx, cy] = rotateHilbert(n, cx, cy, rx, ry);
  }
  return base + d;
}

function serializeEntries(entries) {
  const bytes = [];
  writeVarint(entries.length, bytes);
  let lastId = 0n;
  for (const e of entries) {
    writeVarint(e.tileId - lastId, bytes);
    lastId = e.tileId;
  }
  for (const e of entries) writeVarint(e.runLength, bytes);
  for (const e of entries) writeVarint(e.length, bytes);
  for (let i = 0; i < entries.length; i++) {
    if (i > 0 && entries[i].offset === entries[i - 1].offset + entries[i - 1].length) {
      writeVarint(0, bytes);
    } else {
      writeVarint(entries[i].offset + 1, bytes);
    }
  }
  return zlib.gzipSync(Buffer.from(bytes));
}

function writePmtilesV3(outPath, tiles, metadata, minZoom, maxZoom) {
  // Sort tiles by Hilbert tileId
  tiles.sort((a, b) => (a.tileId < b.tileId ? -1 : a.tileId > b.tileId ? 1 : 0));

  const tileDataChunks = [];
  const entries = [];
  let offset = 0;
  let numAddressed = 0;
  let numTileEntries = 0;

  for (const t of tiles) {
    const gz = zlib.gzipSync(t.data, { level: 6 });
    entries.push({
      tileId: t.tileId,
      offset,
      length: gz.length,
      runLength: 1,
    });
    tileDataChunks.push(gz);
    offset += gz.length;
    numAddressed++;
    numTileEntries++;
  }

  const rootDirBuf = serializeEntries(entries);
  const metaBuf = zlib.gzipSync(Buffer.from(JSON.stringify(metadata)));

  const headerSize = 127;
  const rootDirOffset = headerSize;
  const rootDirLength = rootDirBuf.length;
  const metaOffset = rootDirOffset + rootDirLength;
  const metaLength = metaBuf.length;
  const leafDirOffset = metaOffset + metaLength;
  const leafDirLength = 0;
  const tileDataOffset = leafDirOffset;
  const tileDataLength = offset;

  const header = Buffer.alloc(127);
  header.write('PMTiles', 0, 'ascii');
  header.writeUInt8(3, 7); // spec version 3
  header.writeBigUInt64LE(BigInt(rootDirOffset), 8);
  header.writeBigUInt64LE(BigInt(rootDirLength), 16);
  header.writeBigUInt64LE(BigInt(metaOffset), 24);
  header.writeBigUInt64LE(BigInt(metaLength), 32);
  header.writeBigUInt64LE(BigInt(leafDirOffset), 40);
  header.writeBigUInt64LE(BigInt(leafDirLength), 48);
  header.writeBigUInt64LE(BigInt(tileDataOffset), 56);
  header.writeBigUInt64LE(BigInt(tileDataLength), 64);
  header.writeBigUInt64LE(BigInt(numAddressed), 72);
  header.writeBigUInt64LE(BigInt(numTileEntries), 80);
  header.writeBigUInt64LE(BigInt(numTileEntries), 88); // numTileContents (no dedup)
  header.writeUInt8(1, 96); // clustered = true
  header.writeUInt8(2, 97); // internalCompression = gzip (2)
  header.writeUInt8(2, 98); // tileCompression = gzip (2)
  header.writeUInt8(1, 99); // tileType = mvt (1)
  header.writeUInt8(minZoom, 100);
  header.writeUInt8(maxZoom, 101);
  // bounds in E7 degrees ([-180, -66.51326, 180, 66.51326])
  header.writeInt32LE(-1800000000, 102);
  header.writeInt32LE(-665132604, 106);
  header.writeInt32LE(1800000000, 110);
  header.writeInt32LE(665132604, 114);
  header.writeUInt8(2, 118); // centerZoom
  header.writeInt32LE(0, 119); // centerLon E7
  header.writeInt32LE(200000000, 123); // centerLat E7 (20N)

  const fd = fs.openSync(outPath, 'w');
  fs.writeSync(fd, header);
  fs.writeSync(fd, rootDirBuf);
  fs.writeSync(fd, metaBuf);
  for (const chunk of tileDataChunks) {
    fs.writeSync(fd, chunk);
  }
  fs.closeSync(fd);
}

// ── 6. Main pipeline ────────────────────────────────────────────────────────
console.time('total');
console.log('1/5 Loading provinces.json and decoding provinces.png...');
const provData = JSON.parse(fs.readFileSync(PROVS_JSON, 'utf8'));
const rgbLookup = new Int32Array(1 << 24);
for (const [r, g, b, pid] of provData.rgbToId) {
  rgbLookup[(r << 16) | (g << 8) | b] = pid;
}

const landableMask = new Uint8Array(32768);
for (const [pidStr, rec] of Object.entries(provData.provinces)) {
  const pid = Number(pidStr);
  if (pid > 0 && pid < 32768 && rec.l === 1 && rec.hld !== 'water_or_impassable') {
    landableMask[pid] = 1;
  }
}

const { width, height, pixels } = decodeRgbPng(fs.readFileSync(PNG_PATH));
const grid = new Uint16Array(width * height);
const sumX = new Float64Array(32768);
const sumY = new Float64Array(32768);
const pxCount = new Uint32Array(32768);
for (let y = 0; y < height; y++) {
  const row = y * width;
  let p = row * 3;
  for (let x = 0; x < width; x++) {
    const pid = rgbLookup[(pixels[p] << 16) | (pixels[p + 1] << 8) | pixels[p + 2]];
    p += 3;
    if (landableMask[pid] === 1) {
      grid[row + x] = pid;
      sumX[pid] += x;
      sumY[pid] += y;
      pxCount[pid] += 1;
    } else {
      grid[row + x] = 0;
    }
  }
}
const centroids = {};
for (let pid = 1; pid < 32768; pid++) {
  if (pxCount[pid] > 0) {
    centroids[pid] = pxToLonLat(sumX[pid] / pxCount[pid], sumY[pid] / pxCount[pid], width, height);
  }
}
fs.writeFileSync(OUT_CENTROIDS, JSON.stringify(centroids));
console.log(`    Decoded ${width}x${height} grid and wrote centroids.json.`);

// Extract undirected boundary edges between distinct regions (a < b, 0 = water/impassable)
// Using a compact Map<vertexId, number[]> of incident edge indices.
console.log('2/5 Extracting topology-preserving shared boundary edges...');
const VSTRIDE = width + 1;

// Each edge i connects (u[i] -> v[i]) with region r[i] on its RIGHT (clockwise in y-down)
// and region l[i] on its LEFT.
// Specifically, we store ONLY canonical undirected edges: right > left (so right is ALWAYS landable!).
const edgeU = [];
const edgeV = [];
const edgeR = [];
const edgeL = [];

function pushEdge(x1, y1, x2, y2, rPid, lPid) {
  // Orient so rPid > lPid
  if (rPid > lPid) {
    edgeU.push(y1 * VSTRIDE + x1);
    edgeV.push(y2 * VSTRIDE + x2);
    edgeR.push(rPid);
    edgeL.push(lPid);
  } else {
    edgeU.push(y2 * VSTRIDE + x2);
    edgeV.push(y1 * VSTRIDE + x1);
    edgeR.push(lPid);
    edgeL.push(rPid);
  }
}

// Horizontal edges (between (x, y-1) and (x, y))
for (let y = 0; y <= height; y++) {
  for (let x = 0; x < width; x++) {
    const up = y > 0 ? grid[(y - 1) * width + x] : 0;
    const dn = y < height ? grid[y * width + x] : 0;
    if (up === dn) continue;
    // Edge from (x, y) -> (x+1, y) has dn on RIGHT and up on LEFT (in y-down coords)
    pushEdge(x, y, x + 1, y, dn, up);
  }
}

// Vertical edges (between (x-1, y) and (x, y))
for (let y = 0; y < height; y++) {
  for (let x = 0; x <= width; x++) {
    const lt = x > 0 ? grid[y * width + (x - 1)] : 0;
    const rt = x < width ? grid[y * width + x] : 0;
    if (lt === rt) continue;
    // Edge from (x, y+1) -> (x, y) has rt on RIGHT and lt on LEFT (in y-down coords)
    pushEdge(x, y + 1, x, y, rt, lt);
  }
}

const numEdges = edgeU.length;
console.log(`    Extracted ${numEdges.toLocaleString()} boundary pixel edges.`);

// Build adjacency list per vertex (array of signed edge refs: edgeIdx * 2 + (isStart ? 0 : 1))
// Actually simpler: store vertex -> list of edge indices
const vertEdges = new Map();
function addVertEdge(v, eIdx) {
  let list = vertEdges.get(v);
  if (list === undefined) {
    list = [eIdx];
    vertEdges.set(v, list);
  } else {
    list.push(eIdx);
  }
}
for (let i = 0; i < numEdges; i++) {
  addVertEdge(edgeU[i], i);
  addVertEdge(edgeV[i], i);
}

// Stitch maximal shared arcs between junction vertices (degree !== 2 or pair changes)
console.log('3/5 Stitching & simplifying shared arcs...');
const visitedEdge = new Uint8Array(numEdges);
const arcs = []; // { a (smaller), b (larger), pts: [[x,y]...], fwdIsB: bool }
// Note: along stored canonical edge (u -> v), edgeR is b (larger), edgeL is a (smaller).
// So forward arc traversal keeps b on RIGHT and a on LEFT!

function isJunction(v, rPid, lPid) {
  const list = vertEdges.get(v);
  if (list.length !== 2) return true;
  const e0 = list[0];
  const e1 = list[1];
  return !(edgeR[e0] === edgeR[e1] && edgeL[e0] === edgeL[e1]);
}

function vertexXY(v) {
  const y = (v / VSTRIDE) | 0;
  const x = v - y * VSTRIDE;
  return [x, y];
}

function traceArcFrom(startEdge) {
  const rPid = edgeR[startEdge];
  const lPid = edgeL[startEdge];
  visitedEdge[startEdge] = 1;

  // Trace forward from edgeV[startEdge]
  const fwdVerts = [edgeU[startEdge], edgeV[startEdge]];
  let curV = edgeV[startEdge];
  while (!isJunction(curV, rPid, lPid)) {
    const list = vertEdges.get(curV);
    const nextE = visitedEdge[list[0]] === 0 ? list[0] : visitedEdge[list[1]] === 0 ? list[1] : -1;
    if (nextE === -1) break;
    visitedEdge[nextE] = 1;
    curV = edgeU[nextE] === curV ? edgeV[nextE] : edgeU[nextE];
    fwdVerts.push(curV);
  }

  // Trace backward from edgeU[startEdge]
  const bwdVerts = [];
  curV = edgeU[startEdge];
  while (!isJunction(curV, rPid, lPid)) {
    const list = vertEdges.get(curV);
    const nextE = visitedEdge[list[0]] === 0 ? list[0] : visitedEdge[list[1]] === 0 ? list[1] : -1;
    if (nextE === -1) break;
    visitedEdge[nextE] = 1;
    curV = edgeU[nextE] === curV ? edgeV[nextE] : edgeU[nextE];
    bwdVerts.push(curV);
  }

  const pts = [];
  for (let i = bwdVerts.length - 1; i >= 0; i--) {
    pts.push(vertexXY(bwdVerts[i]));
  }
  for (let i = 0; i < fwdVerts.length; i++) {
    pts.push(vertexXY(fwdVerts[i]));
  }

  const simp = simplifyArc(pts, DP_TOLERANCE);
  const arcIdx = arcs.length;
  arcs.push({ a: lPid, b: rPid, pts: simp });
  return arcIdx;
}

for (let i = 0; i < numEdges; i++) {
  if (visitedEdge[i] === 0) {
    traceArcFrom(i);
  }
}
console.log(`    Stitched ${arcs.length.toLocaleString()} unique shared arcs.`);

// Free heavy pixel/edge buffers
vertEdges.clear();

// Map each landable province -> list of directed arcs { arcIdx, fwd }
// For province pid:
// - If arc.b === pid: use arc FORWARD (pid is on RIGHT -> CW in y-down -> CCW in geo y-up)
// - If arc.a === pid: use arc REVERSED (pid is on RIGHT!)
const provArcs = new Map();
function addProvArc(pid, arcIdx, fwd) {
  let list = provArcs.get(pid);
  if (list === undefined) {
    list = [{ arcIdx, fwd }];
    provArcs.set(pid, list);
  } else {
    list.push({ arcIdx, fwd });
  }
}
for (let i = 0; i < arcs.length; i++) {
  const arc = arcs[i];
  if (arc.b > 0) addProvArc(arc.b, i, true);
  if (arc.a > 0) addProvArc(arc.a, i, false);
}

// Assemble closed rings for every landable province
console.log('4/5 Assembling GeoJSON polygons & border lines...');
const provFeatures = [];
let multiPolyCount = 0;

function stitchRings(dirArcs) {
  const used = new Uint8Array(dirArcs.length);
  const byStart = new Map();
  for (let i = 0; i < dirArcs.length; i++) {
    const { arcIdx, fwd } = dirArcs[i];
    const pts = arcs[arcIdx].pts;
    const sPt = fwd ? pts[0] : pts[pts.length - 1];
    const key = sPt[1] * VSTRIDE + sPt[0];
    let list = byStart.get(key);
    if (list === undefined) {
      list = [i];
      byStart.set(key, list);
    } else {
      list.push(i);
    }
  }

  const rings = [];
  for (let i = 0; i < dirArcs.length; i++) {
    if (used[i]) continue;
    const coords = [];
    let cur = i;
    let startKey = -1;
    let guard = 0;
    while (cur !== -1 && guard++ < dirArcs.length + 5) {
      used[cur] = 1;
      const { arcIdx, fwd } = dirArcs[cur];
      const pts = arcs[arcIdx].pts;
      if (coords.length === 0) {
        const sPt = fwd ? pts[0] : pts[pts.length - 1];
        startKey = sPt[1] * VSTRIDE + sPt[0];
        if (fwd) {
          for (let k = 0; k < pts.length; k++) coords.push(pts[k]);
        } else {
          for (let k = pts.length - 1; k >= 0; k--) coords.push(pts[k]);
        }
      } else {
        // skip first point (shared with previous end)
        if (fwd) {
          for (let k = 1; k < pts.length; k++) coords.push(pts[k]);
        } else {
          for (let k = pts.length - 2; k >= 0; k--) coords.push(pts[k]);
        }
      }
      const endPt = coords[coords.length - 1];
      const endKey = endPt[1] * VSTRIDE + endPt[0];
      if (endKey === startKey) break;
      const cands = byStart.get(endKey);
      cur = -1;
      if (cands) {
        for (const c of cands) {
          if (!used[c]) {
            cur = c;
            break;
          }
        }
      }
    }
    if (coords.length >= 4) {
      // Ensure closed
      const f = coords[0];
      const l = coords[coords.length - 1];
      if (f[0] !== l[0] || f[1] !== l[1]) coords.push([f[0], f[1]]);
      rings.push(coords);
    }
  }
  return rings;
}

for (const [pid, dirArcs] of provArcs.entries()) {
  const rings = stitchRings(dirArcs);
  if (rings.length === 0) continue;

  const outers = [];
  const holes = [];
  for (const r of rings) {
    const area = signedArea(r);
    // In y-down image coords, CW outer rings have negative signed area from this shoelace formula
    if (area < 0) outers.push({ ring: r, area: -area, holes: [] });
    else if (area > 0) holes.push({ ring: r, area });
  }

  // Assign each hole to smallest enclosing outer ring
  for (const h of holes) {
    const [px, py] = h.ring[0];
    let best = null;
    for (const o of outers) {
      if (best && o.area >= best.area) continue;
      if (pointInRing(px, py, o.ring)) {
        best = o;
      }
    }
    if (best) best.holes.push(h.ring);
  }

  if (outers.length === 0) continue;

  const toGeoRing = (r) => r.map(([x, y]) => pxToLonLat(x, y, width, height));

  let geometry;
  if (outers.length === 1) {
    geometry = {
      type: 'Polygon',
      coordinates: [toGeoRing(outers[0].ring), ...outers[0].holes.map(toGeoRing)],
    };
  } else {
    multiPolyCount++;
    geometry = {
      type: 'MultiPolygon',
      coordinates: outers.map((o) => [toGeoRing(o.ring), ...o.holes.map(toGeoRing)]),
    };
  }

  provFeatures.push({
    type: 'Feature',
    id: pid,
    properties: { pid },
    geometry,
  });
}

// Build border LineString features with precomputed same-group flags & shifted parent keys
const borderFeatures = [];
for (let i = 0; i < arcs.length; i++) {
  const arc = arcs[i];
  const a = arc.a;
  const b = arc.b;
  const coast = a === 0 || b === 0 ? 1 : 0;
  const pa = a > 0 ? provData.provinces[String(a)] : null;
  const pb = b > 0 ? provData.provinces[String(b)] : null;

  const props = {
    a,
    b,
    co: coast,
    sd: !coast && pa.d && pa.d === pb.d ? 1 : 0,
    sk: !coast && pa.k && pa.k === pb.k ? 1 : 0,
    se: !coast && pa.e && pa.e === pb.e ? 1 : 0,
    sh: !coast && pa.h && pa.h === pb.h ? 1 : 0,
    sld: !coast && pa.hld && pa.hld === pb.hld ? 1 : 0,
    sst: !coast && pa.hist && pa.hist === pb.hist ? 1 : 0,
    md: !coast && pa.mpeD && pa.mpeD === pb.mpeD ? 1 : 0,
    mk: !coast && pa.mpeK && pa.mpeK === pb.mpeK ? 1 : 0,
    me: !coast && pa.mpeE && pa.mpeE === pb.mpeE ? 1 : 0,
    mh: !coast && (pa.mpeH ?? pa.mpeE) && (pa.mpeH ?? pa.mpeE) === (pb.mpeH ?? pb.mpeE) ? 1 : 0,
    ad: pa?.d ?? '',
    ak: pa?.k ?? '',
    ae: pa?.e ?? '',
    ah: pa?.h ?? '',
    bd: pb?.d ?? '',
    bk: pb?.k ?? '',
    be: pb?.e ?? '',
    bh: pb?.h ?? '',
  };

  borderFeatures.push({
    type: 'Feature',
    properties: props,
    geometry: {
      type: 'LineString',
      coordinates: arc.pts.map(([x, y]) => pxToLonLat(x, y, width, height)),
    },
  });
}

console.log(
  `    Built ${provFeatures.length.toLocaleString()} province polygons (${multiPolyCount} multipolygons) and ${borderFeatures.length.toLocaleString()} border arcs.`
);

// Slice into MVT vector tiles with geojson-vt + vt-pbf
console.log(`5/5 Slicing MVT vector tiles (z=${MIN_ZOOM}..${MAX_ZOOM}) & writing PMTiles v3...`);
const provIdx = new geojsonvt(
  { type: 'FeatureCollection', features: provFeatures },
  {
    maxZoom: MAX_ZOOM,
    indexMaxZoom: MAX_ZOOM,
    indexMaxPoints: 0,
    extent: EXTENT,
    tolerance: 2,
    buffer: 64,
    solidChildren: true,
  }
);
const borderIdx = new geojsonvt(
  { type: 'FeatureCollection', features: borderFeatures },
  {
    maxZoom: MAX_ZOOM,
    indexMaxZoom: MAX_ZOOM,
    indexMaxPoints: 0,
    extent: EXTENT,
    tolerance: 2,
    buffer: 64,
  }
);

// Collect all non-empty tile coordinates across both indices
const tileCoords = new Map();
function addCoord(z, x, y) {
  const key = `${z}/${x}/${y}`;
  if (!tileCoords.has(key)) tileCoords.set(key, [z, x, y]);
}
for (let z = MIN_ZOOM; z <= MAX_ZOOM; z++) {
  const maxDim = 1 << z;
  for (let x = 0; x < maxDim; x++) {
    for (let y = 0; y < maxDim; y++) {
      const pt = provIdx.getTile(z, x, y);
      const bt = borderIdx.getTile(z, x, y);
      if ((pt && pt.features.length > 0) || (bt && bt.features.length > 0)) {
        addCoord(z, x, y);
      }
    }
  }
}

const packedTiles = [];
for (const [z, x, y] of tileCoords.values()) {
  const layers = {};
  const pt = provIdx.getTile(z, x, y);
  if (pt && pt.features.length > 0) layers.provinces = pt;
  const bt = borderIdx.getTile(z, x, y);
  if (bt && bt.features.length > 0) layers.borders = bt;

  const pbf = vtpbf.fromGeojsonVt(layers, { version: 2, extent: EXTENT });
  packedTiles.push({
    tileId: zxyToTileId(z, x, y),
    data: Buffer.from(pbf),
  });
}

const metadata = {
  name: 'MPE 867 Provinces Vector Tiles',
  format: 'pbf',
  type: 'overlay',
  vector_layers: [
    { id: 'provinces', fields: { pid: 'Number' } },
    {
      id: 'borders',
      fields: {
        a: 'Number',
        b: 'Number',
        co: 'Number',
        sd: 'Number',
        sk: 'Number',
        se: 'Number',
        sh: 'Number',
        sld: 'Number',
        sst: 'Number',
        md: 'Number',
        mk: 'Number',
        me: 'Number',
        mh: 'Number',
        ad: 'String',
        ak: 'String',
        ae: 'String',
        ah: 'String',
        bd: 'String',
        bk: 'String',
        be: 'String',
        bh: 'String',
      },
    },
  ],
};

writePmtilesV3(OUT_PMTILES, packedTiles, metadata, MIN_ZOOM, MAX_ZOOM);
const stat = fs.statSync(OUT_PMTILES);
console.log(
  `    Wrote ${packedTiles.length.toLocaleString()} tiles -> ${OUT_PMTILES} (${(stat.size / (1024 * 1024)).toFixed(2)} MB)`
);
console.timeEnd('total');
