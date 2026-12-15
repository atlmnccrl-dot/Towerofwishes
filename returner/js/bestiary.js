/* The new bosses and regular enemies of the ten regions, as data. battle.js folds them into its
 * MOVES, FOES and BOSSES tables and plays them with one rule set; moves2.js stages each move from
 * its `anim` (how it is thrown) and the creature's `fx` (the colour of its light).
 *
 * The 25 boss names and the 20 enemy kinds are the author's (docs/EXPANSION.md, approved
 * 2026-12-13). Every move name, number, status name and behaviour below is a PROPOSAL. */
(function (root) {
  'use strict';
  const MOVES = {}, FOES = {}, BOSSES = {};

  // ---- how a move is thrown (the shapes every creature's moves are built from) -------------------
  const H = (pow, o) => Object.assign({ pow, parry: true, dodge: true }, o);
  const strikes = (name, pows, rhythm, o) => Object.assign({ name, anim: 'strikes', hits: pows.map(p => H(p, o && o.fast ? { fast: true } : null)), rhythm }, o);
  const slam = (name, pow, o) => Object.assign({ name, anim: 'slam', hits: [H(pow, { parry: false })] }, o);
  const sweep = (name, pow, o) => Object.assign({ name, anim: 'sweep', aoe: true, hits: [H(pow)] }, o);
  const late = (name, pow, o) => Object.assign({ name, anim: 'shot', hits: [H(pow, { parry: false, late: true })] }, o);
  const rain = (name, pows, rhythm, o) => Object.assign({ name, anim: 'volley', spread: true, hits: pows.map(p => H(p)), rhythm }, o);
  const cast = (name, pow, o) => Object.assign({ name, anim: 'cast', aoe: true, hits: [H(pow, { parry: false })] }, o);
  const charge = (name, releases) => ({ name, anim: 'charge', charge: true, releases, hits: [] });
  const blast = (name, pow, o) => Object.assign({ name, anim: 'release', aoe: true, unblockable: true, hits: [H(pow, { parry: false, narrow: true })] }, o);
  const stance = name => ({ name, anim: 'stance', stance: 'reversal', hits: [] });
  const mend = (name, frac) => ({ name, anim: 'mend', heals: frac, hits: [] });
  const guard = name => ({ name, anim: 'guard', guards: true, hits: [] });
  // readies a Sure Strike: its next move cannot be dodged or parried (proposal)
  const focus = name => ({ name, anim: 'focus', focus: true, hits: [] });
  // a blow that cannot be dodged, only parried; a hard one (tight) halves the windows
  const nod = h => Object.assign(h, { dodge: false, parry: true });
  const hard = m => { for (const h of m.hits) h.tight = true; return m; };
  const must = m => { for (const h of m.hits) nod(h); return m; };

  // a move's hint for the player, from what it does (no prose to approve: only the rules)
  function tellOf(m) {
    if (m.charge) return 'It gathers power. Break it, or sever the charge.';
    if (m.focus) return 'It steadies itself: its next attack cannot be dodged or parried.';
    if (m.stance) return 'It waits. A careless strike will be returned.';
    if (m.guards) return 'It stands over an ally: that ally takes half damage.';
    if (m.heals && !m.hits.length) return 'It mends one of its own.';
    const h = m.hits[0], n = m.hits.length, x = [];
    x.push(h.dodge === false && h.parry ? 'It cannot be dodged: parry it.' : m.unblockable ? 'It cannot be blocked: dodge at the last moment.' : m.aoe ? (n > 1 ? 'It hits everyone, ' + n + ' times.' : 'It hits everyone.')
      : m.spread ? n + ' blows, out of rhythm, at anyone.' : n > 1 ? n + ' blows.' + (h.fast ? ' They come quick.' : '') : h.late ? 'Dodge late.' : h.parry ? 'One blow. Parry it.' : 'It cannot be parried: dodge.');
    if (h.tight) x.push('It is hard to read: the timing is tight.');
    else if (!m.unblockable && n > 1 && h.parry) x.push('Parry them all to counter.');
    const s = m.seal ? 'your skills are sealed' : m.ink ? 'the wound keeps hurting' : m.slow ? 'you act later' : m.tithe ? 'it takes your diamonds and SP' : null;
    if (s) x.push('If it lands, ' + s + '.');
    return x.slice(0, 2).join(' ');
  }

  /* foe(kind, name, fx, stats, [[key, move, weight], ...])  stats at the level the kind is first met
   * (missions scale them from there). fx: the colour family of its effects. */
  function foe(kind, name, native, fx, st, moves) {
    FOES[kind] = Object.assign({ name, native, fx, unit: kind, moves: moves.map(m => [m[0], m[2]]) }, st);
    for (const [k, m] of moves) MOVES[k] = Object.assign({ foe: kind, fx }, m);
  }
  /* boss(id, name, title2, fx, cls, stats, p1, p2, chargeKey)   cls: 3 | 5 | 6 (which mission it ends) */
  function boss(id, name, title2, region, cls, fx, st, p1, p2, opts) {
    const C = { 3: { hp: 0.5, atk: 0.86, brk: 100 }, 5: { hp: 0.66, atk: 0.93, brk: 120 }, 6: { hp: 1.0, atk: 1.0, brk: 150 } }[cls];
    const all = p1.concat(p2);
    const ch = all.find(m => m[1].charge);
    BOSSES[id] = Object.assign({ name, title: name, title2: title2 || name, region, cls, fx, unit: id, native: 19,
      hp: Math.round(18500 * C.hp * (st.hp || 1) / 100) * 100, atk: Math.round(144 * C.atk * (st.atk || 1)), mag: 70, def: st.def || 38, spd: st.spd || 9.4, brkMax: C.brk,
      ai: [
        { moves: p1.filter(m => !m[1].charge && m[2]).map(m => [m[0], m[2]]), charge: ch ? { key: ch[0], after: 5, chance: 0.4, gap: 3 } : null },
        { moves: p1.filter(m => !m[1].charge && m[2]).map(m => [m[0], m[2] * 0.8]).concat(p2.filter(m => m[2]).map(m => [m[0], m[2]])), charge: ch ? { key: ch[0], after: 2, chance: 0.32, gap: 3 } : null },
      ],
      p2: { spd: (st.spd || 9.4) + 1.0, atk: 6 } }, opts || {});
    for (const [k, m, w, ph] of all) MOVES[k] = Object.assign({ boss: id, fx }, m, p2.some(x => x[0] === k) ? { phase: 2 } : null);
  }

  // =====================================================================================
  // Chapter One: the Frontier's road and the royal soldiers at the fortress (the names are the
  // author's, from The Last Horizon; every number and move is a PROPOSAL)
  // =====================================================================================
  foe('highway_bandit', 'Highway Bandit', 10, 'gold', { hp: 820, atk: 74, def: 10, spd: 10.8, brkMax: 28 }, [
    ['cutpurse_slash', strikes('Cutpurse Slash', [0.55, 0.65], [620, 420]), 3], ['knife_toss', late('Knife Toss', 0.95), 2]]);
  foe('feral_wolf', 'Feral Wolf', 10, 'white', { hp: 700, atk: 78, def: 6, spd: 13.0, brkMax: 24 }, [
    ['wolf_bite', strikes('Snapping Bite', [0.45, 0.45, 0.5], [520, 380, 380], { fast: true }), 3], ['wolf_lunge', slam('Lunge', 1.1), 2]]);
  foe('fallen_adventurer', 'Fallen Adventurer', 12, 'cyan', { hp: 1000, atk: 88, def: 12, spd: 10.6, brkMax: 30 }, [
    ['lost_swing', strikes('Old Habit', [0.65, 0.7], [700, 500]), 3], ['last_stand', sweep('Last Stand', 0.55), 2]]);
  foe('royal_soldier', 'Royal Soldier', 12, 'gold', { hp: 1250, atk: 90, def: 20, spd: 9.6, brkMax: 38 }, [
    ['spear_thrust', strikes('Spear Thrust', [0.7, 0.6], [720, 460]), 3], ['shield_wall', guard('Shield Wall'), 1.4], ['shield_bash', slam('Shield Bash', 1.15), 1.8], ['soldier_focus', focus('Steady Aim'), 0.8]]);
  foe('royal_inquisitor', 'Royal Inquisitor', 12, 'gold', { hp: 1150, atk: 96, def: 16, spd: 10.4, brkMax: 34 }, [
    ['writ_lance', late('Lance of the Writ', 1.0), 2.6], ['verdict', cast('Verdict', 0.5, { seal: 2, sealName: 'SILENCED' }), 1.8], ['royal_order', mend('Royal Order', 0.2), 1.4], ['inquisitor_focus', focus('Judgement'), 1.2]]);

  // =====================================================================================
  // The Jungle (the author's ask, 2026-12-15: nature monsters, a bear, a fire lion, a demonic
  // gorilla, cave tribes with rope swings). Names of moves, numbers and the Bone Shaman: PROPOSALS
  // =====================================================================================
  foe('jungle_bear', 'Jungle Bear', 14, 'gold', { hp: 1900, atk: 122, def: 22, spd: 8.6, brkMax: 48 }, [
    ['bear_maul', strikes('Maul', [0.7, 0.8], [760, 520]), 3], ['bear_crush', slam('Crushing Paw', 1.35), 2], ['bear_roar', focus('Roar'), 1]]);
  foe('vine_swinger', 'Vine Swinger', 14, 'gold', { hp: 1250, atk: 116, def: 10, spd: 13.0, brkMax: 28 }, [
    ['vine_swing', hard(strikes('Rope Swing', [0.95], [950])), 3], ['spear_drop', late('Spear Drop', 1.0), 2]]);
  foe('cave_brute', 'Cave Brute', 14, 'crimson', { hp: 2100, atk: 128, def: 26, spd: 7.8, brkMax: 56 }, [
    ['club_smash', must(slam('Club Smash', 1.4)), 2.6], ['boulder_toss', late('Boulder Toss', 1.1), 2], ['brute_sweep', sweep('Wide Swing', 0.6), 2]]);
  foe('bone_shaman', 'Bone Shaman', 14, 'violet', { hp: 1150, atk: 110, def: 12, spd: 10.6, brkMax: 30 }, [
    ['bone_hex', cast('Bone Hex', 0.45, { slow: 16, slowName: 'HEXED' }), 2.4], ['spirit_mend', mend('Spirit Mend', 0.2), 1.6], ['war_paint', focus('War Paint'), 1.2]]);
  boss('fire_lion', 'The Fire Lion', null, 'jungle', 3, 'crimson', { spd: 11.2 }, [
    ['lion_claws', strikes('Burning Claws', [0.6, 0.7, 0.8], [700, 450, 450], { fast: true }), 3], ['lion_pounce', hard(slam('Fire Pounce', 1.6)), 2.4],
    ['ember_mane', cast('Ember Mane', 0.55, { ink: 2, inkName: 'BURNING' }), 2.2],
    ['lion_gather', charge('Sun Roar', 'sun_roar')], ['sun_roar', hard(blast('Sun Roar', 1.7))]], [
    ['lion_fury', focus('Fury'), 1.4]]);
  boss('demon_gorilla', 'The Demon Gorilla', 'The Jungle’s King', 'jungle', 6, 'violet', { spd: 9.4, def: 40 }, [
    ['hammer_fists', strikes('Hammer Fists', [0.7, 0.8, 1.0], [800, 500, 420]), 3], ['ground_pound', must(sweep('Ground Pound', 0.8)), 2.6],
    ['tree_hurl', late('Tree Hurl', 1.4), 2.2], ['chest_beat', charge('Demon Roar', 'demon_roar')], ['demon_roar', blast('Demon Roar', 2.0)]], [
    ['blood_rage', focus('Blood Rage'), 1.6], ['vine_lash', hard(rain('Vine Lash', [0.5, 0.5, 0.5, 0.5], [700, 420, 700, 420])), 2.4]]);

  // =====================================================================================
  // The Courtyard
  // =====================================================================================
  foe('ashen_squire', 'Ashen Squire', 12, 'crimson', { hp: 1150, atk: 92, def: 16, spd: 10.2, brkMax: 34 }, [
    ['squire_cut', strikes('Squire’s Cut', [0.6, 0.7], [700, 480]), 3], ['shield_rush', slam('Shield Rush', 1.2), 2]]);
  foe('banner_shade', 'Banner Shade', 12, 'crimson', { hp: 900, atk: 84, def: 10, spd: 11.4, brkMax: 28 }, [
    ['tattered_sweep', sweep('Tattered Sweep', 0.5), 3], ['shade_rally', mend('Rally', 0.2), 2]]);
  boss('gatekeeper', 'The Gatekeeper', null, 'courtyard', 3, 'gold', { hp: 1.1, def: 44, spd: 8.2 }, [
    ['chain_sweep', sweep('Chain Sweep', 0.8), 3], ['gate_slam', must(slam('Gate Slam', 1.7)), 2.6], ['portcullis_drop', rain('Portcullis Drop', [0.55, 0.55, 0.55], [900, 600, 900]), 2.2],
    ['lowered_gate', charge('Iron Fall', 'iron_fall')], ['iron_fall', hard(blast('Iron Fall', 1.7))]], [
    ['dragging_chains', sweep('Dragging Chains', 0.6, { slow: 18, slowName: 'CHAINED' }), 2.6]]);
  boss('crimson_stag', 'The Crimson Stag', null, 'courtyard', 5, 'crimson', { spd: 10.6 }, [
    ['antler_rake', strikes('Antler Rake', [0.6, 0.7], [700, 480]), 3], ['red_charge', must(slam('Red Charge', 1.6)), 2.6], ['falling_leaves', rain('Falling Leaves', [0.5, 0.5, 0.5], [800, 500, 900]), 2.2],
    ['rooting', charge('Crimson Bloom', 'crimson_bloom')], ['crimson_bloom', hard(blast('Crimson Bloom', 1.75))]], [
    ['thorn_ring', cast('Thorn Ring', 0.55, { ink: 2, inkName: 'BLEEDING' }), 2.6]]);

  // =====================================================================================
  // The Drowned Ruins
  // =====================================================================================
  foe('drowned_sentry', 'Drowned Sentry', 15, 'cyan', { hp: 1900, atk: 150, def: 24, spd: 9.4, brkMax: 40 }, [
    ['rusted_cut', strikes('Rusted Cut', [0.6, 0.65], [720, 500]), 3], ['halberd_thrust', late('Halberd Thrust', 1.15), 2]]);
  foe('tide_leech', 'Tide Leech', 15, 'cyan', { hp: 1500, atk: 140, def: 12, spd: 12.2, brkMax: 30 }, [
    ['latch', strikes('Latch', [0.8], [800], { ink: 3, inkName: 'LEECHED' }), 3], ['brine_spit', late('Brine Spit', 0.9), 2]]);
  boss('bell_diver', 'The Bell Diver', null, 'ruins', 3, 'cyan', { hp: 1.1, def: 46, spd: 8.4 }, [
    ['diver_anchor', strikes('Anchor Swing', [0.85, 0.95], [900, 650]), 3], ['bell_toll', cast('Bell Toll', 0.6, { slow: 16, slowName: 'RINGING' }), 2.2], ['dive', slam('Dive', 1.8), 2.6],
    ['deep_breath', charge('Pressure', 'pressure')], ['pressure', blast('Pressure', 1.8)]], [
    ['chain_drag', late('Chain Drag', 1.1, { slow: 24, slowName: 'DRAGGED' }), 2.6]]);
  boss('tide_mother', 'The Tide Mother', null, 'ruins', 5, 'cyan', { spd: 10.2, def: 30 }, [
    ['kelp_lash', strikes('Kelp Lash', [0.6, 0.6, 0.7], [700, 450, 450]), 3], ['pearl_rain', rain('Pearl Rain', [0.55, 0.55, 0.55], [800, 500, 900]), 2.4], ['siren_call', late('Siren Call', 1.0, { seal: 2, sealName: 'SILENCED' }), 1.8],
    ['rising_tide', charge('Flood', 'flood')], ['flood', blast('Flood', 1.8)]], [
    ['tide_pull', cast('Undertow', 0.5, { slow: 20, slowName: 'SLOWED' }), 2.4]]);

  // =====================================================================================
  // The Hollow Archive (its four regular kinds are in battle.js)
  // =====================================================================================
  boss('the_index', 'The Index', null, 'archive', 3, 'violet', { hp: 1.05, def: 44, spd: 8.6 }, [
    ['drawer_slam', strikes('Drawer Slam', [0.8, 0.9], [850, 600]), 3], ['card_storm', rain('Card Storm', [0.42, 0.42, 0.42, 0.42], [700, 420, 700, 420]), 2.6], ['file_away', late('File Away', 0.7, { seal: 2, sealName: 'FILED AWAY' }), 1.8],
    ['cross_reference', charge('Catalogue', 'catalogue')], ['catalogue', blast('Catalogue', 1.8)]], [
    ['misfile', cast('Misfile', 0.5, { tithe: true }), 2.2]]);
  boss('erased_knight', 'The Erased Knight', null, 'archive', 5, 'white', { spd: 10.4 }, [
    ['half_cut', strikes('Half Cut', [0.7, 0.8, 0.9], [700, 500, 400]), 3], ['missing_page', late('Missing Page', 1.4), 2.4], ['blank_stance', stance('Blank Stance'), 1.4],
    ['rewrite', charge('Strikethrough', 'strikethrough')], ['strikethrough', blast('Strikethrough', 1.8)]], [
    ['torn_out', slam('Torn Out', 1.7, { seal: 2, sealName: 'TORN OUT' }), 2.4]]);

  // =====================================================================================
  // Emberfall
  // =====================================================================================
  foe('cinder_smith', 'Cinder Smith', 20, 'gold', { hp: 3200, atk: 215, def: 26, spd: 9.6, brkMax: 44 }, [
    ['smith_hammer', strikes('Hammer', [0.7, 0.8], [760, 520]), 3], ['hot_coal', late('Hot Coal', 1.0, { ink: 2, inkName: 'BURNING' }), 2]]);
  foe('slag_golem', 'Slag Golem', 20, 'crimson', { hp: 5000, atk: 240, def: 44, spd: 7.4, brkMax: 72 }, [
    ['slag_fist', slam('Slag Fist', 1.4), 3], ['harden', guard('Harden'), 2]]);
  foe('bellows_imp', 'Bellows Imp', 20, 'gold', { hp: 2200, atk: 190, def: 12, spd: 12.8, brkMax: 30 }, [
    ['puff', sweep('Puff', 0.45), 3], ['stoke', mend('Stoke', 0.2), 2]]);
  boss('anvil_saint', 'The Anvil Saint', null, 'emberfall', 3, 'gold', { hp: 1.1, def: 48, spd: 8.0 }, [
    ['hammer_fall', slam('Hammer Fall', 1.9), 3], ['kneeling_strike', strikes('Kneeling Strike', [0.9, 1.0], [950, 700]), 2.8], ['spark_shower', rain('Spark Shower', [0.55, 0.55, 0.55], [800, 500, 900], { ink: 2, inkName: 'BURNING' }), 2.2],
    ['bellows_breath', charge('White Heat', 'white_heat')], ['white_heat', blast('White Heat', 1.85)]], [
    ['saint_quench', cast('Quench', 0.6, { slow: 18, slowName: 'QUENCHED' }), 2.4]]);
  boss('huff_and_rook', 'Huff and Rook', null, 'emberfall', 5, 'crimson', { spd: 10.0 }, [
    ['bellows_blast', cast('Bellows Blast', 0.6), 2.4], ['twin_fists', strikes('Twin Fists', [0.7, 0.7, 0.8], [750, 450, 600]), 3], ['cinder_gust', rain('Cinder Gust', [0.42, 0.42, 0.42, 0.42], [700, 420, 700, 420], { ink: 2, inkName: 'BURNING' }), 2.2],
    ['stoking', charge('Backdraft', 'backdraft')], ['backdraft', blast('Backdraft', 1.8)]], [
    ['crossfire', strikes('Crossfire', [0.5, 0.5, 0.5, 0.6], [560, 380, 380, 380], { fast: true }), 2.6]]);
  boss('aldren', 'Aldren', 'The Ember King', 'emberfall', 6, 'gold', { spd: 9.8 }, [
    ['brand_of_kings', strikes('Brand of Kings', [0.7, 0.8, 1.0], [800, 550, 450]), 3], ['molten_crown', slam('Molten Crown', 1.9, { ink: 3, inkName: 'BURNING' }), 2.4], ['ash_storm', cast('Ash Storm', 0.65), 2.2],
    ['ember_court', rain('Ember Court', [0.5, 0.5, 0.5, 0.5], [750, 450, 750, 450]), 2.2],
    ['kindling', charge('Emberfall', 'emberfall_blast')], ['emberfall_blast', blast('Emberfall', 2.0)]], [
    ['crown_of_cinders', cast('Crown of Cinders', 0.55, { ink: 3, inkName: 'BURNING' }), 2.4], ['last_ember', late('Last Ember', 1.5), 2.4]], { name: 'Aldren', title: 'Aldren — The Ember King' });

  // =====================================================================================
  // The Mirror Marsh
  // =====================================================================================
  foe('wisp', 'Wisp', 20, 'cyan', { hp: 2100, atk: 200, def: 10, spd: 13.2, brkMax: 28 }, [
    ['lure', late('Lure', 0.9, { tithe: true }), 2], ['flicker', rain('Flicker', [0.45, 0.45], [700, 450]), 3]]);
  foe('bog_shambler', 'Bog Shambler', 20, 'violet', { hp: 4800, atk: 235, def: 36, spd: 7.6, brkMax: 66 }, [
    ['mud_fist', slam('Mud Fist', 1.3), 3], ['mire', sweep('Mire', 0.5, { slow: 14, slowName: 'MIRED' }), 2]]);
  foe('mirror_heron', 'Mirror Heron', 20, 'white', { hp: 2900, atk: 220, def: 20, spd: 11.6, brkMax: 40 }, [
    ['beak', strikes('Beak', [0.6, 0.7], [600, 380], { fast: true }), 3], ['glare', late('Glare', 1.0), 2]]);
  boss('ferryman', 'The Ferryman', null, 'marsh', 3, 'gold', { hp: 1.05, spd: 8.8 }, [
    ['pole_sweep', sweep('Pole Sweep', 0.8), 3], ['ferry_lantern', strikes('Lantern Swing', [0.7, 0.9], [800, 560]), 2.8], ['the_fare', late('The Fare', 0.8, { tithe: true }), 1.8],
    ['crossing', charge('Black Water', 'black_water')], ['black_water', blast('Black Water', 1.8)]], [
    ['root_boat', slam('Root Boat', 1.7, { slow: 20, slowName: 'MIRED' }), 2.6]]);
  boss('mother_toad', 'Old Mother Toad', null, 'marsh', 5, 'violet', { hp: 1.1, def: 42, spd: 8.6 }, [
    ['toad_tongue', late('Tongue', 1.2, { slow: 22, slowName: 'STUCK' }), 2.6], ['belly_slam', slam('Belly Slam', 1.8), 2.8], ['spawn', rain('Spawn', [0.42, 0.42, 0.42, 0.42], [700, 420, 700, 420]), 2.4],
    ['swelling', charge('Croak', 'croak')], ['croak', blast('Croak', 1.8)]], [
    ['swallow', late('Swallow', 1.0, { seal: 2, sealName: 'SWALLOWED' }), 2.4]]);
  boss('hespera', 'Hespera', 'The Mirror Witch', 'marsh', 6, 'violet', { spd: 10.6, def: 32 }, [
    ['mirror_shard', rain('Mirror Shard', [0.55, 0.55, 0.55], [800, 500, 900]), 2.8], ['glass_cut', strikes('Glass Cut', [0.7, 0.8], [700, 500]), 2.8],
    ['other_face_h', late('Other Face', 1.0, { mirror: true }), 2.4], ['reflection', stance('Reflection'), 1.3],
    ['silvering', charge('Shattered Sky', 'shattered_sky')], ['shattered_sky', blast('Shattered Sky', 1.9)]], [
    ['stolen_face', cast('Stolen Face', 0.5, { mirror: true }), 2.4], ['seven_years', late('Seven Years', 1.2, { seal: 2, sealName: 'CURSED' }), 2.0]], { title: 'Hespera — The Mirror Witch' });

  // =====================================================================================
  // The Winter Abbey
  // =====================================================================================
  foe('bell_wraith', 'Bell Wraith', 24, 'cyan', { hp: 3600, atk: 250, def: 18, spd: 10.8, brkMax: 40 }, [
    ['wraith_toll', cast('Toll', 0.45), 3], ['clapper', strikes('Clapper', [0.8], [800]), 2]]);
  foe('frost_novice', 'Frost Novice', 24, 'cyan', { hp: 4200, atk: 260, def: 24, spd: 9.6, brkMax: 46 }, [
    ['icicle', late('Icicle', 0.95), 3], ['chill', strikes('Chill', [0.5], [760], { slow: 14, slowName: 'CHILLED' }), 2]]);
  foe('snow_wolf', 'Snow Wolf', 24, 'white', { hp: 3300, atk: 245, def: 14, spd: 13.0, brkMax: 34 }, [
    ['snap', strikes('Snap', [0.6, 0.65], [600, 380], { fast: true }), 3], ['wolf_lunge', slam('Lunge', 1.15), 2]]);
  boss('the_choir', 'The Choir', null, 'abbey', 3, 'cyan', { spd: 9.6, def: 30 }, [
    ['dirge', cast('Dirge', 0.6), 2.6], ['three_voices', rain('Three Voices', [0.6, 0.6, 0.6], [900, 600, 900]), 3], ['choir_hush', late('Hush', 0.8, { seal: 2, sealName: 'SILENCED' }), 1.8],
    ['held_note', charge('Requiem', 'requiem')], ['requiem', blast('Requiem', 1.85)]], [
    ['discord', cast('Discord', 0.5, { slow: 18, slowName: 'DAZED' }), 2.4]]);
  boss('white_hart', 'The White Hart', null, 'abbey', 5, 'white', { spd: 11.0 }, [
    ['antler_charge', slam('Antler Charge', 1.8), 2.8], ['frost_hooves', strikes('Frost Hooves', [0.7, 0.7, 0.8], [700, 450, 450]), 3], ['hoarfrost', cast('Hoarfrost', 0.55, { ink: 2, inkName: 'FROSTBITTEN' }), 2.2],
    ['stillness', charge('Whiteout', 'whiteout')], ['whiteout', blast('Whiteout', 1.8)]], [
    ['winters_leap', late('Winter’s Leap', 1.4, { slow: 20, slowName: 'FROZEN' }), 2.6]]);
  boss('severin', 'Abbot Severin', 'The Unheard', 'abbey', 6, 'cyan', { spd: 9.6, def: 40 }, [
    ['crozier', strikes('Crozier', [0.8, 0.9, 1.0], [850, 600, 480]), 3], ['silent_bell', cast('Silent Bell', 0.6, { seal: 2, sealName: 'SILENCED' }), 2.0], ['kneel', slam('Kneel', 1.8), 2.4],
    ['snowfall_rite', rain('Snowfall Rite', [0.5, 0.5, 0.5, 0.5], [750, 450, 750, 450]), 2.2],
    ['vigil', charge('The Unheard Bell', 'unheard_bell')], ['unheard_bell', blast('The Unheard Bell', 2.0)]], [
    ['excommunicate', late('Excommunicate', 1.3, { tithe: true }), 2.2], ['cold_sermon', cast('Cold Sermon', 0.6, { slow: 20, slowName: 'FROZEN' }), 2.2]], { title: 'Abbot Severin — The Unheard' });

  // =====================================================================================
  // Port Vesper
  // =====================================================================================
  foe('wreck_crab', 'Wreck Crab', 24, 'gold', { hp: 5600, atk: 265, def: 46, spd: 7.8, brkMax: 74 }, [
    ['pinch', strikes('Pinch', [0.7, 0.8], [800, 560]), 3], ['shell_up', guard('Shell'), 2]]);
  foe('drowned_corsair', 'Drowned Corsair', 24, 'cyan', { hp: 3900, atk: 255, def: 22, spd: 10.6, brkMax: 44 }, [
    ['corsair_hook', strikes('Hook', [0.65, 0.7], [700, 480]), 3], ['corsair_pistol', late('Pistol', 1.1), 2]]);
  foe('lantern_jelly', 'Lantern Jelly', 24, 'violet', { hp: 3000, atk: 235, def: 10, spd: 11.8, brkMax: 30 }, [
    ['sting', strikes('Sting', [0.7], [760], { ink: 2, inkName: 'STUNG' }), 3], ['jelly_glow', mend('Glow', 0.18), 2]]);
  boss('figurehead', 'The Figurehead', null, 'vesper', 3, 'gold', { hp: 1.05, def: 44, spd: 8.6 }, [
    ['prow_strike', strikes('Prow Strike', [0.9, 1.0], [900, 650]), 3], ['splinter_rain', rain('Splinter Rain', [0.55, 0.55, 0.55], [800, 500, 900]), 2.4], ['keel_haul', slam('Keel Haul', 1.8, { slow: 18, slowName: 'HAULED' }), 2.4],
    ['carved_breath', charge('Shipwreck', 'shipwreck')], ['shipwreck', blast('Shipwreck', 1.8)]], [
    ['barnacle_lash', sweep('Barnacle Lash', 0.7, { ink: 2, inkName: 'BLEEDING' }), 2.6]]);
  boss('krakens_hand', 'The Kraken’s Hand', null, 'vesper', 5, 'violet', { hp: 1.15, def: 34, spd: 8.8 }, [
    ['kraken_slam', slam('Slam', 1.9), 3], ['coil', late('Coil', 1.0, { slow: 26, slowName: 'COILED' }), 2.4], ['sucker_rain', rain('Sucker Rain', [0.45, 0.45, 0.45, 0.45], [700, 420, 700, 420]), 2.4],
    ['pulling_under', charge('Maelstrom', 'maelstrom')], ['maelstrom', blast('Maelstrom', 1.85)]], [
    ['ink_cloud', cast('Ink Cloud', 0.5, { seal: 1, sealName: 'BLINDED' }), 2.2]]);
  boss('maren', 'Captain Maren', 'The Tideless', 'vesper', 6, 'cyan', { spd: 10.8 }, [
    ['maren_cutlass', strikes('Cutlass', [0.7, 0.7, 0.9], [650, 450, 450]), 3], ['maren_pistol', late('Pistol', 1.3), 2.4], ['boarding', sweep('Boarding', 0.8), 2.2], ['duellists_wait', stance('Duellist’s Wait'), 1.3],
    ['all_hands', charge('Broadside', 'maren_broadside')], ['maren_broadside', blast('Broadside', 2.0)]], [
    ['tideless', cast('Tideless', 0.6, { slow: 20, slowName: 'BECALMED' }), 2.2], ['black_spot', late('Black Spot', 1.1, { tithe: true }), 2.0]], { title: 'Captain Maren — The Tideless' });

  // =====================================================================================
  // The Starless Steppe
  // =====================================================================================
  foe('dust_rider', 'Dust Rider', 28, 'gold', { hp: 5200, atk: 300, def: 24, spd: 12.4, brkMax: 44 }, [
    ['ride_by', strikes('Ride By', [0.7, 0.75], [600, 400], { fast: true }), 3], ['rider_lance', late('Lance', 1.1), 2]]);
  foe('banner_ghoul', 'Banner Ghoul', 28, 'crimson', { hp: 5800, atk: 310, def: 28, spd: 9.8, brkMax: 50 }, [
    ['ghoul_claw', strikes('Claw', [0.6, 0.7], [720, 500]), 3], ['ghoul_howl', cast('Howl', 0.4), 2]]);
  foe('war_drum', 'War Drum', 28, 'gold', { hp: 6400, atk: 280, def: 40, spd: 8.6, brkMax: 64 }, [
    ['drum_beat', cast('Beat', 0.4, { slow: 12, slowName: 'SHAKEN' }), 3], ['quicken', mend('Quicken', 0.15), 2]]);
  boss('the_standard', 'The Standard', null, 'steppe', 3, 'crimson', { spd: 9.8, def: 30 }, [
    ['banner_whip', sweep('Banner Whip', 0.8), 3], ['spearhead', late('Spearhead', 1.3), 2.4], ['dust_march', rain('Dust March', [0.45, 0.45, 0.45, 0.45], [700, 420, 700, 420]), 2.4],
    ['raising', charge('The Charge', 'the_charge')], ['the_charge', blast('The Charge', 1.85)]], [
    ['tattered_lash', strikes('Tattered Lash', [0.6, 0.6, 0.7], [650, 420, 420]), 2.6]]);
  boss('iron_horse', 'The Iron Horse', null, 'steppe', 5, 'gold', { hp: 1.05, def: 44, spd: 11.2 }, [
    ['trample', slam('Trample', 1.9), 3], ['iron_kick', strikes('Kick', [0.9, 1.0], [600, 420], { fast: true }), 2.8], ['dust_cloud', cast('Dust Cloud', 0.55, { slow: 16, slowName: 'BLINDED' }), 2.0],
    ['pawing', charge('Stampede', 'stampede')], ['stampede', blast('Stampede', 1.9)]], [
    ['rear', late('Rear', 1.4), 2.6]]);
  boss('roderic', 'Marshal Roderic', 'The Last March', 'steppe', 6, 'crimson', { spd: 10.0, def: 42 }, [
    ['sabre_drill', strikes('Sabre Drill', [0.7, 0.8, 0.8, 1.0], [800, 500, 500, 400]), 3], ['marshal_lance', late('Lance', 1.5), 2.4], ['volley_order', rain('Volley Order', [0.5, 0.5, 0.5, 0.5], [750, 450, 750, 450]), 2.2],
    ['shield_wall', stance('Shield Wall'), 1.3],
    ['forward', charge('The Last March', 'last_march')], ['last_march', blast('The Last March', 2.0)]], [
    ['no_retreat', cast('No Retreat', 0.65), 2.2], ['trampled', slam('Trampled', 1.9, { slow: 18, slowName: 'TRAMPLED' }), 2.2]], { title: 'Marshal Roderic — The Last March' });

  // =====================================================================================
  // The Black Crown (Chapter Nine; names from the expansion brief; every move is a PROPOSAL)
  // =====================================================================================
  foe('crownless_knight', 'Crownless Knight', 30, 'gold', { hp: 5600, atk: 310, def: 34, spd: 9.8, brkMax: 54 }, [
    ['crownless_cut', strikes('Cut', [0.7, 0.8], [700, 480]), 3], ['shield_bash', must(slam('Shield Bash', 1.1)), 2], ['knight_guard', guard('Kneel and Guard'), 1]]);
  boss('crownless_executioner', 'The Crownless Executioner', null, 'crown', 5, 'crimson', { hp: 1.1, def: 40, spd: 8.8 }, [
    ['exe_chop', slam('Chop', 1.9), 3], ['chain_drag', late('Chain Drag', 1.1, { slow: 20, slowName: 'CHAINED' }), 2.4], ['exe_sweep', sweep('Wide Blade', 0.85), 2.4],
    ['raised_blade', charge('Sentence', 'sentence')], ['sentence', blast('Sentence', 1.9)]], [
    ['hidden_crimes', cast('Hidden Crimes', 0.6, { ink: 2, inkName: 'CONDEMNED' }), 2.4]]);
  boss('king_malrec', 'King Malrec', 'The Crown Below', 'crown', 6, 'gold', { spd: 10.2, def: 44 }, [
    ['malrec_cut', strikes('Old Blade', [0.7, 0.8, 0.9], [700, 460, 460]), 3], ['kings_word', focus('A King’s Word'), 1.2], ['crowned_thrust', late('Crowned Thrust', 1.4), 2.4],
    ['thousand_years', stance('A Thousand Years'), 1.2],
    ['old_war', charge('The Old War', 'old_war_blast')], ['old_war_blast', blast('The Old War', 2.0)]], [
    ['raise_the_dead', cast('Raise the Fallen', 0.65), 2.2], ['gold_sickness', rain('Gold Sickness', [0.5, 0.5, 0.5, 0.5], [700, 420, 700, 420], { slow: 16, slowName: 'WITHERED' }), 2.2]], { title: 'King Malrec — The Crown Below' });

  // =====================================================================================
  // The Exiled Isles (Chapter Ten; names from the expansion brief; every move is a PROPOSAL)
  // =====================================================================================
  foe('exiled_guardian', 'Exiled Guardian', 32, 'cyan', { hp: 6000, atk: 320, def: 36, spd: 10.0, brkMax: 56 }, [
    ['leaf_spear', strikes('Leaf Spear', [0.7, 0.85], [700, 460]), 3], ['shell_wall', guard('Shell Wall'), 1], ['tide_thrust', late('Tide Thrust', 1.15), 2]]);
  foe('celestial_beast', 'Celestial Beast', 32, 'cyan', { hp: 5400, atk: 330, def: 26, spd: 12.6, brkMax: 46 }, [
    ['pounce', strikes('Pounce', [0.75, 0.8], [560, 380], { fast: true }), 3], ['starlight_breath', cast('Starlight Breath', 0.5), 2]]);
  boss('wingless_seraph', 'The Wingless Seraph', null, 'isles', 5, 'gold', { spd: 11.0, def: 36 }, [
    ['seraph_blade', strikes('Thin Blade', [0.6, 0.7, 0.7, 0.9], [700, 420, 420, 380], { fast: true }), 3], ['cracked_halo', cast('Cracked Halo', 0.6), 2.4], ['fall', must(slam('The Fall', 1.7)), 2.2],
    ['torn_wings', charge('Judgement', 'judgement')], ['judgement', blast('Judgement', 1.9)]], [
    ['grounded', late('Grounded', 1.2, { seal: 1, sealName: 'HUMBLED' }), 2.4]]);
  boss('ivory_dragon', 'The Ivory Dragon', 'The Last Dragon', 'isles', 6, 'gold', { hp: 1.1, spd: 10.0, def: 46 }, [
    ['dragon_bite', slam('Bite', 1.9), 3], ['rake', strikes('Rake', [0.8, 0.9, 1.0], [700, 460, 460]), 2.8], ['wing_gust', sweep('Wing Gust', 0.8, { slow: 14, slowName: 'BUFFETED' }), 2.2],
    ['tail_sweep', sweep('Tail', 0.95), 2.0],
    ['drawing_breath', charge('Ivory Breath', 'ivory_breath')], ['ivory_breath', blast('Ivory Breath', 2.0)]], [
    ['old_wrath', rain('Old Wrath', [0.5, 0.5, 0.5, 0.5], [700, 420, 700, 420]), 2.4]], { title: 'The Ivory Dragon — The Last Dragon' });

  // =====================================================================================
  // The Moon-Throne (its four regular kinds are in battle.js)
  // =====================================================================================
  boss('tithe_taker', 'The Tithe-Taker', null, 'throne', 3, 'gold', { spd: 9.8, def: 36 }, [
    ['scales', late('Scales', 1.0, { tithe: true }), 2.2], ['ledger_strike', strikes('Ledger Strike', [0.8, 0.9], [800, 560]), 3], ['weigh', cast('Weigh', 0.55), 2.2],
    ['reckoning', charge('Foreclosure', 'foreclosure')], ['foreclosure', blast('Foreclosure', 1.85)]], [
    ['interest', rain('Interest', [0.45, 0.45, 0.45, 0.45], [700, 420, 700, 420], { ink: 2, inkName: 'INDEBTED' }), 2.6]]);
  boss('moth_queen', 'The Moth Queen', null, 'throne', 5, 'violet', { spd: 11.4, def: 28 }, [
    ['wing_storm', cast('Wing Storm', 0.6), 2.6], ['dust_veil', rain('Dust Veil', [0.5, 0.5, 0.5], [800, 500, 900], { slow: 14, slowName: 'DUSTED' }), 2.6], ['proboscis', late('Proboscis', 1.3), 2.4],
    ['cocoon', charge('Emergence', 'emergence')], ['emergence', blast('Emergence', 1.85)]], [
    ['moonlure', late('Moonlure', 1.0, { seal: 2, sealName: 'ENTRANCED' }), 2.2]]);

  // =====================================================================================
  // Inside the Moon
  // =====================================================================================
  foe('pale_echo', 'Pale Echo', 36, 'white', { hp: 8200, atk: 390, def: 30, spd: 11.0, brkMax: 50 }, [
    ['pale_cut', strikes('Pale Cut', [0.7, 0.8], [700, 480]), 3], ['fade', late('Fade', 1.2, { seal: 1, sealName: 'FORGOTTEN' }), 2]]);
  boss('first_returner', 'The First Returner', null, 'moon', 3, 'white', { spd: 10.4 }, [
    ['first_cut', strikes('First Cut', [0.8, 0.9, 1.0], [800, 550, 450]), 3], ['old_promise', late('Old Promise', 1.4), 2.4], ['echo_blades', rain('Echo Blades', [0.5, 0.5, 0.5, 0.5], [750, 450, 750, 450]), 2.2],
    ['waiting', stance('Waiting'), 1.3],
    ['one_more_time', charge('The First Return', 'first_return')], ['first_return', blast('The First Return', 1.9)]], [
    ['unpaid', cast('Unpaid', 0.6, { tithe: true }), 2.2]]);
  boss('echo_king', 'Echo of the King', null, 'moon', 5, 'gold', { spd: 10.4, def: 40 }, [
    ['echo_severance', sweep('Royal Severance', 0.9), 3], ['echo_procession', strikes('King’s Procession', [0.55, 0.55, 0.5, 0.8], [900, 900, 380, 380]), 3], ['echo_heavens', slam('Falling Heavens', 2.0), 2.5],
    ['echo_skybreak_charge', charge('Skybreak', 'echo_skybreak')], ['echo_skybreak', blast('Skybreak', 2.0)]], [
    ['echo_rain', cast('Heaven’s Rain', 0.62), 2.5], ['echo_descent', strikes('Sudden Descent', [1.3], [560], { fast: true }), 2.6]]);

  for (const k in MOVES) MOVES[k].tell = tellOf(MOVES[k]);

  const api = { MOVES, FOES, BOSSES, tellOf };
  if (typeof module !== 'undefined' && module.exports) module.exports = api; else root.Bestiary = api;
})(typeof window !== 'undefined' ? window : globalThis);
