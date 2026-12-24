// The pixel pipeline: the 3D scene is rendered into a small buffer (about 250 px tall) with an
// orthographic isometric camera at 16 buffer pixels per metre, then scaled up by a whole number
// without smoothing. The camera moves in whole buffer pixels; the remainder is applied in the
// final pass as a screen-pixel offset, so scrolling is smooth but nothing shimmers.
// Post: bloom for lamps, colour grade, vignette, ordered dither, lightning flash, fades.
import { CALM } from './calm.js';
import * as THREE from '../../vendor/three.module.min.js';
import { Sky } from './sky.js';

export const PPU = 16;              // buffer pixels per world unit
let TARGET_H = 200;
export function setTargetHeight(h) { TARGET_H = h; }               // aim for a picture this tall (the UI's pixels; the world is drawn finer, below)
// how many world pixels stand in one UI pixel (each way): 2 draws the world twice as fine as the lettering, 1 is the
// old coarse picture. The view of the world (metres on screen) never changes with it. The points of sparks
// and dust are sized in buffer pixels, so their shaders read `fine` (fx.js).
let DETAIL = 2;
export function setDetail(d) { DETAIL = d; }
export const picture = () => ({ h: TARGET_H, detail: DETAIL }); // what is asked for now (main.js steps it down on a slow device)
export const fine = { value: 2 };
export const PITCH = THREE.MathUtils.degToRad(40);
export const YAW = THREE.MathUtils.degToRad(45);
const DIST = 80;

const QUAD_VS = `varying vec2 vUv; void main(){ vUv = uv; gl_Position = vec4(position.xy, 0.0, 1.0); }`;

export class PixelRenderer {
  constructor(canvas) {
    this.canvas = canvas;
    const gl = new THREE.WebGLRenderer({ canvas, antialias: false, alpha: false, stencil: false, powerPreference: 'high-performance' });
    gl.setPixelRatio(1);
    gl.shadowMap.enabled = true;
    gl.shadowMap.type = THREE.BasicShadowMap;
    gl.toneMapping = THREE.NoToneMapping;
    this.gl = gl;
    const ctx = gl.getContext();
    this.hdr = !!(ctx.getExtension('EXT_color_buffer_float') || ctx.getExtension('EXT_color_buffer_half_float'));

    this.scene = new THREE.Scene();
    this.camera = new THREE.OrthographicCamera(-1, 1, 1, -1, 1, 200);
    this.camera.position.set(Math.sin(YAW) * Math.cos(PITCH), Math.sin(PITCH), Math.cos(YAW) * Math.cos(PITCH)).multiplyScalar(DIST);
    this.camera.lookAt(0, 0, 0);
    this.camera.updateMatrixWorld();
    this.ortho = this.camera; this.persp = new THREE.PerspectiveCamera(50, 2, 0.12, 260); this.lens = null; // the cinema's lens (setLens)
    this.sky = new Sky(); this.scene.add(this.sky.mesh);
    this.right = new THREE.Vector3().setFromMatrixColumn(this.camera.matrixWorld, 0);
    this.up = new THREE.Vector3().setFromMatrixColumn(this.camera.matrixWorld, 1);
    this.fwd = new THREE.Vector3().setFromMatrixColumn(this.camera.matrixWorld, 2).negate();

    this.view = { yaw: YAW, pitch: PITCH }; // the angle the camera looks from (cinematics may swing it; play keeps the default)
    this.focus = new THREE.Vector3();     // where the camera looks (smoothed by the caller)
    this.shakeAmt = 0; this.shakeT = 0; this.shakeT0 = 0.25; this.shakeClock = 0;
    this.kickV = new THREE.Vector3();     // a punch along a blow's direction that springs back (kick())
    this.ppu = PPU; this.zoom = 1;
    this.sub = new THREE.Vector2();

    // post uniforms (public)
    this.post = {
      flash: 0, fade: 0, fadeColor: new THREE.Color(0, 0, 0), hurt: 0, vignette: 0.55, saturation: 0.82,
      lift: new THREE.Color(0.003, 0.005, 0.011), gain: new THREE.Color(1.0, 1.0, 1.04), exposure: 1.0, bloom: 0.55,
      dawn: 0, desat: 0, time: 0,
    };

    this._buildPasses();
    this.resize();
    addEventListener('resize', () => this.resize());
  }

  // Swing the camera to look from another angle (radians; cutscenes only): the ortho camera turns about the focus,
  // and the screen axes the pixel snapping uses turn with it. setView() with no arguments puts the default back.
  setView(yaw = YAW, pitch = PITCH) {
    if (this.lens) return; if (Math.abs(yaw - this.view.yaw) < 1e-5 && Math.abs(pitch - this.view.pitch) < 1e-5) return;
    this.view.yaw = yaw; this.view.pitch = pitch;
    this.ortho.position.set(Math.sin(yaw) * Math.cos(pitch), Math.sin(pitch), Math.cos(yaw) * Math.cos(pitch)).multiplyScalar(DIST);
    this.ortho.up.set(0, 1, 0); this.ortho.lookAt(0, 0, 0); this.ortho.updateMatrixWorld();
    this.right.setFromMatrixColumn(this.ortho.matrixWorld, 0); this.up.setFromMatrixColumn(this.ortho.matrixWorld, 1); this.fwd.setFromMatrixColumn(this.ortho.matrixWorld, 2).negate();
  }
  // The cinema's lens: a true perspective camera, set anywhere in the world (cutscenes and the title only). L: { pos,
  // look ([x, y, z]), fov (vertical, degrees), roll (degrees), fog [near, far] in metres from the lens, sky (sky.js set) }.
  // setLens(null) gives the game its own camera back.
  setLens(L) {
    if (!L) { if (!this.lens) return; this.lens = null; this.camera = this.ortho; this.sky.mesh.visible = false; this.view.yaw = 99; this.setView(); return; }
    const first = !this.lens; this.lens = L; this.camera = this.persp; if (first || L.sky !== this._skyOf || this.scene.background !== this._bgOf) { this._skyOf = L.sky; this._bgOf = this.scene.background; this.sky.set(this.scene, L.sky || {}); }
  }
  _aimLens(dt) {
    const L = this.lens, c = this.persp; c.fov = L.fov || 45; c.aspect = (this.bw + 2) / (this.bh + 2);
    c.position.set(L.pos[0], L.pos[1], L.pos[2]); c.up.set(0, 1, 0);
    if (Math.abs(L.look[0] - L.pos[0]) + Math.abs(L.look[2] - L.pos[2]) < 1e-3) c.up.set(0, 0, -1); // straight up or down
    c.lookAt(L.look[0], L.look[1], L.look[2]); if (L.roll) c.rotateZ(L.roll * Math.PI / 180);
    if (this.shakeT > 0) {
      this.shakeT -= dt; this.shakeClock += dt; const k = Math.max(0, this.shakeT / (this.shakeT0 || 0.25)), a = this.shakeAmt * k * 0.022, q = this.shakeClock;
      c.rotateX((Math.sin(q * 47.3) * 0.6 + Math.sin(q * 83.1 + 1.7) * 0.4) * a); c.rotateY((Math.sin(q * 53.9 + 0.6) * 0.6 + Math.sin(q * 91.7 + 2.9) * 0.4) * a); if (this.shakeT <= 0) this.shakeAmt = 0;
    }
    c.updateProjectionMatrix(); c.updateMatrixWorld(); this.sub.set(0, 0);
    this.right.setFromMatrixColumn(c.matrixWorld, 0); this.up.setFromMatrixColumn(c.matrixWorld, 1); this.fwd.setFromMatrixColumn(c.matrixWorld, 2).negate();
    const S = this.sky; S.mesh.visible = true; S.mesh.position.copy(c.position); S.u.time.value = this.post.time; S.u.bolt.value = CALM.on ? 0 : this.post.flash;
  }
  viewIsDefault() { return Math.abs(this.view.yaw - YAW) < 1e-5 && Math.abs(this.view.pitch - PITCH) < 1e-5; }
  _rt(w, h, depth, linear) {
    return new THREE.WebGLRenderTarget(w, h, {
      minFilter: linear ? THREE.LinearFilter : THREE.NearestFilter, magFilter: linear ? THREE.LinearFilter : THREE.NearestFilter,
      type: this.hdr ? THREE.HalfFloatType : THREE.UnsignedByteType, depthBuffer: depth, stencilBuffer: false, generateMipmaps: false,
    });
  }

  _buildPasses() {
    const quad = new THREE.PlaneGeometry(2, 2);
    this.quadScene = new THREE.Scene(); this.quadCam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
    this.quad = new THREE.Mesh(quad, null); this.quadScene.add(this.quad); this.quad.frustumCulled = false;
    this.brightMat = new THREE.ShaderMaterial({
      // every world pixel under the cell is read (N x N, set in resize), so a candle's glow does not flicker as the camera slides
      defines: { N: 3 }, uniforms: { tex: { value: null }, cell: { value: new THREE.Vector2() } }, vertexShader: QUAD_VS, depthTest: false, depthWrite: false,
      fragmentShader: `uniform sampler2D tex; uniform vec2 cell; varying vec2 vUv;
        vec3 b(vec2 o){ vec3 c = texture2D(tex, vUv + o*cell).rgb; float l = max(c.r, max(c.g, c.b)); return c * smoothstep(0.72, 1.6, l); }
        void main(){ vec3 c = vec3(0.0); for (int y = 0; y < N; y++) for (int x = 0; x < N; x++) c += b((vec2(float(x), float(y)) + 0.5) / float(N) - 0.5); gl_FragColor = vec4(c / float(N * N), 1.0); }`,
    });
    this.blurMat = new THREE.ShaderMaterial({
      uniforms: { tex: { value: null }, dir: { value: new THREE.Vector2() } }, vertexShader: QUAD_VS, depthTest: false, depthWrite: false,
      fragmentShader: `uniform sampler2D tex; uniform vec2 dir; varying vec2 vUv;
        void main(){ vec3 c = texture2D(tex, vUv).rgb*0.227;
          c += (texture2D(tex, vUv+dir*1.384).rgb + texture2D(tex, vUv-dir*1.384).rgb)*0.316;
          c += (texture2D(tex, vUv+dir*3.230).rgb + texture2D(tex, vUv-dir*3.230).rgb)*0.070;
          gl_FragColor = vec4(c, 1.0); }`,
    });
    const P = this.post;
    this.finalMat = new THREE.ShaderMaterial({
      uniforms: {
        tex: { value: null }, bloomTex: { value: null }, rtSize: { value: new THREE.Vector2() }, scale: { value: 1 }, sub: { value: new THREE.Vector2() },
        flash: { value: 0 }, fade: { value: 0 }, fadeColor: { value: P.fadeColor }, hurt: { value: 0 }, vignette: { value: P.vignette }, saturation: { value: P.saturation },
        lift: { value: P.lift }, gain: { value: P.gain }, exposure: { value: 1 }, bloom: { value: P.bloom }, dawn: { value: 0 }, view: { value: new THREE.Vector2() }, time: { value: 0 },
      },
      vertexShader: QUAD_VS, depthTest: false, depthWrite: false,
      fragmentShader: `uniform sampler2D tex; uniform sampler2D bloomTex; uniform vec2 rtSize; uniform float scale; uniform vec2 sub; uniform vec2 view;
        uniform float flash, fade, hurt, vignette, saturation, exposure, bloom, dawn, time; uniform vec3 fadeColor, lift, gain;
        const float bayer[16] = float[16](0.,8.,2.,10.,12.,4.,14.,6.,3.,11.,1.,9.,15.,7.,13.,5.);
        vec3 toSRGB(vec3 c){ c = max(c, 0.0); return mix(c*12.92, 1.055*pow(c, vec3(1.0/2.4)) - 0.055, step(0.0031308, c)); }
        void main(){
          vec2 frag = gl_FragCoord.xy;
          vec2 bp = frag / scale + vec2(1.0) + sub;          // buffer pixel coordinate (1 px pad)
          vec2 pix = floor(bp);
          vec3 c = texture2D(tex, (pix + 0.5) / rtSize).rgb;
          vec3 bl = texture2D(bloomTex, bp / rtSize).rgb;
          c += bl * bloom;
          c *= exposure;
          // filmic-ish rolloff for lamp hot spots
          c = c / (1.0 + max(c - 0.9, 0.0));
          float l = dot(c, vec3(0.2126, 0.7152, 0.0722));
          float redness = clamp((c.r - max(c.g, c.b)) * 6.0, 0.0, 1.0);
          c = mix(vec3(l), c, mix(saturation, 1.25, redness));
          c = c * gain + lift * (1.0 - l);
          // dawn: the night lifts, warm light floods in
          c = mix(c, c * vec3(1.35, 1.12, 0.86) + vec3(0.05, 0.03, 0.0), dawn);
          vec2 uv = (pix - 1.0 - sub) / view;
          vec2 q = uv - 0.5; float v = 1.0 - dot(q, q) * vignette * 2.2;
          c *= clamp(v, 0.0, 1.0);
          // a blow taken: blood at the edges of the picture only; the middle, where the next blow is read, stays clear
          float he = smoothstep(0.3, 0.66, length(q * vec2(1.0, 0.92))) * hurt; c = mix(c, vec3(0.42, 0.012, 0.018), he * 0.85);
          c = mix(c, vec3(0.75, 0.82, 0.95), flash);
          vec3 s = toSRGB(c);
          s = clamp((s - 0.42) * 1.12 + 0.42, 0.0, 1.0);
          // ordered dither, then quantise: a touch of banding in fog and light, like hand-placed pixels
          int bi = int(mod(pix.x, 4.0)) + int(mod(pix.y, 4.0)) * 4;
          float d = (bayer[bi] / 16.0 - 0.5) / 40.0;
          s = floor((s + d) * 40.0 + 0.5) / 40.0;
          s = mix(s, fadeColor, fade);
          gl_FragColor = vec4(s, 1.0);
        }`,
    });
  }

  resize() {
    const dpr = Math.min(window.devicePixelRatio || 1, 3);
    const pw = Math.round(innerWidth * dpr), ph = Math.round(innerHeight * dpr);
    const s = Math.max(1, Math.round(ph / TARGET_H));
    const bw = Math.ceil(pw / s), bh = Math.ceil(ph / s);
    const px = Math.max(1, Math.round(s / DETAIL)); this.px = px; this.k = s / px; fine.value = Math.max(1, Math.round(this.k)); // px: screen pixels a world pixel; k: world pixels a UI pixel
    this.scale = s; this.bw = bw; this.bh = bh; this.dpr = dpr;
    this.gl.setPixelRatio(fine.value); this.gl.setSize(bw * s / fine.value + 1e-4, bh * s / fine.value + 1e-4, false); // (the ratio only sizes three's own points: a mote stays a UI pixel wide)
    this.canvas.style.width = (bw * s / dpr) + 'px'; this.canvas.style.height = (bh * s / dpr) + 'px';
    const rw = Math.ceil(bw * this.k) + 2, rh = Math.ceil(bh * this.k) + 2; this.rw = rw; this.rh = rh;
    if (this.rt) { this.rt.dispose(); this.bA.dispose(); this.bB.dispose(); }
    this.rt = this._rt(rw, rh, true, false);
    const qw = Math.max(1, Math.ceil(rw / (3 * this.k))), qh = Math.max(1, Math.ceil(rh / (3 * this.k)));
    this.bA = this._rt(qw, qh, false, true); this.bB = this._rt(qw, qh, false, true);
    const taps = Math.max(2, Math.round(3 * this.k)); if (this.brightMat.defines.N !== taps) { this.brightMat.defines.N = taps; this.brightMat.needsUpdate = true; }
    this._updateFrustum();
    if (this.onResize) this.onResize(bw, bh, s);
  }

  _updateFrustum() {
    const ppu = this.ppu * this.zoom * this.k;
    const hw = this.rw / 2 / ppu, hh = this.rh / 2 / ppu;
    const c = this.ortho; c.left = -hw; c.right = hw; c.top = hh; c.bottom = -hh; c.updateProjectionMatrix();
  }

  setZoom(z) { if (Math.abs(z - this.zoom) > 1e-4) { this.zoom = z; this._updateFrustum(); } }
  shake(amount, time = 0.25) { this.shakeAmt = Math.max(this.shakeAmt, amount); if (time > this.shakeT) { this.shakeT = time; this.shakeT0 = time; } }
  // the camera jolts a little along a blow (world x, z direction) and eases back
  kick(dx, dz, amt = 0.1) { const l = Math.hypot(dx, dz) || 1; this.kickV.x += dx / l * amt; this.kickV.z += dz / l * amt; if (this.kickV.length() > 0.35) this.kickV.setLength(0.35); }

  // World point -> buffer pixel position on screen (top-left origin), for HUD anchoring.
  project(v, out = { x: 0, y: 0 }) {
    const p = v.clone().project(this.camera);
    out.x = ((p.x * 0.5 + 0.5) * this.rw - 1 - this.sub.x) / this.k;
    out.y = this.bh - ((p.y * 0.5 + 0.5) * this.rh - 1 - this.sub.y) / this.k;
    return out;
  }

  // Buffer pixel (top-left origin) -> world point on the plane at height y.
  unproject(bx, by, y = 0) {
    const nx = (bx * this.k + 1 + this.sub.x) / this.rw * 2 - 1;
    const ny = ((this.bh - by) * this.k + 1 + this.sub.y) / this.rh * 2 - 1;
    const o = new THREE.Vector3(nx, ny, -1).unproject(this.camera); const d = this.lens ? o.clone().sub(this.camera.position).normalize() : this.fwd;
    const t = (y - o.y) / d.y; return o.addScaledVector(d, t);
  }

  render(dt) {
    const P = this.post; P.time += dt;
    // camera: snap focus to whole buffer pixels along the view plane, keep the remainder for the final pass
    let f = this.focus.clone(); const fog = this.scene.fog; let fogN = 0, fogF = 0;
    if (this.lens) { this._aimLens(dt); if (fog) { fogN = fog.near; fogF = fog.far; const F = this.lens.fog || [10, 62]; fog.near = F[0]; fog.far = F[1]; } } // the place's fog is measured for a camera 80 m away
    else if (this.shakeT > 0) {
      // smooth noise (two sines per axis) instead of a new random spot each frame: a rumble, not a jitter; it fades
      // out with the square of the time left, so a blow lands hard and settles quickly
      this.shakeT -= dt; this.shakeClock += dt; const k = Math.max(0, this.shakeT / (this.shakeT0 || 0.25)); const a = this.shakeAmt * Math.min(1, k * 1.6) * (0.35 + 0.65 * k);
      const c = this.shakeClock; const nx = Math.sin(c * 47.3) * 0.6 + Math.sin(c * 83.1 + 1.7) * 0.4, ny = Math.sin(c * 53.9 + 0.6) * 0.6 + Math.sin(c * 91.7 + 2.9) * 0.4;
      f.addScaledVector(this.right, nx * a * 0.5).addScaledVector(this.up, ny * a * 0.5);
      if (this.shakeT <= 0) this.shakeAmt = 0;
    }
    if (this.kickV.lengthSq() > 1e-6) { f.add(this.kickV); this.kickV.multiplyScalar(Math.exp(-dt * 16)); }
    let sx = 0, sy = 0;
    if (!this.lens) {
    const ppu = this.ppu * this.zoom * this.k;
    const fx = f.dot(this.right), fy = f.dot(this.up), fz = f.dot(this.fwd);
    sx = Math.round(fx * ppu) / ppu; sy = Math.round(fy * ppu) / ppu;
    this.sub.set((fx - sx) * ppu, (fy - sy) * ppu);
    this.camera.position.copy(this.right).multiplyScalar(sx).addScaledVector(this.up, sy).addScaledVector(this.fwd, fz - DIST);
    this.camera.updateMatrixWorld();
    }
    if (this.onBeforeRender) this.onBeforeRender(sx, sy);

    const gl = this.gl;
    // shadows: every frame, every other frame (BALANCED) or never (FAST: the moon stops casting, set by the game)
    const sm = gl.shadowMap; this._frame = (this._frame || 0) + 1;
    sm.autoUpdate = false; sm.needsUpdate = (this.shadowEvery || 1) <= 1 || this._frame % this.shadowEvery === 0;
    gl.setRenderTarget(this.rt); gl.render(this.scene, this.camera);
    if (this.lens && fog) { fog.near = fogN; fog.far = fogF; }
    // keep every shader program once built: three.js frees a program when its last material goes (an attack's
    // telegraph, a burst) and builds it again on the next one, a visible hitch on phones
    const ps = gl.info.programs;
    if (ps && ps.length !== this._pinN) { for (const p of ps) if (!p._pinned) { p._pinned = true; p.usedTimes++; } this._pinN = ps.length; }
    // bloom
    this.quad.material = this.brightMat; this.brightMat.uniforms.tex.value = this.rt.texture; this.brightMat.uniforms.cell.value.set(1 / this.bA.width, 1 / this.bA.height);
    gl.setRenderTarget(this.bA); gl.render(this.quadScene, this.quadCam);
    this.quad.material = this.blurMat;
    this.blurMat.uniforms.tex.value = this.bA.texture; this.blurMat.uniforms.dir.value.set(1 / this.bA.width, 0); gl.setRenderTarget(this.bB); gl.render(this.quadScene, this.quadCam);
    this.blurMat.uniforms.tex.value = this.bB.texture; this.blurMat.uniforms.dir.value.set(0, 1 / this.bA.height); gl.setRenderTarget(this.bA); gl.render(this.quadScene, this.quadCam);
    // final
    const u = this.finalMat.uniforms; this.quad.material = this.finalMat;
    u.tex.value = this.rt.texture; u.bloomTex.value = this.bA.texture; u.rtSize.value.set(this.rt.width, this.rt.height); u.scale.value = this.px;
    u.sub.value.set(this.sub.x, this.sub.y); u.view.value.set(this.bw * this.k, this.bh * this.k);
    u.flash.value = CALM.on ? P.flash * 0.2 : P.flash; u.fade.value = Math.max(P.fade, P.veil || 0); u.hurt.value = P.hurt; u.vignette.value = P.vignette; u.saturation.value = P.saturation * (1 - P.desat);
    u.exposure.value = P.exposure; u.bloom.value = P.bloom; u.dawn.value = P.dawn; u.time.value = P.time;
    gl.setRenderTarget(null); gl.render(this.quadScene, this.quadCam);
  }
}
