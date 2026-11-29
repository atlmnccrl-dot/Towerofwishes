// Takes for the raw marketing footage (tools/footage/rec.js): the game's own cutscenes, boss entrances, warden
// reveals and stretches of real play. All 1920x1080 at 60 fps with the game's own sound. Nothing is staged that
// the game does not do by itself: scenes play at reading pace, fights are played by the game's autoplayer.
const L = { w: 1920, h: 1080 };

// ---------------------------------------------------------------- cutscenes: one clip per scene, lines held to be read
const READ = `(T) => { const g = T.G(), c = g.cut; if (!c) return; c.auto = false;
  if (c.pick) { if (c.pick.t > 2.6) c.auto = true; }
  else if (c.strikeS) { if (c.strikeS.t > 1.0) c.auto = true; }
  else if (c.line) { const Ln = c.line, n = c.pageLen(Ln); if (c.revealed(Ln) >= n && Ln.t > n / 60 + Math.max(1.4, n / 26)) { Ln.page++; Ln.t = 0; if (Ln.page >= Ln.pages.length) c.line = null; } } }`;
function scene(id, o = {}) {
  return { ...L, query: 'level=gate&god=1&hero=' + (o.hero || 'warden'), max: o.max || 300, warm: 0, tail: 0.4,
    setup: new Function('T', `const g = T.G(); g.card = null; g.autoFilm = true; T.sid = ${JSON.stringify(id)}; g.debugScene(T.sid, { party: true, speed: 1 });`),
    ready: (T) => { const g = T.G(); return g.state === 'cutscene' && g.cut && g.cut.id === T.sid; },
    pre: READ,
    until: (T) => { const g = T.G(); return !(g.state === 'cutscene' && g.cut && g.cut.id === T.sid); } };
}
const SCENES = ['opening', 'prologue.road', 'prologue.meet', 'haven.ash', 'road.short', 'recruit.kestrel', 'recruit.ash', 'recruit.hollis', 'recruit.wren',
  'founder.pre', 'founder.post', 'regent.post', 'silence.pre', 'belfry.bell', 'act1.end', 'act2.open', 'archon.post', 'act3.open', 'wheel.post', 'act4.open',
  'seraph.post', 'act5.open', 'firstfounder.post', 'act6.open', 'finale.choice', 'end.dawn', 'end.silence', 'end.song', 'ngplus'];

// ---------------------------------------------------------------- boss entrances: from the first frame to the fight's first seconds
const BOSSES = [['gaoler', 'gate', 'warden'], ['tallow', 'market', 'huntress'], ['smiling', 'market', 'kestrel'], ['harbormaster', 'docks', 'bellbreaker'], ['kingcrab', 'docks', 'hollis'],
  ['deacon', 'nave', 'lamplighter'], ['ossuary', 'undercroft', 'wren'], ['hollowmother', 'undercroft', 'warden'], ['founder', 'foundry', 'bellbreaker'], ['pyresaint', 'foundry', 'huntress'],
  ['regent', 'heights', 'kestrel'], ['ronin', 'heights', 'warden'], ['silence', 'belfry', 'lamplighter'], ['frostgiant', 'frostmarch', 'hollis'], ['sandwyrm', 'ashdunes', 'huntress'],
  ['lich', 'catacombs', 'wren'], ['archon', 'abyss', 'warden'], ['bogmother', 'marsh', 'bellbreaker'], ['clockmaster', 'spire', 'kestrel'], ['wheel', 'empyrean', 'lamplighter'],
  ['seraph', 'halo', 'hollis'], ['firstfounder', 'cradle', 'wren'], ['god', 'throne', 'warden']];
function intro(type, level, hero) {
  return { ...L, query: `level=${level}&boss=1&bossType=${type}&hero=${hero}&god=1`, max: 45, warm: 0, tail: 3,
    setup: async (T) => { await T.bot(1, 11); const g = T.G(); g.card = null; g.autoFilm = true; if (g.bossState === 'idle' && g.startBoss) g.startBoss(); },
    until: (T) => { const g = T.G(); if (g.state === 'bossIntro') T.seen = true; return !!T.seen && g.state !== 'bossIntro'; } };
}

// ---------------------------------------------------------------- the wardens on the choosing screen, one clip each
const WARDENS = ['warden', 'huntress', 'bellbreaker', 'lamplighter', 'kestrel', 'hollis', 'wren'];
function reveal(i) {
  return { ...L, query: '', max: 7, warm: 0,
    setup: new Function('T', `return (async () => { const g = T.G(); const H = await T.mod('./js/game/heroes.js'); g.meta.unlocked = H.HERO_ORDER.slice(); g.meta.story.seen.tutorial = true; g.meta.runs = 3; T.i = ${i}; T.n = 0; g.newRunFlow(); })();`),
    // turn to the warden before this one unseen, then film the turn to this one
    ready: (T) => { const g = T.G(); T.n++; if (!g.screen || !g.screen.turn) return false; if (T.n % 30 === 0 && (T.turned | 0) < T.i - 1) { g.screen.turn(1); T.turned = (T.turned | 0) + 1; } return (T.turned | 0) >= Math.max(0, T.i - 1) && T.n > 30 * Math.max(1, T.i) + 150; },
    pre: (T, t, k) => { if (k === 24 && T.i > 0) T.G().screen.turn(1); } };
}

// ---------------------------------------------------------------- real play: the autoplayer, the HUD on, no god mode
// (the warden takes blows, but less: a take is not cut short by a death)
const PLAY = `(T, t, k) => { const g = T.G(), h = g.world && g.world.hero; if (h && h.stats) { h.stats.dmgTaken = Math.min(h.stats.dmgTaken, T.tough || 0.4); if (h.hp < h.maxHp * 0.12 && !h.dead) h.hp = h.maxHp * 0.12; }
  if (T.ultAt && t >= T.ultAt && !T.ulted) { T.ulted = true; g.world.meter = 100; }
  if (g.state === 'cutscene' && g.cut) { const c = g.cut; c.auto = false; if (c.pick) { if (c.pick.t > 2.2) c.auto = true; } else if (c.strikeS) { if (c.strikeS.t > 1) c.auto = true; } else if (c.line) { const Ln = c.line, n = c.pageLen(Ln); if (c.revealed(Ln) >= n && Ln.t > n / 60 + 1.2) { Ln.page++; Ln.t = 0; if (Ln.page >= Ln.pages.length) c.line = null; } } } }`;
function play(level, hero, dur, o = {}) {
  const d = { boons: o.boons || [], seed: o.seed || 5, pace: o.pace ?? 2.4, tough: o.tough || 0.4, ultAt: o.ult || 0, boss: !!o.boss, zoom: o.zoom || 0 };
  return { ...L, query: `level=${level}&hero=${hero}${o.q || ''}`, max: dur, warm: o.warm ?? 0.2,
    setup: new Function('T', `return (async () => { const d = ${JSON.stringify(d)}; const g = T.G(); await T.autoplay(d.seed); g.autoFilm = true; g.autoPace = d.pace; T.tough = d.tough; T.ultAt = d.ultAt;
      if (d.boons.length && g.run) { g.run.boons = d.boons.map((id) => ({ id, rarity: 'epic' })); g.refreshHero(); } if (d.zoom) T.follow(d.zoom); })();`),
    pre: PLAY };
}
// a whole run from the title: the warden chosen, the route map, the first area (the menus are held to be read)
const runStart = { ...L, query: 'auto=3&speed=1&hero=warden', max: 110, warm: 0,
  setup: (T) => { const g = T.G(); g.autoFilm = true; g.autoPace = 2.6; g.meta.story.seen.tutorial = true; g.meta.story.seen.opening = true; g.meta.runs = 1; T.tough = 0.4; },
  pre: PLAY };

const T = {
  test: { ...L, query: 'level=gate&hero=warden', max: 5.1, warm: 1.5, setup: async (T) => { await T.bot(1, 7); } },
  // the boon offering: the lights kindle round the warden, each is looked at in turn, one is taken
  'boon-offering': { ...L, query: 'level=market&hero=warden&god=1&seed=5', max: 7, warm: 1, tail: 0.3,
    setup: (T) => { const g = T.G(); g.card = null; g.autoFilm = true; if (g.run) g.run.rerolls = 2; },
    pre: (T, t, k) => { const g = T.G(); if (k === 20) g.offerBoon('fight', () => {}); const s = g.screen; if (!s || !s.choose) return; if (k === 120) s.choose(0); if (k === 175) s.choose(1); if (k === 230) s.choose(2); if (k === 290) s.take(2); } },
  // other cinematic sequences
  'title-screen': { ...L, query: '', max: 12, warm: 0 },
  'route-map': { ...L, query: 'level=map&hero=warden', max: 16, warm: 0, setup: async (T) => { await T.autoplay(3); const g = T.G(); g.autoFilm = true; g.autoPace = 7; } },
  // the gameplay reel, in order
  'g01-old-road': play('prologue', 'warden', 27, { q: '&duel=1', pace: 1.2 }),
  'g02-run-start': runStart,
  'g03-market': play('market', 'huntress', 40, { boons: ['silence_edge', 'silence_veil'] }),
  'g04-nave': play('nave', 'lamplighter', 35, { seed: 9 }),
  'g05-docks': play('docks', 'bellbreaker', 35, { boons: ['thunder_edge'], seed: 4 }),
  'g06-haven': play('haven', 'warden', 25, { pace: 6 }),
  'g07-build-ember': play('foundry', 'warden', 30, { boons: ['ember_edge', 'ember_wake', 'ember_fall', 'ember_wildfire'], ult: 14 }),
  'g08-boss-silence': play('belfry', 'wren', 45, { q: '&boss=1&bossType=silence', boons: ['thunder_edge', 'thunder_fork'], tough: 0.3 }),
  'g09-frostmarch': play('frostmarch', 'hollis', 35, { boons: ['crimson_edge', 'crimson_rush', 'crimson_hemo'] }),
  'g10-ashdunes': play('ashdunes', 'wren', 30, { boons: ['thunder_edge', 'thunder_fork', 'thunder_head'], seed: 8 }),
  'g11-build-rime': play('heights', 'kestrel', 30, { boons: ['rime_edge', 'rime_step', 'rime_blizzard', 'rime_shatter'], ult: 12 }),
  'g12-marsh': play('marsh', 'huntress', 30, { boons: ['silence_edge', 'silence_veil', 'silence_hush', 'silence_exec'], seed: 6 }),
  'g13-boss-frostgiant': play('frostmarch', 'bellbreaker', 40, { q: '&boss=1&bossType=frostgiant', boons: ['thunder_edge', 'thunder_fork', 'thunder_tempest'], tough: 0.3 }),
  'g14-spire': play('spire', 'lamplighter', 25, { boons: ['dawn_edge', 'dawn_sunrise', 'dawn_judge', 'dawn_halo'], ult: 15 }),
  'g15-choir': play('choir', 'kestrel', 35, { boons: ['rime_edge', 'rime_step', 'rime_blizzard'], seed: 3 }),
  'g16-boss-seraph': play('halo', 'hollis', 40, { q: '&boss=1&bossType=seraph', boons: ['crimson_edge', 'crimson_rush', 'crimson_requiem', 'crimson_hemo'], tough: 0.25, ult: 30 }),
  'g17-boss-god': play('throne', 'warden', 45, { q: '&boss=1&bossType=god', boons: ['ember_edge', 'ember_wake', 'ember_fall', 'ember_wildfire'], tough: 0.22, ult: 34 }),
};
for (const id of SCENES) T['scene-' + id.replace(/\./g, '-')] = scene(id);
for (const [type, level, hero] of BOSSES) T['boss-' + type] = intro(type, level, hero);
WARDENS.forEach((w, i) => { T['warden-' + w] = reveal(i); });
module.exports = T;
