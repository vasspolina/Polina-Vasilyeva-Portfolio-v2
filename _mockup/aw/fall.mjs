// Alexander Wang packs: the fall, worked out once and baked. Plain rigid boxes, impulses at sampled points.
//   node _mockup/aw/fall.mjs [seed]   -> assets/alexander-wang/flats/fall.json  (read by js/aw-flats.js)
import fs from "fs"; import path from "path"; import { fileURLToPath } from "url";
let seed = +(process.argv[2] || 7); const rnd = () => { seed = (seed * 1664525 + 1013904223) >>> 0; return seed / 4294967296; }, U = (a, b) => a + (b - a) * rnd();
// kind: size in inches as it collides (thin packs a little thicker than drawn)
const KIND = { racer: [8.25, 9.75, 2.69], crew: [8.25, 9.75, 2.69], tray: [9.75, 2.69, 8.25], vneck: [5.45, 6.5, 2.7], tri: [5.45, 6.5, 2.7], carton: [3.75, 10.2, 3.75], boxer: [6.2, 10, 1.8], tag: [7.6, 10.6, .7], tank: [8, 9.5, .7] };
const MIX = ["racer", "carton", "crew", "vneck", "tray", "boxer", "tank", "tri", "carton", "tag", "racer", "vneck", "boxer", "crew", "tri", "carton", "tray", "tank"];
const N = +(process.argv[3] || 38), W = 24, ZB = -6.5, ZF = 4.5, FPS = 30, SECS = 6, SUB = 12, G = -95;
const add = (a, b) => [a[0] + b[0], a[1] + b[1], a[2] + b[2]], sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]], mul = (a, k) => [a[0] * k, a[1] * k, a[2] * k], dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2], cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]], len = a => Math.hypot(...a);
const qmul = (a, b) => [a[3] * b[0] + a[0] * b[3] + a[1] * b[2] - a[2] * b[1], a[3] * b[1] - a[0] * b[2] + a[1] * b[3] + a[2] * b[0], a[3] * b[2] + a[0] * b[1] - a[1] * b[0] + a[2] * b[3], a[3] * b[3] - a[0] * b[0] - a[1] * b[1] - a[2] * b[2]];
const axes = q => { const [x, y, z, w] = q; return [[1 - 2 * (y * y + z * z), 2 * (x * y + z * w), 2 * (x * z - y * w)], [2 * (x * y - z * w), 1 - 2 * (x * x + z * z), 2 * (y * z + x * w)], [2 * (x * z + y * w), 2 * (y * z - x * w), 1 - 2 * (x * x + y * y)]]; };
const turn = (ax, a) => { const s = Math.sin(a / 2); return [ax[0] * s, ax[1] * s, ax[2] * s, Math.cos(a / 2)]; };
const B = [];
for (let i = 0; i < N; i++) {
  const kind = MIX[i % MIX.length], s = KIND[kind], h = s.map(v => v / 2), m = s[0] * s[1] * s[2] * .01 + .4, P = [];
  const st = [-1, -.5, 0, .5, 1]; for (const a of st) for (const b of st) for (const c of st) if ([a, b, c].filter(v => Math.abs(v) === 1).length >= 2 || (Math.abs(a) + Math.abs(b) + Math.abs(c) === 1)) P.push([a * h[0], b * h[1], c * h[2]]);
  let q = qmul(turn([0, 1, 0], U(-.5, .5)), turn([0, 0, 1], U(-1.1, 1.1))); q = qmul(turn([1, 0, 0], kind === "tray" ? U(.6, 1.2) : U(-.5, .2)), q);
  B.push({ kind, h, P, im: 1 / m, ii: [3 / (m * (h[1] ** 2 + h[2] ** 2)), 3 / (m * (h[0] ** 2 + h[2] ** 2)), 3 / (m * (h[0] ** 2 + h[1] ** 2))], x: [((i * 7) % 10 - 4.5) * 4.6 + U(-1, 1), 26 + Math.floor(i / 5) * 11 + U(0, 5), U(ZB + 4, ZF - 4)], q, v: [0, -22, 0], w: [U(-2, 2), U(-2, 2), U(-3, 3)], r: len(h) });
}
const Iinv = (b, t) => { let o = [0, 0, 0]; for (let k = 0; k < 3; k++) o = add(o, mul(b.R[k], dot(t, b.R[k]) * b.ii[k])); return o; };
const PL = [[[0, 1, 0], 0], [[1, 0, 0], -W], [[-1, 0, 0], -W], [[0, .12, .9928], ZB], [[0, 0, -1], -ZF]];
const dt = 1 / FPS / SUB, F = [];
for (let f = 0; f < FPS * SECS; f++) {
  F.push(B.map(b => [...b.x, ...b.q]));
  for (let z = 0; z < SUB; z++) {
    const late = f / (FPS * SECS);
    for (const b of B) { b.v[1] += G * dt; const d = 1 - dt * (late > .7 ? 5 : .5); b.v = mul(b.v, d); b.w = mul(b.w, 1 - dt * (late > .7 ? 7 : 1.4)); b.R = axes(b.q); b.W = b.P.map(p => add(b.x, add(mul(b.R[0], p[0]), add(mul(b.R[1], p[1]), mul(b.R[2], p[2]))))); }
    const C = [];
    for (const b of B) for (const [n, d] of PL) { if (dot(n, b.x) - d > b.r) continue; for (const p of b.W) { const e = d - dot(n, p); if (e > 0) C.push({ a: b, b: null, n, p, e }); } }
    for (let i = 0; i < N; i++) for (let j = i + 1; j < N; j++) {
      if (len(sub(B[i].x, B[j].x)) > B[i].r + B[j].r) continue;
      for (const [a, b] of [[B[i], B[j]], [B[j], B[i]]]) for (const p of a.W) {
        const d = sub(p, b.x), l = b.R.map(r => dot(r, d)); let k = -1, e = 1e9; for (let q = 0; q < 3; q++) { const g = b.h[q] - Math.abs(l[q]); if (g < 0) { k = -1; e = -1; break; } if (g < e) { e = g; k = q; } }
        if (k < 0) continue;
        C.push({ a, b, n: mul(b.R[k], Math.sign(l[k]) || 1), p, e });
      }
    }
    for (const c of C) { c.ra = sub(c.p, c.a.x); c.rb = c.b && sub(c.p, c.b.x); const k = (r, o, n) => o ? o.im + dot(cross(Iinv(o, cross(r, n)), r), n) : 0; c.k = n => 1 / (k(c.ra, c.a, n) + k(c.rb, c.b, n)); c.mn = c.k(c.n); c.jn = 0; c.jt = [0, 0, 0]; c.bias = Math.min(14, .12 / dt * Math.max(0, c.e - .03)); }
    const push = (c, j) => { c.a.v = add(c.a.v, mul(j, c.a.im)); c.a.w = add(c.a.w, Iinv(c.a, cross(c.ra, j))); if (c.b) { c.b.v = sub(c.b.v, mul(j, c.b.im)); c.b.w = sub(c.b.w, Iinv(c.b, cross(c.rb, j))); } };
    const rel = c => { let v = add(c.a.v, cross(c.a.w, c.ra)); if (c.b) v = sub(v, add(c.b.v, cross(c.b.w, c.rb))); return v; };
    for (let it = 0; it < 12; it++) for (const c of C) {
      let v = rel(c), vn = dot(v, c.n), j = (c.bias - vn) * c.mn, o = c.jn; c.jn = Math.max(0, o + j); push(c, mul(c.n, c.jn - o));
      v = rel(c); const t = sub(v, mul(c.n, dot(v, c.n))), s = len(t); if (s > 1e-5) { const u = mul(t, 1 / s), lim = .45 * c.jn; let J = add(c.jt, mul(u, -s * c.k(u))); const L = len(J); if (L > lim) J = mul(J, lim / L); push(c, sub(J, c.jt)); c.jt = J; }
    }
    for (const b of B) { b.x = add(b.x, mul(b.v, dt)); const dq = qmul([...mul(b.w, dt / 2), 0], b.q); b.q = b.q.map((v, i) => v + dq[i]); const L = Math.hypot(...b.q); b.q = b.q.map(v => v / L); }
  }
}
const I = new Int16Array(F.length * N * 7); let n = 0; for (const f of F) for (const b of f) for (let k = 0; k < 7; k++) I[n++] = Math.max(-32767, Math.min(32767, Math.round(b[k] * (k < 3 ? 200 : 32000))));
fs.writeFileSync(path.join(path.dirname(fileURLToPath(import.meta.url)), "../../assets/alexander-wang/flats/" + (process.argv[4] || "fall") + ".json"), JSON.stringify({ fps: FPS, n: N, kinds: B.map(b => b.kind), data: Buffer.from(I.buffer).toString("base64") }));
// how deep the packs end up in each other, corners and edges, in inches
let deep = 0; for (const b of B) { b.R = axes(b.q); b.W = b.P.map(p => add(b.x, add(mul(b.R[0], p[0]), add(mul(b.R[1], p[1]), mul(b.R[2], p[2]))))); }
for (const a of B) for (const b of B) if (a !== b) for (let i = 0; i < a.W.length; i += 1) for (let j = i + 1; j < a.W.length; j += 3) { const p = mul(add(a.W[i], a.W[j]), .5), d = sub(p, b.x), g = Math.min(...b.R.map((r, q) => b.h[q] - Math.abs(dot(r, d)))); if (g > .5) deep++; }
console.log("seed", process.argv[2], "deep", deep, "speed", (B.reduce((s, b) => s + len(b.v), 0) / N).toFixed(3), "top", Math.max(...B.map(b => b.x[1])).toFixed(1), "out", B.filter(b => Math.abs(b.x[0]) > W + 2 || b.x[1] < -1 || b.x[2] > ZF + 2 || b.x[2] < ZB - 3).length);
