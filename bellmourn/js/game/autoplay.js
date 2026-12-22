// Autoplay for end-to-end tests: inside an area it walks on a grid path (closed gates block), opens chests,
// fights with the bot, enters the boss arena and leaves by the exit; on the Old Road (the tutorial) it answers each beat
// (walks when told, one ultimate, gets up again, the title). Everything between areas (the warden, the
// route map, boons, events, shrines, the merchant, the summary) is picked by game.autoInput / autoScreen.
// Pure logic. Cutscenes are skipped by game.autoInput (game.autoChoice picks: SING when it can, else RING).
import { makeBot } from './bot.js';

const S = 0.25, R = 0.39;

export function makeAutoplay(seed = 3) {
  const bot = makeBot(1, seed);
  const st = { grid: null, key: '', path: null, pathT: 0, target: null, visited: new Set(), stuckT: 0, lastPos: null, wiggle: 0 };

  function buildGrid(L, w) {
    const def = L.def; const [x0, z0, x1, z1] = def.bounds; const nx = Math.ceil((x1 - x0) / S), nz = Math.ceil((z1 - z0) / S);
    const solids = L.solids.filter((s) => !s.open);
    const g = new Uint8Array(nx * nz);
    for (let j = 0; j < nz; j++) for (let i = 0; i < nx; i++) {
      const x = x0 + (i + 0.5) * S, z = z0 + (j + 0.5) * S; let ok = x > x0 + R && x < x1 - R && z > z0 + R && z < z1 - R;
      if (ok) for (const s of solids) { if (s.r !== undefined) { if (Math.hypot(x - s.x, z - s.z) < s.r + R) { ok = false; break; } } else { const cx = Math.max(s.x0, Math.min(s.x1, x)), cz = Math.max(s.z0, Math.min(s.z1, z)); if ((x - cx) ** 2 + (z - cz) ** 2 < R * R) { ok = false; break; } } }
      g[j * nx + i] = ok ? 1 : 0;
    }
    return { g, nx, nz, x0, z0 };
  }
  const cellOf = (G, x, z) => [Math.max(0, Math.min(G.nx - 1, Math.floor((x - G.x0) / S))), Math.max(0, Math.min(G.nz - 1, Math.floor((z - G.z0) / S)))];
  function nearestFree(G, i, j) { if (G.g[j * G.nx + i]) return [i, j]; for (let r = 1; r < 14; r++) for (let dj = -r; dj <= r; dj++) for (let di = -r; di <= r; di++) { const a = i + di, b = j + dj; if (a >= 0 && b >= 0 && a < G.nx && b < G.nz && G.g[b * G.nx + a]) return [a, b]; } return [i, j]; }
  function bfs(G, from, to) {
    const [si, sj] = nearestFree(G, ...from), [ti, tj] = nearestFree(G, ...to);
    const prev = new Int32Array(G.nx * G.nz).fill(-1); const q = [sj * G.nx + si]; prev[q[0]] = q[0]; let head = 0; const T = tj * G.nx + ti;
    while (head < q.length) { const k = q[head++]; if (k === T) break; const i = k % G.nx, j = (k / G.nx) | 0; for (const [di, dj] of [[1, 0], [-1, 0], [0, 1], [0, -1], [1, 1], [1, -1], [-1, 1], [-1, -1]]) { const a = i + di, b = j + dj; if (a < 0 || b < 0 || a >= G.nx || b >= G.nz) continue; const n = b * G.nx + a; if (prev[n] !== -1 || !G.g[n]) continue; if (di && dj && (!G.g[j * G.nx + a] || !G.g[b * G.nx + i])) continue; prev[n] = k; q.push(n); } }
    if (prev[T] === -1) return null;
    const path = []; let k = T; while (k !== prev[k]) { path.push({ x: G.x0 + (k % G.nx + 0.5) * S, z: G.z0 + (((k / G.nx) | 0) + 0.5) * S }); k = prev[k]; } return path.reverse();
  }
  const center = (zn) => ({ x: (zn[0] + zn[2]) / 2, z: (zn[1] + zn[3]) / 2 });

  function targets(game) {
    const L = game.level, def = L.def; const out = [];
    // the training on the Old Road: walk on, walk to the lamp when told, leave only when it says go
    if (game.tutorial) return out; // the duel: stay and fight
    for (const t of game.touches || []) if (!t.used && t.id && !st.visited.has('touch:' + t.id)) out.push({ id: 'touch:' + t.id, x: t.x, z: t.z, touch: t });
    for (const c of L.chests) if (!c.h.open && !st.visited.has('chest:' + c.id)) out.push({ id: 'chest:' + c.id, x: c.x, z: c.z + 1.0, chest: c });
    for (const e of game.encs || []) if (e.state === 'idle') { const c = center(e.zone); out.push({ id: 'enc:' + e.id, x: c.x, z: c.z }); }
    for (const l of L.lamps) if (!l.h.lit && !st.visited.has('lamp:' + l.id) && game.world.hero.hp < game.world.hero.maxHp * 0.8) out.push({ id: 'lamp:' + l.id, x: l.x + 1.2, z: l.z + 0.6, lamp: l });
    if (def.boss && game.bossState === 'idle') { const z = def.boss.zone; out.push({ id: 'boss', x: (z[0] + z[2]) / 2, z: z[3] - 1.5 }); }
    if (def.exit && (!def.exit.requires || game.bossState === 'done')) { const c = center(def.exit.zone); out.push({ id: 'exit', x: c.x, z: c.z, last: true }); }
    return out;
  }

  return function frame(game, dt) {
    const w = game.world, h = w.hero; const inp = bot(w, dt);
    // the training asks for things a fight alone may not bring: two dashes, the ultimate, a tonic
    const D = game.tutorial; const T = D && D.beat; st.tT = (st.tT || 0) + dt;
    if (D) {
      if (T === 'move' || T === 'walk') { inp.mx = Math.max(-1, Math.min(1, -h.x)); inp.mz = -1; return inp; }
      if (T === 'ult' && w.meter >= 100 && D.bt > 2.2) inp.ultPressed = true;
      if (D.down) { if (st.tT > 0.2) { st.tT = 0; inp.attackPressed = true; } return inp; }
      if (D.lock && st.tT > 0.16) { st.tT = 0; inp.attackPressed = true; return inp; }
      if (T === 'title' && D.bt > 2.8) D.tap();
      if (['road', 'omen', 'toll', 'fall', 'title'].includes(T)) return inp;
    }
    if (!D && h.hp < h.maxHp * 0.35 && h.tonics > 0 && st.tT > 1.5) { st.tT = 0; inp.healPressed = true; }
    // wedged between props (a foe's shove or a knockback can leave the hero in a gap narrower than they
    // are): when the hero has tried to move without getting anywhere, step out along a free heading
    if (st.escape && (st.escape.t -= dt) > 0) { inp.mx = st.escape.mx; inp.mz = st.escape.mz; inp.attackPressed = false; return inp; }
    const key0 = game.levelId + L_key(game); if (key0 !== st.key) { st.grid = buildGrid(game.level, w); st.key = key0; st.path = null; }
    // the fight: the nearest foe hunting the hero that can actually be reached (a hound behind a closed gate
    // or across the water is not a target: walking at it only pins the hero against the bars). Foes of a
    // locked fight come first; anything already within reach of a blow counts.
    st.fightT = (st.fightT || 0) - dt;
    if (st.fightT <= 0) {
      st.fightT = 0.5; st.foe = null; st.fightPath = null;
      const cand = w.foes().filter((f) => (f.ai.aggro || T) && !f.hidden && f.state !== 'spawn' && (Math.hypot(f.x - h.x, f.z - h.z) < 14 || f.boss || T))
        .sort((a, b) => ((b.ai.locked || b.boss ? 1 : 0) - (a.ai.locked || a.boss ? 1 : 0)) || Math.hypot(a.x - h.x, a.z - h.z) - Math.hypot(b.x - h.x, b.z - h.z));
      for (const f of cand.slice(0, 5)) {
        if (Math.hypot(f.x - h.x, f.z - h.z) < 2.6) { st.foe = f; break; }
        const fp = bfs(st.grid, cellOf(st.grid, h.x, h.z), cellOf(st.grid, f.x, f.z)); if (fp) { st.foe = f; st.fightPath = fp; break; }
      }
      if (!st.foe) { const n = cand.find((f) => Math.hypot(f.x - h.x, f.z - h.z) < 2.6); if (n) st.foe = n; }
    }
    if (st.foe && (st.foe.dead || (!st.foe.ai.aggro && !T))) { st.foe = null; st.fightT = 0; }
    const fighting = !!st.foe || (game.boss && !game.boss.dead && Math.hypot(game.boss.x - h.x, game.boss.z - h.z) < 3);
    if (fighting) {
      // fight with the bot, but walk around walls and fences to reach the chosen foe
      st.path = null; const near = st.foe; const nd = near ? Math.hypot(near.x - h.x, near.z - h.z) : 0;
      if (near && nd > 2.6 && !inp.dashPressed) {
        const fp = st.fightPath;
        while (fp && fp.length > 1 && Math.hypot(fp[0].x - h.x, fp[0].z - h.z) < 0.7) fp.shift();
        if (fp && fp.length) { const wp = fp[Math.min(1, fp.length - 1)]; const dx = wp.x - h.x, dz = wp.z - h.z, d = Math.hypot(dx, dz); if (d > 0.2) { inp.mx = dx / d; inp.mz = dz / d; } }
      }
      unstick(game, h, inp, dt);
      return inp;
    }
    if (game.levelId !== st.levelId) { st.levelId = game.levelId; st.visited.clear(); st.rested = false; }
    st.pathT -= dt;
    // idle too long without a fight: rebuild the walk grid and forget the target that held it
    if (st.lastPos2 && Math.hypot(st.lastPos2.x - h.x, st.lastPos2.z - h.z) < 0.3) st.idleT = (st.idleT || 0) + dt; else { st.idleT = 0; st.lastPos2 = { x: h.x, z: h.z }; }
    if (st.idleT > 4) { st.idleT = 0; st.key = ''; st.path = null; if (st.target) { st.skip = st.skip || {}; st.skip[st.target.id] = 20; } st.grid = buildGrid(game.level, w); st.key = game.levelId + L_key(game); }
    if (st.skip) for (const k in st.skip) { st.skip[k] -= dt; if (st.skip[k] <= 0) delete st.skip[k]; }
    if (!st.path || st.pathT <= 0) {
      const T = targets(game); let best = null, bestLen = 1e9;
      for (const t of T) { if (st.skip && st.skip[t.id] && T.length > 1) continue; const p = bfs(st.grid, cellOf(st.grid, h.x, h.z), cellOf(st.grid, t.x, t.z)); if (p && p.length + (t.last ? 400 : 0) < bestLen) { best = { t, p }; bestLen = p.length + (t.last ? 400 : 0); } }
      st.target = best ? best.t : null; st.path = best ? best.p : null; st.pathT = 1.0;
      if (!best && T.length) st.key = ''; // no way to anything: the walk grid is stale (a gate opened since): rebuild it
    }
    const t = st.target;
    // nowhere to go from here (wedged in a pocket the walk grid cannot reach out of): step out in a new direction
    // every second until a path appears
    if (!t && !game.tutorial && !(w.foes().some((f) => !f.dead && f.ai && f.ai.aggro))) { st.escT = (st.escT || 0) - dt; if (st.escT <= 0) { st.escT = 1.0; st.escA = Math.random() * Math.PI * 2; } inp.mx = Math.sin(st.escA); inp.mz = Math.cos(st.escA); if (Math.random() < dt * 0.6) inp.dashPressed = true; }
    game.autoDebug = { target: t && t.id, path: st.path ? st.path.length : -1, n: targets(game).map((x) => x.id).join(',') };
    if (t) {
      const dT = Math.hypot(t.x - h.x, t.z - h.z);
      // a lamp lights (and restores) by itself within 3.5 m: being there is enough; a chest takes USE from
      // where the game offers the prompt (1.7 m from the chest itself)
      // any side target (a chest, a lamp) pursued too long is given up: the area's way on comes first
      st.tgtT = st.tgtId === t.id ? (st.tgtT || 0) + dt : 0; st.tgtId = t.id; if ((t.chest || t.lamp) && st.tgtT > 25) { st.visited.add(t.id); st.path = null; return inp; }
      const obj = t.lamp || t.chest; const dObj = obj ? Math.hypot(obj.x - h.x, obj.z - h.z) : 9;
      if (t.lamp && dObj < 2.4) { st.visited.add(t.id); if (t.rest) st.rested = true; st.path = null; return inp; }
      // a touch: walked into (or given up on after a while: it may sit just out of reach of the walk grid)
      if (t.touch) { st.touchT = st.touchId === t.id ? (st.touchT || 0) + dt : 0; st.touchId = t.id; if (t.touch.used || dT < 1.4 || st.touchT > 14) { st.visited.add(t.id); st.path = null; } }
      if (t.chest && dObj < 1.5) { inp.interactPressed = true; st.visited.add(t.id); st.path = null; return inp; }
      if (obj && dT < 0.5) { const dx = obj.x - h.x, dz = obj.z - h.z; inp.mx = dx / dObj; inp.mz = dz / dObj; return inp; }
      if (t.id.startsWith('enc:') && dT < 1.5) st.path = null;
      while (st.path && st.path.length > 1 && Math.hypot(st.path[0].x - h.x, st.path[0].z - h.z) < 0.5) st.path.shift();
      const wp = st.path && st.path[0] ? st.path[Math.min(1, st.path.length - 1)] : t;
      const dx = wp.x - h.x, dz = wp.z - h.z, d = Math.hypot(dx, dz);
      if (d > 0.2) { inp.mx = dx / d; inp.mz = dz / d; }
      if (unstick(game, h, inp, dt)) st.path = null;
    }
    return inp;
  };

  // Trying to move but going nowhere for a second: pick the free heading nearest the one wanted (probing
  // every solid, the low crates too, at the hero's own radius) and walk it for a moment.
  function unstick(game, h, inp, dt) {
    const wants = Math.hypot(inp.mx || 0, inp.mz || 0) > 0.5;
    const moved = st.lastPos ? Math.hypot(st.lastPos.x - h.x, st.lastPos.z - h.z) : 1;
    if (moved > 0.25) { st.lastPos = { x: h.x, z: h.z }; st.stuckT = 0; return false; }
    if (!wants || h.state === 'attack' || h.state === 'hurt' || h.state === 'cast') { st.stuckT = Math.max(0, (st.stuckT || 0) - dt); return false; }
    st.stuckT = (st.stuckT || 0) + dt; if (st.stuckT < 1.0) return false;
    st.stuckT = 0; st.lastPos = { x: h.x, z: h.z };
    const solids = game.level.solids.filter((s) => !s.open && !s.off);
    const free = (x, z, r) => !solids.some((s) => (s.r !== undefined ? Math.hypot(x - s.x, z - s.z) < s.r + r : (x > s.x0 - r && x < s.x1 + r && z > s.z0 - r && z < s.z1 + r)));
    const want = Math.atan2(inp.mx, inp.mz); let best = null;
    for (const r of [h.r * 0.95, h.r * 0.6, 0.05]) {
      for (let k = 0; k < 24; k++) {
        const a = want + (k % 2 ? 1 : -1) * Math.ceil(k / 2) * (Math.PI / 12);
        if (free(h.x + Math.sin(a) * 0.35, h.z + Math.cos(a) * 0.35, r) && free(h.x + Math.sin(a) * 0.8, h.z + Math.cos(a) * 0.8, r)) { best = a; break; }
      }
      if (best !== null) break;
    }
    if (best === null) best = Math.random() * Math.PI * 2;
    st.escape = { mx: Math.sin(best), mz: Math.cos(best), t: 0.45 };
    inp.mx = st.escape.mx; inp.mz = st.escape.mz; inp.dashPressed = Math.random() < 0.5;
    st.fightT = 0; return true;
  }
}
function L_key(game) { return Object.values(game.level.marks).map((g) => (g && g.solid && g.solid.open ? 1 : 0)).join(''); }
