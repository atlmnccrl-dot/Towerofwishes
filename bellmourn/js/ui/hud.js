// The boons you hold, at a glance: one mark for each element, with how many boons of it (a duo counts for both of its
// elements, as it does in the rules). Small and quiet: no plate behind it, no mark for each boon. The element just
// gained gives one short lift (pass o.fresh = the id that was taken). The HUD and the map draw it:
//   drawBoonStrip(ui, run, x, y, { alpha, fresh, t }) -> width
import { PAL, RES_ORDER, alpha as withAlpha } from './kit.js';
import { sigil, sigilName, iconSize } from './icons.js';
import { mini, miniW } from './combat.js';
import { boonDef } from './data.js';

// [{ res, n }] in the elements' own order
export function boonCounts(run) {
  const c = new Map(); const add = (r) => c.set(r, (c.get(r) || 0) + 1);
  for (const b of (run && run.boons) || []) { const d = boonDef(b.id); if (!d) continue; if (d.duo) d.duo.forEach(add); else add(d.res || 'ember'); }
  return [...RES_ORDER, ...[...c.keys()].filter((k) => !RES_ORDER.includes(k))].filter((r) => c.has(r)).map((res) => ({ res, n: c.get(res) }));
}
const LIFT = 0.7; let seen = { key: '', t0: -9 }; // the last thing taken, and when the strip first saw it
export function drawBoonStrip(ui, run, x, y, o = {}) {
  const C = boonCounts(run); if (!C.length) return 0; const t = o.t ?? ui.t ?? 0; let up = null;
  if (o.fresh) {
    const key = o.fresh + '|' + run.boons.map((b) => b.rarity).join(); if (seen.key !== key) seen = { key, t0: t };
    const k = (t - seen.t0) / LIFT; if (k >= 0 && k < 1) { const d = boonDef(o.fresh); up = { of: String(o.fresh).startsWith('grow:') ? [String(o.fresh).slice(5)] : d ? d.duo || [d.res] : [], dy: Math.round(Math.sin(k * Math.PI) * 3) }; }
  }
  let px = x + 1;
  withAlpha(ui, o.alpha ?? 0.9, () => {
    for (const g of C) {
      const s = iconSize(sigilName(g.res)); const dy = up && up.of.includes(g.res) ? up.dy : 0; const n = String(g.n);
      sigil(ui, g.res, px, y + Math.round((7 - s.h) / 2) - dy); px += s.w + 2; mini(ui, n, px, y + 2 - dy, dy ? PAL.candleHi : PAL.text); px += miniW(n) + 5;
    }
  });
  return px - 5 - x;
}
