// The Hollow Warden (1.2): a rival who walks the same road (PROPOSAL: who he is, his lines, his rules). A
// warden whose bell never rang: from the second run on he may bar the way once a run, joining one of an
// area's fights. When he kills the warden he climbs a rank (more health, harder blows, a new line); when he
// falls he pays well and goes away for the run, but he comes back. He watches how the warden fights: one who
// dodges a lot meets a rival who waits out the dodge, one who parries meets one who feints (rivalStyle; the
// game applies it to his timing). Pure: no DOM.

import { RIVAL_LINES, RIVAL_PAGE } from './lore.js';
export const RIVAL = { type: 'ronin', name: 'THE HOLLOW WARDEN', tint: 0x8a50ff, maxRank: 9 };

export function rivalOf(meta) {
  const R = meta.rival = meta.rival || { rank: 0, kills: 0, falls: 0, met: 0, style: { dash: 0, parry: 0 } };
  R.style = R.style || { dash: 0, parry: 0 }; return R;
}
// does he come to this area's fight? Not on the first run, not before the second area, once a run; likelier
// the deeper the run goes without him. rng: the run's seeded generator for this node
export function rivalComes(meta, run, node, rng) {
  if (!meta || !run || !node || (meta.runs | 0) < 1 || run.rush || run.coop) return false;
  if (run.flags && (run.flags.rivalMet || run.flags.rivalGone)) return false;
  if (!(node.kind === 'area' || node.kind === 'boss') || (run.depth | 0) < 2) return false;
  const p = Math.min(0.9, 0.22 + 0.12 * ((run.depth | 0) - 2));
  return rng() < p;
}
// how strong he stands at his rank: on top of an echo's scaling (run.js miniScale)
export function rivalScale(meta) {
  const r = rivalOf(meta).rank | 0; return { hp: 1.35 + 0.16 * r, dmg: 1.05 + 0.07 * r };
}
// what he has learnt: 'dash' (he holds his blow a beat for the dodge to end), 'parry' (he feints) or null
export function rivalStyle(meta) {
  const S = rivalOf(meta).style; if (S.dash + S.parry < 6) return null;
  return S.dash > S.parry * 1.5 ? 'dash' : S.parry > S.dash * 0.4 ? 'parry' : 'dash';
}
// what he says when he comes (PROPOSAL)
export function rivalLine(meta) {
  const R = rivalOf(meta); const r = R.rank | 0;
  if (!R.met) return 'A WARDEN WITH NO BELL BARS THE WAY';
  if (R.kills > R.falls + 1) return 'THE HOLLOW WARDEN: YOU AGAIN. YOU STILL RING SO QUIETLY';
  if (R.falls > R.kills + 1) return 'THE HOLLOW WARDEN: I HAVE BEEN PRACTISING';
  return 'THE HOLLOW WARDEN: ' + RIVAL_LINES[Math.min(RIVAL_LINES.length - 1, r)]; // by rank (lore.js)
}
// he struck the last blow: a rank up
export function rivalWon(meta) { const R = rivalOf(meta); R.kills++; R.rank = Math.min(RIVAL.maxRank, (R.rank | 0) + 1); return R; }
// he fell: counted; his rank holds (he will be back)
export function rivalFell(meta) { const R = rivalOf(meta); R.falls++; const C = meta.codex = meta.codex || {}; C.lore = C.lore || {}; C.lore[RIVAL_PAGE] = true; return R; }
export function rivalMet(meta) { const R = rivalOf(meta); R.met++; return R; }
// the run's habits, folded into what he remembers (old runs weigh less)
export function rivalLearn(meta, { dashes = 0, parries = 0 } = {}) {
  const S = rivalOf(meta).style; S.dash = Math.round((S.dash * 0.6 + dashes) * 10) / 10; S.parry = Math.round((S.parry * 0.6 + parries * 3) * 10) / 10; return S;
}
