// One draw call per character. A rig is 22-37 little boxes, each its own mesh: drawn one by one, twice (the picture
// and the moon's shadow), a crowded square cost hundreds of draw calls a frame. bake(rig) pours every opaque, untextured
// part into ONE skinned mesh whose "bones" are the parts themselves: they stay in the rig, posed, moved and hidden
// by the same code as before, and are simply not drawn on their own any more (their layer mask is empty).
// What cannot be poured (glass, textures, glows added later, a part whose material is swapped while it lives) goes on
// being drawn as it was.
import * as THREE from '../../vendor/three.module.min.js';

// Lambert with a colour and an emission per vertex; aEmit.w: 0 a plain part, 1 a glowing one (no flash or tint
// covers it, no fog dims it); -1 and 2 are the same two casting no shadow.
// The material's own `emissive` is the overlay (hit flash, wind-up heat, frost): when set it replaces the parts' own.
const HEAD_V = 'attribute vec4 aEmit;\nvarying vec4 vEmit;\n', HEAD_F = 'varying vec4 vEmit;\n';
function patch(s) {
  s.vertexShader = HEAD_V + s.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\n  vEmit = aEmit;');
  s.fragmentShader = HEAD_F + s.fragmentShader.replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\n  if (vEmit.w > 0.5 || dot(emissive, vec3(1.0)) <= 0.0) totalEmissiveRadiance = vEmit.rgb;');
  s.fragmentShader = s.fragmentShader.replace('#include <fog_fragment>', 'if (vEmit.w < 0.5) {\n  #include <fog_fragment>\n  }'); // a glow shines through the fog, as its own material did
}
function bakeMaterial() { const m = new THREE.MeshLambertMaterial({ color: 0xffffff, vertexColors: true, emissive: 0x000000 }); m.onBeforeCompile = patch; m.customProgramCacheKey = () => 'bake1'; return m; }
// the shadow pass: a part that cast no shadow of its own (the glows, the smallest pieces) is thrown out of the frame
const DEPTH = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking });
DEPTH.onBeforeCompile = (s) => { s.vertexShader = 'attribute vec4 aEmit;\n' + s.vertexShader.replace('#include <project_vertex>', '#include <project_vertex>\n  if (aEmit.w > 1.5 || aEmit.w < -0.5) gl_Position = vec4(2.0, 2.0, 2.0, 1.0);'); };
DEPTH.customProgramCacheKey = () => 'bakeD';

// can this part be poured in?
function solid(o) {
  const m = o.material;
  return o.isMesh && !o.isInstancedMesh && !o.isSkinnedMesh && m && !Array.isArray(m) && (m.isMeshLambertMaterial || m.isMeshBasicMaterial)
    && !m.map && !m.emissiveMap && !m.transparent && m.opacity === 1 && m.side === THREE.FrontSide && m.blending === THREE.NormalBlending && m.depthTest && m.depthWrite && !m.vertexColors
    && o.renderOrder === 0 && o.geometry.attributes.position && o.geometry.attributes.normal;
}

// the poured geometries, shared by every character built from the same parts
const geoCache = new Map();
function geoSig(g) { if (g.userData.sig) return g.userData.sig; const p = g.attributes.position.array; let h = p.length; for (let i = 0; i < p.length; i++) h = (Math.imul(h, 31) + Math.round(p[i] * 8192)) | 0; return (g.userData.sig = p.length + '.' + h); }
function pour(parts) {
  const key = parts.map((o) => geoSig(o.geometry) + (o.castShadow ? ':' : ';') + o.material.uuid).join('|'); if (geoCache.has(key)) return geoCache.get(key);
  let nv = 0, ni = 0; for (const o of parts) { const g = o.geometry; nv += g.attributes.position.count; ni += g.index ? g.index.count : g.attributes.position.count; }
  const pos = new Float32Array(nv * 3), nor = new Float32Array(nv * 3), col = new Float32Array(nv * 3), em = new Float32Array(nv * 4), si = new Uint16Array(nv * 4), sw = new Float32Array(nv * 4), idx = new Uint16Array(ni);
  let v = 0, k = 0;
  parts.forEach((o, b) => {
    const g = o.geometry, P = g.attributes.position, N = g.attributes.normal, m = o.material, glow = m.isMeshBasicMaterial;
    const c = m.color, e = glow ? c : m.emissive, ei = glow ? 1 : m.emissiveIntensity;
    if (g.index) for (let i = 0; i < g.index.count; i++) idx[k++] = g.index.getX(i) + v; else for (let i = 0; i < P.count; i++) idx[k++] = i + v;
    for (let i = 0; i < P.count; i++, v++) {
      pos[v * 3] = P.getX(i); pos[v * 3 + 1] = P.getY(i); pos[v * 3 + 2] = P.getZ(i); nor[v * 3] = N.getX(i); nor[v * 3 + 1] = N.getY(i); nor[v * 3 + 2] = N.getZ(i);
      if (!glow) { col[v * 3] = c.r; col[v * 3 + 1] = c.g; col[v * 3 + 2] = c.b; }
      em[v * 4] = e.r * ei; em[v * 4 + 1] = e.g * ei; em[v * 4 + 2] = e.b * ei; em[v * 4 + 3] = o.castShadow ? (glow ? 1 : 0) : (glow ? 2 : -1);
      si[v * 4] = b; sw[v * 4] = 1;
    }
  });
  const G = new THREE.BufferGeometry();
  G.setAttribute('position', new THREE.BufferAttribute(pos, 3)); G.setAttribute('normal', new THREE.BufferAttribute(nor, 3)); G.setAttribute('color', new THREE.BufferAttribute(col, 3));
  G.setAttribute('aEmit', new THREE.BufferAttribute(em, 4)); G.setAttribute('skinIndex', new THREE.BufferAttribute(si, 4)); G.setAttribute('skinWeight', new THREE.BufferAttribute(sw, 4)); G.setIndex(new THREE.BufferAttribute(idx, 1));
  if (geoCache.size > 160) { for (const g of geoCache.values()) g.dispose(); geoCache.clear(); } // three re-uploads one still in use
  geoCache.set(key, G); return G;
}

// is the part shown: itself and every group above it, up to the rig's root (the root hides the whole mesh anyway)
function shown(o, root) { for (let p = o; p !== root; p = p.parent) if (!p || !p.visible) return false; return true; }

const I4 = new THREE.Matrix4();
export function bake(rig) {
  const root = rig.root; const parts = [], glow = new THREE.Color();
  root.traverse((o) => { if (solid(o)) parts.push(o); });
  if (parts.length < 3) return null;
  const mats = parts.map((o) => o.material), out = parts.map(() => false); // out: a part drawn on its own again
  const mesh = new THREE.SkinnedMesh(pour(parts), bakeMaterial());
  const sk = new THREE.Skeleton(parts, parts.map(() => I4));
  sk.update = function () {
    const M = this.boneMatrices;
    for (let i = 0; i < parts.length; i++) {
      const o = parts[i];
      if (!out[i] && o.material !== mats[i]) { out[i] = true; o.layers.enable(0); } // its material was swapped: let it go
      if (out[i] || !shown(o, root)) M.fill(0, i * 16, i * 16 + 16); else o.matrixWorld.toArray(M, i * 16);
    }
    if (this.boneTexture !== null) this.boneTexture.needsUpdate = true;
  };
  for (const o of parts) o.layers.disableAll();
  mesh.bind(sk, I4); mesh.castShadow = true; mesh.receiveShadow = false; mesh.customDepthMaterial = DEPTH; mesh.name = 'baked';
  mesh.frustumCulled = false; // (its bounds move with the pose; one call either way)
  root.add(mesh);
  // the parts poured in leave the rig's own flash and tint; what is left keeps them
  const poured = new Set(parts); const all = rig.parts || []; rig.parts = all.filter((o) => !poured.has(o));
  const flash0 = rig.flash && rig.flash.bind(rig), tint0 = rig.tint && rig.tint.bind(rig), sil0 = rig.silhouette && rig.silhouette.bind(rig);
  const st = { f: 0, c: null, k: 0 };
  const show = () => {
    const m = mesh.material;
    if (st.f > 0) { m.emissive.setRGB(1, 1, 1); m.emissiveIntensity = Math.round(st.f * 4) / 4 * 1.6; }
    else if (st.c !== null && st.k > 0) { m.emissive.copy(glow.set(st.c)); m.emissiveIntensity = st.k * 0.26; }
    else { m.emissive.setRGB(0, 0, 0); m.emissiveIntensity = 1; }
  };
  rig.flash = (a) => { if (flash0) flash0(a); if (a !== st.f) { st.f = a; show(); } };
  rig.tint = (c, a) => { if (tint0) tint0(c, a); st.c = c === undefined ? null : c; st.k = c ? Math.max(0, Math.min(1, a)) : 0; show(); };
  if (sil0) rig.silhouette = (on) => { // the black shape on the select screen: the parts themselves, as before
    mesh.visible = !on; parts.forEach((o, i) => { if (!out[i]) { if (on) o.layers.enable(0); else o.layers.disableAll(); } });
    rig.parts = all; sil0(on); if (!on) rig.parts = all.filter((o) => !poured.has(o));
  };
  rig.baked = { mesh, parts, shown: (o) => shown(o, root), dispose() { sk.dispose(); mesh.material.dispose(); } };
  return rig.baked;
}

// a still copy of the character as it stands, in one geometry (the afterimages): positions in the world
const _v = new THREE.Vector3();
export function freeze(rig) {
  rig.root.updateMatrixWorld(true);
  const src = []; rig.root.traverse((o) => { if (o.isMesh && !o.isSkinnedMesh && o.geometry.attributes.position && shown(o, rig.root)) src.push(o); });
  let nv = 0, ni = 0; for (const o of src) { const g = o.geometry; nv += g.attributes.position.count; ni += g.index ? g.index.count : g.attributes.position.count; }
  const pos = new Float32Array(nv * 3), idx = nv > 65535 ? new Uint32Array(ni) : new Uint16Array(ni); let v = 0, k = 0;
  for (const o of src) {
    const g = o.geometry, P = g.attributes.position; if (g.index) for (let i = 0; i < g.index.count; i++) idx[k++] = g.index.getX(i) + v; else for (let i = 0; i < P.count; i++) idx[k++] = i + v;
    for (let i = 0; i < P.count; i++, v++) { _v.fromBufferAttribute(P, i).applyMatrix4(o.matrixWorld); pos[v * 3] = _v.x; pos[v * 3 + 1] = _v.y; pos[v * 3 + 2] = _v.z; }
  }
  const G = new THREE.BufferGeometry(); G.setAttribute('position', new THREE.BufferAttribute(pos, 3)); G.setIndex(new THREE.BufferAttribute(idx, 1)); return G;
}
