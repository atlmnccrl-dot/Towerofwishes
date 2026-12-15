/* The world: ten regions, six missions each, every mission a run of stages fought back to back.
 * Pure data and rules (no DOM); progression.js pays the rewards, game.js plays the stages.
 *
 * The regions, their level bands, bosses, enemies and the units that join are the author's
 * (docs/EXPANSION.md, approved 2026-12-13). PROPOSALS awaiting the author: every line-up, which
 * mission a unit joins after, the mission levels inside a band, the turn limits and the rule that a
 * ruler built before the expansion is fought by the story's own party. */
(function (root) {
  'use strict';
  const need = (g, f) => root[g] || (typeof globalThis !== 'undefined' && globalThis[g]) || (typeof require !== 'undefined' ? require(f) : null);
  const B = need('Battle', './battle.js');

  const STORY = ['ronan', 'lys', 'baird', 'selene'];
  /* lv: the band a region is played in (missions climb through it). pair: two lands share a band and
   * can be played in either order, so each climbs a little less and pays a little less.
   * joins: who joins after which mission. needs: the rulers that must have fallen first.
   * ease / bossEase: the region's own weight on its stages and its three bosses (fitted by test/tune.js:
   * the Archive's and the Moon-Throne's kinds were made for single fights, not runs of three). */
  const REGIONS = [
    // Chapter One (The Last Horizon, the author's plan 2026-12-14; the order of fights is the flow the
    // author approved the same day). The Frontier is short: three missions before the fortress, the
    // starter alone at first; the two starters not chosen join as the expedition forms (after the second).
    { id: 'frontier', name: 'The Frontier', lv: [10, 12], next: 12, act: 1, plate: 'frontier', chapter: 1,
      foes: ['highway_bandit', 'feral_wolf'], bosses: [], joins: { 2: ['ronan', 'lys', 'baird'] }, needs: [],
      plan: [
        { stages: [['highway_bandit'], ['highway_bandit', 'highway_bandit']], ease: 0.32 },
        { stages: [['feral_wolf'], ['feral_wolf', 'feral_wolf']], ease: 0.3 },
        { stages: [['highway_bandit', 'feral_wolf'], ['highway_bandit', 'highway_bandit', 'feral_wolf'], ['feral_wolf', 'highway_bandit', 'feral_wolf']], ease: 0.6 },
      ] },
    { id: 'courtyard', name: 'The Forgotten Courtyard', lv: [12, 14], next: 15, act: 1, plate: 'courtyard', chapter: 1,
      foes: ['fallen_adventurer', 'ashen_squire', 'banner_shade', 'royal_soldier', 'royal_inquisitor'], bosses: ['gatekeeper', 'crimson_stag', 'guardian'],
      joins: { 1: 'fenn', 2: 'odile', 4: 'isolde' }, needs: ['frontier'], bossEase: [0.6, 0.8, 0.8],
      plan: [
        { stages: [['fallen_adventurer', 'fallen_adventurer'], ['fallen_adventurer', 'ashen_squire', 'fallen_adventurer']], ease: 0.7 },
        { stages: [['banner_shade', 'fallen_adventurer'], ['ashen_squire', 'banner_shade', 'fallen_adventurer']], ease: 0.8 },
        { stages: [['royal_soldier', 'royal_soldier'], ['royal_soldier', 'royal_inquisitor', 'royal_soldier']], boss: 'gatekeeper', ease: 0.75 },
        { stages: [['royal_soldier', 'ashen_squire', 'royal_soldier'], ['banner_shade', 'royal_inquisitor', 'royal_soldier'], ['royal_soldier', 'royal_inquisitor', 'royal_soldier']], guest: 'varric' },
        { stages: [['royal_soldier', 'royal_inquisitor'], ['ashen_squire', 'banner_shade', 'royal_soldier']], boss: 'crimson_stag', ease: 0.85 },
        { stages: [['ashen_squire', 'banner_shade', 'fallen_adventurer'], ['royal_inquisitor', 'royal_soldier', 'royal_soldier']], boss: 'guardian', ease: 0.85 },
      ] },
    // the Jungle (the author's ask, 2026-12-15): a required stop between the Courtyard and the Ruins.
    // Stages, levels and the name are PROPOSALS
    { id: 'jungle', name: 'The Jungle', lv: [14, 16], next: 16, act: 1, plate: 'jungle',
      foes: ['vine_swinger', 'jungle_bear', 'cave_brute', 'bone_shaman'], bosses: ['fire_lion', 'demon_gorilla'], bossEase: [1.05, 0.92],
      joins: {}, needs: ['courtyard'],
      plan: [
        { stages: [['vine_swinger', 'vine_swinger'], ['vine_swinger', 'jungle_bear']], ease: 1.1 },
        { stages: [['cave_brute', 'vine_swinger'], ['bone_shaman', 'cave_brute', 'vine_swinger']], ease: 1.1 },
        { stages: [['jungle_bear', 'vine_swinger'], ['cave_brute', 'bone_shaman', 'vine_swinger']], boss: 'fire_lion', ease: 1.1 },
        { stages: [['jungle_bear', 'jungle_bear'], ['vine_swinger', 'bone_shaman', 'vine_swinger'], ['cave_brute', 'jungle_bear', 'bone_shaman']], ease: 1.05 },
        { stages: [['vine_swinger', 'cave_brute', 'vine_swinger'], ['jungle_bear', 'bone_shaman', 'cave_brute']], ease: 1.05 },
        { stages: [['bone_shaman', 'jungle_bear', 'cave_brute'], ['vine_swinger', 'vine_swinger', 'bone_shaman']], boss: 'demon_gorilla', ease: 1.05 },
      ] },
    { id: 'ruins', name: 'The Drowned Ruins', lv: [15, 17], next: 17, act: 2, plate: 'ruins',
      foes: ['drowned_sentry', 'tide_leech'], bosses: ['bell_diver', 'tide_mother'], bossAt: { 3: 0, 6: 1 }, bossEase: [1, 1.45],
      joins: { 1: 'corin', 2: 'wren', 4: 'sable' }, needs: ['jungle'], arrives: ['selene'] },
    { id: 'archive', name: 'The Hollow Archive', lv: [17, 20], next: 20, act: 3, plate: 'archive', ease: 0.8,
      foes: ['ink_hound', 'page_wraith', 'chained_reader', 'bookbound_sentinel'], bosses: ['the_index', 'erased_knight', 'archivist'],
      joins: { 1: 'quill', 2: 'thessaly', 4: 'bram' }, needs: ['ruins'], story: STORY },
    { id: 'emberfall', name: 'Emberfall', lv: [20, 23], next: 24, pair: true, act: 3, plate: 'emberfall',
      foes: ['cinder_smith', 'bellows_imp', 'slag_golem'], bosses: ['anvil_saint', 'huff_and_rook', 'aldren'],
      joins: { 1: 'hale', 2: 'cindra', 3: 'ottoline', 4: 'garrick', 5: 'pip' }, needs: ['archive'] },
    { id: 'marsh', name: 'The Mirror Marsh', lv: [20, 23], next: 24, pair: true, act: 3, plate: 'marsh', ease: 0.9,
      foes: ['wisp', 'bog_shambler', 'mirror_heron'], bosses: ['ferryman', 'mother_toad', 'hespera'],
      joins: { 1: 'nettle', 2: 'brannoch', 3: 'liesel', 4: 'dagny', 5: 'moss' }, needs: ['archive'] },
    { id: 'abbey', name: 'The Winter Abbey', lv: [24, 27], next: 28, pair: true, act: 3, plate: 'abbey',
      foes: ['frost_novice', 'snow_wolf', 'bell_wraith'], bosses: ['the_choir', 'white_hart', 'severin'],
      joins: { 1: 'anwen', 2: 'tolliver', 3: 'edda', 4: 'osk', 5: 'lumi' }, needs: ['archive'] },
    { id: 'vesper', name: 'Port Vesper', lv: [24, 27], next: 28, pair: true, act: 3, plate: 'vesper',
      foes: ['drowned_corsair', 'wreck_crab', 'lantern_jelly'], bosses: ['figurehead', 'krakens_hand', 'maren'],
      joins: { 1: 'jory', 2: 'marisol', 3: 'tam', 4: 'pearl', 5: 'kit' }, needs: ['archive'] },
    { id: 'steppe', name: 'The Starless Steppe', lv: [28, 32], next: 32, act: 3, plate: 'steppe', ease: 0.6, bossEase: [0.92, 0.92, 0.95],
      foes: ['dust_rider', 'banner_ghoul', 'war_drum'], bosses: ['the_standard', 'iron_horse', 'roderic'],
      joins: { 1: 'asha', 2: 'temur', 3: 'bao', 4: 'ilsabet', 5: 'goran' }, needs: ['archive'] },
    { id: 'throne', name: 'The Moon-Throne', lv: [32, 36], next: 36, act: 4, plate: 'throne', guest: 'varric',
      foes: ['lantern_bearer', 'moon_moth', 'hollow_knight', 'collector_mask'], bosses: ['tithe_taker', 'moth_queen', 'collector'],
      joins: { 2: 'lume', 4: 'aubrey' }, needs: ['emberfall', 'marsh', 'abbey', 'vesper', 'steppe'], story: STORY },
    { id: 'moon', name: 'Inside the Moon', lv: [36, 40], next: 40, act: 5, plate: 'moon', ease: 0.62, bossEase: [0.8, 0.8, 0.85],
      foes: ['pale_echo', 'hollow_knight', 'moon_moth'], bosses: ['first_returner', 'echo_king', 'unreturned'],
      joins: {}, needs: ['throne'], story: STORY },
  ];
  const REGION = {}; for (const r of REGIONS) REGION[r.id] = r;

  // how many stand in each stage before a mission's boss (missions 3, 5 and 6 end in one)
  const SHAPE = [[2, 2], [2, 3, 3], [3, 3], [3, 3, 3], [3, 3], [3, 3]];
  const BOSS_AT = { 3: 0, 5: 1, 6: 2 };
  // the share of a region's experience each mission pays (the ruler most)
  const SHARE = [0.10, 0.13, 0.18, 0.15, 0.20, 0.24];
  // turns a stage should take, for the "within N turns" goal (every actor's turn counts)
  const PACE = { foe: 8, 3: 25, 5: 30, 6: 46 };

  const MISSIONS = {}, ORDER = [];
  const SHARE3 = [0.25, 0.33, 0.42];
  for (const R of REGIONS) {
    let n = 0;                               // stages so far in this region: the line-ups walk through its kinds
    R.missions = [];
    const count = R.plan ? R.plan.length : 6, at = R.bossAt || BOSS_AT;
    for (let m = 1; m <= count; m++) {
      const id = R.id + '_' + m, K = R.foes, plan = R.plan && R.plan[m - 1];
      const lv = R.lv[0] + Math.round((R.lv[1] - R.lv[0]) * (m - 1) / Math.max(1, count - 1));
      let stages = [], bossId = null, bi = -1;
      if (plan) {
        // a region with a written order of fights: its line-ups as given
        stages = plan.stages.map(foes => ({ foes: foes.slice() }));
        bossId = plan.boss || null; bi = bossId ? R.bosses.indexOf(bossId) : -1;
      } else {
        for (const size of SHAPE[m - 1]) {
          const foes = [];
          // the first stage of a region shows its first kind alone; after that the kinds mix
          // (every third stage doubles one kind up; the rest walk through the kinds in turn)
          for (let j = 0; j < size; j++) foes.push(n === 0 ? K[0] : K[(n + (n % 3 === 2 && j === 2 ? 0 : j)) % K.length]);
          stages.push({ foes }); n++;
        }
        if (at[m] != null) { bi = at[m]; bossId = R.bosses[bi]; }
      }
      if (bossId) stages.push({ boss: bossId });
      const ruler = m === count, old = ruler && !!R.story;      // a ruler built before the expansion: its scenes are staged for the story's party
      const guest = (plan ? plan.guest : R.guest) || null;
      // (a guest is a fifth to take turns: the goals allow for him)
      const turns = Math.round(stages.reduce((t, st) => t + (st.boss ? PACE[B.BOSSES[st.boss].cls || 6] : PACE.foe * st.foes.length), 0) * (guest ? 1.3 : 1));
      MISSIONS[id] = { id, region: R.id, n: m, lv, stages, boss: bossId, ruler, party: old ? R.story.slice() : null, guest, ease: (plan && plan.ease) || R.ease || 1, bossEase: (R.bossEase || [])[bi] || 1,
        joins: R.joins[m] || null, share: count === 3 ? SHARE3[m - 1] : SHARE[m - 1], turns, act: R.act, plate: R.plate };
      R.missions.push(id); ORDER.push(id);
    }
  }

  const cleared = (p, id) => !!(p.cleared && p.cleared[id]);
  const regionCleared = (p, rid) => cleared(p, REGION[rid].missions[REGION[rid].missions.length - 1]);
  const regionOpen = (p, rid) => REGION[rid].needs.every(r => regionCleared(p, r));
  // a mission opens when the one before it is cleared (the first with its region)
  function missionOpen(p, id) {
    const M = MISSIONS[id]; if (!M || !regionOpen(p, M.region)) return false;
    return M.n === 1 || cleared(p, M.region + '_' + (M.n - 1));
  }
  // the next mission the story points at: the first open one not yet cleared, in region order
  function nextMission(p) { return ORDER.find(id => missionOpen(p, id) && !cleared(p, id)) || null; }
  const regionProgress = (p, rid) => REGION[rid].missions.filter(id => cleared(p, id)).length;

  const api = { REGIONS, REGION, MISSIONS, ORDER, STORY, SHAPE, SHARE, PACE, cleared, regionCleared, regionOpen, missionOpen, nextMission, regionProgress };
  if (typeof module !== 'undefined' && module.exports) module.exports = api; else root.World = api;
})(typeof window !== 'undefined' ? window : globalThis);
