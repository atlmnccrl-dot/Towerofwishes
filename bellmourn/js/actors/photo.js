// Portraits of the wardens for the screens (ui/portraits.js): their real body, in a small studio of its own (one key
// light, one cold fill), taken once at the size asked for and read back. The studio is not part of the world's scene.
import * as THREE from '../../vendor/three.module.min.js';
import { Rig } from './rig.js';
import { bake } from './bake.js';
import { poseFor } from './anims.js';
import { HEROES } from '../game/heroes.js';
import { BOSSES2 } from '../game/bosses2.js';
import { makeBeast } from './beasts.js';

let S = null;
function studio() {
  if (!S) { const sc = new THREE.Scene(); const key = new THREE.DirectionalLight(0xffe2c0, 3.6); key.position.set(-1.2, 1.4, 2.2); const cold = new THREE.DirectionalLight(0x7090d0, 1.6); cold.position.set(2.4, 0.6, -0.4); sc.add(key, key.target, cold, cold.target, new THREE.AmbientLight(0x8090b0, 1.1)); S = { sc, cam: new THREE.OrthographicCamera(-1, 1, 1, -1, 0.1, 10) }; }
  return S;
}
export function takePortrait(gl, id, W, H) {
  studio();
  const D = HEROES[id]; const look = { ...D.look, armor: null }; const rig = new Rig(look); const sc = look.scale || 1;
  rig.apply(poseFor({ anim: 'idle', team: 'hero', heroId: id, def: { look }, stats: {}, status: {}, id: 1, animT: 0.4 }, 0.4)); if (rig.weapon) rig.weapon.visible = false; if (rig.weaponL) rig.weaponL.visible = false;
  rig.root.rotation.y = 0.42; bake(rig); S.sc.add(rig.root); rig.root.updateMatrixWorld(true);
  const p = new THREE.Vector3(); rig.j.head.getWorldPosition(p); const hs = (look.headSize || 0.24) * sc; const w = hs / 0.36, h = w * H / W; const c = S.cam; const cy = p.y + hs * 0.5 - h * 0.1;
  c.left = -w / 2; c.right = w / 2; c.top = h / 2; c.bottom = -h / 2; c.position.set(p.x, cy, 4); c.lookAt(p.x, cy, 0); c.updateProjectionMatrix();
  return shutter(gl, rig, W, H);
}

// A boss, for the codex: its own body, waist up, from a little below. FRAME: how much of it to show round its head
// (metres wide, and how far below the head the middle of the picture sits).
const FRAME = { athoth: { w: 2.5, dy: 0.15, turn: 0.5 } };
export function takeBossPortrait(gl, type, W, H) {
  const D = BOSSES2[type]; if (!D || !D.look) return null; studio(); const F = FRAME[type] || { w: 2.4, dy: 0.2, turn: 0.4 };
  const rig = makeBeast(D.look); if (!rig) return null; const e = { anim: 'idle', animT: 0.4, state: 'idle', t: 0.4, phase: 1, team: 'foe', type, def: D, ai: {}, stats: {}, status: {}, id: 1, x: 0, z: 0, vx: 0, vz: 0, face: 0, hp: 1, maxHp: 1, leapH: 0 };
  for (let i = 0; i < 24; i++) rig.animate(e, 0.4 + i / 30, 1 / 30);
  rig.root.position.set(0, 0, 0); rig.root.rotation.y = F.turn; S.sc.add(rig.root); rig.root.updateMatrixWorld(true);
  const p = new THREE.Vector3(); (rig.j.head || rig.j.base).getWorldPosition(p); const w = F.w, h = w * H / W; const c = S.cam;
  c.left = -w / 2; c.right = w / 2; c.top = h / 2; c.bottom = -h / 2; c.position.set(p.x, p.y - F.dy, 5); c.lookAt(p.x, p.y - F.dy, 0); c.updateProjectionMatrix();
  return shutter(gl, rig, W, H);
}

function shutter(gl, rig, W, H) {
  const c = S.cam;
  const rt = new THREE.WebGLRenderTarget(W, H, { minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter, generateMipmaps: false }); const old = gl.getRenderTarget(); const col = new THREE.Color(); gl.getClearColor(col); const al = gl.getClearAlpha(); const sm = gl.shadowMap.enabled, ac = gl.autoClear;
  const buf = new Uint8Array(W * H * 4);
  try { gl.autoClear = true; gl.setClearColor(0x000000, 0); gl.setRenderTarget(rt); gl.clear(); gl.render(S.sc, c); gl.readRenderTargetPixels(rt, 0, 0, W, H, buf); }
  finally { gl.setRenderTarget(old); gl.setClearColor(col, al); gl.shadowMap.enabled = sm; gl.autoClear = ac; S.sc.remove(rig.root); if (rig.baked) rig.baked.dispose(); rt.dispose(); }
  // the target is linear and upside down
  const out = new Uint8ClampedArray(W * H * 4); let any = false;
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { const i = ((H - 1 - y) * W + x) * 4, o = (y * W + x) * 4; if (buf[i + 3] > 127) any = true; for (let k = 0; k < 3; k++) out[o + k] = 255 * Math.pow(buf[i + k] / 255, 1 / 2.2); out[o + 3] = buf[i + 3]; }
  return any ? out : null;
}
