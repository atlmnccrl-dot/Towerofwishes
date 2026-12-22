// photographs the concept bodies (and Carmine, for scale) in the game's own pixel look:
//   NODE_PATH=$(npm root -g) node tools/shoot-authorities.js <outdir> [ids...]   (needs a local server on :8790 at the repo root)
const { chromium } = require('playwright'); const fs = require('fs');
(async () => {
  const out = process.argv[2]; fs.mkdirSync(out, { recursive: true }); const only = process.argv.slice(3);
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] }); const p = await b.newPage({ viewport: { width: 320, height: 200 } });
  p.on('pageerror', (e) => console.log('ERR', e.message)); await p.goto('http://127.0.0.1:8790/bellmourn/index.html?level=gate&god=1'); await p.waitForFunction(() => window.BM && BM.ready && BM.game.state === 'play', null, { timeout: 90000 });
  const ids = await p.evaluate(async () => {
    BM.game.update = () => {}; const I = (x) => import('/bellmourn/' + x + '?c=' + (x.startsWith('proto') ? Date.now() : '')).catch(() => import('/bellmourn/' + x)); const THREE = await import('/bellmourn/vendor/three.module.min.js');
    const A = await import('/bellmourn/prototype/authorities.js'); const { ActorView } = await import('/bellmourn/js/actors/view.js'); const { poseFor } = await import('/bellmourn/js/actors/anims.js'); const H = await import('/bellmourn/js/game/heroes.js');
    const cv = document.createElement('canvas'); const gl = new THREE.WebGLRenderer({ canvas: cv, alpha: true, antialias: false, preserveDrawingBuffer: true }); gl.setClearColor(0, 0); gl.shadowMap.enabled = true;
    const sc = new THREE.Scene(); const L = (c, i, x, y, z, sh) => { const l = new THREE.DirectionalLight(c, i); l.position.set(x * 6, y * 6, z * 6); if (sh) { l.castShadow = true; l.shadow.mapSize.set(2048, 2048); Object.assign(l.shadow.camera, { left: -5, right: 5, top: 6, bottom: -4, far: 40 }); l.shadow.bias = -0.002; l.shadow.normalBias = 0.03; } sc.add(l, l.target); };
    L(0xffe8d0, 3.0, -1.1, 1.7, 1.9, true); L(0x7f9cf0, 2.0, 2.4, 1.0, -0.8); L(0x90a4e0, 0.9, 1.6, 0.4, 1.6); sc.add(new THREE.AmbientLight(0x8f9cc8, 1.25));
    const cam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0.1, 200); const av = Object.create(ActorView.prototype); Object.assign(av, { scene: sc, fx: null, map: new Map(), glows: new Map() });
    const hero = () => { av.map.clear(); const e = { id: 1, x: 0, z: 0, face: 0, animT: 0.4, anim: 'idle', status: {}, hp: 100, maxHp: 100, phase: 1, vx: 0, vz: 0, ai: {}, r: 0.6, t: 0, atk: null, state: 'idle', bones: {}, team: 'hero', heroId: 'warden', def: { look: H.HEROES.warden.look }, stats: { weapon: 'none', armorTier: 0, lookId: '', relics: [] } }; const v = av.rigFor(e); v.rig.apply(poseFor(e, 0.4)); return v.rig.root; };
    // u: world units per pixel, so every body and Carmine share one pixel size
    window.__shoot = (id, form, o) => {
      const root = id === 'warden' ? hero() : new A.AUTHORITIES[id](form).root; sc.add(root); root.position.set(0, 0, 0); const K1 = id === 'warden' ? 1 : (A.SCALE[id] || 1.25); root.scale.multiplyScalar(K1);
      // the game's screen pass tones glowing parts down and blooms them; here: keep the hue, then a soft halo
      const lit = []; root.traverse((m) => { if (m.isMesh && m.material.isMeshBasicMaterial) { const c = m.material.color, k = Math.max(c.r, c.g, c.b); m.material = m.material.clone(); if (k > 1) m.material.color.multiplyScalar(1 / k); lit.push(m); } }); root.rotation.y = o.yaw ?? 0.42; root.updateMatrixWorld(true);
      const W = o.W, Hh = o.H, u = o.u; gl.setSize(W, Hh, false); cam.left = -W * u / 2; cam.right = W * u / 2; cam.top = Hh * u / 2; cam.bottom = -Hh * u / 2; const at = new THREE.Vector3(0, Hh * u / 2 - 0.55, 0); cam.position.copy(at).addScaledVector(new THREE.Vector3(0, 0.2, 1).normalize(), 60); cam.lookAt(at); cam.updateProjectionMatrix(); gl.render(sc, cam);
      const c2 = document.createElement('canvas'); c2.width = W; c2.height = Hh; const q = c2.getContext('2d', { willReadFrequently: true });
      if (!o.black && lit.length) { const body = document.createElement('canvas'); body.width = W; body.height = Hh; body.getContext('2d').drawImage(cv, 0, 0); const dark = new THREE.MeshBasicMaterial({ colorWrite: false }); const was = new Map(); root.traverse((m) => { if (m.isMesh && !lit.includes(m)) { was.set(m, m.material); m.material = dark; } }); gl.render(sc, cam); for (const [m, x] of was) m.material = x; q.filter = 'blur(7px)'; q.globalAlpha = 0.5; q.drawImage(cv, 0, 0); q.filter = 'blur(2px)'; q.globalAlpha = 0.6; q.drawImage(cv, 0, 0); q.filter = 'none'; q.globalAlpha = 1; q.drawImage(body, 0, 0); q.globalCompositeOperation = 'lighter'; q.filter = 'blur(4px)'; q.globalAlpha = 0.13; q.drawImage(cv, 0, 0); q.filter = 'none'; q.globalAlpha = 1; q.globalCompositeOperation = 'source-over'; } else q.drawImage(cv, 0, 0); const d = q.getImageData(0, 0, W, Hh); let x0 = W, x1 = 0, y0 = Hh, y1 = 0;
      for (let y = 0; y < Hh; y++) for (let x = 0; x < W; x++) if (d.data[(y * W + x) * 4 + 3] > 40) { x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y); y1 = Math.max(y1, y); }
      if (o.black) { for (let i = 0; i < d.data.length; i += 4) if (d.data[i + 3]) { d.data[i] = 12; d.data[i + 1] = 14; d.data[i + 2] = 24; } q.putImageData(d, 0, 0); }
      const pad = 2, w = x1 - x0 + 1 + pad * 2, h = y1 - y0 + 1 + pad * 2; const c3 = document.createElement('canvas'); c3.width = w; c3.height = h; c3.getContext('2d').drawImage(c2, x0 - pad, y0 - pad, w, h, 0, 0, w, h); sc.remove(root); return { url: c3.toDataURL('image/png'), w, h, edge: x0 === 0 || y0 === 0 || x1 === W - 1 || y1 === Hh - 1 };
    };
    return { all: Object.keys(A.AUTHORITIES), second: A.SECOND };
  });
  const save = async (name, id, form, o) => { const r = await p.evaluate((q) => window.__shoot(...q), [id, form, o]); fs.writeFileSync(`${out}/${name}.png`, Buffer.from(r.url.split(',')[1], 'base64')); console.log(name, r.w + 'x' + r.h, r.edge ? 'CUT OFF' : ''); };
  const O = { W: 480, H: 420, u: 0.025 }; if (!only.length) await save('warden', 'warden', 0, O);
  for (const id of ids.all) if (!only.length || only.includes(id)) { await save(id, id, 0, O); await save(id + '-black', id, 0, { ...O, black: true }); if (ids.second.includes(id)) await save(id + '-2', id, 1, O); }
  await b.close();
})();
