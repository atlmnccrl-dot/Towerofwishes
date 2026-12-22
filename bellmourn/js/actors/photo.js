// Portraits of the wardens for the screens (ui/portraits.js): their real body, in a small studio of its own (one key
// light, one cold fill), taken once at the size asked for and read back. The studio is not part of the world's scene.
import * as THREE from '../../vendor/three.module.min.js';
import { Rig } from './rig.js';
import { bake } from './bake.js';
import { poseFor } from './anims.js';
import { HEROES } from '../game/heroes.js';

let S = null;
export function takePortrait(gl, id, W, H) {
  if (!S) { const sc = new THREE.Scene(); const key = new THREE.DirectionalLight(0xffe2c0, 3.6); key.position.set(-1.2, 1.4, 2.2); const cold = new THREE.DirectionalLight(0x7090d0, 1.6); cold.position.set(2.4, 0.6, -0.4); sc.add(key, key.target, cold, cold.target, new THREE.AmbientLight(0x8090b0, 1.1)); S = { sc, cam: new THREE.OrthographicCamera(-1, 1, 1, -1, 0.1, 10) }; }
  const D = HEROES[id]; const look = { ...D.look, armor: null }; const rig = new Rig(look); const sc = look.scale || 1;
  rig.apply(poseFor({ anim: 'idle', team: 'hero', heroId: id, def: { look }, stats: {}, status: {}, id: 1, animT: 0.4 }, 0.4)); if (rig.weapon) rig.weapon.visible = false; if (rig.weaponL) rig.weaponL.visible = false;
  rig.root.rotation.y = 0.42; bake(rig); S.sc.add(rig.root); rig.root.updateMatrixWorld(true);
  const p = new THREE.Vector3(); rig.j.head.getWorldPosition(p); const hs = (look.headSize || 0.24) * sc; const w = hs / 0.36, h = w * H / W; const c = S.cam; const cy = p.y + hs * 0.5 - h * 0.1;
  c.left = -w / 2; c.right = w / 2; c.top = h / 2; c.bottom = -h / 2; c.position.set(p.x, cy, 4); c.lookAt(p.x, cy, 0); c.updateProjectionMatrix();
  const rt = new THREE.WebGLRenderTarget(W, H, { minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter, generateMipmaps: false }); const old = gl.getRenderTarget(); const col = new THREE.Color(); gl.getClearColor(col); const al = gl.getClearAlpha(); const sm = gl.shadowMap.enabled, ac = gl.autoClear;
  const buf = new Uint8Array(W * H * 4);
  try { gl.autoClear = true; gl.setClearColor(0x000000, 0); gl.setRenderTarget(rt); gl.clear(); gl.render(S.sc, c); gl.readRenderTargetPixels(rt, 0, 0, W, H, buf); }
  finally { gl.setRenderTarget(old); gl.setClearColor(col, al); gl.shadowMap.enabled = sm; gl.autoClear = ac; S.sc.remove(rig.root); if (rig.baked) rig.baked.dispose(); rt.dispose(); }
  // the target is linear and upside down
  const out = new Uint8ClampedArray(W * H * 4); let any = false;
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { const i = ((H - 1 - y) * W + x) * 4, o = (y * W + x) * 4; if (buf[i + 3] > 127) any = true; for (let k = 0; k < 3; k++) out[o + k] = 255 * Math.pow(buf[i + k] / 255, 1 / 2.2); out[o + 3] = buf[i + 3]; }
  return any ? out : null;
}
