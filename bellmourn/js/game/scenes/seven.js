// THE SEVENFOLD PRISON's scenes (docs/transition/README.md): the sky behind the Bell once Orrin has fallen, the Haven
// before the first door, and what is left in the nave when the First Shepherd is gone.
// PROPOSAL: every line, every card, every shot.
import * as THREE from '../../../vendor/three.module.min.js';
import { cam, spawn, walk, say, wait, fade, sound, call, flag, title, tween, lens, noLens, par, seq } from '../cutscene.js';
import { CALM } from '../../engine/calm.js';
import { heroP, bossP, bellP, has } from './util.js';
import { gathering } from './act2.js';

const cl = (v) => Math.max(0, Math.min(1, v)), soft = (k) => { k = cl(k); return k * k * (3 - 2 * k); }, mix = (a, b, k) => a + (b - a) * k;
const by = (S, ids, text, o = {}) => { const id = ids.find((x) => has(S, x)); return id ? say(id === S.lead ? 'lead' : id, text, o) : null; };

// ------------------------------------------------------------------ the seven doors
// Seven stone frames standing on nothing, in an arc far behind the Bell. They are drawn into being one line at a time;
// one of them has a light behind it.
function doorsInTheSky(S, B) {
  const old = S.level.sevenDoors; if (old) return old; const root = new THREE.Group(); S.level.group.add(root); const doors = [];
  const box = new THREE.BoxGeometry(1, 1, 1);
  for (let i = 0; i < 7; i++) {
    const a = (i - 3) / 3; const g = new THREE.Group(); g.position.set(B.x + a * 31, 11 + (1 - a * a) * 10, B.z - 46 - (1 - a * a) * 10); g.rotation.y = -a * 0.45; g.scale.setScalar(1.9 + (1 - a * a) * 0.35); root.add(g);
    const stone = new THREE.MeshBasicMaterial({ color: new THREE.Color(0, 0, 0), fog: false }), leaf = new THREE.MeshBasicMaterial({ color: new THREE.Color(0, 0, 0), fog: false }), rim = new THREE.MeshBasicMaterial({ color: new THREE.Color(0, 0, 0), fog: false }), slitM = new THREE.MeshBasicMaterial({ color: new THREE.Color(1.5, 1.12, 0.62), fog: false });
    const P = []; const put = (w, h, d, x, y, z, m) => { const q = new THREE.Mesh(box, m); q.scale.set(w, h, d); q.position.set(x, y, z); g.add(q); return q; };
    P.push(put(0.42, 4, 0.5, -1.15, 2, 0, stone), put(0.42, 4, 0.5, 1.15, 2, 0, stone), put(3.0, 0.5, 0.6, 0, 4.2, 0, stone), put(2.2, 0.28, 0.5, 0, 4.6, 0, stone), put(3.1, 0.3, 1.1, 0, -0.15, 0, stone), put(3.7, 0.3, 1.6, 0, -0.45, 0, stone));
    put(1.9, 3.95, 0.05, 0, 2, -0.08, leaf); const slit = put(0.01, 3.9, 0.06, 0, 2, 0, slitM); put(0.05, 3.95, 0.1, -0.92, 2, 0.06, rim); put(0.05, 3.95, 0.1, 0.92, 2, 0.06, rim); put(1.88, 0.05, 0.1, 0, 3.94, 0.06, rim);
    for (let k = 0; k < 7; k++) put(0.09, k === i ? 0.3 : 0.14, 0.1, -0.6 + k * 0.2, 4.2, 0.32, rim); // seven notches over every door; its own is cut deep
    g.visible = false; doors.push({ g, stone, leaf, rim, k: 0, lit: 0, set(k, lit = 0) { this.k = k; this.lit = lit; g.visible = k > 0.01; stone.color.setRGB(0.055 * k + 0.2 * lit, 0.065 * k + 0.15 * lit, 0.1 * k + 0.09 * lit); leaf.color.setRGB(0.004, 0.005, 0.01); rim.color.setRGB(0.2 * k + 0.9 * lit, 0.23 * k + 0.6 * lit, 0.34 * k + 0.1 * lit); slit.visible = lit > 0.01; slit.scale.x = 0.04 + 1.7 * lit * lit; } });
  }
  return (S.level.sevenDoors = { root, doors });
}
const NOTES = [98, 110, 123.5, 130.8, 146.8, 164.8, 185]; // one toll to a door, climbing

export const cross = {
  id: 'seven.cross', music: 'none',
  steps: (S) => {
    const B = bellP(S), h = heroP(S); const spot = { x: B.x - 0.9, z: B.z + 3.6 }; let D = null;
    return [
      spawn('lead', { use: 'hero' }),
      walk('lead', spot, { face: { x: B.x, z: B.z - 10 }, wait: false }),
      call((cs) => { D = doorsInTheSky(S, B); for (const d of D.doors) d.set(0); cs.g.atmos.lightning = false; cs.g.sound.setRain(0.35); }),
      // over the warden's shoulder, past the cracked Bell: a seam runs down the sky
      par(lens((k, cs, t) => ({ pos: [spot.x + 1.5, mix(1.5, 11.5, soft((t - 1.2) / 3.2)), spot.z + mix(3.4, 1.4, soft((t - 1.2) / 3.2))], look: [B.x + 0.4, mix(3.2, 15.5, soft((t - 1.0) / 3.0)), B.z - 20], fov: mix(46, 56, soft((t - 1.0) / 3.0)), fog: [30, 160] }), 7.2, { wait: false }), wait(7.2),
        seq(wait(1.0), title('THE SKY BEHIND THE BELL HAS SEAMS IN IT.', '', 2.6, { style: 'low' })),
        ...NOTES.map((f, i) => seq(wait(2.7 + i * 0.5), call((cs) => { cs.g.sound.play('toll', { f, vol: 0.5 + i * 0.05 }); if (cs.g.settings.shake !== false) cs.g.r.shake(0.12 + i * 0.03, 0.3); }), tween((k) => D && D.doors[i].set(soft(k)), 0.8)))),
      // the first one wakes
      par(lens((k, cs, t) => { const d = D && D.doors[0].g.position; const x = d ? d.x : B.x - 27, y = d ? d.y : 13, z = d ? d.z : B.z - 44; const e = soft(k); return { pos: [mix(spot.x - 2, spot.x - 8, e), mix(9, 10, e), mix(spot.z - 6, spot.z - 12, e)], look: [x + mix(7, 5.2, e), y + mix(3, 3.8, e), z], fov: mix(46, 27, e), roll: mix(0, -3, e), fog: [30, 160] }; }, 5.4, { wait: false }), wait(5.4),
        seq(wait(0.7), sound('gate', { vol: 0.8 }), sound('boom', { vol: 0.5 }), tween((k, cs) => { if (D) D.doors[0].set(1, soft(k)); cs.g.r.post.flash = CALM.on ? 0 : 0.12 * Math.sin(k * Math.PI); }, 1.6)),
        seq(wait(1.0), call((cs) => { const c = cs.g.sound; if (c.ctx && c._choir) c._choir(c.ctx.currentTime, [98, 146.8, 196, 246.9], 4, 0.05); })),
        seq(wait(2.0), title('SEVEN DOORS', 'ONE OF THEM HAS OPENED', 3.2, { style: 'name', at: 'right' }))),
      // back on the stones
      lens((k) => ({ pos: [spot.x + 2.3, 1.35, spot.z + mix(0.2, -0.3, soft(k))], look: [spot.x + 0.1, 1.6, spot.z - 0.1], fov: mix(44, 40, soft(k)), fog: [8, 60] }), 9, { wait: false }),
      say('lead', 'HE WAS NOT GUARDING A BELL.', { soft: true }),
      say('lead', 'HE WAS STANDING IN FRONT OF THAT.'),
      fade(1, 0.9), noLens(),
      call((cs) => { if (D) for (const d of D.doors) d.set(0); }, { keep: true }),
      flag('act1End'), flag('sevenDoors'),
    ];
  },
};

// ------------------------------------------------------------------ the Haven, before the first door
export const firstDoor = {
  id: 'seven.firstname', music: 'haven', fadeIn: true,
  steps: (S) => [
    ...gathering(S), cam([S.level.def.fire.x + 0.6, 1.2, S.level.def.fire.z + 1.0], { zoom: 1.5, dur: 0 }), fade(0, 1.2),
    title('THE FIRST DOOR', 'THE ROAD OF THE FIRST NAME', 3),
    call((cs) => { const F = cs.g.level && cs.g.level.fire; if (F && F.flare) F.flare(1); const D = cs.S.level.def; cs.g.fx.embers(D.fire.x, 1.1, D.fire.z, 40, [3, 1.5, 0.4]); cs.g.sound.play('lamp'); }),
    by(S, ['lamplighter', 'bellbreaker'], 'ORRIN BETRAYED THIS CITY. EVERY CHILD CAN TELL YOU THAT.'),
    by(S, ['wren', 'huntress'], 'EVERY CHILD CAN. WHO TAUGHT THEM TO?'),
    by(S, ['kestrel'], 'MY FATHER\'S REGISTER HAD A MARK IN THE COVER. SEVEN NOTCHES. I THOUGHT IT WAS A MAKER\'S MARK.'),
    say('lead', 'THE SAME SEVEN ARE CUT OVER THAT DOOR.'),
    say('lead', 'SO WE ASK WHOEVER KEEPS IT.'),
    flag('door1Open'),
  ],
};

// ------------------------------------------------------------------ the First Shepherd has fallen
// The register is dark but for one slot. What it could not account for says so. The name is earned here.
export const athoth = {
  id: 'athoth.post', music: 'none',
  steps: (S) => {
    const h = heroP(S), b = bossP(S); const Z = S.def && S.def.boss ? S.def.boss.zone : [h.x - 9, h.z - 9, h.x + 9, h.z + 9]; const wz = Z[1] + 0.3, slot = { x: 9.26, y: 1.39, z: wz + 0.1 }; // the last slot: props/firstname.js register().last
    const stand = { x: slot.x - 3.3, z: wz + 2.7 }; const ises = has(S, 'bellchoir') && S.lead !== 'bellchoir', kes = has(S, 'kestrel') && S.lead !== 'kestrel';
    const at = (p, l, f, o = {}) => ({ pos: p, look: l, fov: f, fog: [16, 90], ...o });
    return [
      spawn('lead', { use: 'hero' }), spawn('body', { use: 'boss' }), call((cs) => { cs.g.sound.setRain(0); }),
      // where it fell: the mask, on the stones, very close; the wall behind it putting out its lights
      par(lens((k) => at([b.x + mix(3.4, 2.6, soft(k)), mix(0.5, 1.1, soft(k)), b.z + mix(4.6, 5.6, soft(k))], [mix(b.x, 0, soft(k)), mix(0.9, 4.4, soft(k)), mix(b.z, wz, soft(k))], 50, { roll: mix(-9, 0, soft(k)) }), 4.2, { wait: false }), wait(4.2)),
      fade(1, 0.35), call((cs) => { const e = cs.actor('body'); if (e) { e.wasHidden = !!e.hidden; e.hidden = true; } const l = cs.actor('lead'); if (l) { l.x = stand.x - 2.6; l.z = stand.z + 1.6; } }),
      kes ? spawn('kestrel', { hero: 'kestrel', x: stand.x - 1.9, z: stand.z + 0.9, face: Math.PI * 0.8 }) : null,
      ises ? spawn('bellchoir', { hero: 'bellchoir', x: stand.x + 0.9, z: stand.z - 1.2, face: Math.PI * 0.75 }) : null,
      walk('lead', stand, { face: slot, wait: false }),
      lens((k) => at([mix(8.9, 8.5, soft(k)), mix(2.3, 1.8, soft(k)), wz + mix(6.8, 5.6, soft(k))], [mix(6.6, 7.5, soft(k)), 1.8, wz], mix(50, 44, soft(k))), 7, { wait: false }), fade(0, 0.5), wait(0.5),
      say('lead', 'EVERY NAME IT EVER KEPT WAS ON THAT WALL. NOW LOOK.', { soft: true }),
      say('lead', 'ONE SLOT IS STILL LIT.'),
      kes ? say('kestrel', 'I KNOW THESE MARKS. THIEF. DEBTOR. WITNESS. THE GAOL NEVER CHOSE THEM. WE COPIED THEM OUT.') : say('lead', 'THIEF. DEBTOR. WITNESS. THE GAOL\'S OWN WORDS. THE GAOL ONLY COPIED THEM.'),
      ises ? say('bellchoir', 'THAT ONE IS MINE. ONE CHILD, ONE NAME. IT COUNTED ME, AND IT GOT FORTY-TWO.') : title('THE LAST SLOT READS: CHOIR CHILD. ONE NAME. FORTY-TWO VOICES.', '', 4.4, { style: 'low' }),
      say('lead', 'THEN IT COULD BE WRONG. ALL THIS TIME, IT COULD BE WRONG.'),
      say('lead', 'AND IT WAS SORTING US LONG BEFORE ORRIN TOUCHED THE BELL.'),
      // the slot itself, and the name, earned
      par(lens((k) => at([mix(slot.x - 1.6, slot.x - 0.5, soft(k)), 1.5, wz + mix(2.6, 1.5, soft(k))], [slot.x - 0.55, slot.y, wz], 38), 1.6, { wait: false }), wait(1.6)),
      call((cs) => { cs.g.sound.play('bigBell', { vol: 0.9 }); if (cs.g.settings.shake !== false) cs.g.r.shake(0.4, 0.6); cs.g.fx.embers(h.x, 1.2, h.z, 40, [3, 2.5, 1.4]); }),
      title('ATHOTH', 'THE FIRST SHEPHERD. ITS NAME IS WON', 4.2, { style: 'name', at: 'left' }),
      sound('nameBait', { vol: 0.8 }), title('FIRST VOICE', 'A NEW KIND OF BOON CAN ANSWER YOU NOW', 4.2, { style: 'name', at: 'left' }),
      fade(1, 0.6), noLens(), call((cs) => { const e = cs.actor('body'); if (e) e.hidden = !!e.wasHidden; }, { keep: true }), fade(0, 0.6), flag('athothFallen'),
    ];
  },
};

export default { [cross.id]: cross, [firstDoor.id]: firstDoor, [athoth.id]: athoth };
