import fs from 'node:fs';
import path from 'node:path';

/*
 * Run with: npx tsx tools/render-exhibits.ts <output folder> [name prefix]
 * Writes 24-bit BMP files, which are then saved as JPEG in public/assets/exhibits.
 *
 * Evidence photographs. Each scene is a small signed-distance model lit by a flash
 * at the camera, then degraded to look like a third-generation copy of a print.
 */
export type SceneId = 'corridor' | 'booth' | 'ward' | 'canteen' | 'doorway' | 'terminal' | 'tank' | 'copier';

interface Hit {
  d: number;
  a: number;
}

type MapFn = (x: number, y: number, z: number, h: Hit) => void;

export interface Scene {
  cam: [number, number, number];
  look: [number, number, number];
  fov: number;
  flash: number;
  /** Light already in the room, by position. */
  ambient?: (x: number, y: number, z: number) => number;
  map: MapFn;
}

const { abs, max, min, sqrt, hypot, floor } = Math;

const put = (h: Hit, d: number, a: number) => {
  if (d < h.d) {
    h.d = d;
    h.a = a;
  }
};

function box(x: number, y: number, z: number, cx: number, cy: number, cz: number, hx: number, hy: number, hz: number, r = 0.01) {
  const dx = abs(x - cx) - hx;
  const dy = abs(y - cy) - hy;
  const dz = abs(z - cz) - hz;
  const ox = max(dx, 0);
  const oy = max(dy, 0);
  const oz = max(dz, 0);
  return sqrt(ox * ox + oy * oy + oz * oz) + min(max(dx, max(dy, dz)), 0) - r;
}

function capsule(x: number, y: number, z: number, ax: number, ay: number, az: number, bx: number, by: number, bz: number, r: number) {
  const bax = bx - ax;
  const bay = by - ay;
  const baz = bz - az;
  const pax = x - ax;
  const pay = y - ay;
  const paz = z - az;
  const t = min(1, max(0, (pax * bax + pay * bay + paz * baz) / (bax * bax + bay * bay + baz * baz)));
  return hypot(pax - bax * t, pay - bay * t, paz - baz * t) - r;
}

const smin = (a: number, b: number, k: number) => {
  const h = max(k - abs(a - b), 0) / k;
  return min(a, b) - h * h * k * 0.25;
};

/** A standing person, arms at the sides. */
function person(x: number, y: number, z: number, px: number, pz: number, s = 1) {
  const X = (x - px) / s;
  const Y = y / s;
  const Z = (z - pz) / s;
  if (hypot(X, Z) > 1.2) return (hypot(X, Z) - 0.8) * s;
  const ax = abs(X);
  let d = hypot(X * 1.12, (Y - 1.66) * 0.86, Z) - 0.105;
  d = smin(d, capsule(X, Y, Z, 0, 1.4, 0, 0, 1.52, 0, 0.05), 0.05);
  d = smin(d, box(X, Y, Z, 0, 1.18, 0, 0.13, 0.22, 0.04, 0.07), 0.1);
  d = smin(d, capsule(ax, Y, Z, 0.23, 1.36, 0, 0.27, 0.78, 0.01, 0.045), 0.06);
  d = smin(d, capsule(ax, Y, Z, 0.09, 0.9, 0, 0.09, 0.06, 0, 0.075), 0.07);
  return d * s * 0.8;
}

const tile = (u: number, v: number, size: number, base: number, line: number) => {
  const fu = abs((u / size) % 1);
  const fv = abs((v / size) % 1);
  if (fu < 0.03 || fu > 0.97 || fv < 0.03 || fv > 0.97) return line;
  return base - ((floor(u / size) * 7 + floor(v / size) * 13) & 3) * 0.02;
};

function room(x: number, y: number, z: number, h: Hit, w: number, ht: number, z0: number, z1: number, wall = 0.62) {
  put(h, y, tile(x + 50, z + 50, 0.3, 0.42, 0.2));
  put(h, ht - y, tile(x + 50, z + 50, 0.6, 0.6, 0.3));
  const wa = y < 1.05 ? wall * 0.72 : y < 1.09 ? 0.2 : wall;
  put(h, w - abs(x), wa);
  put(h, z1 - z, wa);
  put(h, z - z0, wa);
}

function chair(x: number, y: number, z: number, cx: number, cz: number, back: 1 | -1) {
  let d = box(x, y, z, cx, 0.45, cz, 0.2, 0.02, 0.2);
  d = min(d, box(x, y, z, cx, 0.78, cz + 0.2 * back, 0.19, 0.13, 0.012));
  d = min(d, capsule(abs(x - cx), y, z, 0.18, 0, cz + 0.19 * back, 0.18, 0.9, cz + 0.2 * back, 0.013));
  d = min(d, capsule(abs(x - cx), y, z, 0.18, 0, cz - 0.18 * back, 0.18, 0.45, cz - 0.17 * back, 0.013));
  return d;
}

/** figure: distance down the corridor at which a person stands; 0 for none. */
export function corridorScene(figure: number, second = false, flash = 5.5, litFrom = 99, level = 0.6): Scene {
  return {
    ambient: (_x, _y, z) => {
      const k = min(1, max(0, (z - litFrom) / 2.2));
      return level * k * k * (3 - 2 * k);
    },
    cam: [0.12, 1.55, 0],
    look: [-0.02, 1.35, 8],
    fov: 0.95,
    flash,
    map: (x, y, z, h) => {
      room(x, y, z, h, 1.15, 2.45, -1, 21);
      const zz = ((z + 1.6) % 3.4) - 1.7;
      const side = x < 0 ? -1 : 1;
      if (z > 0.5) {
        put(h, box(x, y, zz, 1.17 * side, 1.02, 0, 0.05, 1.03, 0.46), 0.3);
        put(h, box(x, y, zz, 1.1 * side, 1.0, 0.36, 0.03, 0.025, 0.05), 0.95);
        put(h, box(x, y, zz, 0, 2.45, 1.2, 0.3, 0.03, 0.55), 0.92);
      }
      put(h, box(x, y, z, 0, 1.05, 21, 0.5, 1.05, 0.06), 0.12);
      if (figure) put(h, person(x, y, z, 0.18, figure, 1.04), 0.035);
      if (second) put(h, person(x, y, z, -0.16, figure + 0.9, 1.04), 0.03);
    },
  };
}

const SCENES: Record<SceneId, Scene> = {
  corridor: corridorScene(0),
  booth: {
    cam: [0.75, 1.6, -1.35],
    look: [-0.15, 0.85, 1.2],
    fov: 1.0,
    flash: 2.6,
    map: (x, y, z, h) => {
      room(x, y, z, h, 1.25, 2.2, -1.6, 1.75, 0.36);
      put(h, box(x, y, z, 0, 1.25, 1.74, 0.95, 0.42, 0.02), 0.03);
      put(h, box(x, y, z, 0, 0.8, 1.7, 1.02, 0.03, 0.05), 0.7);
      put(h, box(x, y, z, 0, 1.7, 1.7, 1.02, 0.03, 0.05), 0.7);
      put(h, chair(x, y, z, 0, 0.95, -1), 0.8);
      if (z > 1.68 && y > 1.12 && y < 1.36 && abs(x) < 0.9) {
        const g = ((x + 1) / 0.055) % 6;
        if (g < 5 && g % 1 < 0.28) h.a = 0.75;
      }
    },
  },
  ward: {
    cam: [1.5, 1.6, -0.6],
    look: [-0.6, 0.6, 3.6],
    fov: 1.0,
    flash: 4.4,
    map: (x, y, z, h) => {
      room(x, y, z, h, 2.4, 2.8, -1.2, 9);
      const zz = z < 0.4 || z > 8 ? 9 : ((z - 0.4) % 1.9) - 0.95;
      put(h, box(x, y, zz, -1.3, 0.55, 0, 0.95, 0.08, 0.42, 0.03), 0.86);
      put(h, box(x, y, zz, -1.3, 0.38, 0, 0.98, 0.03, 0.44), 0.3);
      put(h, box(x, y, zz, -2.02, 0.7, 0, 0.16, 0.05, 0.28, 0.04), 0.95);
      const az = abs(zz);
      put(h, capsule(x, y, az, -0.35, 0, 0.43, -0.35, 0.86, 0.43, 0.017), 0.8);
      put(h, capsule(x, y, az, -2.25, 0, 0.43, -2.25, 1.05, 0.43, 0.017), 0.8);
      put(h, capsule(x, y, az, -0.35, 0.84, 0.43, -1.6, 0.84, 0.43, 0.013), 0.8);
      put(h, box(x, y, zz, -1.05, 0.645, 0, 0.035, 0.012, 0.46), 0.1);
      put(h, box(x, y, zz, -1.75, 0.645, 0, 0.035, 0.012, 0.46), 0.1);
      put(h, box(x, y, az, -1.05, 0.42, 0.5, 0.035, 0.2, 0.008), 0.1);
      put(h, capsule(x, y, zz, -2.1, 0, 0.7, -2.1, 1.75, 0.7, 0.014), 0.8);
      put(h, box(x, y, zz, -2.1, 1.6, 0.62, 0.05, 0.12, 0.03, 0.02), 0.9);
    },
  },
  canteen: {
    cam: [0.9, 1.75, -0.4],
    look: [-0.35, 0.6, 5],
    fov: 1.0,
    flash: 4.8,
    map: (x, y, z, h) => {
      room(x, y, z, h, 3.4, 2.7, -1.4, 15);
      const xx = abs(abs(x) - 1.35);
      put(h, box(x, y, z, x < 0 ? -1.35 : 1.35, 0.74, 7, 0.4, 0.02, 6.3), 0.7);
      const zz = z < 0.7 || z > 13.3 ? 5 : ((z - 0.7) % 0.6) - 0.3;
      put(h, max(hypot(xx - 0.2, zz) - 0.115, abs(y - 0.78) - 0.012), 0.98);
      put(h, hypot(xx - 0.2, (y - 0.795) * 1.6, zz) - 0.045, 0.6);
      put(h, max(hypot(xx - 0.06, zz - 0.17) - 0.035, abs(y - 0.81) - 0.045), 0.95);
      put(h, box(xx, y, zz, 0.62, 0.45, 0, 0.16, 0.015, 0.17), 0.3);
      put(h, box(xx, y, zz, 0.79, 0.72, 0, 0.012, 0.16, 0.16), 0.3);
    },
  },
  doorway: {
    cam: [0.55, 1.45, -4.6],
    look: [0, 1.35, 0.5],
    fov: 0.8,
    flash: 5.2,
    map: (x, y, z, h) => {
      put(h, y + 0.02 * Math.sin(x * 5) * Math.sin(z * 4), 0.22);
      const plank = abs((y / 0.17) % 1) < 0.08 ? 0.2 : 0.5;
      const front = max(abs(z - 0.3) - 0.1, -max(abs(x) - 0.62, y - 2.25));
      put(h, max(front, y - 4.5), plank);
      put(h, box(abs(x), y, z, 0.68, 1.15, 0.18, 0.05, 1.18, 0.04), 0.78);
      put(h, box(x, y, z, 0, 2.36, 0.18, 0.78, 0.07, 0.05), 0.78);
      put(h, box(x, y, z, 0, 0.06, -0.15, 0.95, 0.06, 0.3), 0.45);
      put(h, 5 - z, 0.03);
      put(h, person(x, y - 0.12, z, 0.03, 0.22, 1.02), 0.13);
    },
  },
  terminal: {
    cam: [0.95, 1.5, -1.5],
    look: [-0.1, 0.8, 0.9],
    fov: 0.95,
    flash: 2.8,
    map: (x, y, z, h) => {
      room(x, y, z, h, 1.9, 2.5, -2, 1.75);
      put(h, box(x, y, z, 0, 0.72, 1.2, 0.95, 0.02, 0.42), 0.62);
      put(h, box(abs(x), y, z, 0.88, 0.36, 1.2, 0.03, 0.36, 0.38), 0.35);
      put(h, box(x, y, z, 0, 1.02, 1.32, 0.23, 0.19, 0.2, 0.03), 0.8);
      put(h, box(x, y, z, 0, 1.03, 1.105, 0.18, 0.14, 0.015), 0.03);
      const key = abs((x / 0.034) % 1) < 0.2 || abs((z / 0.034) % 1) < 0.2;
      put(h, box(x, y, z, 0, 0.755, 0.93, 0.23, 0.014, 0.075), key ? 0.2 : 0.85);
      put(h, chair(x, y, z, 0, 0.42, -1), 0.25);
      put(h, max(hypot(x - 0.5, z - 1.05) - 0.045, abs(y - 0.8) - 0.06), 0.97);
      put(h, box(x, y, z, -0.55, 0.76, 1.1, 0.12, 0.02, 0.16), 0.95);
    },
  },
  tank: {
    cam: [1.6, 1.85, -2.1],
    look: [-0.1, 0.5, 0.7],
    fov: 0.95,
    flash: 3.6,
    map: (x, y, z, h) => {
      room(x, y, z, h, 2.5, 2.6, -2.6, 2.4, 0.5);
      const outer = box(x, y, z, 0, 0.5, 0.8, 1.2, 0.48, 0.6, 0.05);
      const inner = box(x, y, z, 0, 0.75, 0.8, 1.1, 0.6, 0.5, 0.05);
      put(h, max(outer, -inner), 0.85);
      put(h, box(x, y, z, 0, 0.3, 0.8, 1.1, 0.42, 0.5), 0.02);
      put(h, box(x, y, z, 0, 1.55, 1.5, 1.22, 0.55, 0.05, 0.03), 0.8);
      put(h, capsule(x, y, z, 1.7, 0, 1.6, 1.7, 2.6, 1.6, 0.05), 0.4);
      put(h, capsule(x, y, z, 1.25, 0.2, 1.2, 1.7, 0.2, 1.6, 0.03), 0.4);
      put(h, max(hypot(x + 0.5, z + 0.35) - 0.09, abs(y - 0.004) - 0.004), 0.05);
      put(h, max(hypot(x + 0.2, z + 0.75) - 0.06, abs(y - 0.004) - 0.004), 0.06);
    },
  },
  copier: {
    cam: [1.0, 1.65, -1.7],
    look: [-0.15, 0.55, 0.8],
    fov: 0.95,
    flash: 3,
    map: (x, y, z, h) => {
      room(x, y, z, h, 1.7, 2.45, -2.1, 1.5);
      put(h, box(x, y, z, -0.1, 0.5, 1.0, 0.75, 0.5, 0.36, 0.03), 0.72);
      put(h, box(x, y, z, -0.1, 1.05, 1.0, 0.4, 0.012, 0.3), 0.05);
      const Y = y - 1.05;
      const Z = z - 1.32;
      put(h, box(x, Y * 0.42 - Z * 0.91, Y * 0.91 + Z * 0.42, -0.1, 0, 0.32, 0.42, 0.03, 0.32), 0.5);
      put(h, box(x, y, z, 0.5, 1.05, 0.78, 0.13, 0.015, 0.09), 0.2);
      if (y < 0.05) {
        for (let i = 0; i < 9; i += 1) {
          const cx = -0.9 + ((i * 37) % 19) / 10;
          const cz = -0.5 + ((i * 53) % 11) / 11;
          put(h, box(x, y, z, cx, 0.004 + i * 0.001, cz, 0.105, 0.002, 0.148, 0.001), 0.98);
          const ox = (x - cx) / 0.06;
          const oz = (z - cz) / 0.085;
          if (h.a > 0.97 && ox * ox + oz * oz < 1) h.a = 0.12;
        }
      } else put(h, y - 0.03, 0.42);
    },
  },
};

function render(scene: Scene, w: number, hgt: number): Float32Array {
  const out = new Float32Array(w * hgt);
  const [ox, oy, oz] = scene.cam;
  let fx = scene.look[0] - ox;
  let fy = scene.look[1] - oy;
  let fz = scene.look[2] - oz;
  const fl = hypot(fx, fy, fz);
  fx /= fl;
  fy /= fl;
  fz /= fl;
  const rl = hypot(fz, fx);
  const rx = fz / rl;
  const rz = -fx / rl;
  const ux = fy * rz;
  const uy = fz * rx - fx * rz;
  const uz = -fy * rx;
  const h: Hit = { d: 0, a: 0 };
  const at = (x: number, y: number, z: number) => {
    h.d = 1e9;
    h.a = 0;
    scene.map(x, y, z, h);
    return h.d;
  };
  for (let j = 0; j < hgt; j += 1) {
    for (let i = 0; i < w; i += 1) {
      const u = ((i + 0.5) / w - 0.5) * 2 * scene.fov;
      const v = (0.5 - (j + 0.5) / hgt) * 2 * scene.fov * (hgt / w);
      let dx = fx + rx * u - ux * v;
      let dy = fy + uy * v;
      let dz = fz + rz * u - uz * v;
      const l = hypot(dx, dy, dz);
      dx /= l;
      dy /= l;
      dz /= l;
      let t = 0.02;
      let hit = false;
      for (let s = 0; s < 90 && t < 24; s += 1) {
        const d = at(ox + dx * t, oy + dy * t, oz + dz * t);
        if (d < 0.0015 * (1 + t)) {
          hit = true;
          break;
        }
        t += d * 0.92;
      }
      if (!hit) continue;
      const px = ox + dx * t;
      const py = oy + dy * t;
      const pz = oz + dz * t;
      const e = 0.003;
      const d0 = at(px, py, pz);
      const alb = h.a;
      let nx = at(px + e, py, pz) - d0;
      let ny = at(px, py + e, pz) - d0;
      let nz = at(px, py, pz + e) - d0;
      const nl = hypot(nx, ny, nz) || 1;
      nx /= nl;
      ny /= nl;
      nz /= nl;
      const facing = max(0, -(nx * dx + ny * dy + nz * dz));
      const amb = scene.ambient ? scene.ambient(px, py, pz) : 0;
      const lamp = alb === 0.92 ? amb * 1.6 : 0;
      const fall = (scene.flash * scene.flash) / (scene.flash * scene.flash * 0.35 + t * t * 0.75);
      const edge = 1 - 0.38 * (u * u + v * v);
      out[j * w + i] = alb * (0.25 + 0.75 * facing) * fall * edge * 0.62 + facing ** 60 * 0.3 * fall * alb + alb * amb * (0.45 + 0.55 * max(abs(ny), abs(nx) * 0.7)) + lamp;
    }
  }
  return out;
}

export interface Look {
  /** 'copy' is a harsh photocopy; 'film' keeps mid-tones. */
  look: 'copy' | 'film';
  seed: number;
  brightness?: number;
}

/** Returns 8-bit grey pixels at twice the render size, with grain and dust. */
export function paintScene(scene: Scene | SceneId, w: number, h: number, { look, seed, brightness = 1 }: Look): { width: number; height: number; data: Uint8Array } {
  const lum = render(typeof scene === 'string' ? SCENES[scene] : scene, w, h);
  const W = w * 2;
  const H = h * 2;
  const data = new Uint8Array(W * H);
  let s = seed || 1;
  const rnd = () => {
    s = (Math.imul(s, 1664525) + 1013904223) >>> 0;
    return s / 4294967296;
  };
  const sample = (x: number, y: number) => {
    const x0 = min(w - 1, max(0, floor(x)));
    const y0 = min(h - 1, max(0, floor(y)));
    const x1 = min(w - 1, x0 + 1);
    const y1 = min(h - 1, y0 + 1);
    const tx = x - floor(x);
    const ty = y - floor(y);
    return (lum[y0 * w + x0] * (1 - tx) + lum[y0 * w + x1] * tx) * (1 - ty) + (lum[y1 * w + x0] * (1 - tx) + lum[y1 * w + x1] * tx) * ty;
  };
  for (let y = 0; y < H; y += 1) {
    const band = look === 'copy' && rnd() < 0.012 ? 0.1 : 0;
    for (let x = 0; x < W; x += 1) {
      let v = sample(x / 2 - 0.25, y / 2 - 0.25) * brightness;
      v = v ** 0.75 + (rnd() - 0.5) * (look === 'copy' ? 0.28 : 0.12);
      if (look === 'copy') {
        v = (v - 0.4) * 1.6 + 0.44 + band;
        if (rnd() < 0.0012) v = 1;
        if (rnd() < 0.0008) v = 0;
        v = 0.07 + 0.88 * min(1, max(0, v));
      }
      const c = 255 * min(1, max(0, v));
      data[y * W + x] = c;
    }
  }
  return { width: W, height: H, data };
}

const out = process.argv[2];
const only = process.argv[3] ?? '';
fs.mkdirSync(out, { recursive: true });

function writeBmp(name: string, { width, height, data }: { width: number; height: number; data: Uint8Array }) {
  const row = Math.ceil((width * 3) / 4) * 4;
  const buf = Buffer.alloc(54 + row * height);
  buf.write('BM');
  buf.writeUInt32LE(buf.length, 2);
  buf.writeUInt32LE(54, 10);
  buf.writeUInt32LE(40, 14);
  buf.writeInt32LE(width, 18);
  buf.writeInt32LE(height, 22);
  buf.writeUInt16LE(1, 26);
  buf.writeUInt16LE(24, 28);
  for (let y = 0; y < height; y += 1) {
    for (let x = 0; x < width; x += 1) buf.fill(data[(height - 1 - y) * width + x], 54 + y * row + x * 3, 54 + y * row + x * 3 + 3);
  }
  fs.writeFileSync(path.join(out, name + '.bmp'), buf);
}

const copy = (seed: number, brightness = 1.35): Look => ({ look: 'copy', seed, brightness });
const film = (seed: number): Look => ({ look: 'film', seed });

const EXHIBITS: [string, Scene | SceneId, Look][] = [
  ['booth', 'booth', copy(3, 1.6)],
  ['ward', 'ward', copy(4, 1.5)],
  ['canteen', 'canteen', copy(5, 1.5)],
  ['doorway', 'doorway', copy(6, 1.6)],
  ['terminal', 'terminal', copy(7, 1.6)],
  ['tank', 'tank', copy(8, 1.3)],
  ['copier', 'copier', copy(9, 1.5)],
  ['corridor-empty', corridorScene(0, false, 4, 7), copy(10, 1.1)],
  ['corridor-one', corridorScene(8, false, 3, 9.5), copy(11, 1.1)],
  ['corridor-two', corridorScene(8, true, 3, 10.2), copy(12, 1.1)],
  ['corridor-far', corridorScene(17, false, 4, 7), copy(10, 1.1)],
];
for (const [name, scene, look] of EXHIBITS) if (name.startsWith(only)) writeBmp(name, paintScene(scene, 440, 310, look));

const OPENING: Scene[] = [
  corridorScene(0, false, 1.1, 2.5, 0.5),
  corridorScene(18, false, 1.0, 4, 0.5),
  corridorScene(12, false, 0.9, 8, 0.5),
  corridorScene(7, false, 0.7, 7.4, 0.42),
  corridorScene(3.4, false, 0.5, 4.2, 0.3),
  corridorScene(1.05, false, 0.32, 1.8, 0.2),
];
if ('opening'.startsWith(only)) OPENING.forEach((scene, i) => writeBmp('opening-' + i, paintScene(scene, 560, 315, film(40 + i))));
