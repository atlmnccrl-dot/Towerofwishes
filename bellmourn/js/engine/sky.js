// The sky behind a cinematic lens (renderer.js setLens). The game's own camera only ever looks down, so the world has
// no sky; a camera at eye height needs one. A dome round the camera: the mist's colour at the horizon rising to the
// dark, slow banks of cloud, stars where they part, and a moon with its halo. Colours come from the place's own fog
// and background unless a shot asks for others.
import * as THREE from '../../vendor/three.module.min.js';

export class Sky {
  constructor() {
    this.u = {
      horizon: { value: new THREE.Color() }, zenith: { value: new THREE.Color() }, glow: { value: new THREE.Color(0, 0, 0) },
      moonDir: { value: new THREE.Vector3(0.3, 0.3, -1).normalize() }, moonCol: { value: new THREE.Color(1.5, 1.6, 1.9) }, moonR: { value: 0.0 },
      time: { value: 0 }, cloud: { value: 1 }, bolt: { value: 0 },
    };
    const m = new THREE.ShaderMaterial({
      uniforms: this.u, side: THREE.BackSide, depthWrite: false, depthTest: false, fog: false,
      vertexShader: 'varying vec3 vD; void main(){ vD = position; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
      fragmentShader: `varying vec3 vD; uniform vec3 horizon, zenith, glow, moonDir, moonCol; uniform float moonR, time, cloud, bolt;
        float h(vec2 p){ return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
        float n(vec2 p){ vec2 i = floor(p), f = fract(p); f = f*f*(3.-2.*f); return mix(mix(h(i), h(i+vec2(1,0)), f.x), mix(h(i+vec2(0,1)), h(i+vec2(1,1)), f.x), f.y); }
        float fb(vec2 p){ return n(p)*.5 + n(p*2.1+3.)*.27 + n(p*4.3+7.)*.15 + n(p*8.7)*.08; }
        void main(){
          vec3 d = normalize(vD); float y = max(d.y, 0.0);
          vec3 c = mix(horizon, zenith, pow(smoothstep(0.0, 0.62, y), 0.62));
          c += glow * exp(-y * 9.0);
          vec2 q = d.xz / (y + 0.16);
          float k = fb(q * 0.75 + vec2(time * 0.012, time * 0.004)); float bank = smoothstep(0.42, 0.72, k) * cloud * smoothstep(0.02, 0.2, y);
          float star = step(0.9965, h(floor(d.xy / max(0.2, abs(d.z)) * 95.0) + floor(d.z * 2.0))) * smoothstep(0.12, 0.5, y) * (1.0 - bank);
          c += vec3(0.5, 0.56, 0.7) * star;
          float a = acos(clamp(dot(d, moonDir), -1.0, 1.0));
          if (moonR > 0.0) {
            float disc = smoothstep(moonR, moonR * 0.95, a); vec3 mx = normalize(cross(vec3(0,1,0), moonDir)); vec2 mp = vec2(dot(d, mx), d.y - moonDir.y) / moonR;
            float seas = smoothstep(0.42, 0.68, fb(mp * 1.7 + 5.0)); vec3 face = moonCol * (1.0 - 0.42 * seas) * (1.0 - 0.25 * dot(mp, mp));
            c += moonCol * 0.2 * exp(-max(0.0, a - moonR) / (moonR * 0.55 + 0.02)) ; c = mix(c, face, disc);
          }
          vec3 lit = mix(horizon * 0.75, zenith, 0.35) + moonCol * 0.1 * exp(-a * 2.6) * step(0.0001, moonR);
          c = mix(c, lit * (0.65 + 0.8 * smoothstep(0.75, 0.45, k)), bank * 0.82);
          c += vec3(0.5, 0.58, 0.8) * bolt * (0.25 + 0.75 * k);
          gl_FragColor = vec4(c, 1.0);
        }`,
    });
    this.mesh = new THREE.Mesh(new THREE.SphereGeometry(50, 32, 20), m); this.mesh.frustumCulled = false; this.mesh.renderOrder = -1000; this.mesh.visible = false;
  }
  // o: horizon, zenith (colours), glow [r,g,b], moon { yaw, pitch, r (degrees), color [r,g,b] }, clouds
  set(scene, o = {}) {
    const u = this.u; const fog = scene.fog ? scene.fog.color : new THREE.Color(0x2a3442); const bg = scene.background && scene.background.isColor ? scene.background : fog;
    if (o.horizon !== undefined) u.horizon.value.set(o.horizon); else u.horizon.value.copy(fog);
    if (o.zenith !== undefined) u.zenith.value.set(o.zenith); else u.zenith.value.copy(bg).multiplyScalar(0.35);
    u.glow.value.setRGB(...(o.glow || [0, 0, 0])); u.cloud.value = o.clouds ?? 1;
    const M = o.moon; u.moonR.value = M ? (M.r ?? 5) * Math.PI / 180 : 0;
    if (M) { const y = (M.yaw ?? 0) * Math.PI / 180, p = (M.pitch ?? 20) * Math.PI / 180; u.moonDir.value.set(Math.sin(y) * Math.cos(p), Math.sin(p), Math.cos(y) * Math.cos(p)); u.moonCol.value.setRGB(...(M.color || [1.5, 1.6, 1.9])); }
  }
}
