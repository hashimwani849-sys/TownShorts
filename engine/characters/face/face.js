// Face textures: atlas v1 (assets/textures/faces/faces_atlas.png, 4x8 cells), expression table EXPR, and face v2 composition (engine/characters/face/face2.js).
// pipeline/lint.py reads the expression names from the EXPR table below. Was part of engine/rig.js.
import * as THREE from 'three';
import { FACE2, composeV2, resolveV2, drawEyes, drawBrows, drawTears, browsOf, pupilMul } from './face2.js';

let ATLAS = null;
export async function loadFaceAtlas(url = '/assets/textures/faces/faces_atlas.png') {
  ATLAS = await new Promise((ok) => {
    const i = new Image();
    i.onload = () => ok(i);
    i.onerror = () => {
      console.warn('face atlas missing, using procedural fallback:', url);
      ok(null);
    };
    i.src = url;
  });
}
const CELL = {
  surprised: [0, 0],
  confident: [0, 1],
  cry: [0, 2],
  nervous: [0, 3],
  neutral: [1, 0],
  blink: [1, 1],
  talk: [1, 2],
  smirk: [1, 3],
  laugh: [2, 0],
  sleep: [2, 1],
  angry: [2, 2],
  sad: [2, 3],
  smile: [3, 0],
  grin: [3, 1],
  worried: [3, 2],
  shocked: [3, 3],
  // rows 4-7 are drawn by assets/textures/faces/extend_faces_atlas.py
  suspicious: [4, 0],
  skeptical: [4, 1],
  bored: [4, 2],
  dizzy: [4, 3],
  starry: [5, 0],
  furious: [5, 1],
  teary: [5, 2],
  wink: [5, 3],
  determined: [6, 0],
  disgusted: [6, 1],
  pout: [6, 2],
  scream: [6, 3],
  deadpan: [7, 0],
  shy: [7, 1],
  mischief: [7, 2],
  awe: [7, 3],
};
// expr -> [eyes cell, closed mouth cell, open (talking) mouth cell]
const EXPR = {
  happy: ['smile', 'smile', 'grin'],
  grin: ['confident', 'confident', 'grin'],
  laugh: ['laugh', 'laugh', 'grin'],
  sad: ['sad', 'sad', 'talk'],
  cry: ['cry', 'cry', 'cry'],
  angry: ['angry', 'angry', 'talk'],
  shocked: ['shocked', 'shocked', 'surprised'],
  surprised: ['surprised', 'surprised', 'talk'],
  scared: ['worried', 'worried', 'talk'],
  nervous: ['nervous', 'nervous', 'talk'],
  smug: ['smirk', 'smirk', 'talk'],
  neutral: ['neutral', 'neutral', 'talk'],
  sleepy: ['sleep', 'sleep', 'sleep'],
  confident: ['confident', 'confident', 'grin'],
  love: ['smile', 'smile', 'grin'],
  evil: ['angry', 'confident', 'grin'],
  ko: ['neutral', 'surprised', 'surprised'],
  worried: ['worried', 'worried', 'talk'],
  content: ['blink', 'blink', 'grin'],
  // dramatic
  furious: ['furious', 'furious', 'furious'],
  determined: ['determined', 'determined', 'talk'],
  teary: ['teary', 'teary', 'talk'],
  heartbroken: ['teary', 'sad', 'talk'],
  scream: ['scream', 'scream', 'scream'],
  panic: ['worried', 'scream', 'scream'],
  horrified: ['scream', 'furious', 'scream'],
  awe: ['awe', 'awe', 'grin'],
  suspicious: ['suspicious', 'suspicious', 'talk'],
  betrayed: ['teary', 'furious', 'furious'],
  // idle
  bored: ['bored', 'bored', 'talk'],
  skeptical: ['skeptical', 'skeptical', 'talk'],
  shy: ['shy', 'shy', 'talk'],
  pout: ['pout', 'pout', 'talk'],
  annoyed: ['bored', 'angry', 'talk'],
  curious: ['skeptical', 'surprised', 'talk'],
  proud: ['blink', 'confident', 'grin'],
  relieved: ['sleep', 'smile', 'grin'],
  // comic
  dizzy: ['dizzy', 'dizzy', 'dizzy'],
  starstruck: ['starry', 'starry', 'starry'],
  wink: ['wink', 'wink', 'grin'],
  disgusted: ['disgusted', 'disgusted', 'disgusted'],
  deadpan: ['deadpan', 'deadpan', 'talk'],
  mischief: ['mischief', 'mischief', 'grin'],
  sly: ['suspicious', 'smirk', 'talk'],
  awkward: ['nervous', 'shy', 'talk'],
  whee: ['laugh', 'grin', 'grin'],
  dreamy: ['sleep', 'smile', 'grin'],
  stunned: ['scream', 'deadpan', 'surprised'],
  hysterical: ['laugh', 'scream', 'scream'],
  silly: ['dizzy', 'wink', 'wink'],
  grumpy: ['deadpan', 'pout', 'talk'],
};
const SPLIT = 250;
const faceCache = {};
function proceduralFallback(g, expr, open, blink, extra) {
  const eMap = {
    angry: { eyes: { k: 'round', rx: 38, ry: 40, pr: 14, slant: 0.45 }, brows: 'angry', mouth: { w: 58, o: open ? 64 : 18, smile: -0.45, cy: 312 } },
    furious: { eyes: { k: 'round', rx: 38, ry: 40, pr: 11, slant: 0.55 }, brows: 'angry', mouth: { w: 68, o: open ? 86 : 42, grit: 1, cy: 306 }, lines: 1 },
    determined: { eyes: { k: 'round', rx: 38, ry: 42, pr: 15, slant: 0.3, lid: 0.12 }, brows: 'angry', mouth: { w: 58, o: open ? 56 : 12, smile: 0.15, cy: 310 } },
    evil: { eyes: { k: 'round', rx: 38, ry: 40, pr: 13, slant: 0.48, iris: '#b31b2c' }, brows: 'angry', mouth: { w: 72, o: open ? 68 : 22, smile: 0.8, teeth: 1, cy: 304 } },
    sad: { eyes: { k: 'round', rx: 38, ry: 42, pr: 16 }, brows: 'worried', mouth: { w: 56, o: open ? 48 : 12, smile: -0.65, cy: 314 } },
    teary: { eyes: { k: 'round', rx: 38, ry: 42, pr: 16 }, brows: 'worried', mouth: { w: 56, o: open ? 56 : 14, smile: -0.65, cy: 314 }, tears: 1 },
    cry: { eyes: { k: 'arc', up: 0 }, brows: 'worried', mouth: { w: 66, o: 96, smile: -0.55, rt: 10, tongue: 1, cy: 306 }, tears: 1 },
    heartbroken: { eyes: { k: 'round', rx: 38, ry: 42, pr: 16 }, brows: 'worried', mouth: { w: 60, o: open ? 62 : 14, smile: -0.75, cy: 314 }, tears: 1 },
    betrayed: { eyes: { k: 'round', rx: 40, ry: 44, pr: 11 }, brows: 'worried', mouth: { w: 62, o: open ? 68 : 22, grit: 1, cy: 310 }, tears: 1 },
    worried: { eyes: { k: 'round', rx: 40, ry: 44, pr: 13 }, brows: 'worried', mouth: { w: 58, o: open ? 56 : 14, smile: -0.45, cy: 312 } },
    scared: { eyes: { k: 'round', rx: 44, ry: 48, pr: 8 }, brows: 'worried', mouth: { w: 58, o: open ? 90 : 48, rt: 18, cy: 306 } },
    nervous: { eyes: { k: 'round', rx: 40, ry: 44, pr: 13 }, brows: 'worried', mouth: { w: 60, o: open ? 50 : 28, grit: 1, cy: 312 }, sweat: 1 },
    awkward: { eyes: { k: 'round', rx: 38, ry: 42, pr: 13, gaze: [0.6, 0.2] }, brows: 'worried', mouth: { w: 52, o: open ? 40 : 12, smile: 0.15, asym: 0.5, cy: 312 }, sweat: 1 },
    shocked: { eyes: { k: 'round', rx: 46, ry: 48, pr: 7 }, brows: 'raised', mouth: { w: 52, o: open ? 116 : 86, rt: 26, cy: 300 }, lines: 1 },
    scream: { eyes: { k: 'round', rx: 45, ry: 48, pr: 6 }, brows: 'raised', mouth: { w: 64, o: 136, rt: 30, teeth: 2, tongue: 1, cy: 292 }, lines: 1 },
    horrified: { eyes: { k: 'round', rx: 46, ry: 48, pr: 6 }, brows: 'raised', mouth: { w: 64, o: 128, rt: 28, teeth: 2, cy: 294 }, lines: 1 },
    panic: { eyes: { k: 'round', rx: 44, ry: 47, pr: 7 }, brows: 'worried', mouth: { w: 62, o: 112, rt: 24, teeth: 1, cy: 298 }, sweat: 1 },
    surprised: { eyes: { k: 'round', rx: 42, ry: 46, pr: 12 }, brows: 'raised', mouth: { w: 46, o: open ? 94 : 68, rt: 22, cy: 306 } },
    awe: { eyes: { k: 'round', rx: 44, ry: 48, pr: 18, iris: '#38bdf8' }, brows: 'raised', mouth: { w: 48, o: open ? 84 : 52, rt: 20, cy: 306 } },
    starstruck: { eyes: { k: 'round', rx: 44, ry: 48, pr: 20, iris: '#f59e0b' }, brows: 'raised', mouth: { w: 68, o: 76, smile: 0.85, teeth: 1, cy: 298 }, blush: 1 },
    laugh: { eyes: { k: 'arc', up: 1 }, brows: 'raised', mouth: { w: 78, o: open ? 96 : 64, smile: 0.75, teeth: 1, tongue: 1, cy: 296 } },
    whee: { eyes: { k: 'arc', up: 1 }, brows: 'raised', mouth: { w: 78, o: 88, smile: 0.85, teeth: 1, tongue: 1, cy: 296 }, blush: 1 },
    hysterical: { eyes: { k: 'arc', up: 1 }, brows: 'raised', mouth: { w: 78, o: 112, smile: 0.7, teeth: 2, tongue: 1, cy: 294 }, tears: 1 },
    grin: { eyes: { k: 'round', rx: 38, ry: 44, pr: 17 }, brows: 'raised', mouth: { w: 74, o: open ? 84 : 52, smile: 0.8, teeth: 1, cy: 300 } },
    confident: { eyes: { k: 'round', rx: 38, ry: 42, pr: 16, lid: 0.14 }, brows: 'one_raised_r', mouth: { w: 68, o: open ? 68 : 28, smile: 0.75, teeth: 1, cy: 304 } },
    proud: { eyes: { k: 'arc', up: 1 }, brows: 'raised', mouth: { w: 68, o: open ? 66 : 32, smile: 0.8, teeth: 1, cy: 302 }, blush: 1 },
    love: { eyes: { k: 'round', rx: 44, ry: 46, pr: 20, hearts: 1 }, brows: 'raised', mouth: { w: 60, o: open ? 64 : 24, smile: 0.85, cy: 300 }, blush: 1 },
    smug: { eyes: { k: 'round', rx: 38, ry: 42, pr: 15, lid: 0.25 }, brows: 'one_raised_l', mouth: { w: 62, o: open ? 50 : 12, smile: 0.6, asym: 0.55, cy: 308 } },
    mischief: { eyes: { k: 'round', rx: 38, ry: 42, pr: 15, slant: 0.3 }, brows: 'one_raised_r', mouth: { w: 68, o: open ? 58 : 22, smile: 0.85, teeth: 1, cy: 304 } },
    sly: { eyes: { k: 'round', rx: 38, ry: 42, pr: 15, lid: 0.3 }, brows: 'one_raised_r', mouth: { w: 62, o: open ? 48 : 12, smile: 0.55, asym: 0.6, cy: 308 } },
    suspicious: { eyes: { k: 'round', rx: 38, ry: 40, pr: 13, lid: 0.32 }, brows: 'one_raised_l', mouth: { w: 46, o: open ? 38 : 8, smile: -0.15, asym: 0.3, cy: 312 } },
    skeptical: { eyes: { k: 'round', rx: 38, ry: 42, pr: 14, lid: 0.2 }, brows: 'one_raised_l', mouth: { w: 50, o: open ? 42 : 8, smile: -0.1, asym: 0.4, cy: 312 } },
    curious: { eyes: { k: 'round', rx: 38, ry: 42, pr: 15 }, brows: 'one_raised_l', mouth: { w: 42, o: open ? 56 : 24, rt: 16, cy: 312 } },
    sleepy: { eyes: { k: 'arc', up: 0 }, brows: 'flat', mouth: { w: 40, o: open ? 40 : 12, smile: 0.1, cy: 314 } },
    content: { eyes: { k: 'arc', up: 1 }, brows: 'raised', mouth: { w: 64, o: open ? 56 : 14, smile: 0.75, cy: 304 } },
    relieved: { eyes: { k: 'arc', up: 1 }, brows: 'worried', mouth: { w: 60, o: open ? 50 : 14, smile: 0.65, cy: 306 }, sweat: 1 },
    dreamy: { eyes: { k: 'round', rx: 40, ry: 44, pr: 18, lid: 0.22 }, brows: 'raised', mouth: { w: 58, o: open ? 48 : 14, smile: 0.7, cy: 304 }, blush: 1 },
    shy: { eyes: { k: 'round', rx: 38, ry: 42, pr: 16, gaze: [-0.45, 0.3] }, brows: 'worried', mouth: { w: 44, o: open ? 36 : 10, smile: 0.45, cy: 310 }, blush: 1 },
    pout: { eyes: { k: 'round', rx: 38, ry: 42, pr: 15, lid: 0.22 }, brows: 'angry', mouth: { w: 38, o: open ? 32 : 8, smile: -0.45, cy: 312 }, blush: 1 },
    annoyed: { eyes: { k: 'round', rx: 38, ry: 40, pr: 14, lid: 0.35 }, brows: 'angry', mouth: { w: 50, o: open ? 42 : 10, smile: -0.35, cy: 314 } },
    bored: { eyes: { k: 'round', rx: 38, ry: 40, pr: 14, lid: 0.45 }, brows: 'flat', mouth: { w: 48, o: open ? 38 : 8, smile: -0.2, cy: 314 } },
    deadpan: { eyes: { k: 'round', rx: 38, ry: 40, pr: 14, lid: 0.4 }, brows: 'flat', mouth: { w: 50, o: open ? 36 : 6, smile: 0, cy: 314 } },
    grumpy: { eyes: { k: 'round', rx: 38, ry: 40, pr: 14, lid: 0.35 }, brows: 'angry', mouth: { w: 46, o: open ? 38 : 10, smile: -0.5, cy: 314 } },
    disgusted: { eyes: { k: 'round', rx: 38, ry: 38, pr: 12, slant: 0.4 }, brows: 'angry', mouth: { w: 56, o: open ? 52 : 14, smile: -0.6, asym: 0.4, cy: 312 } },
    dizzy: { eyes: { k: 'round', rx: 42, ry: 44, pr: 9, gaze: [0.5, -0.5] }, brows: 'worried', mouth: { w: 46, o: 68, rt: 18, cy: 308 } },
    silly: { eyes: { k: 'round', rx: 40, ry: 44, pr: 14, gaze: [-0.6, -0.3] }, brows: 'one_raised_l', mouth: { w: 66, o: 76, smile: 0.7, tongue: 1, cy: 302 } },
    ko: { eyes: { k: 'arc', up: 0 }, brows: 'flat', mouth: { w: 46, o: 72, rt: 22, cy: 308 } },
    neutral: { eyes: { k: 'round', rx: 38, ry: 43, pr: 16 }, brows: 'flat', mouth: { w: 52, o: open ? 48 : 10, smile: 0.15, cy: 310 } },
    happy: { eyes: { k: 'round', rx: 39, ry: 44, pr: 17 }, brows: 'raised', mouth: { w: 70, o: open ? 72 : 14, smile: 0.8, teeth: open ? 1 : 0, cy: 302 } },
  };
  const d = eMap[expr] || eMap.happy;
  composeV2(g, {
    eyes: d.eyes,
    gz: [[0, 0], [0, 0]],
    blink,
    ph: 0,
    brows: browsOf(d.brows),
    mouth: d.mouth,
    tears: d.tears,
    tph: 0.3,
    sweat: d.sweat,
    lines: d.lines,
    blush: d.blush || extra.blush,
  });
}
function paintAtlas(g, expr, open, blink, extra) {
  if (!ATLAS) {
    proceduralFallback(g, expr, open, blink, extra);
    return;
  }
  // the original atlas composition (unchanged): eyes cell + mouth cell + procedural extras
  const [E, Mc, O] = EXPR[expr] || EXPR.happy;
  const cell = (name, y0, y1) => {
    const [r, c] = CELL[name];
    g.drawImage(ATLAS, c * 512, r * 512 + y0, 512, y1 - y0, 0, y0, 512, y1 - y0);
  };
  if (expr === 'cry') cell('cry', 0, 512);
  else {
    if (
      blink &&
      ![
        'sleepy',
        'content',
        'laugh',
        'dizzy',
        'silly',
        'wink',
        'starstruck',
        'deadpan',
        'grumpy',
        'proud',
        'relieved',
      ].includes(expr)
    )
      cell('blink', 0, SPLIT);
    else if (expr === 'ko') {
      g.strokeStyle = '#0b0b0b';
      g.lineWidth = 16;
      g.lineCap = 'round';
      [196, 315].forEach((x) => {
        g.beginPath();
        g.moveTo(x - 26, 180);
        g.lineTo(x + 26, 232);
        g.moveTo(x + 26, 180);
        g.lineTo(x - 26, 232);
        g.stroke();
      });
    } else cell(E, 0, SPLIT);
    cell(open ? O : Mc, SPLIT, 512);
  }
  if (expr === 'love' && !blink)
    [196, 315].forEach((x) => {
      g.fillStyle = '#ff2d6a';
      g.beginPath();
      g.moveTo(x, 236);
      g.bezierCurveTo(x - 46, 200, x - 26, 160, x, 184);
      g.bezierCurveTo(x + 26, 160, x + 46, 200, x, 236);
      g.fill();
    });
  if (expr === 'dreamy' || expr === 'whee') {
    const star = (x, y, r) => {
      g.fillStyle = '#fff6b0';
      g.beginPath();
      for (let i = 0; i < 8; i++) {
        const an = (i / 8) * Math.PI * 2,
          rr = i % 2 ? r * 0.3 : r;
        g.lineTo(x + Math.cos(an) * rr, y + Math.sin(an) * rr);
      }
      g.closePath();
      g.fill();
    }; // pastel sparkle + rosy cheeks
    g.fillStyle = 'rgba(255,130,170,.4)';
    g.beginPath();
    g.ellipse(140, 270, 34, 18, 0, 0, 7);
    g.ellipse(372, 270, 34, 18, 0, 0, 7);
    g.fill();
    if (expr === 'dreamy') {
      star(168, 150, 20);
      star(344, 150, 20);
      star(96, 215, 12);
      star(416, 215, 12);
    } else {
      star(86, 170, 14);
      star(426, 170, 14);
    }
  }
  if (extra.lashes && !blink) {
    g.strokeStyle = '#0b0b0b';
    g.lineWidth = 9;
    g.lineCap = 'round';
    [
      [196, -1],
      [315, 1],
    ].forEach(([x, s]) => {
      g.beginPath();
      g.moveTo(x + s * 18, 178);
      g.lineTo(x + s * 34, 166);
      g.moveTo(x + s * 22, 190);
      g.lineTo(x + s * 38, 184);
      g.stroke();
    });
  }
  if (extra.blush) {
    g.fillStyle = 'rgba(255,110,130,.35)';
    g.beginPath();
    g.ellipse(150, 262, 30, 16, 0, 0, 7);
    g.ellipse(362, 262, 30, 16, 0, 0, 7);
    g.fill();
  }
}
export function faceTexture(expr, open, blink, extra = {}) {
  const key = `${expr}|${open}|${blink}|${extra.lashes || ''}|${extra.blush || ''}`;
  if (faceCache[key]) return faceCache[key];
  const cv = document.createElement('canvas');
  cv.width = cv.height = 512;
  const g = cv.getContext('2d');
  paintAtlas(g, expr, open, blink, extra);
  const t = new THREE.CanvasTexture(cv);
  t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = 8;
  return (faceCache[key] = t);
}

// ---------- face v2 (engine/characters/face/face2.js): procedural layers on top of / instead of the atlas ----------
// Atlas expressions keep their pixels unless an option is used: explicit gaze / pupils turn the eyes into white eyes with pupils, auto gaze slides the
// black ovals (or the pupils of the round-eyed ones) a few pixels, brows replace the atlas brows, tears add streams. NEW expressions (FACE2) are fully procedural.
const OVAL = [176, 166, 219, 243]; // eye box of the black-oval cells (left eye; the right one mirrors around x 255.5)
const EYEK = {
  smile: { box: OVAL },
  confident: { box: OVAL },
  neutral: { box: OVAL },
  sad: { box: OVAL },
  smirk: { box: OVAL },
  surprised: { box: OVAL },
  angry: { box: [176, 179, 219, 241], lid: 0.1, slant: 0.5 },
  worried: { rx: 41, ry: 45, cy: 205, pr: 13, box: [154, 150, 244, 252] },
  nervous: { rx: 41, ry: 45, cy: 205, pr: 13, box: [154, 150, 244, 252] },
  shocked: { rx: 47, ry: 49, cy: 201, pr: 7, box: [148, 150, 247, 252] },
  scream: { rx: 46, ry: 45, cy: 205, pr: 7, box: [148, 150, 247, 252] },
};
const NO_EYE_EDIT = new Set(['ko', 'love', 'cry', 'dreamy', 'whee', 'sleepy']);
const f2cache = [];
const f2map = new Map();
export function faceTexture2(expr, lvl, blink, o = {}, extra = {}) {
  const key = JSON.stringify([expr, lvl, blink, o, extra.lashes || '', extra.blush || '']);
  let t = f2map.get(key);
  if (t) return t;
  const cv = document.createElement('canvas');
  cv.width = cv.height = 512;
  const g = cv.getContext('2d');
  if (FACE2[expr]) composeV2(g, resolveV2(expr, lvl, blink, o));
  else {
    const open = lvl >= 0.5;
    paintAtlas(g, expr, open, blink, extra);
    const [E] = EXPR[expr] || EXPR.happy,
      kd = !NO_EYE_EDIT.has(expr) && !blink ? EYEK[E] : null,
      gz = o.g || [
        [0, 0],
        [0, 0],
      ],
      conv = kd && (o.ex || o.pu != null),
      mul = pupilMul(o.pu);
    const clearEyes = () => {
      const [x0, y0, x1, y1] = kd.box;
      g.clearRect(x0 - 2, y0 - 2, x1 - x0 + 4, y1 - y0 + 4);
      g.clearRect(511 - x1 - 2, y0 - 2, x1 - x0 + 4, y1 - y0 + 4);
    };
    if (o.br) g.clearRect(100, 0, 312, 138);
    if (conv) {
      clearEyes();
      const e = kd.rx
        ? { k: 'round', rx: kd.rx, ry: kd.ry, pr: kd.pr * mul }
        : { k: 'round', rx: 41, ry: 45, pr: 15 * mul, lid: kd.lid, slant: kd.slant };
      drawEyes(g, { eyes: e, gz, blink: false, ey: kd.cy || 205, ph: 0 });
    } else if (o.au && kd) {
      if (kd.rx) {
        clearEyes();
        drawEyes(g, {
          eyes: { k: 'round', rx: kd.rx, ry: kd.ry, pr: kd.pr, lid: kd.lid, slant: kd.slant },
          gz: gz.map((v) => [v[0] * 0.7, v[1] * 0.7]),
          blink: false,
          ey: kd.cy,
          ph: 0,
        });
      } else if (ATLAS) {
        const [x0, y0, x1, y1] = kd.box,
          [r, c] = CELL[E],
          w = x1 - x0 + 4,
          h = y1 - y0 + 4;
        clearEyes();
        [
          [x0, gz[0]],
          [511 - x1, gz[1]],
        ].forEach(([sx, v]) =>
          g.drawImage(ATLAS, c * 512 + sx - 2, r * 512 + y0 - 2, w, h, sx - 2 + v[0] * 9, y0 - 2 + v[1] * 8, w, h),
        );
      } else {
        clearEyes();
        drawEyes(g, {
          eyes: { k: 'oval', lid: kd.lid, slant: kd.slant },
          gz: gz.map((v) => [v[0] * 0.7, v[1] * 0.7]),
          blink: false,
          ey: 205,
          ph: 0,
        });
      }
    }
    if (o.br) drawBrows(g, browsOf(o.br));
    if (o.te) {
      drawTears(g, o.tp || 0, 240);
    }
  }
  t = new THREE.CanvasTexture(cv);
  t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = 8;
  f2map.set(key, t);
  f2cache.push(key);
  if (f2cache.length > 300) {
    const k = f2cache.shift(),
      old = f2map.get(k);
    f2map.delete(k);
    old?.dispose();
  } // bounded: gaze / mouth combinations are many
  return t;
}
