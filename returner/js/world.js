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
    { id: 'courtyard', name: 'The Courtyard', lv: [12, 14], next: 15, act: 1, plate: 'courtyard',
      foes: ['ashen_squire', 'banner_shade'], bosses: ['gatekeeper', 'crimson_stag', 'varric'],
      joins: { 1: 'isolde', 2: 'fenn', 4: 'odile' }, needs: [], story: ['ronan', 'lys', 'baird'] },
    { id: 'ruins', name: 'The Drowned Ruins', lv: [15, 17], next: 17, act: 2, plate: 'ruins',
      foes: ['drowned_sentry', 'tide_leech'], bosses: ['bell_diver', 'tide_mother', 'guardian'],
      joins: { 1: 'corin', 2: 'wren', 4: 'sable' }, needs: ['courtyard'], arrives: ['selene'], story: STORY },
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
  for (const R of REGIONS) {
    let n = 0;                               // stages so far in this region: the line-ups walk through its kinds
    R.missions = [];
    for (let m = 1; m <= 6; m++) {
      const id = R.id + '_' + m, K = R.foes, stages = [];
      const lv = R.lv[0] + Math.round((R.lv[1] - R.lv[0]) * (m - 1) / 5);
      for (const size of SHAPE[m - 1]) {
        const foes = [];
        // the first stage of a region shows its first kind alone; after that the kinds mix
        // (every third stage doubles one kind up; the rest walk through the kinds in turn)
        for (let j = 0; j < size; j++) foes.push(n === 0 ? K[0] : K[(n + (n % 3 === 2 && j === 2 ? 0 : j)) % K.length]);
        stages.push({ foes }); n++;
      }
      const bossId = BOSS_AT[m] != null ? R.bosses[BOSS_AT[m]] : null;
      if (bossId) stages.push({ boss: bossId });
      const ruler = m === 6, old = ruler && !!R.story;      // a ruler built before the expansion: its scenes are staged for the story's party
      // (a guest is a fifth to take turns: the Moon-Throne's goals allow for him)
      const turns = Math.round(stages.reduce((t, st) => t + (st.boss ? PACE[B.BOSSES[st.boss].cls || 6] : PACE.foe * st.foes.length), 0) * (R.guest ? 1.3 : 1));
      MISSIONS[id] = { id, region: R.id, n: m, lv, stages, boss: bossId, ruler, party: old ? R.story.slice() : null, guest: R.guest || null, ease: R.ease || 1, bossEase: (R.bossEase || [])[BOSS_AT[m]] || 1,
        joins: R.joins[m] || null, share: SHARE[m - 1], turns, act: R.act, plate: R.plate };
      R.missions.push(id); ORDER.push(id);
    }
  }

  const cleared = (p, id) => !!(p.cleared && p.cleared[id]);
  const regionCleared = (p, rid) => cleared(p, rid + '_6');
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
