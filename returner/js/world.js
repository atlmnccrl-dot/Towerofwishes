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
  // The chapters run in the plan's fixed order (The Last Horizon, 2026-12-14): the Frontier, the
  // Courtyard and the Jungle (1), the Ruins (2), the Archive (3), Emberfall (4), the Marsh (5), the
  // Abbey (6), Vesper (7), the Steppe (8), the Black Crown (9), the Exiled Isles (10), the Moon-Throne
  // (11), Where the World Ends (12). Each land opens when the one before it falls.
  const CHAPTERS = { 1: 'The Forgotten Courtyard', 2: 'The Kingdom Beneath the Water', 3: 'The Hollow Archive', 4: 'The Fires of Emberfall', 5: 'Beyond the Reflection', 6: 'The Abbey That Never Fell', 7: 'The Last Voyage of Vesper', 8: 'The Starless War', 9: 'The Black Crown', 10: 'The Exiled Isles', 11: 'The Fall of the Moon-Throne', 12: 'Where the World Ends' };
  const REGIONS = [
    // Chapter One (The Last Horizon, the author's plan 2026-12-14; the order of fights is the flow the
    // author approved the same day). The Frontier is short: three missions before the fortress, the
    // starter alone. Heroes now join one at a time (the author, 2026-12-15: "slow build"): the other two
    // starters ('starter' = the next starter not yet with you) join after the Gatekeeper and the Crimson
    // Stag, Isolde at the end of the Jungle, Fenn in the Ruins, Odile in the Archive.
    { id: 'frontier', name: 'The Frontier', lv: [10, 12], next: 12, act: 1, plate: 'frontier', chapter: 1,
      foes: ['highway_bandit', 'feral_wolf'], bosses: [], joins: {}, needs: [],
      plan: [
        { stages: [['highway_bandit'], ['highway_bandit', 'highway_bandit']], ease: 0.32 },
        { stages: [['feral_wolf'], ['feral_wolf', 'feral_wolf']], ease: 0.3 },
        { stages: [['highway_bandit'], ['feral_wolf', 'highway_bandit'], ['highway_bandit', 'feral_wolf']], ease: 0.28 },
      ] },
    { id: 'courtyard', name: 'The Forgotten Courtyard', lv: [12, 14], next: 15, act: 1, plate: 'courtyard', chapter: 1,
      foes: ['fallen_adventurer', 'ashen_squire', 'banner_shade', 'royal_soldier', 'royal_inquisitor'], bosses: ['gatekeeper', 'crimson_stag', 'guardian'],
      joins: { 3: 'starter', 5: 'starter' }, needs: ['frontier'], bossEase: [0.17, 0.5, 0.62],
      plan: [
        { stages: [['fallen_adventurer'], ['fallen_adventurer', 'fallen_adventurer']], ease: 0.3 },
        { stages: [['banner_shade'], ['ashen_squire', 'fallen_adventurer']], ease: 0.3 },
        { stages: [['royal_soldier'], ['royal_soldier', 'royal_inquisitor']], boss: 'gatekeeper', ease: 0.25 },
        { stages: [['royal_soldier', 'ashen_squire'], ['banner_shade', 'royal_inquisitor'], ['royal_soldier', 'royal_inquisitor', 'royal_soldier']], guest: 'varric', ease: 0.95 },
        { stages: [['royal_soldier', 'royal_inquisitor'], ['ashen_squire', 'banner_shade']], boss: 'crimson_stag', ease: 0.4 },
        { stages: [['ashen_squire', 'banner_shade', 'fallen_adventurer'], ['royal_inquisitor', 'royal_soldier', 'royal_soldier']], boss: 'guardian', ease: 0.6 },
      ] },
    // the Jungle (the author's ask, 2026-12-15): a required stop between the Courtyard and the Ruins.
    // Stages, levels and the name are PROPOSALS
    { id: 'jungle', name: 'The Jungle', lv: [14, 16], next: 16, act: 1, plate: 'jungle', chapter: 1,
      foes: ['vine_swinger', 'jungle_bear', 'cave_brute', 'bone_shaman'], bosses: ['fire_lion', 'demon_gorilla'], bossEase: [0.72, 0.6],
      joins: { 6: 'isolde' }, needs: ['courtyard'],
      plan: [
        { stages: [['vine_swinger', 'vine_swinger'], ['vine_swinger', 'jungle_bear']], ease: 1.15 },
        { stages: [['cave_brute', 'vine_swinger'], ['bone_shaman', 'cave_brute', 'vine_swinger']], ease: 1.0 },
        { stages: [['jungle_bear', 'vine_swinger'], ['cave_brute', 'bone_shaman', 'vine_swinger']], boss: 'fire_lion', ease: 0.8 },
        { stages: [['jungle_bear', 'jungle_bear'], ['vine_swinger', 'bone_shaman', 'vine_swinger'], ['cave_brute', 'jungle_bear', 'bone_shaman']], ease: 0.68 },
        { stages: [['vine_swinger', 'cave_brute', 'vine_swinger'], ['jungle_bear', 'bone_shaman', 'cave_brute']], ease: 0.78 },
        { stages: [['bone_shaman', 'jungle_bear', 'cave_brute'], ['vine_swinger', 'vine_swinger', 'bone_shaman']], boss: 'demon_gorilla', ease: 0.75 },
      ] },
    { id: 'ruins', name: 'The Drowned Ruins', lv: [15, 17], next: 17, act: 2, plate: 'ruins', chapter: 2,
      foes: ['drowned_sentry', 'tide_leech'], bosses: ['bell_diver', 'tide_mother'], bossAt: { 3: 0, 6: 1 }, bossEase: [1, 1.45],
      joins: { 1: 'corin', 2: 'wren', 3: 'fenn', 4: 'sable' }, needs: ['jungle'], arrives: ['selene'] },
    { id: 'archive', name: 'The Hollow Archive', lv: [17, 20], next: 20, act: 3, plate: 'archive', ease: 0.8, chapter: 3,
      foes: ['ink_hound', 'page_wraith', 'chained_reader', 'bookbound_sentinel'], bosses: ['the_index', 'erased_knight', 'archivist'],
      joins: { 1: 'quill', 2: 'thessaly', 4: 'bram', 5: 'odile' }, needs: ['ruins'], story: STORY },
    { id: 'emberfall', name: 'Emberfall', lv: [20, 22], next: 22, act: 3, plate: 'emberfall', chapter: 4,
      foes: ['cinder_smith', 'bellows_imp', 'slag_golem'], bosses: ['anvil_saint', 'huff_and_rook', 'aldren'],
      joins: { 1: 'hale', 2: 'cindra', 3: 'ottoline', 4: 'garrick', 5: 'pip' }, needs: ['archive'] },
    { id: 'marsh', name: 'The Mirror Marsh', lv: [22, 24], next: 24, act: 3, plate: 'marsh', ease: 0.9, chapter: 5,
      foes: ['wisp', 'bog_shambler', 'mirror_heron'], bosses: ['ferryman', 'mother_toad', 'hespera'],
      joins: { 1: 'nettle', 2: 'brannoch', 3: 'liesel', 4: 'dagny', 5: 'moss' }, needs: ['emberfall'] },
    { id: 'abbey', name: 'The Winter Abbey', lv: [24, 26], next: 26, act: 3, plate: 'abbey', chapter: 6,
      foes: ['frost_novice', 'snow_wolf', 'bell_wraith'], bosses: ['the_choir', 'white_hart', 'severin'],
      joins: { 1: 'anwen', 2: 'tolliver', 3: 'edda', 4: 'osk', 5: 'lumi' }, needs: ['marsh'] },
    { id: 'vesper', name: 'Port Vesper', lv: [26, 28], next: 28, act: 3, plate: 'vesper', chapter: 7,
      foes: ['drowned_corsair', 'wreck_crab', 'lantern_jelly'], bosses: ['figurehead', 'krakens_hand', 'maren'],
      joins: { 1: 'jory', 2: 'marisol', 3: 'tam', 4: 'pearl', 5: 'kit' }, needs: ['abbey'] },
    { id: 'steppe', name: 'The Starless Steppe', lv: [28, 30], next: 30, act: 3, plate: 'steppe', ease: 0.6, chapter: 8, bossEase: [0.92, 0.92, 0.95],
      foes: ['dust_rider', 'banner_ghoul', 'war_drum'], bosses: ['the_standard', 'iron_horse', 'roderic'],
      joins: { 1: 'asha', 2: 'temur', 3: 'bao', 4: 'ilsabet', 5: 'goran' }, needs: ['vesper'] },
    { id: 'crown', name: 'The Black Crown', lv: [30, 32], next: 32, act: 3, plate: 'crown', ease: 0.82, chapter: 9,
      foes: ['crownless_knight', 'banner_ghoul', 'hollow_knight'], bosses: ['crownless_executioner', 'king_malrec'], bossAt: { 3: 0, 6: 1 },
      joins: { 1: 'vael', 3: 'soren', 5: 'astrid' }, needs: ['steppe'] },
    { id: 'isles', name: 'The Exiled Isles', lv: [32, 34], next: 34, act: 3, plate: 'isles', chapter: 10,
      foes: ['exiled_guardian', 'celestial_beast'], bosses: ['wingless_seraph', 'ivory_dragon'], bossAt: { 3: 0, 6: 1 },
      joins: { 1: 'seraphine', 3: 'aerion', 5: 'iona' }, needs: ['crown'] },
    { id: 'throne', name: 'The Moon-Throne', lv: [34, 37], next: 37, act: 4, plate: 'throne', guest: 'varric', chapter: 11,
      foes: ['lantern_bearer', 'moon_moth', 'hollow_knight', 'collector_mask'], bosses: ['tithe_taker', 'moth_queen', 'collector'],
      joins: { 2: 'lume', 4: 'aubrey' }, needs: ['isles'], story: STORY },
    { id: 'moon', name: 'Where the World Ends', lv: [37, 40], next: 40, act: 5, plate: 'worldsend', chapter: 12, ease: 0.62, bossEase: [0.8, 0.8, 0.85],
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

  const api = { CHAPTERS, REGIONS, REGION, MISSIONS, ORDER, STORY, SHAPE, SHARE, PACE, cleared, regionCleared, regionOpen, missionOpen, nextMission, regionProgress };
  if (typeof module !== 'undefined' && module.exports) module.exports = api; else root.World = api;
})(typeof window !== 'undefined' ? window : globalThis);
