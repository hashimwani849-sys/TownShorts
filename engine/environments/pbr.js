// PBR surface library: assets/textures/pbr/<name>/{diff,nor,rough}.jpg (Poly Haven CC0), listed in assets/textures/pbr/index.json
//   { "<name>": { "size": <metres one tile covers>, "rough": true|false (has a roughness map) } }
// preloadPBR() loads everything once at init; pbrMat() is then synchronous, like mat() in sets.js.
import * as THREE from 'three';

const LIB = {};
let INDEX = {};
const load = (url) =>
  new Promise((ok) =>
    new THREE.TextureLoader().load(url, ok, undefined, () => {
      console.warn('pbr: cannot load ' + url);
      ok(null);
    }),
  );

export async function preloadPBR(names) {
  try {
    INDEX = await (await fetch('/assets/textures/pbr/index.json')).json();
  } catch (e) {
    INDEX = {};
  }
  for (const n of names ? names.filter((n) => INDEX[n]) : Object.keys(INDEX)) {
    if (LIB[n]) continue;
    const d = `/assets/textures/pbr/${n}/`,
      [diff, nor, rough] = await Promise.all([
        load(d + 'diff.jpg'),
        load(d + 'nor.jpg'),
        INDEX[n].rough === false ? null : load(d + 'rough.jpg'),
      ]);
    if (diff) diff.colorSpace = THREE.SRGBColorSpace;
    LIB[n] = { diff, nor, rough, size: INDEX[n].size || 2 };
  }
}
export const pbrNames = () => Object.keys(INDEX);
export const hasPBR = (n) => !!LIB[n];
// Procedural PBR + classic Roblox Studs textures when disk PBR packs are absent
const PROC = {};
function makeTex(N, draw, srgb = false) {
  const cv = document.createElement('canvas');
  cv.width = cv.height = N;
  draw(cv.getContext('2d'), N);
  const t = new THREE.CanvasTexture(cv);
  if (srgb) t.colorSpace = THREE.SRGBColorSpace;
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  return t;
}
function heightToNormal(h, N, str = 3.2) {
  const cv = document.createElement('canvas');
  cv.width = cv.height = N;
  const g = cv.getContext('2d');
  const im = g.createImageData(N, N);
  for (let y = 0; y < N; y++) {
    for (let x = 0; x < N; x++) {
      const i = y * N + x;
      const dx = (h[y * N + ((x + 1) % N)] - h[y * N + ((x - 1 + N) % N)]) * str;
      const dy = (h[((y + 1) % N) * N + x] - h[((y - 1 + N) % N) * N + x]) * str;
      const nx = -dx, ny = -dy, nz = 1;
      const l = Math.hypot(nx, ny, nz) || 1;
      im.data[i * 4] = Math.round(((nx / l) * 0.5 + 0.5) * 255);
      im.data[i * 4 + 1] = Math.round(((ny / l) * 0.5 + 0.5) * 255);
      im.data[i * 4 + 2] = Math.round(((nz / l) * 0.5 + 0.5) * 255);
      im.data[i * 4 + 3] = 255;
    }
  }
  g.putImageData(im, 0, 0);
  const t = new THREE.CanvasTexture(cv);
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  return t;
}
function procPBR(name) {
  const key = /brick|cobble|paver|tile/.test(name)
    ? 'brick'
    : /grass|turf|lawn|moss/.test(name)
      ? 'grass'
      : /ice|snow|frost/.test(name)
        ? 'ice'
        : /stone|rock|cliff|slate/.test(name)
          ? 'stone'
          : /sand|dirt|earth/.test(name)
            ? 'sand'
            : /gold|metal|brass|steel/.test(name)
              ? 'metal'
              : 'studs';
  if (PROC[key]) return PROC[key];
  const N = 256,
    h = new Float32Array(N * N);
  let sd = 41 + key.charCodeAt(0);
  const R = () => (sd = (sd * 16807) % 2147483647) / 2147483647;
  const diff = makeTex(
    N,
    (g) => {
      if (key === 'brick') {
        g.fillStyle = '#a89f96';
        g.fillRect(0, 0, N, N);
        const rows = 8, cols = 4, bh = N / rows, bw = N / cols;
        for (let r = 0; r < rows; r++) {
          for (let c = -1; c <= cols; c++) {
            const x = c * bw + (r % 2) * (bw * 0.5), y = r * bh;
            const v = 212 + Math.floor(R() * 38);
            g.fillStyle = `rgb(${v},${Math.round(v * 0.96)},${Math.round(v * 0.92)})`;
            g.fillRect(x + 2, y + 2, bw - 4, bh - 4);
            g.fillStyle = 'rgba(255,255,255,0.16)';
            g.fillRect(x + 2, y + 2, bw - 4, 2);
            for (let yy = Math.max(0, Math.floor(y + 2)); yy < Math.min(N, Math.floor(y + bh - 2)); yy++)
              for (let xx = Math.max(0, Math.floor(x + 2)); xx < Math.min(N, Math.floor(x + bw - 2)); xx++)
                h[yy * N + xx] = 0.72 + R() * 0.14;
          }
        }
      } else if (key === 'grass') {
        g.fillStyle = '#e4f5d8';
        g.fillRect(0, 0, N, N);
        // Subtle classic Roblox studs + lush blade texture
        for (let gy = 0; gy < 4; gy++)
          for (let gx = 0; gx < 4; gx++) {
            const cx = (gx + 0.5) * (N / 4), cy = (gy + 0.5) * (N / 4), rad = N / 14;
            g.strokeStyle = 'rgba(255,255,255,0.22)';
            g.lineWidth = 2;
            g.beginPath();
            g.arc(cx, cy, rad, 0, Math.PI * 2);
            g.stroke();
          }
        for (let i = 0; i < 6500; i++) {
          const x = Math.floor(R() * N), y = Math.floor(R() * N);
          const v = 195 + Math.floor(R() * 60);
          g.fillStyle = `rgba(${Math.round(v * 0.86)},${v},${Math.round(v * 0.8)},0.35)`;
          g.fillRect(x, y, 2, 3);
          h[y * N + x] = 0.4 + R() * 0.45;
        }
        for (let y = 0; y < N; y++)
          for (let x = 0; x < N; x++) {
            const dx = (x % 64) - 32, dy = (y % 64) - 32, d = Math.hypot(dx, dy);
            if (d < 16) h[y * N + x] += (1 - d / 16) * 0.18;
          }
      } else if (key === 'ice') {
        g.fillStyle = '#eef8ff';
        g.fillRect(0, 0, N, N);
        for (let i = 0; i < 48; i++) {
          g.strokeStyle = `rgba(255,255,255,${0.25 + R() * 0.35})`;
          g.lineWidth = 1 + R() * 2;
          g.beginPath();
          const x = R() * N, y = R() * N;
          g.moveTo(x, y);
          g.lineTo(x + (R() - 0.5) * 65, y + (R() - 0.5) * 65);
          g.stroke();
        }
        for (let i = 0; i < N * N; i++) h[i] = 0.5 + R() * 0.18;
      } else {
        // Classic Roblox beveled stud grid for plazas/stones/metals
        g.fillStyle = key === 'metal' ? '#eef2f8' : '#ededed';
        g.fillRect(0, 0, N, N);
        const step = N / 4;
        for (let gy = 0; gy < 4; gy++)
          for (let gx = 0; gx < 4; gx++) {
            const cx = (gx + 0.5) * step, cy = (gy + 0.5) * step, rad = step * 0.28;
            g.fillStyle = 'rgba(0,0,0,0.08)';
            g.beginPath();
            g.arc(cx + 1.5, cy + 1.5, rad, 0, Math.PI * 2);
            g.fill();
            g.fillStyle = 'rgba(255,255,255,0.28)';
            g.beginPath();
            g.arc(cx, cy, rad, 0, Math.PI * 2);
            g.fill();
            g.strokeStyle = 'rgba(255,255,255,0.45)';
            g.lineWidth = 1.5;
            g.beginPath();
            g.arc(cx, cy, rad * 0.88, Math.PI * 0.9, Math.PI * 1.9);
            g.stroke();
          }
        for (let y = 0; y < N; y++)
          for (let x = 0; x < N; x++) {
            const dx = (x % step) - step * 0.5, dy = (y % step) - step * 0.5, d = Math.hypot(dx, dy);
            const r0 = step * 0.28;
            h[y * N + x] = (d < r0 ? 0.85 : 0.45) + R() * 0.05;
          }
      }
    },
    true,
  );
  const rough = makeTex(N, (g) => {
    const base = key === 'ice' ? 42 : key === 'metal' ? 65 : key === 'studs' ? 98 : key === 'brick' ? 165 : 195;
    g.fillStyle = `rgb(${base},${base},${base})`;
    g.fillRect(0, 0, N, N);
    for (let i = 0; i < 4000; i++) {
      const v = Math.max(20, Math.min(245, base + Math.floor((R() - 0.5) * 45)));
      g.fillStyle = `rgb(${v},${v},${v})`;
      g.fillRect(R() * N, R() * N, 3, 3);
    }
  });
  const nor = heightToNormal(h, N, key === 'brick' ? 3.5 : 2.6);
  const size = key === 'brick' ? 6 : key === 'grass' ? 8 : 4;
  return (PROC[key] = { diff, nor, rough, size });
}

// w, h: size in units of the surface this material goes on (one texture tile covers `size` units); o: any MeshStandardMaterial option
// (color tints the albedo, e.g. gold or ice), plus normalScale. Uses rich procedural Roblox PBR + stud textures when disk packs are absent.
export function pbrMat(name, w = 4, h = 4, o = {}) {
  const L = LIB[name]?.diff ? LIB[name] : procPBR(name);
  const { normalScale = 1, fallback = '#888888', ...opt } = o;
  const t = (x) => {
    if (!x) return null;
    const c = x.clone();
    c.wrapS = c.wrapT = THREE.RepeatWrapping;
    c.repeat.set(w / L.size, h / L.size);
    c.anisotropy = 8;
    c.needsUpdate = true;
    return c;
  };
  return new THREE.MeshStandardMaterial({
    map: t(L.diff),
    normalMap: t(L.nor),
    roughnessMap: t(L.rough),
    roughness: 1,
    normalScale: new THREE.Vector2(normalScale, normalScale),
    color: opt.color || (LIB[name]?.diff ? '#ffffff' : fallback),
    ...opt,
  });
}
