// Co-op snapshots: the host's world as compact messages, and the guest's mirror of it. Pure (no DOM): Node tests
// pack a real World and apply it to a mirror. Host-authoritative: the host runs the one real simulation; the guest
// never steps a simulation of its own, it shows what the host says.
//
// A snapshot: { n, t, ents: [{ id, s?: spawn info (first time only), d: changed fields }], gone: [ids],
//               projs: [...], hz: [...], zs: [...], ev: [...], meter }
// Entities are sent as deltas against what this guest last received (the transport is reliable and in order);
// projectiles, hazards and zones are sent whole each time (few and short-lived). Events go once, with entity
// references turned into ids. Every field that is a number, a string or a boolean is sent (rounded), so a boss's
// own animation fields reach the guest without a list per boss; objects that are logic only (AI, hit sets, defs,
// stats, closures) are not.

const SKIP = new Set(['ai', 'def', 'stats', 'kit', 'buf', 'inp', 'netInp', 'lastNet', 'think', 'hitSet', 'T', 'B', 'tr', 'echo', 'buffs', 'src', 'prop', 'tele', 'atk', 'status', 'lockOn', 'raiser', 'owner', 'target', 'parent', 'mine', 'hp0']);
const ROUND = (v) => (typeof v === 'number' ? (Number.isFinite(v) ? Math.round(v * 1000) / 1000 : 0) : v);

// the fields of an object worth sending: numbers, strings, booleans, small arrays of numbers; nested plain objects
// listed in NEST are flattened to their own primitive fields
function prims(o, skip = SKIP) {
  const out = {};
  for (const k in o) {
    if (skip.has(k)) continue; const v = o[k]; const t = typeof v;
    if (t === 'number' || t === 'boolean' || t === 'string') out[k] = ROUND(v);
    else if (Array.isArray(v) && v.length <= 8 && v.every((x) => typeof x === 'number')) out[k] = v.map(ROUND);
  }
  return out;
}
const sub = (o) => (o ? prims(o, new Set(['src', 'hitSet', 'prop', 'onStrike', 'onEnd', 'fn'])) : null);
const statusOf = (s) => { const o = {}; for (const k in s || {}) if (s[k]) o[k] = 1; return o; };

// what the guest needs to make the entity in the first place
function spawnInfo(e) {
  const s = { team: e.team, type: e.type, kind: e.boss ? 'boss' : (e.team === 'hero' ? (e.human ? 'partner' : (e.ally ? 'ally' : 'hero')) : 'foe') };
  if (e.heroId) s.heroId = e.heroId;
  if (e.stats) { s.weapon = e.stats.weapon || null; s.armorTier = e.stats.armorTier | 0; s.lookId = e.stats.lookId || null; }
  if (e.def && e.def.tier !== undefined) s.tier = e.def.tier;
  if (e.elite) s.elite = e.elite; if (e.element) s.element = e.element; if (e.mini) s.mini = true;
  return s;
}

// the host keeps one Packer per guest
export class Packer {
  constructor() { this.last = new Map(); this.n = 0; }
  reset() { this.last.clear(); }
  pack(world, events = [], extra = {}) {
    const ents = [], seen = new Set();
    for (const e of world.ents) {
      seen.add(e.id); const now = prims(e); now.st = statusOf(e.status); now.atk = sub(e.atk); now.tele = sub(e.tele);
      const prev = this.last.get(e.id); const d = {};
      if (!prev) Object.assign(d, now);
      else for (const k in now) { const a = now[k], b = prev[k]; if (typeof a === 'object' && a !== null) { if (JSON.stringify(a) !== JSON.stringify(b)) d[k] = a; } else if (a !== b) d[k] = a; }
      for (const k in prev || {}) if (!(k in now)) d[k] = null;
      if (!prev) ents.push({ id: e.id, s: spawnInfo(e), d }); else if (Object.keys(d).length) ents.push({ id: e.id, d });
      this.last.set(e.id, now);
    }
    const gone = []; for (const id of this.last.keys()) if (!seen.has(id)) { gone.push(id); this.last.delete(id); }
    const ref = (v) => (v && typeof v === 'object' && v.id !== undefined && v.team ? { ref: v.id } : undefined);
    const ev = events.map((x) => { const o = { type: x.type }; for (const k in x) { if (k === 'type') continue; const v = x[k]; const t = typeof v; if (t === 'number' || t === 'string' || t === 'boolean') o[k] = ROUND(v); else { const r = ref(v); if (r) o[k] = r; } } return o; });
    return {
      n: ++this.n, t: ROUND(world.t), ents, gone, ev, meter: ROUND(world.meter || 0),
      projs: world.projs.map((p) => ({ ...prims(p), src: p.src ? p.src.id : null })),
      hz: world.hazards.map((h) => prims(h, new Set(['src', 'hitSet', 'prop', 'onHit', 'onEnd']))),
      zs: world.zones.map((z) => prims(z, new Set(['src', 'hitSet', 'prop', 'onHit', 'onEnd']))),
      ...extra,
    };
  }
}

// ---- the guest's side: a mirror World (an ordinary World that is never stepped), kept in step with snapshots.
// Positions and facing ease between snapshots (interp); animation clocks run on locally between them.
const LERP_KEYS = ['x', 'z', 'face', 'leapH'];
export function makeEntity(mirror, id, s, d) {
  let e = null;
  try {
    if (s.kind === 'boss') e = mirror.spawnBoss(s.type, d.x || 0, d.z || 0, { mini: s.mini });
    else if (s.team === 'hero') { e = mirror._heroEnt(d.x || 0, d.z || 0, { heroId: s.heroId, weapon: s.weapon, armorTier: s.armorTier, lookId: s.lookId }); e.ally = true; e.human = s.kind === 'partner' || s.kind === 'hero'; mirror.allies.push(e); } // on the guest every person's warden (the host's too) is a 'human' of the party
    else e = mirror.spawnFoe(s.type, d.x || 0, d.z || 0, { tier: s.tier || 0, elite: s.elite, element: s.element, rise: false });
  } catch (err) { e = null; }
  if (!e) e = mirror._ent({ team: s.team || 'foe', type: s.type, def: { look: { body: 0x444444 } } }); // an unknown kind: a stand-in, never a crash
  e.id = id; e.netSpawn = s; e.stats = e.stats || {}; if (s.team === 'hero') Object.assign(e.stats, { weapon: s.weapon, armorTier: s.armorTier, lookId: s.lookId });
  return e;
}
export function apply(mirror, snap, now) {
  const byId = mirror.byId || (mirror.byId = new Map());
  for (const { id, s, d } of snap.ents) {
    let e = byId.get(id);
    if (!e && s) { e = makeEntity(mirror, id, s, d); byId.set(id, e); }
    if (!e) continue;
    for (const k in d) {
      const v = d[k];
      if (k === 'st') { e.status = {}; for (const q in v || {}) e.status[q] = { t: 1 }; continue; }
      if (k === 'atk' || k === 'tele') { e[k] = v; continue; }
      if (LERP_KEYS.includes(k) && e.netT !== undefined) { (e.net1 || (e.net1 = {}))[k] = v; continue; } // eased toward in interp()
      e[k] = v === null ? undefined : v;
    }
    e.netT = now;
  }
  for (const id of snap.gone || []) { const e = byId.get(id); if (e) { byId.delete(id); mirror.ents = mirror.ents.filter((x) => x !== e); mirror.allies = mirror.allies.filter((x) => x !== e); } }
  // the short-lived things: rebuilt whole
  const ent = (id) => (id === null || id === undefined ? null : byId.get(id) || null);
  mirror.projs = (snap.projs || []).map((p) => ({ ...p, src: ent(p.src), hitSet: new Set() }));
  mirror.hazards = (snap.hz || []).map((h) => ({ ...h, hitSet: new Set() }));
  mirror.zones = (snap.zs || []).map((z) => ({ ...z, hitSet: new Set() }));
  mirror.meter = snap.meter || 0; mirror.t = snap.t;
  // events: references back to the mirror's entities
  return (snap.ev || []).map((x) => { const o = { ...x }; for (const k in o) if (o[k] && typeof o[k] === 'object' && 'ref' in o[k]) o[k] = ent(o[k].ref); return o; });
}
// between snapshots: positions ease toward the latest target, whatever the frame rate (a slow frame never stalls
// it), and jump when far behind (a knock-back, a teleport, a long hitch); clocks run on
export function interp(mirror, dt, now, span = 0.06) {
  const k = Math.min(1, dt / Math.max(0.016, span));
  for (const e of mirror.ents) {
    if (e.net1) for (const q in e.net1) {
      const b = e.net1[q]; const a = e[q] ?? b;
      if (q === 'face') { let df = (b - a) % (Math.PI * 2); if (df > Math.PI) df -= Math.PI * 2; else if (df < -Math.PI) df += Math.PI * 2; e.face = a + df * k; }
      else if (Math.abs(b - a) > 3) e[q] = b; else e[q] = a + (b - a) * k;
    }
    e.animT += dt; if (e.dead) e.deadT = (e.deadT || 0) + dt;
  }
}
