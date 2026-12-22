// Co-op in the fight simulation (Node, no browser): two wardens played by people (here, bots standing in for
// them), fair targeting, the fall and the raise, the end when both fall, the tether, and single-player unchanged.
// node bellmourn/test/coop-test.mjs [seeds=6]
import { World } from '../js/game/sim.js';
import { makeBot } from '../js/game/bot.js';
import { heroStats, newHeroSave, HERO_ORDER } from '../js/game/heroes.js';
import { Packer, apply, interp } from '../js/net/codec.js';

const N = +(process.argv[2] || 6);
const ARENA = { bounds: [-16, -16, 16, 16], solids: [{ x: -6, z: -6, r: 0.8, h: 3 }] };
let partnerHits = 0; const hunts = []; let fails = 0, checks = 0; const ok = (c, m) => { checks++; if (!c) { fails++; console.log('  FAIL', m); } };
const stats = (id, lv = 7) => { const save = { heroes: {} }; const P = save.heroes[id] = newHeroSave(id); P.level = lv; return heroStats(save, id); };
const finite = (e) => [e.x, e.z, e.hp, e.face].every(Number.isFinite);

// 1. two people's wardens against a pack and a boss: both fight, both are hunted, nobody breaks
for (let s = 1; s <= N; s++) {
  const A = HERO_ORDER[s % 7], B = HERO_ORDER[(s + 3) % 7];
  const w = new World({ ...ARENA, seed: s }); w.coop = { raises: 2 };
  const host = w.spawnHero(-1, 8, stats(A)); const mate = w.spawnPartner(B, 1, 8, stats(B));
  ok(mate.maxHp === host.stats.maxHp || mate.maxHp === stats(B).maxHp, 'the partner is a whole warden (full health), seed ' + s);
  for (let i = 0; i < 6; i++) w.spawnFoe(['hushed', 'brute', 'hound'][i % 3], -6 + i * 2.4, -4, { rise: false, aggro: true });
  const boss = w.spawnBoss('gaoler', 0, -9, {});
  const botA = makeBot(1, s * 3 + 1), botB = makeBot(1, s * 5 + 2, { self: mate });
  const hitOn = new Map([[host.id, 0], [mate.id, 0]]); const dmgBy = new Map([[host.id, 0], [mate.id, 0]]); let t = 0, deaths = 0, nan = false, hunted = 0;
  while (t < 150 && (w.foes().length) && deaths === 0) {
    mate.netInp = botB(w, 1 / 60); w.update(1 / 60, botA(w, 1 / 60)); t += 1 / 60;
    for (const ev of w.drain()) {
      if (ev.type === 'hit' && ev.dst && hitOn.has(ev.dst.id)) hitOn.set(ev.dst.id, hitOn.get(ev.dst.id) + 1);
      if (ev.type === 'hit' && ev.src && dmgBy.has(ev.src.id) && ev.dst && ev.dst.team === 'foe') dmgBy.set(ev.src.id, dmgBy.get(ev.src.id) + (ev.dmg || 0));
      if (ev.type === 'heroDeath') deaths++;
    }
    if (!w.ents.every(finite)) { nan = true; break; }
    if (w.foes().some((f) => f.ai && f.ai.tg === mate)) hunted += 1 / 60;
  }
  ok(!nan, 'no NaN, seed ' + s);
  ok(dmgBy.get(mate.id) > 0 && dmgBy.get(host.id) > 0, `both wardens deal damage (${A} ${Math.round(dmgBy.get(host.id))}, ${B} ${Math.round(dmgBy.get(mate.id))}), seed ` + s);
  // hunted: how long some foe had the partner as its quarry (a warden who shoots from afar and dodges may take no blow at all)
  ok(hunted > 1, `foes hunt the partner too (${hunted.toFixed(1)} s hunted; hits on host ${hitOn.get(host.id)}, on partner ${hitOn.get(mate.id)}), seed ` + s); partnerHits += hitOn.get(mate.id); hunts.push(hunted.toFixed(1));
  console.log(`  seed ${s}: ${A} + ${B} vs pack and the Gaoler: ${w.foes().length ? 'ongoing' : 'cleared'} at ${t.toFixed(0)} s, boss hp ${Math.round(Math.max(0, boss.hp))}, falls ${deaths}`);
}

ok(partnerHits >= N, `the partners do get hit (${partnerHits} blows over ${N} fights; hunted for ${hunts.join(', ')} s)`); console.log(`  partners hunted for ${hunts.join(', ')} s, hit ${partnerHits} times`);

// 2. the fall and the raise
{
  const w = new World({ ...ARENA, seed: 3 }); w.coop = { raises: 1 };
  const host = w.spawnHero(0, 0, stats('warden')); const mate = w.spawnPartner('huntress', 6, 0, stats('huntress'));
  mate.hp = 1; w._heroDown(mate); const ev1 = w.drain().map((e) => e.type);
  ok(mate.dead && mate.downed && ev1.includes('wardenDown') && !ev1.includes('heroDeath'), 'a partner who falls while the host stands is down, not out');
  ok(w.ents.includes(mate), 'the downed partner stays in the world');
  for (let i = 0; i < 60; i++) w.update(1 / 60, { mx: 0, mz: 0 }); ok(mate.dead && mate.raiseT === 0, 'nobody beside them: no raise');
  host.x = mate.x - 1; host.z = mate.z; for (let i = 0; i < 60 * 3; i++) w.update(1 / 60, { mx: 0, mz: 0 });
  const ev2 = w.drain().map((e) => e.type);
  ok(!mate.dead && !mate.downed && Math.abs(mate.hp - Math.round(mate.maxHp * 0.4)) <= 1 && ev2.includes('wardenRaised'), 'standing beside them raises them at 40%');
  ok(w.coop.raises === 0, 'a raise spends one of the area\'s raises');
  mate.hp = 1; w._heroDown(mate); w.drain(); host.x = mate.x - 1; for (let i = 0; i < 60 * 4; i++) w.update(1 / 60, { mx: 0, mz: 0 });
  ok(mate.dead, 'no raises left: the partner stays down');
  host.revives = 0; w._heroDown(host); const ev3 = w.drain().filter((e) => e.type === 'heroDeath');
  ok(ev3.length === 1, 'when the last warden falls the run ends (one heroDeath)');
  // the host falls first: down, the partner can raise them
  const w2 = new World({ ...ARENA, seed: 4 }); w2.coop = { raises: 2 };
  const h2 = w2.spawnHero(0, 0, stats('bellbreaker')); const m2 = w2.spawnPartner('kestrel', 1, 0, stats('kestrel'));
  h2.revives = 0; w2._heroDown(h2); const e4 = w2.drain().map((e) => e.type);
  ok(h2.dead && h2.downed && !e4.includes('heroDeath'), 'the host who falls while the partner stands is down, not out');
  for (let i = 0; i < 60 * 3; i++) w2.update(1 / 60, { mx: 0, mz: 0 });
  ok(!h2.dead, 'the partner raises the host');
}

// 3. the tether, presses used once, and the dead are never culled
{
  const w = new World({ ...ARENA, seed: 5 }); w.coop = { raises: 2 };
  const host = w.spawnHero(-12, 0, stats('warden')); const mate = w.spawnPartner('wren', 12, 0, stats('wren'));
  for (let i = 0; i < 120; i++) w.update(1 / 60, { mx: 0, mz: 0 });
  ok(Math.hypot(host.x - mate.x, host.z - mate.z) <= 14.2, 'the tether holds the wardens within 14 m (' + Math.hypot(host.x - mate.x, host.z - mate.z).toFixed(1) + ')');
  mate.netInp = { mx: 0, mz: 0, dashPressed: true }; w.update(1 / 60, { mx: 0, mz: 0 }); const dashes1 = mate.state === 'dash' ? 1 : 0;
  for (let i = 0; i < 40; i++) w.update(1 / 60, { mx: 0, mz: 0 });
  ok(mate.state !== 'dash', 'a press is used once (no endless dashing when the network goes quiet)');
  mate.hp = 1; w._heroDown(mate); for (let i = 0; i < 20; i++) { const f = w.spawnFoe('rat', 0, 5, { rise: false }); f.hp = 0; f.dead = true; } w.update(1 / 60, { mx: 0, mz: 0 });
  ok(w.ents.includes(mate), 'a downed partner is never culled with the dead');
  void dashes1;
}

// 4. single player is unchanged: no co-op, an AI ally still falls out of the fight; the player still dies
{
  const w = new World({ ...ARENA, seed: 6 }); const host = w.spawnHero(0, 0, stats('warden')); const al = w.spawnAlly('huntress', 2, 0);
  al.hp = 1; w._heroDown(al); const e1 = w.drain().map((e) => e.type); ok(e1.includes('allyDown') && !al.downed, 'single player: an ally falls out of the fight as before');
  host.revives = 0; w._heroDown(host); ok(w.drain().some((e) => e.type === 'heroDeath'), 'single player: the warden dies as before');
}

// 5. snapshots: the guest's mirror shows the host's world (entities, projectiles, hazards, events), and deltas stay small
{
  const w = new World({ ...ARENA, seed: 8 }); w.coop = { raises: 2 };
  const host = w.spawnHero(-1, 8, stats('huntress')); const mate = w.spawnPartner('bellbreaker', 1, 8, stats('bellbreaker'));
  for (let i = 0; i < 5; i++) w.spawnFoe(['hushed', 'crossbow', 'acolyte'][i % 3], -4 + i * 2, -2, { rise: false, aggro: true });
  w.spawnBoss('smiling', 0, -8, {});
  const P = new Packer(); const mirror = new World({ ...ARENA, seed: 99 }); const botA = makeBot(1, 4), botB = makeBot(1, 5, { self: mate });
  let bytes = 0, frames = 0, evs = 0, refsOk = true, first = 0;
  for (let f = 0; f < 60 * 12; f++) {
    mate.netInp = botB(w, 1 / 60); w.update(1 / 60, botA(w, 1 / 60)); const ev = w.drain();
    if (f % 3 === 0) { const snap = P.pack(w, ev); const txt = JSON.stringify(snap); if (!first) first = txt.length; bytes += txt.length; frames++;
      const out = apply(mirror, JSON.parse(txt), f / 60); evs += out.length; for (const o of out) for (const k in o) if (o[k] && typeof o[k] === 'object' && o[k].ref !== undefined) refsOk = false; }
    interp(mirror, 1 / 60, f / 60);
  }
  const live = (W) => W.ents.filter((e) => !e.dead).length;
  ok(mirror.ents.length === w.ents.length, `the mirror has every entity (${mirror.ents.length} / ${w.ents.length})`);
  ok(live(mirror) === live(w), 'the same ones are alive');
  const worst = Math.max(...w.ents.map((e) => { const m = mirror.byId.get(e.id); return m ? Math.hypot(m.x - e.x, m.z - e.z) : 99; }));
  ok(worst < 1.5, 'positions match within 1.5 m at 20 Hz (' + worst.toFixed(2) + ')');
  ok(mirror.projs.length === w.projs.length && mirror.hazards.length === w.hazards.length, 'projectiles and hazards match');
  ok(refsOk && evs > 0, 'events arrive with entity references resolved (' + evs + ')');
  const mh = mirror.byId.get(mate.id); ok(mh && mh.human && mh.heroId === 'bellbreaker' && mh.stats.weapon, 'the partner is mirrored as a warden with its weapon');
  const avg = bytes / frames; ok(avg < first && avg < 9000, `deltas are small (first ${first} B, average ${Math.round(avg)} B at 20 Hz = ${Math.round(avg * 20 / 1024)} KB/s)`);
}

console.log(fails ? `${fails} of ${checks} co-op checks failed` : `all ${checks} co-op checks pass`);
process.exit(fails ? 1 : 0);
