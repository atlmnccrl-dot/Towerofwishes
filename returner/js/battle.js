/* Combat rules for the boss encounters (Varric, the Ancient Guardian, the Archivist) and the
 * Archive's group fights. Pure logic: no DOM, runs in Node for tests.
 *
 * The presentation layer asks for a plan (what an action will do, hit by hit), plays
 * the choreography, and calls applyHit() at each moment of impact with the defence the
 * player managed (none / dodge / parry). So what you see is what was resolved.
 */
(function (root) {
  'use strict';

  // the roster beyond the first four and the ten regions' own creatures (pure data files)
  const need = (g, f) => root[g] || (typeof globalThis !== 'undefined' && globalThis[g]) || (typeof require !== 'undefined' ? require(f) : null);
  const Roster = need('Roster', './roster.js'), Bestiary = need('Bestiary', './bestiary.js');

  // ---- seeded RNG ---------------------------------------------------------
  function rng(seed) {
    let a = seed >>> 0;
    return function () {
      a |= 0; a = (a + 0x6D2B79F5) | 0;
      let t = Math.imul(a ^ (a >>> 15), 1 | a);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }

  // ---- the party (values from the reference screen) -----------------------
  const PARTY = {
    ronan: { name: 'Ronan', lv: 12, hp: 387, sp: 74, maxSp: 100, atk: 50, mag: 20, def: 22, spd: 12.0, pips: 1, pipName: 'Edge', role: 'Swordsman — Severance' },
    lys:   { name: 'Lys',   lv: 12, hp: 312, sp: 128, maxSp: 140, atk: 18, mag: 54, def: 16, spd: 10.6, pips: 2, pipName: 'Echo', role: 'Mage — Echo Burial' },
    baird: { name: 'Baird', lv: 12, hp: 498, sp: 56, maxSp: 100, atk: 42, mag: 12, def: 34, spd: 8.8, pips: 1, pipName: 'Debt', role: 'Guardian — Debt of Flesh' },
    // joins in Act II (approved 2026-12-04): fast, dodges and counters
    selene:{ name: 'Selene', lv: 12, hp: 344, sp: 84, maxSp: 120, atk: 47, mag: 26, def: 18, spd: 12.6, pips: 0, pipName: 'Moon', role: 'Moonblade — Eclipse' },
    // Act IV (approved outline): Varric remembers who he was and fights beside the party as a guest,
    // at the party's level; his attacks cut through wards (he is a returner too)
    varric:{ name: 'Varric', lv: 12, hp: 540, sp: 60, maxSp: 100, atk: 56, mag: 24, def: 26, spd: 10.0, pips: 1, pipName: 'Crown', role: 'The Returner — guest', guest: true },
  };

  // how a hero earns the diamonds a technique costs, besides the basic attack: a parry (Ronan), being
  // hit (Baird), a heavy blow on anyone (Lys). Selene's come from her cuts alone, as before
  Object.assign(PARTY.ronan, Roster.FIRST.ronan); Object.assign(PARTY.lys, Roster.FIRST.lys);
  Object.assign(PARTY.baird, Roster.FIRST.baird); Object.assign(PARTY.selene, Roster.FIRST.selene, { pipOn: null });
  Object.assign(PARTY, Roster.UNITS);

  // ---- actions --------------------------------------------------------------
  // kind: phys | mag | support. target: enemy | ally | party | self
  const ACTIONS = {
    // Ronan
    lunge:        { name: 'Lunge', owner: 'ronan', menu: 'attack', kind: 'phys', target: 'enemy', pow: 1.0, brk: 9, pip: 1,
                    desc: ['A quick, precise strike.', 'Deals {moderate} damage and', 'builds {Break}.'], dmgWord: 'moderate' },
    severing_arc: { name: 'Severing Arc', owner: 'ronan', menu: 'skills', kind: 'phys', target: 'enemy', pow: 1.45, brk: 22, sp: 18, hits: 2,
                    desc: ['Two crossing cuts that open', 'his guard. {Heavy} Break.'] },
    thread_cut:   { name: 'Thread Cut', owner: 'ronan', menu: 'skills', kind: 'phys', target: 'enemy', pow: 0.8, brk: 10, sp: 26, severs: true,
                    desc: ['Cuts what binds, not the body.', 'Severs {charges}, {stances}', 'and summoned {blades}.'] },
    hundred_seams:{ name: 'Severance: Hundred Seams', owner: 'ronan', menu: 'techniques', kind: 'phys', target: 'enemy', pow: 0.62, brk: 7, pipCost: 3, hits: 7, ult: true,
                    desc: ['Cuts every seam at once.', '{Seven} strikes. Executes a', '{Broken} foe for more.'] },
    // Lys
    sigil_bolt:   { name: 'Sigil Bolt', owner: 'lys', menu: 'attack', kind: 'mag', target: 'enemy', pow: 0.95, brk: 6, pip: 0, shatters: 1,
                    desc: ['A bolt from her sigil.', '{Magic}: no counter can catch', 'it. Shatters one {blade}.'] },
    ward:         { name: 'Ward', owner: 'lys', menu: 'skills', kind: 'support', target: 'party', sp: 24, barrier: 110,
                    desc: ['A dome over the party.', 'Each ally gains a {110} point', '{barrier}.'] },
    hex_stillness:{ name: 'Hex of Stillness', owner: 'lys', menu: 'skills', kind: 'mag', target: 'enemy', pow: 0.4, brk: 4, sp: 20, delay: 38, weaken: 2,
                    desc: ['Pins him in place.', '{Delays} his next turn and', 'weakens his blows.'] },
    mend:         { name: 'Mend', owner: 'lys', menu: 'skills', kind: 'support', target: 'ally', sp: 28, heal: 210,
                    desc: ['Restores {210} HP', 'to one ally.'] },
    echo_burial:  { name: 'Echo Burial', owner: 'lys', menu: 'techniques', kind: 'mag', target: 'enemy', pipCost: 3, echo: true, brk: 20, ult: true,
                    desc: ['Buries the strongest blow the', 'party took, then {returns} it', 'to him as an echo.'] },
    // Baird
    shield_bash:  { name: 'Shield Bash', owner: 'baird', menu: 'attack', kind: 'phys', target: 'enemy', pow: 0.95, brk: 18, pip: 0,
                    desc: ['Drives the shield into him.', '{Low} damage, {heavy} Break.'] },
    intercept:    { name: 'Intercept', owner: 'baird', menu: 'skills', kind: 'support', target: 'self', sp: 14, intercept: true,
                    desc: ['Steps in front of the others.', 'Takes their hits until his', 'next turn, at {70%}.'] },
    earthbreaker: { name: 'Earthbreaker', owner: 'baird', menu: 'skills', kind: 'phys', target: 'enemy', pow: 1.25, brk: 28, sp: 24, ranged: true, sweep: true,
                    desc: ['A shockwave through stone.', 'Breaks a {counter stance}.', '{Heavy} Break.'] },
    debt_of_flesh:{ name: 'Debt of Flesh', owner: 'baird', menu: 'techniques', kind: 'phys', target: 'enemy', pipCost: 3, pow: 2.6, brk: 45, hpCost: 0.25, bulwark: true, ult: true,
                    desc: ['Pays a quarter of his life to', 'raise a bone-iron {bulwark}.', 'Crushing blow, then {counters}.'] },
    // combinations (listed under Techniques of either partner)
    rising_verdict:{ name: 'Rising Verdict', owner: 'baird', partner: 'ronan', menu: 'techniques', kind: 'phys', target: 'enemy', pow: 0.78, brk: 12, sp: 20, partnerSp: 20, combo: true, hits: 3,
                    desc: ['Baird launches him skyward;', 'Ronan meets him in the air.', 'Uses {both} turns.'] },
    prism_lock:   { name: 'Prism Lock', owner: 'lys', partner: 'baird', menu: 'techniques', kind: 'mag', target: 'enemy', pow: 0.98, brk: 15, sp: 26, partnerSp: 14, combo: true, delay: 24, hits: 2,
                    desc: ['Lys seals him in light;', 'Baird shatters the seal.', '{Delays} him. Uses {both} turns.'] },
    // Selene (approved 2026-12-04)
    crescent_cut: { name: 'Crescent Cut', owner: 'selene', menu: 'attack', kind: 'phys', target: 'enemy', pow: 0.92, brk: 8, pip: 1,
                    desc: ['A quick moonlit cut.', 'Deals {moderate} damage and', 'builds her {Moon} gauge.'] },
    moonstep:     { name: 'Moonstep', owner: 'selene', menu: 'skills', kind: 'support', target: 'self', sp: 16, moonstep: true,
                    desc: ['She reads the next blow.', 'The next hit on her is', '{dodged}, and she {counters}.'] },
    silver_mark:  { name: 'Silver Mark', owner: 'selene', menu: 'skills', kind: 'phys', target: 'enemy', pow: 0.35, brk: 4, sp: 20, mark: 2, ranged: true,
                    desc: ['Marks the foe in silver.', 'The party builds {+50% Break}', 'for {2} of its turns.'] },
    eclipse:      { name: 'Eclipse', owner: 'selene', menu: 'techniques', kind: 'phys', target: 'enemy', pow: 0.5, brk: 6, pipCost: 3, hits: 5, ult: true,
                    desc: ['Five cuts out of the dark.', 'The more {Break} he has,', 'the harder each one lands.'] },
    // Varric as a guest (Act IV). His own moves from the courtyard, now on the party's side (proposals)
    v_severance:  { name: 'Royal Severance', owner: 'varric', menu: 'attack', kind: 'phys', target: 'enemy', pow: 1.05, brk: 12, pip: 1, pierces: true,
                    desc: ['He sweeps low with the blade.', 'Cuts through {wards} and', '{guards}. Builds his {Crown}.'] },
    v_procession: { name: "King's Procession", owner: 'varric', menu: 'skills', kind: 'phys', target: 'enemy', pow: 0.42, brk: 7, sp: 24, hits: 4, pierces: true,
                    desc: ['Four measured strikes.', '{Heavy} Break, through', 'wards.'] },
    v_cleave:     { name: 'Grave Cleave', owner: 'varric', menu: 'skills', kind: 'phys', target: 'enemy', pow: 0.85, brk: 15, sp: 18, hits: 2, pierces: true,
                    desc: ['Two heavy cuts.', 'Deals {heavy} damage.'] },
    v_king:       { name: 'The King Returns', owner: 'varric', menu: 'techniques', kind: 'phys', target: 'enemy', pow: 2.3, brk: 30, pipCost: 3, ult: true, pierces: true, sweep: true,
                    desc: ['Everything he ever cut', 'comes back at once. Hits', '{every} enemy in a group.'] },
    // two-hero combinations for the other pairs, from Act IV on (approved outline: "two-hero combos
    // for any pair"; the names and numbers are proposals)
    sigil_edge:   { name: 'Sigil Edge', owner: 'ronan', partner: 'lys', menu: 'techniques', kind: 'phys', target: 'enemy', pow: 0.95, brk: 14, sp: 18, partnerSp: 14, combo: true, hits: 2, pierces: true, fromAct: 4,
                    desc: ['Lys writes a sigil on his blade;', 'Ronan cuts through {wards}.', 'Uses {both} turns.'] },
    crossing_moons:{ name: 'Crossing Moons', owner: 'selene', partner: 'ronan', menu: 'techniques', kind: 'phys', target: 'enemy', pow: 0.6, brk: 10, sp: 18, partnerSp: 18, combo: true, hits: 4, fromAct: 4,
                    desc: ['Two blades cross four times.', '{Heavy} Break.', 'Uses {both} turns.'] },
    silver_echo:  { name: 'Silver Echo', owner: 'lys', partner: 'selene', menu: 'techniques', kind: 'mag', target: 'enemy', pow: 0.82, brk: 10, sp: 22, partnerSp: 14, combo: true, hits: 2, mark: 2, fromAct: 4,
                    desc: ['Selene marks him in silver;', 'Lys echoes the mark twice.', '{Marks} him. Uses {both} turns.'] },
    moonward:     { name: 'Moonward', owner: 'baird', partner: 'selene', menu: 'techniques', kind: 'phys', target: 'enemy', pow: 1.0, brk: 16, sp: 16, partnerSp: 16, combo: true, barrier: 90, fromAct: 4,
                    desc: ['Baird holds the line; Selene', 'strikes from behind it. The', 'party gains a {90} {barrier}.'] },
    moon_and_crown:{ name: 'Moon and Crown', owner: 'varric', partner: 'selene', menu: 'techniques', kind: 'phys', target: 'enemy', pow: 0.9, brk: 16, sp: 20, partnerSp: 16, combo: true, hits: 3, pierces: true, fromAct: 4,
                    desc: ['Father and daughter, one', 'blade each. Cuts through', '{wards}. Uses {both} turns.'] },
    // Act V, phase three: the party fights in the Skybreaker form (approved outline); every hero has it
    skybreaker:   { name: 'Skybreaker', owner: 'any', menu: 'techniques', kind: 'phys', target: 'enemy', pow: 1.55, brk: 36, sp: 28, pierces: true, skyform: true,
                    desc: ['The form lends its blade.', 'A {great} blow that cuts', 'through everything.'] },
    defend:       { name: 'Defend', menu: 'defend', kind: 'support', target: 'self', guard: true,
                    desc: ['Brace until your next turn.', 'Halves damage, wider {parry}', 'window, +12 SP.'] },
  };

  Object.assign(ACTIONS, Roster.ACTIONS);
  for (const k in ACTIONS) ACTIONS[k].id = k;
  // each hero's own actions, in menu order (attack, skills, technique)
  const OWN = {};
  for (const [k, a] of Object.entries(ACTIONS)) if (a.owner && a.owner !== 'any' && !a.combo) (OWN[a.owner] = OWN[a.owner] || []).push(k);
  // ---- Mastery, Awakening, Bonds (structure approved 2026-12-13; every number here is a proposal) ----
  // A fight reads its actions through actOf: the table's own, or this fight's copy (a mastered
  // skill, an awakened technique, a bonded pair's combination).
  const GROWTH = { rank: [6, 18, 40], pow: 1.10, cost: 0.80, brk: 1.30, aid: 1.15, awakeTech: 1.20,
    bond: { at: 6, pow: 0.62, hits: 2, brk: 14, sp: 18, partnerSp: 14 } };
  const actOf = (s, key) => (s && s.acts && s.acts[key]) || ACTIONS[key];
  const actEntries = s => Object.keys(ACTIONS).concat((s && s.bondKeys) || []).map(k => [k, actOf(s, k)]);
  const scaleAct = (a, k) => { for (const f of ['pow', 'heal', 'barrier']) if (typeof a[f] === 'number') a[f] = +(a[f] * k).toFixed(3); };
  function buildActs(s, opts) {
    s.acts = {}; s.bondKeys = []; s.used = {};
    const own = k => s.acts[k] || (s.acts[k] = Object.assign({}, ACTIONS[k]));
    for (const id of s.party) {
      const m = (opts.mastery && opts.mastery[id]) || {};
      for (const k in m) {
        const r = m[k], A = ACTIONS[k]; if (!A || !r || A.owner !== id || A.combo) continue;
        const a = own(k); a.rank = r;
        scaleAct(a, GROWTH.pow);                                             // I: more power
        if (r >= 2 && a.sp) a.sp = Math.max(1, Math.round(a.sp * GROWTH.cost)); // II: a lower cost
        if (r >= 3) { if (a.brk) a.brk = Math.round(a.brk * GROWTH.brk); else scaleAct(a, GROWTH.aid); }   // III: breaks harder (or mends more)
      }
      if (opts.awake && opts.awake[id] >= 3 && OWN[id]) { const a = own(OWN[id][OWN[id].length - 1]); scaleAct(a, GROWTH.awakeTech); a.awakened = true; }
    }
    for (const [x, y] of opts.bonds || []) for (const [o, q] of [[x, y], [y, x]]) {
      if (!s.party.includes(o) || !s.party.includes(q) || !OWN[o]) continue;
      const base = ACTIONS[OWN[o][0]], g = GROWTH.bond, k = 'bond_' + o + '_' + q;
      s.acts[k] = { id: k, name: 'Bond: ' + PARTY[q].name, owner: o, partner: q, menu: 'techniques', kind: base.kind, ranged: base.ranged, target: 'enemy', pow: g.pow, hits: g.hits, brk: g.brk,
        sp: g.sp, partnerSp: g.partnerSp, combo: true, bond: true, fromAct: 1, desc: ['Strike together with ' + PARTY[q].name + ': two blows.', 'Both spend SP; ' + PARTY[q].name + '’s next turn comes later.'] };
      s.bondKeys.push(k);
    }
  }

  const ITEMS = {
    tonic:   { name: 'Crimson Tonic', count: 3, heal: 180, desc: ['Restores {180} HP.'] },
    ether:   { name: 'Moon Ether', count: 2, sp: 45, desc: ['Restores {45} SP.'] },
    phoenix: { name: 'Ember of Return', count: 1, revive: 0.4, desc: ['Revives a fallen ally', 'with {40%} HP.'] },
  };

  // ---- Varric's moves -------------------------------------------------------
  // hits: [{t: ms after start (impact), pow, parry, dodge, aoe}]  (timings drive the sequences)
  const MOVES = {
    royal_severance: { name: 'Royal Severance', phase: 1, aoe: true, hits: [{ pow: 1.0, parry: true, dodge: true }],
                       tell: 'He sweeps Skybreaker low; the light runs along the stone.' },
    falling_heavens: { name: 'Falling Heavens', phase: 1, hits: [{ pow: 2.0, parry: false, dodge: true }],
                       tell: 'He rises out of sight. Watch his shadow.' },
    kings_procession:{ name: "King's Procession", phase: 1, hits: [{ pow: 0.55, parry: true, dodge: true }, { pow: 0.55, parry: true, dodge: true },
                       { pow: 0.5, parry: true, dodge: true }, { pow: 0.8, parry: true, dodge: true }], rhythm: [900, 900, 380, 380],
                       tell: 'Four measured strikes. The last two come quick.' },
    silent_reversal: { name: 'Silent Reversal', phase: 1, stance: 'reversal', hits: [],
                       tell: 'He lowers the blade and waits. A careless strike will be returned.' },
    skybreak_charge: { name: 'Skybreak', phase: 1, charge: true, hits: [],
                       tell: 'Skybreaker drinks the moonlight. Break him or sever it.' },
    skybreak:        { name: 'Skybreak', phase: 1, aoe: true, unblockable: true, hits: [{ pow: 2.1, parry: false, dodge: true, narrow: true }],
                       tell: 'The courtyard breaks.' },
    grave_cleave:    { name: 'Grave Cleave', phase: 1, hits: [{ pow: 0.9, parry: true, dodge: true }, { pow: 1.1, parry: true, dodge: true }],
                       tell: 'Two heavy cuts with a borrowed blade.' },
    // phase two
    spectral_procession: { name: 'Spectral Procession', phase: 2, hits: [{ pow: 0.75, parry: true, dodge: true, blade: true }, { pow: 0.75, parry: true, dodge: true, blade: true }, { pow: 0.75, parry: true, dodge: true, blade: true }],
                       rhythm: [1100, 700, 1300], spread: true, tell: 'His floating blades strike out of rhythm.' },
    gravity_rend:    { name: 'Gravity Rend', phase: 2, hits: [{ pow: 1.7, parry: false, dodge: true, late: true }],
                       tell: 'The air bends toward him. Dodge late.' },
    heavens_rain:    { name: "Heaven's Rain", phase: 2, aoe: true, hits: [{ pow: 0.6, parry: true, dodge: true }, { pow: 0.6, parry: true, dodge: true }],
                       tell: 'Blades fall on everyone, twice.' },
    sudden_descent:  { name: 'Sudden Descent', phase: 2, hits: [{ pow: 1.35, parry: true, dodge: true, fast: true }],
                       tell: 'He is above you before the light catches up.' },
    king_returns_tell: { name: 'The King Returns', phase: 2, charge: true, hits: [],
                       tell: 'The moon answers him. Brace, ward, or break him.' },
    king_returns:    { name: 'The King Returns', phase: 2, aoe: true, unblockable: true, ult: true, hits: [{ pow: 2.4, parry: false, dodge: true, narrow: true }],
                       tell: 'Everything he ever cut comes back at once.' },
  };

  // ---- the Ancient Guardian's moves (approved 2026-12-04) --------------------------------
  Object.assign(MOVES, {
    claw_sweep:  { name: 'Claw Sweep', boss: 'guardian', aoe: true, hits: [{ pow: 0.85, parry: true, dodge: true }],
                   tell: 'One claw rakes across the stone toward all of you.' },
    ruin_slam:   { name: 'Ruin Slam', boss: 'guardian', hits: [{ pow: 1.85, parry: false, dodge: true }],
                   tell: 'Both fists rise. Get out from under them.' },
    core_charge: { name: 'Core Charge', boss: 'guardian', charge: true, releases: 'core_beam', hits: [],
                   tell: 'The red eye fills with light. Break him or sever the charge.' },
    core_beam:   { name: 'Core Beam', boss: 'guardian', aoe: true, unblockable: true, hits: [{ pow: 1.9, parry: false, dodge: true, narrow: true }],
                   tell: 'The beam crosses the floor.' },
    undertow:    { name: 'Undertow', boss: 'guardian', aoe: true, undertow: 20, hits: [{ pow: 0.4, parry: true, dodge: true }],
                   tell: 'Cables drag the water. Whoever it catches acts later.' },
    halo_fall:   { name: 'Halo Fall', boss: 'guardian', phase: 2, spread: true, hits: [{ pow: 0.8, parry: true, dodge: true }, { pow: 0.8, parry: true, dodge: true }, { pow: 0.8, parry: true, dodge: true }],
                   rhythm: [1000, 600, 1200], tell: 'Stone rings fall out of rhythm.' },
  });
  // ---- the Archivist (Act III, approved 2026-12-04): quill, chains, pages; in phase two the book in
  // its chest opens and unwrites a hero (that hero's skills and techniques are sealed) -------------
  Object.assign(MOVES, {
    quill_strike: { name: 'Quill Strike', boss: 'archivist', hits: [{ pow: 0.8, parry: true, dodge: true }, { pow: 0.95, parry: true, dodge: true }], rhythm: [700, 520],
                    tell: 'The quill comes down twice. Parry the nib.' },
    chain_lash:   { name: 'Chain Lash', boss: 'archivist', aoe: true, hits: [{ pow: 0.75, parry: true, dodge: true }],
                    tell: 'Chains whip across the floor at all of you.' },
    page_storm:   { name: 'Page Storm', boss: 'archivist', spread: true, hits: [{ pow: 0.55, parry: true, dodge: true }, { pow: 0.55, parry: true, dodge: true }, { pow: 0.55, parry: true, dodge: true }],
                    rhythm: [800, 500, 900], tell: 'Torn pages fly like blades, out of rhythm.' },
    ink_well:     { name: 'Ink Tide', boss: 'archivist', charge: true, releases: 'ink_tide', hits: [],
                    tell: 'It dips the quill into the dark. Break it or sever the charge.' },
    ink_tide:     { name: 'Ink Tide', boss: 'archivist', aoe: true, unblockable: true, hits: [{ pow: 1.8, parry: false, dodge: true, narrow: true }],
                    tell: 'A wave of ink crosses the Archive.' },
    unwrite:      { name: 'Unwrite', boss: 'archivist', phase: 2, seal: 2, hits: [{ pow: 0.65, parry: false, dodge: true, late: true }],
                    tell: 'The book in its chest opens. Dodge late, or lose your skills.' },
  });
  MOVES.skybreak_charge.releases = 'skybreak'; MOVES.king_returns_tell.releases = 'king_returns';

  // ---- the Archive's own (Act III regulars). The four kinds are approved (2026-12-04); their moves,
  // numbers and the statuses Inked / Bound / Guarded are proposals awaiting the author ---------------
  Object.assign(MOVES, {
    rake:        { name: 'Rake', foe: 'page_wraith', hits: [{ pow: 0.55, parry: true, dodge: true, fast: true }, { pow: 0.6, parry: true, dodge: true, fast: true }], rhythm: [620, 400],
                   tell: 'Two quick swipes of torn paper.' },
    paper_cut:   { name: 'Paper Cut', foe: 'page_wraith', hits: [{ pow: 1.15, parry: false, dodge: true, late: true }],
                   tell: 'A page turns edge-on. Dodge it late.' },
    bite:        { name: 'Bite', foe: 'ink_hound', ink: 3, hits: [{ pow: 0.8, parry: true, dodge: true }],
                   tell: 'It goes for the throat. Its ink stays in the wound.' },
    pounce:      { name: 'Pounce', foe: 'ink_hound', hits: [{ pow: 1.15, parry: true, dodge: true, fast: true }],
                   tell: 'It leaps with no warning.' },
    read_aloud:  { name: 'Read Aloud', foe: 'chained_reader', aoe: true, hits: [{ pow: 0.6, parry: false, dodge: true }],
                   tell: 'It reads from the book; the words cut all of you.' },
    bind:        { name: 'Bind', foe: 'chained_reader', bind: 26, hits: [{ pow: 0.8, parry: true, dodge: true }],
                   tell: 'Its chain whips out. Whoever it catches acts later.' },
    shield_slam: { name: 'Shield Slam', foe: 'bookbound_sentinel', hits: [{ pow: 1.3, parry: true, dodge: true }],
                   tell: 'The great book comes down like a door.' },
    stand_guard: { name: 'Guard', foe: 'bookbound_sentinel', guards: true, hits: [],
                   tell: 'It stands over an ally: that ally takes half damage until it moves again.' },
  });
  // ---- the Collector (Act IV, approved outline: masked, many-armed, lanterns of stolen memories, a
  // crimson Moon halo, the throne rising in phase two). Move names and numbers are proposals -------
  Object.assign(MOVES, {
    lantern_lash:   { name: 'Lantern Lash', boss: 'collector', hits: [{ pow: 0.75, parry: true, dodge: true }, { pow: 0.9, parry: true, dodge: true }], rhythm: [650, 480],
                      tell: 'Two lanterns swing on their chains. Parry them.' },
    many_hands:     { name: 'Many Hands', boss: 'collector', spread: true, hits: [{ pow: 0.5, parry: true, dodge: true }, { pow: 0.5, parry: true, dodge: true }, { pow: 0.5, parry: true, dodge: true }, { pow: 0.55, parry: true, dodge: true }],
                      rhythm: [700, 420, 900, 380], tell: 'Every hand reaches at once, out of rhythm.' },
    price_of_return:{ name: 'Price of Return', boss: 'collector', aoe: true, tithe: true, hits: [{ pow: 0.55, parry: false, dodge: true }],
                      tell: 'The lanterns brighten. Each of you pays something.' },
    collection:     { name: 'The Collection', boss: 'collector', charge: true, releases: 'collected', hits: [],
                      tell: 'He opens every lantern. Break him or sever it.' },
    collected:      { name: 'The Collection', boss: 'collector', aoe: true, unblockable: true, hits: [{ pow: 1.9, parry: false, dodge: true, narrow: true }],
                      tell: 'Everything he took is thrown back at you.' },
    moon_tithe:     { name: 'Moon Tithe', boss: 'collector', phase: 2, tithe: true, hits: [{ pow: 1.2, parry: false, dodge: true, late: true }],
                      tell: 'The mask turns to you. Dodge late, or forget.' },
    halo_of_debts:  { name: 'Halo of Debts', boss: 'collector', phase: 2, aoe: true, hits: [{ pow: 0.5, parry: true, dodge: true }, { pow: 0.5, parry: true, dodge: true }],
                      tell: 'The halo turns; its light cuts all of you, twice.' },
  });
  // ---- the Unreturned (Act V, approved outline: everything the returners lost, given a body, wearing
  // Varric's crown and Ronan's face, three phases). Move names and numbers are proposals ---------------
  Object.assign(MOVES, {
    crown_sweep:     { name: 'Crown Sweep', boss: 'unreturned', aoe: true, hits: [{ pow: 0.64, parry: true, dodge: true }],
                       tell: 'Varric’s sweep, in a pale blade. It crosses all of you.' },
    borrowed_seams:  { name: 'Borrowed Seams', boss: 'unreturned', spread: true, hits: [{ pow: 0.3, parry: true, dodge: true, fast: true }, { pow: 0.3, parry: true, dodge: true, fast: true },
                       { pow: 0.3, parry: true, dodge: true, fast: true }, { pow: 0.3, parry: true, dodge: true }, { pow: 0.4, parry: true, dodge: true }], rhythm: [560, 380, 380, 640, 320],
                       tell: 'Ronan’s own technique, turned on you. Five cuts.' },
    forgotten_name:  { name: 'Forgotten Name', boss: 'unreturned', seal: 2, hits: [{ pow: 0.9, parry: false, dodge: true, late: true }],
                       tell: 'It says a hero’s name, and the world forgets it. Dodge late.' },
    last_return:     { name: 'The Last Return', boss: 'unreturned', charge: true, releases: 'returned_all', hits: [],
                       tell: 'Every return there ever was gathers in it. Break it, or sever it.' },
    returned_all:    { name: 'The Last Return', boss: 'unreturned', aoe: true, unblockable: true, hits: [{ pow: 1.3, parry: false, dodge: true, narrow: true }],
                       tell: 'Everything comes back at once.' },
    // phase two: the drowned crown; it remembers what you fought
    echo_tide:       { name: 'Echo: Ink Tide', boss: 'unreturned', phase: 2, aoe: true, ink: 2, hits: [{ pow: 0.46, parry: false, dodge: true }],
                       tell: 'The Archive’s ink, remembered. It stays in the wound.' },
    echo_beam:       { name: 'Echo: Core Beam', boss: 'unreturned', phase: 2, hits: [{ pow: 1.3, parry: false, dodge: true, late: true }],
                       tell: 'The Guardian’s eye, remembered. Dodge late.' },
    echo_price:      { name: 'Echo: Price of Return', boss: 'unreturned', phase: 2, aoe: true, tithe: true, hits: [{ pow: 0.4, parry: false, dodge: true }],
                       tell: 'The Collector’s lanterns, remembered. Each of you pays.' },
    // phase three: cracked with Skybreaker's light
    skyfall:         { name: 'Skyfall', boss: 'unreturned', phase: 3, aoe: true, hits: [{ pow: 0.6, parry: true, dodge: true }, { pow: 0.6, parry: true, dodge: true }],
                       tell: 'The sky inside the Moon comes down, twice.' },
    unmaking:        { name: 'Unmaking', boss: 'unreturned', phase: 3, hits: [{ pow: 1.55, parry: false, dodge: true, late: true }],
                       tell: 'It reaches for one of you, to undo them. Dodge late.' },
  });
  // ---- the Moon-Throne's own (Act IV regulars: the kinds are approved; moves and numbers are proposals)
  Object.assign(MOVES, {
    lantern_swing: { name: 'Lantern Swing', foe: 'lantern_bearer', hits: [{ pow: 1.0, parry: true, dodge: true }],
                     tell: 'The crook swings the lantern at you.' },
    gather:        { name: 'Gather', foe: 'lantern_bearer', tithe: true, hits: [{ pow: 0.6, parry: false, dodge: true, late: true }],
                     tell: 'It holds the lantern up to you. What it takes, you forget.' },
    wing_gust:     { name: 'Wing Gust', foe: 'moon_moth', aoe: true, hits: [{ pow: 0.5, parry: false, dodge: true }],
                     tell: 'Its wings beat once over all of you.' },
    moon_dust:     { name: 'Moon Dust', foe: 'moon_moth', dust: 22, hits: [{ pow: 0.7, parry: true, dodge: true }],
                     tell: 'Pale dust in the eyes: whoever it catches acts later.' },
    hollow_cut:    { name: 'Hollow Cut', foe: 'hollow_knight', hits: [{ pow: 0.6, parry: true, dodge: true }, { pow: 0.7, parry: true, dodge: true }], rhythm: [700, 520],
                     tell: 'Two cuts with a broken sword.' },
    grave_thrust:  { name: 'Grave Thrust', foe: 'hollow_knight', hits: [{ pow: 1.4, parry: false, dodge: true, late: true }],
                     tell: 'It lunges the way Ronan does. Dodge late.' },
    mourning_gaze: { name: 'Mourning Gaze', foe: 'collector_mask', aoe: true, hits: [{ pow: 0.45, parry: false, dodge: true, late: true }],
                     tell: 'The mask weeps, and looks at all of you.' },
    weep:          { name: 'Weep', foe: 'collector_mask', heals: 0.22, hits: [],
                     tell: 'Its tears mend one of its own.' },
  });
  const FOES = {
    page_wraith:        { name: 'Page Wraith', lv: 30, hp: 2900, atk: 190, def: 22, spd: 10.8, brkMax: 40, moves: [['rake', 3], ['paper_cut', 2]] },
    ink_hound:          { name: 'Ink Hound', lv: 29, hp: 2400, atk: 178, def: 16, spd: 12.6, brkMax: 34, moves: [['bite', 3], ['pounce', 2]] },
    chained_reader:     { name: 'Chained Reader', lv: 31, hp: 3000, atk: 265, def: 20, spd: 9.2, brkMax: 44, moves: [['read_aloud', 3], ['bind', 2]] },
    bookbound_sentinel: { name: 'Bookbound Sentinel', lv: 33, hp: 4600, atk: 285, def: 42, spd: 7.6, brkMax: 70, moves: [['shield_slam', 3], ['stand_guard', 2]] },
    lantern_bearer:     { name: 'Lantern Bearer', lv: 37, hp: 6400, atk: 330, def: 26, spd: 10.0, brkMax: 48, moves: [['lantern_swing', 3], ['gather', 2]] },
    moon_moth:          { name: 'Moon Moth', lv: 36, hp: 4700, atk: 305, def: 14, spd: 13.4, brkMax: 30, moves: [['wing_gust', 3], ['moon_dust', 2]] },
    // returners who came back too many times: the first fall does not hold
    hollow_knight:      { name: 'Hollow Knight', lv: 39, hp: 3900, atk: 260, def: 36, spd: 9.4, brkMax: 60, returns: 0.4, moves: [['hollow_cut', 3], ['grave_thrust', 2]] },
    collector_mask:     { name: 'Collector’s Mask', lv: 38, hp: 2800, atk: 220, def: 20, spd: 11.2, brkMax: 40, moves: [['mourning_gaze', 3], ['weep', 2]] },
  };

  // the level each kind was tuned at (missions grow or shrink it from there)
  for (const k of ['page_wraith', 'ink_hound', 'chained_reader', 'bookbound_sentinel']) FOES[k].native = 17;
  for (const k of ['lantern_bearer', 'moon_moth', 'hollow_knight', 'collector_mask']) FOES[k].native = 22;
  Object.assign(MOVES, Bestiary.MOVES); Object.assign(FOES, Bestiary.FOES);
  for (const k in FOES) if (FOES[k].lv == null) FOES[k].lv = FOES[k].native + 14;

  const VARRIC = { name: 'Varric', title: 'The Returner', title2: 'The Unreturned King', lv: 30, hp: 6400, atk: 64, mag: 60, def: 28, spd: 9.6, brkMax: 100 };
  const GUARDIAN = { name: 'Ancient Guardian Ω', title: 'Ancient Guardian Ω', title2: 'Ancient Guardian Ω', lv: 32, hp: 13000, atk: 96, mag: 50, def: 36, spd: 8.4, brkMax: 140 };
  const ARCHIVIST = { name: 'The Archivist', title: 'The Archivist', title2: 'The Archivist', lv: 36, hp: 18500, atk: 144, mag: 70, def: 40, spd: 9.4, brkMax: 150 };
  const COLLECTOR = { name: 'The Collector', title: 'The Collector', title2: 'The Collector', lv: 42, hp: 31000, atk: 330, mag: 80, def: 44, spd: 10.2, brkMax: 160 };
  const UNRETURNED = { name: 'The Unreturned', title: 'The Unreturned', title2: 'The Drowned Crown', title3: 'The Unreturned', lv: 48, hp: 32000, atk: 195, mag: 90, def: 48, spd: 10.4, brkMax: 180, phases: 3 };
  const BOSSES = { varric: VARRIC, guardian: GUARDIAN, archivist: ARCHIVIST, collector: COLLECTOR, unreturned: UNRETURNED };
  VARRIC.native = 12; GUARDIAN.native = 15; ARCHIVIST.native = 19; COLLECTOR.native = 23; UNRETURNED.native = 25;
  Object.assign(BOSSES, Bestiary.BOSSES);
  for (const k in BOSSES) if (BOSSES[k].lv == null) BOSSES[k].lv = BOSSES[k].native + 17;
  /* An enemy met above or below the level it was tuned at: health and blows grow with the party's
   * own growth per level (levels, gear and the tree together; fitted by test/tune.js). */
  const GROW = { hp: 0.075, atk: 0.058 };
  const curve = (k, lv) => 1 + k * (lv - 12);
  // ease: a region's own weight on its stages (one number per region, fitted by the same simulation)
  function grown(D, lv, ease) {
    if (lv == null) return { hp: 1, atk: 1, lv: D.lv };
    const e = ease || 1;
    return { hp: e * curve(GROW.hp, lv) / curve(GROW.hp, D.native), atk: e * curve(GROW.atk, lv) / curve(GROW.atk, D.native), lv: D.lv + lv - D.native };
  }
  // where each phase ends (fraction of max HP); a boss falls only in its last phase
  const PHASE_CUTS = { 2: [0.5], 3: [0.66, 0.33] };
  const bossOf = s => s.actors[s.boss];
  // the enemy an action is aimed at, or the one acting (boss fights: always the boss)
  const foeOf = (s, id) => s.actors[id] || s.actors[s.boss] || alive(s, 'enemy')[0];

  // ---- state ----------------------------------------------------------------
  /* Stamina for dodging and parrying (proposal numbers): a quicker hero has more of it; each dodge
   * and parry spends some, a little comes back at the hero's turn, Defend fills it. Without enough,
   * the hero is WINDED and the blow lands. */
  const STA = { dodge: 28, parry: 18, regen: 0.4 };
  const staOf = spd => Math.round(60 + 4 * (spd || 10));
  function create(opts) {
    opts = opts || {};
    const owner = opts.skybreakerOwner || 'varric';   // 'varric' (you passed) | 'player' (you bought it)
    // a boss fight (opts.boss), or a group of the Archive's own (opts.foes: a list of kinds)
    const foes = opts.foes || null;
    const boss = foes ? null : (opts.boss || 'varric'), party = opts.partyIds || ['ronan', 'lys', 'baird'];
    const count = {};
    const enemies = foes ? foes.map(k => { count[k] = (count[k] || 0) + 1; return k + '_' + count[k]; }) : [boss];
    const s = {
      boss, party, enemies, group: !!foes, act: opts.act || 1,
      seed: opts.seed || 1, rand: rng(opts.seed || 1), time: 0, turn: 0,
      phase: 1, over: null, log: [],
      skybreakerOwner: owner,
      items: JSON.parse(JSON.stringify(Object.fromEntries(Object.entries(ITEMS).map(([k, v]) => [k, v.count])))),
      actors: {}, order: party.concat(enemies),
      lastPlayerPhys: false, echoBest: { dmg: 0, move: null }, flags: { ultUsed: false, phase2Started: false },
      // menus not yet learned on this journey (opts.locked: { skills: true, techniques: true })
      locked: Object.assign({}, opts.locked),
    };
    for (const id of party) {
      // opts.party (from progression: levels and skill tree) overrides the reference values
      const p = Object.assign({}, PARTY[id], opts.party && opts.party[id]);
      s.actors[id] = { id, side: 'party', name: p.name, lv: p.lv, hp: p.hp, maxHp: p.hp, sp: Math.min(p.sp, p.maxSp), maxSp: p.maxSp,
        atk: p.atk, mag: p.mag, def: p.def, spd: p.spd, pips: p.pips, maxPips: 3, ct: 0, guard: false, barrier: 0,
        intercept: false, bulwark: false, moonstep: false, sealed: 0, inked: 0, ko: false, brkMul: p.brkMul || 1, guest: !!PARTY[id].guest,
        pipOn: PARTY[id].pipOn || null, buff: null, sta: staOf(p.spd), maxSta: staOf(p.spd),
        // how far this hero has grown past the reference values: heals and barriers grow with it
        aid: Math.max(1, Math.max(p.mag / PARTY[id].mag, p.atk / PARTY[id].atk)) };
      // a mission's later stages: the party arrives as the last stage left it (opts.carry)
      const c = opts.carry && opts.carry[id];
      if (c) { const a = s.actors[id]; a.hp = Math.max(0, Math.min(a.maxHp, c.hp)); a.sp = Math.min(a.maxSp, c.sp); a.pips = Math.min(3, c.pips || 0); if (a.hp <= 0) { a.ko = true; a.pips = 0; } }
    }
    buildActs(s, opts);
    if (opts.items) for (const k in s.items) if (opts.items[k] != null) s.items[k] = opts.items[k];
    const LET = 'ABCD';
    enemies.forEach((id, i) => {
      const kind = foes ? foes[i] : boss, D = foes ? FOES[kind] : BOSSES[boss];
      const many = foes && foes.filter(k => k === kind).length > 1;
      // opts.foeScale (the Moonwell Depths): a group grown or shrunk to its floor. opts.level (a
      // mission): every enemy grown from the level it was tuned at to the mission's
      const fs = (foes && opts.foeScale) || (opts.level != null && D.native != null ? grown(D, opts.level, foes ? opts.ease : opts.bossEase) : null), hp0 = fs ? Math.round(D.hp * fs.hp) : D.hp;
      s.actors[id] = { id, kind, side: 'enemy', name: D.name + (many ? ' ' + LET[+id.split('_').pop() - 1] : ''), lv: fs ? fs.lv : D.lv, hp: hp0, maxHp: hp0, atk: fs ? Math.round(D.atk * fs.atk) : D.atk,
        mag: D.mag || 0, def: D.def, spd: D.spd, brk: 0, brkMax: D.brkMax, ct: 0, broken: 0, stance: null,
        charge: null, weaken: 0, mark: 0, blades: 0, halo: false, book: false, guardedBy: null, ko: false, lastMoves: [],
        ward: kind === 'collector', returned: false, burn: null, grow: fs ? fs.atk : 1 };
    });
    if (owner === 'player' && s.actors.ronan) s.actors.ronan.atk += 8;  // Skybreaker in Ronan's hands
    // opening order: the party in its order, then the enemies (as in the reference timelines)
    party.forEach((id, i) => { s.actors[id].ct = i * 2; });
    enemies.forEach((id, i) => { s.actors[id].ct = party.length * 2 + i * 1.5; });
    return s;
  }

  const alive = (s, side) => Object.values(s.actors).filter(a => a.side === side && !a.ko);

  /* Between a mission's stages: what each hero carries into the next one. The living catch their
   * breath (a little health and SP back); the fallen get up, barely. Guests and the gone do not carry. */
  const REST = { hp: 0.15, sp: 0.10, risen: 0.25 };
  function carryOut(s) {
    const out = {};
    for (const id of s.party) {
      const a = s.actors[id]; if (!a || a.gone) continue;
      out[id] = a.ko ? { hp: Math.round(a.maxHp * REST.risen), sp: a.sp, pips: 0 }
        : { hp: Math.min(a.maxHp, a.hp + Math.round(a.maxHp * REST.hp)), sp: Math.min(a.maxSp, a.sp + Math.round(a.maxSp * REST.sp)), pips: a.pips };
    }
    return out;
  }

  // who acts next (lowest ct; ties by order)
  function nextActor(s) {
    let best = null;
    for (const id of s.order) {
      const a = s.actors[id]; if (a.ko) continue;
      if (!best || a.ct < best.ct - 1e-9) best = a;
    }
    return best;
  }

  function turnCost(a) { return 100 / a.spd; }

  // preview of the next n turns (for the timeline), without changing state
  function preview(s, n) {
    const ct = {}; for (const id of s.order) ct[id] = s.actors[id].ct;
    const out = [];
    for (let i = 0; i < n; i++) {
      let best = null;
      for (const id of s.order) {
        const a = s.actors[id]; if (a.ko) continue;
        if (best === null || ct[id] < ct[best] - 1e-9) best = id;
      }
      if (best === null) break;
      out.push(best);
      ct[best] += turnCost(s.actors[best]);
    }
    return out;
  }

  function endTurn(s, a, costMul) {
    a.ct += turnCost(a) * (costMul || 1);
    s.turn++;
    // normalise ct so numbers stay small
    const m = Math.min(...Object.values(s.actors).filter(x => !x.ko).map(x => x.ct));
    for (const x of Object.values(s.actors)) x.ct -= m;
  }

  // returns what happened at the turn's start (ink damage), for the presentation
  function beginTurn(s, a) {
    const info = {};
    if (a.side === 'party') {
      a.guard = false; a.intercept = false; a.moonstep = false; a.sealedNow = a.sealed > 0; a.sealed = Math.max(0, a.sealed - 1);
      if (s.skyform) a.sp = Math.min(a.maxSp, a.sp + 10);
      a.sta = Math.min(a.maxSta, a.sta + Math.round(a.maxSta * STA.regen));
      if (a.inked > 0) {          // Inked: the hound's ink eats a little of the wound each turn
        const d = Math.max(1, Math.round(a.maxHp * 0.06));
        a.hp = Math.max(0, a.hp - d); a.inked--; info.ink = d; info.inkName = a.inkName || null;
        if (a.hp === 0) { a.ko = true; info.ko = true; a.pips = 0; a.barrier = 0; a.sealed = 0; a.inked = 0; checkLoss(s); }
      }
    }
    if (a.side === 'enemy') {
      if (a.broken > 0) { a.broken = 0; a.brk = 0; }
      releaseGuard(s, a.id);      // a Sentinel's guard lasts until it moves again
      if (a.burn) {               // Burning, Bleeding, Poisoned: it eats at the foe when its turn comes
        const b = a.burn; b.turns--; if (b.turns <= 0) a.burn = null;
        let d = b.dmg;
        if (a.id === s.boss) {    // it cannot end a boss's phase or its life: the blow that does is the party's
          const np = BOSSES[s.boss].phases || 2, cut = s.phase < np ? Math.round(a.maxHp * PHASE_CUTS[np][s.phase - 1]) : 0;
          d = Math.max(0, Math.min(d, a.hp - cut - 1));
          a.hp -= d; info.burn = { dmg: d, name: b.name };
        } else {
          const r = applyPlayerHit(s, { hits: [{ dmg: d, brk: 0, target: a.id }], act: { pierces: true }, target: a.id, actor: null }, 0);
          info.burn = { dmg: d, name: b.name, ko: r.ko, returned: r.returned, last: r.last };
        }
      }
    }
    return info;
  }
  function releaseGuard(s, byId) { for (const e of Object.values(s.actors)) if (e.guardedBy === byId) e.guardedBy = null; }
  const guarded = (s, v) => !!(v.guardedBy && s.actors[v.guardedBy] && !s.actors[v.guardedBy].ko);

  // ---- damage ---------------------------------------------------------------
  function roll(s, lo, hi) { return lo + (hi - lo) * s.rand(); }

  function playerDamage(s, a, act, hitIndex, v) {
    const stat = act.kind === 'mag' ? a.mag : a.atk;
    let d = (act.pow || 0) * stat * 4.2 * roll(s, 0.93, 1.07) - v.def * 1.1;
    if (v.broken) d *= 1.5;
    if (act.id === 'hundred_seams' && v.broken) d *= 1.35;
    if (act.id === 'eclipse') d *= v.broken ? 1.9 : 1 + 0.8 * v.brk / v.brkMax;
    if (act.vsBroken && v.broken) d *= act.vsBroken;
    if (act.brkScale) d *= 1 + act.brkScale * (v.broken ? 1.1 : v.brk / v.brkMax);
    if (a.buff) d *= 1 + a.buff.atk;
    if (guarded(s, v) && !act.pierces) d *= 0.5;
    if (v.ward && !act.pierces && a.id !== 'varric') d *= WARD;
    if (s.skyform) d *= SKYFORM;
    return Math.max(1, Math.round(d));
  }
  const WARD = 0.55;     // the Collector's lanterns: what reaches him through them
  const SKYFORM = 1.3;   // the Skybreaker form: every blow lands harder

  const MIRROR = 2.3;    // a mirrored blow: the hero's own strength, turned around
  function enemyDamage(s, move, hit, target, v) {
    let d = hit.pow * v.atk * 3.0 * roll(s, 0.92, 1.08) - target.def * 0.9;
    if (move.mirror) d = hit.pow * Math.max(target.atk, target.mag) * MIRROR * roll(s, 0.92, 1.08) - target.def * 0.9;
    if (v.weaken > 0) d *= 0.8;
    if (s.phase >= 2 && v.id === s.boss) d *= 1.12;
    if (s.boss === 'varric' && s.skybreakerOwner === 'player') d *= 0.92;
    return Math.max(1, Math.round(d));
  }

  // ---- player actions -------------------------------------------------------
  function available(s, id) {
    const a = s.actors[id]; const list = [];
    for (const [k, act] of actEntries(s)) {
      if (act.owner !== id && (act.partner !== id || act.bond) && act.menu !== 'defend' && act.owner !== 'any') continue;
      if (act.skyform && !s.skyform) continue;
      if (act.combo && (!s.actors[act.owner] || !s.actors[act.partner] || (act.fromAct || 1) > s.act)) continue;
      if (s.actors[act.owner] && s.actors[act.owner].gone) continue;
      const ok = canUse(s, id, k);
      list.push({ id: k, act, ok: ok === true, why: ok === true ? null : ok });
    }
    return list;
  }

  const fallen = s => s.party.map(id => s.actors[id]).filter(p => p && p.ko && !p.gone);
  function canUse(s, id, key) {
    const a = s.actors[id], act = actOf(s, key);
    if (!act) return 'unknown';
    if (s.locked && s.locked[act.menu]) return 'Unlocks later';
    if (act.combo) {
      const lead = s.actors[act.owner], part = s.actors[act.partner];
      if (!lead || !part || (act.fromAct || 1) > s.act) return 'Not in this fight';
      if (lead.ko || part.ko) return 'Partner is down';
      if (lead.sealedNow || part.sealedNow || lead.sealed || part.sealed) return 'Unwritten';
      if (lead.sp < act.sp || part.sp < act.partnerSp) return 'Not enough SP';
      return true;
    }
    if (a.sealedNow && (act.menu === 'skills' || act.menu === 'techniques')) return 'Unwritten';
    if (act.sp && a.sp < act.sp) return 'Not enough SP';
    if (act.pipCost && a.pips < act.pipCost) return 'Needs ' + act.pipCost + ' ' + PARTY[id].pipName;
    if (act.skyform && !s.skyform) return 'Not yet';
    if (key === 'echo_burial' && s.echoBest.dmg <= 0) return 'Nothing buried yet';
    if (act.revive && !fallen(s).length) return 'Nobody has fallen';
    return true;
  }

  /* Plan a player action. Returns {actor, key, act, target, hits:[{dmg, brk}], counter}
   * Nothing is applied until applyPlayerHit / finishPlayerAction. */
  function planPlayer(s, id, key, targetId) {
    const a = s.actors[id], act = Object.assign({ id: key }, actOf(s, key));
    let tid = targetId;
    if (act.target === 'enemy') { const t = s.actors[tid]; if (!t || t.side !== 'enemy' || t.ko) tid = s.boss || (alive(s, 'enemy')[0] || {}).id; }
    const v = act.target === 'enemy' ? s.actors[tid] : null;
    const plan = { actor: id, key, act, target: tid || id, hits: [], countered: false, echoMove: null };
    if (act.target === 'enemy') {
      // Silent Reversal catches a direct physical strike (not ranged, not magic, not severing)
      if (v.stance === 'reversal' && act.kind === 'phys' && !act.ranged && !act.severs && !act.combo && !act.ult) {
        plan.countered = true;
        plan.counterDmg = Math.max(1, Math.round(v.atk * 1.6 * roll(s, 0.95, 1.05) - a.def * 0.8));
        return plan;
      }
      const n = act.hits || 1;
      if (act.echo) {
        const base = s.echoBest.dmg * 0.9 + a.mag * 2.2;
        plan.echoMove = s.echoBest.move;
        plan.hits.push({ dmg: Math.round(base * (v.broken ? 1.5 : 1) * (guarded(s, v) ? 0.5 : 1) * (v.ward ? WARD : 1)), brk: act.brk, target: tid });
      } else if (act.sweep && s.group) {
        // in a group fight a sweep (Earthbreaker) crosses the whole line, at a little less each
        plan.sweep = true;
        for (const f of alive(s, 'enemy')) plan.hits.push({ dmg: Math.round(playerDamage(s, a, act, 0, f) * 0.8), brk: act.brk, target: f.id });
      } else {
        for (let i = 0; i < n; i++) plan.hits.push({ dmg: playerDamage(s, a, act, i, v), brk: act.brk, target: tid });
      }
    }
    return plan;
  }

  /* A rough forecast of what an action would do to a foe, for the targeting display. Pure: it rolls
   * nothing (a mid roll stands in for the dice) and changes nothing. Returns null for actions that
   * do not strike a foe, else {dmg, brk, hits, countered, broken}. */
  function estimate(s, id, key, targetId) {
    const act = actOf(s, key);
    if (!act || act.target !== 'enemy' || !s.actors[id]) return null;
    const plan = planPlayer(Object.assign({}, s, { rand: () => 0.5 }), id, key, targetId);
    const v = s.actors[plan.target], a = s.actors[id];
    if (!v) return null;
    if (plan.countered) return { dmg: 0, brk: 0, hits: 0, countered: true, broken: !!v.broken, target: v.id };
    let dmg = 0, brk = 0;
    for (const h of plan.hits) {
      if ((h.target || plan.target) !== v.id) continue;
      dmg += h.dmg;
      let b = h.brk || 0;
      if (v.mark > 0) b *= 1.5;
      if (v.blades > 0 && !act.severs) b *= 0.5;
      b *= a.brkMul || 1;
      brk += b;
    }
    if (v.broken) brk = 0;
    return { dmg, brk: Math.round(brk), hits: plan.hits.length, sweep: !!plan.sweep, countered: false, broken: !!v.broken, target: v.id };
  }

  function applyPlayerHit(s, plan, i) {
    const h = plan.hits[i], v = foeOf(s, h.target || plan.target);
    if (!v || v.ko) return { dmg: 0, broke: false, phaseShift: false, ko: false, wasted: true, target: v && v.id };
    let brk = h.brk || 0;
    if (v.mark > 0) brk *= 1.5;                                          // Silver Mark
    if (v.blades > 0 && !plan.act.severs) brk *= 0.5;
    brk *= (s.actors[plan.actor] && s.actors[plan.actor].brkMul) || 1;   // skill-tree Break power
    v.hp = Math.max(0, v.hp - h.dmg);
    const wasBroken = v.broken > 0;
    if (wasBroken || v.mark > 0) plan.open = true;
    if (!wasBroken) v.brk = Math.min(v.brkMax, v.brk + brk);
    const res = { dmg: h.dmg, broke: false, phaseShift: false, ko: false, target: v.id };
    if (!wasBroken && v.brk >= v.brkMax) { breakBoss(s, v); res.broke = true; }
    if (v.id === s.boss) {
      const np = BOSSES[s.boss].phases || 2, cut = PHASE_CUTS[np][s.phase - 1];
      if (s.phase < np && v.hp <= v.maxHp * cut) { v.hp = Math.round(v.maxHp * cut); res.phaseShift = true; }
      if (s.phase === np && v.hp <= 0) { v.ko = true; res.ko = true; s.over = 'win'; }
    } else if (v.hp <= 0 && FOES[v.kind] && FOES[v.kind].returns && !v.returned) {
      // a Hollow Knight comes back once (it has done this too many times to stop)
      v.returned = true; v.hp = Math.round(v.maxHp * FOES[v.kind].returns); v.brk = 0; v.broken = 0; v.charge = null; res.returned = true;
    } else if (v.hp <= 0) {
      v.ko = true; res.ko = true; v.charge = null; releaseGuard(s, v.id); v.guardedBy = null;
      if (!alive(s, 'enemy').length) { res.last = true; s.over = 'win'; }
    }
    return res;
  }

  function breakBoss(s, v) {
    v = v || bossOf(s);
    v.broken = 1; v.charge = null; v.stance = null;
    v.ct += 55;                      // loses its turn
    releaseGuard(s, v.id);           // a broken Sentinel drops its guard
    s.log.push('BREAK');
  }

  // effects that happen once per action (after the hits), returns notes for the UI
  function finishPlayerAction(s, plan) {
    const a = s.actors[plan.actor], act = plan.act, v = act.target === 'enemy' ? s.actors[plan.target] : null;
    const notes = [];
    if (plan.countered) {
      a.hp = Math.max(0, a.hp - plan.counterDmg); if (a.hp === 0) a.ko = true;
      v.stance = null; notes.push('reversal');
      endTurn(s, a); s.lastPlayerPhys = true; checkLoss(s); return notes;
    }
    if (act.owner === a.id && !act.combo && (act.menu === 'skills' || act.menu === 'techniques')) { const u = s.used[a.id] || (s.used[a.id] = {}); u[act.id] = (u[act.id] || 0) + 1; }
    if (act.sp) a.sp -= act.sp;
    if (act.combo) { s.actors[act.partner].sp -= act.partnerSp; s.actors[act.partner].ct += turnCost(s.actors[act.partner]) * 0.8; }
    if (act.pipCost) a.pips -= act.pipCost;
    if (act.pip) a.pips = Math.min(a.maxPips, a.pips + act.pip);
    if (act.hpCost) a.hp = Math.max(1, Math.round(a.hp * (1 - act.hpCost)));
    if (a.buff && --a.buff.turns <= 0) a.buff = null;      // the hero has acted: a boost counts down (before a new one is given)
    // what the blow leaves behind: on its target, or on the whole line when it swept a group
    for (const f of (plan.sweep ? alive(s, 'enemy') : v && !v.ko ? [v] : [])) {
      if (act.severs) {
        if (f.charge) { f.charge = null; notes.push('severed-charge'); }
        if (f.stance) { f.stance = null; notes.push('severed-stance'); }
        if (f.blades) { f.blades = 0; notes.push('severed-blades'); }
        if (f.guardedBy) { f.guardedBy = null; notes.push('severed-guard'); }   // cuts the Sentinel's guard off its ward
      }
      if (act.ranged && f.stance === 'reversal') { f.stance = null; notes.push('stance-broken'); }
      if (act.shatters && f.blades > 0) { f.blades = Math.max(0, f.blades - act.shatters); notes.push('blade-shattered'); }
      if (act.delay) { f.ct += act.delay; if (!notes.includes('delayed')) notes.push('delayed'); }
      if (act.weaken) f.weaken = act.weaken;
      if (act.mark) { f.mark = act.mark; if (!notes.includes('marked')) notes.push('marked'); }
      if (act.burn) { f.burn = { turns: act.burn[0], dmg: Math.max(1, Math.round(act.burn[1] * (act.kind === 'mag' ? a.mag : a.atk) * 3.2)), name: act.burnName || 'Burning' }; if (!notes.includes('burning')) notes.push('burning'); }
    }
    if (act.moonstep) a.moonstep = true;
    // help for the party: what a heal or a barrier is worth grows with the one who gives it
    const k = a.aid || 1, give = act.target === 'party' ? null : act.target === 'ally' ? s.actors[plan.target] : a;
    if (act.reviveAll) for (const p of fallen(s)) { p.ko = false; p.hp = Math.round(p.maxHp * act.reviveAll); notes.push('revived'); }
    if (act.revive) { const t = give && give.ko && !give.gone ? give : fallen(s)[0]; if (t) { t.ko = false; t.hp = Math.round(t.maxHp * act.revive); plan.revived = t.id; notes.push('revived'); } }
    const whom = give ? (give.ko ? [] : [give]) : alive(s, 'party');
    if (act.barrier) for (const p of alive(s, 'party')) p.barrier = Math.max(p.barrier, Math.round(act.barrier * k));
    if (act.barrierSelf) a.barrier = Math.max(a.barrier, Math.round(act.barrierSelf * k));
    if (act.heal && give && !give.ko) { give.hp = Math.min(give.maxHp, give.hp + Math.round(act.heal * k)); if (give.inked) { give.inked = 0; notes.push('cleansed'); } }
    if (act.healParty) for (const p of alive(s, 'party')) p.hp = Math.min(p.maxHp, p.hp + Math.round(act.healParty * k));
    if (act.healSelf) a.hp = Math.min(a.maxHp, a.hp + Math.round(a.maxHp * act.healSelf));
    if (act.cleanse) for (const p of whom) { if (p.inked || p.sealed) notes.push('cleansed'); p.inked = 0; p.sealed = 0; p.sealedNow = false; }
    if (act.spGift) for (const p of alive(s, 'party')) p.sp = Math.min(p.maxSp, p.sp + act.spGift);
    if (act.spSelf) a.sp = Math.min(a.maxSp, a.sp + act.spSelf);
    if (act.buff) for (const p of whom) p.buff = { atk: act.buff.atk, turns: act.buff.turns };
    if (act.haste) for (const p of whom) p.ct -= act.haste;
    if (a.pipOn === 'aid' && act.menu === 'skills' && (act.target === 'ally' || act.target === 'party')) a.pips = Math.min(a.maxPips, a.pips + 1);
    if (a.pipOn === 'open' && plan.open && !act.pipCost) a.pips = Math.min(a.maxPips, a.pips + 1);
    if (act.intercept) a.intercept = true;
    if (act.bulwark) a.bulwark = true;
    if (act.guard) { a.guard = true; a.sp = Math.min(a.maxSp, a.sp + 12); a.sta = a.maxSta; }
    if (act.echo) s.echoBest = { dmg: 0, move: null };
    if (act.id === 'sigil_bolt') a.pips = Math.min(a.maxPips, a.pips + 1);
    s.lastPlayerPhys = act.kind === 'phys' && act.target === 'enemy';
    endTurn(s, a);
    return notes;
  }

  function useItem(s, id, item, targetId) {
    const a = s.actors[id], it = ITEMS[item], t = s.actors[targetId || id];
    if (!it || s.items[item] <= 0) return false;
    if (it.revive) { if (!t.ko || t.gone) return false; t.ko = false; t.hp = Math.round(t.maxHp * it.revive); }
    else { if (t.ko) return false; if (it.heal) t.hp = Math.min(t.maxHp, t.hp + it.heal); if (it.sp) t.sp = Math.min(t.maxSp, t.sp + it.sp); }
    s.items[item]--;
    endTurn(s, a);
    return true;
  }

  // ---- the boss's choice --------------------------------------------------------
  function planEnemy(s, id) {
    const v = foeOf(s, id);
    let key;
    v.weaken = Math.max(0, v.weaken - 1);
    v.mark = Math.max(0, v.mark - 1);
    if (v.stance === 'reversal') v.stance = null;   // the stance lasts one round
    if (v.charge) key = v.charge;                    // a charge always releases (unless broken or severed first)
    else key = v.id !== s.boss ? chooseFoe(s, v) : CHOOSE[s.boss] ? CHOOSE[s.boss][s.phase - 1](s) : chooseByTable(s);
    v.charge = null;
    const move = Object.assign({ id: key }, MOVES[key]);
    const targets = alive(s, 'party');
    const plan = { actor: v.id, key, move, hits: [] };
    // a Sure Strike readied last turn: this move's blows cannot be dodged or parried
    const sure = v.sure && move.hits.length > 0;
    if (sure) { v.sure = false; plan.sure = true; }
    if (move.focus) v.sure = true;
    if (move.guards) {             // the Sentinel stands over the ally in most danger
      const ward = alive(s, 'enemy').filter(e => e !== v).sort((a, b) => (a.hp / a.maxHp) - (b.hp / b.maxHp))[0];
      if (ward) { ward.guardedBy = v.id; plan.ward = ward.id; }
    }
    if (move.heals) {              // a Mask's tears mend the most hurt of its own (itself too)
      const t = alive(s, 'enemy').slice().sort((a, b) => (a.hp / a.maxHp) - (b.hp / b.maxHp))[0];
      if (t) plan.heal = { target: t.id, amount: Math.min(t.maxHp - t.hp, Math.round(t.maxHp * move.heals)) };
    }
    if (move.charge) v.charge = move.releases;
    if (move.stance) v.stance = move.stance;
    const pick = () => targets[Math.floor(s.rand() * targets.length)];
    // single-target moves favour whoever hurt him last or is weakest
    let focus = targets.slice().sort((a, b) => (a.hp / a.maxHp) - (b.hp / b.maxHp))[s.rand() < 0.5 ? 0 : Math.floor(s.rand() * targets.length)];
    if (move.seal) { const open = targets.filter(t => !t.sealed); const pool = open.length ? open : targets;
      focus = pool.slice().sort((a, b) => (b.pips - a.pips) || (b.hp - a.hp))[0]; }
    for (let i = 0; i < move.hits.length; i++) {
      const h = move.hits[i];
      const group = move.aoe ? targets : [move.spread ? pick() : focus];
      for (const t of group) {
        let tgt = t;
        const guardian = targets.find(p => p.intercept);          // whoever stepped in front (Baird, or another Vanguard)
        if (guardian && t !== guardian) tgt = guardian;
        plan.hits.push({ index: i, target: tgt.id, intended: t.id, pow: h.pow, parry: sure ? false : h.parry, dodge: sure ? false : h.dodge, narrow: !!h.narrow,
          late: !!h.late, fast: !!h.fast, blade: !!h.blade, tight: !!h.tight, sure, dmg: enemyDamage(s, move, h, tgt, v) * (tgt !== t ? 0.7 : 1) | 0 });
      }
    }
    v.lastMoves.unshift(key); v.lastMoves.length = Math.min(v.lastMoves.length, 4);
    return plan;
  }

  function weighted(s, table) {
    let sum = 0; for (const [, w] of table) sum += w;
    let r = s.rand() * sum;
    for (const [k, w] of table) { r -= w; if (r <= 0) return k; }
    return table[table.length - 1][0];
  }

  function choosePhase1(s) {
    const v = bossOf(s), last = v.lastMoves[0];
    const has = s.skybreakerOwner === 'varric';
    if (has && s.turn >= 6 && !v.lastMoves.includes('skybreak') && !v.lastMoves.includes('skybreak_charge') && s.rand() < 0.45) return 'skybreak_charge';
    const t = [['royal_severance', 3], ['kings_procession', 3], ['falling_heavens', 2.5]];
    if (s.lastPlayerPhys && last !== 'silent_reversal') t.push(['silent_reversal', 2]);
    if (!has) t.push(['grave_cleave', 3]);
    return weighted(s, t.filter(([k]) => k !== last || k === 'kings_procession'));
  }

  function choosePhase2(s) {
    const v = bossOf(s), last = v.lastMoves[0];
    if (!s.flags.ultUsed && v.hp <= v.maxHp * 0.25) { s.flags.ultUsed = true; return 'king_returns_tell'; }
    const t = [['heavens_rain', 2.5], ['gravity_rend', 2.5], ['sudden_descent', 3]];
    if (v.blades > 0) t.push(['spectral_procession', 3.5]);
    return weighted(s, t.filter(([k]) => k !== last));
  }

  // the Guardian: claws and fists, a charged beam, the undertow; Halo Fall once the halo relights
  function guardianPhase1(s) {
    const v = bossOf(s), last = v.lastMoves[0];
    if (s.turn >= 5 && !v.lastMoves.includes('core_charge') && !v.lastMoves.includes('core_beam') && s.rand() < 0.4) return 'core_charge';
    const t = [['claw_sweep', 3], ['ruin_slam', 3], ['undertow', 1.6]];
    return weighted(s, t.filter(([k]) => k !== last));
  }
  function guardianPhase2(s) {
    const v = bossOf(s), last = v.lastMoves[0];
    if (!v.lastMoves.slice(0, 3).some(k => k === 'core_charge' || k === 'core_beam') && s.rand() < 0.35) return 'core_charge';
    const t = [['halo_fall', 3.2], ['claw_sweep', 2.4], ['ruin_slam', 2.6], ['undertow', 1.4]];
    return weighted(s, t.filter(([k]) => k !== last));
  }
  // the Archivist: quill and chains, the ink charge; once the book opens, Unwrite on a strong hero
  function archivistPhase1(s) {
    const v = bossOf(s), last = v.lastMoves[0];
    if (s.turn >= 5 && !v.lastMoves.slice(0, 3).some(k => k === 'ink_well' || k === 'ink_tide') && s.rand() < 0.4) return 'ink_well';
    return weighted(s, [['quill_strike', 3], ['chain_lash', 2.6], ['page_storm', 2.2]].filter(([k]) => k !== last));
  }
  function archivistPhase2(s) {
    const v = bossOf(s), last = v.lastMoves[0];
    const unsealed = alive(s, 'party').filter(p => !p.sealed);
    if (last !== 'unwrite' && unsealed.length && s.rand() < 0.38) return 'unwrite';
    if (!v.lastMoves.slice(0, 3).some(k => k === 'ink_well' || k === 'ink_tide') && s.rand() < 0.3) return 'ink_well';
    return weighted(s, [['quill_strike', 3], ['chain_lash', 2.4], ['page_storm', 2.8]].filter(([k]) => k !== last));
  }
  // a move that would do nothing now: a guard with nobody to stand over, a mend with nobody hurt, a
  // counter-stance when nobody has been striking, a seal when everyone is sealed
  function idle(s, v, k) {
    const m = MOVES[k], es = alive(s, 'enemy');
    if (m.guards) return es.length < 2 || es.some(e => e.guardedBy === v.id);
    if (m.heals && !m.hits.length) return !es.some(e => e.hp < e.maxHp * 0.8);
    if (m.stance) return !s.lastPlayerPhys;
    if (m.focus) return !!v.sure;
    if (m.seal) return !alive(s, 'party').some(p => !p.sealed);
    return false;
  }
  // a regular enemy: a weighted pick from its moves, not the same twice running when it can help it
  function chooseFoe(s, v) {
    const t = FOES[v.kind].moves.filter(([k]) => !idle(s, v, k));
    const fresh = t.filter(([k]) => k !== v.lastMoves[0]);
    return weighted(s, fresh.length ? fresh : t.length ? t : FOES[v.kind].moves);
  }
  /* A boss played from its table (BOSSES[id].ai, one entry per phase): weighted moves, never the same
   * twice running, and a charged attack that comes back once it has had time to be forgotten. */
  function chooseByTable(s) {
    const v = bossOf(s), D = BOSSES[s.boss], ai = D.ai[Math.min(s.phase, D.ai.length) - 1], c = ai.charge;
    if (c && s.turn >= (s.flags.shiftAt || 0) + c.after && notRecent(v, [c.key, MOVES[c.key].releases], c.gap) && s.rand() < c.chance) return c.key;
    const t = ai.moves.filter(([k]) => k !== v.lastMoves[0] && !idle(s, v, k));
    return weighted(s, t.length ? t : ai.moves);
  }
  // the Collector: lanterns, many hands, the price; the charged Collection; on the throne, the tithe
  function collectorPhase1(s) {
    const v = bossOf(s), last = v.lastMoves[0];
    if (s.turn >= 5 && !v.lastMoves.slice(0, 3).some(k => k === 'collection' || k === 'collected') && s.rand() < 0.38) return 'collection';
    return weighted(s, [['lantern_lash', 3], ['many_hands', 2.6], ['price_of_return', 1.8]].filter(([k]) => k !== last));
  }
  function collectorPhase2(s) {
    const v = bossOf(s), last = v.lastMoves[0];
    if (!v.lastMoves.slice(0, 3).some(k => k === 'collection' || k === 'collected') && s.rand() < 0.3) return 'collection';
    return weighted(s, [['moon_tithe', 2.4], ['halo_of_debts', 2.6], ['many_hands', 2.4], ['lantern_lash', 2]].filter(([k]) => k !== last));
  }
  // the Unreturned: Varric's sweep, Ronan's seams, the forgotten name, the Last Return; in phase two the
  // echoes of the bosses before it; in phase three the sky falls
  function notRecent(v, ks, n) { return !v.lastMoves.slice(0, n).some(k => ks.includes(k)); }
  function unreturnedPhase1(s) {
    const v = bossOf(s), last = v.lastMoves[0];
    if (s.turn >= 6 && notRecent(v, ['last_return', 'returned_all'], 4) && s.rand() < 0.35) return 'last_return';
    const t = [['crown_sweep', 3], ['borrowed_seams', 2.6], ['forgotten_name', alive(s, 'party').some(p => !p.sealed) ? 1.6 : 0]];
    return weighted(s, t.filter(([k, w]) => k !== last && w > 0));
  }
  function unreturnedPhase2(s) {
    const v = bossOf(s), last = v.lastMoves[0];
    if (s.turn >= s.flags.shiftAt + 5 && notRecent(v, ['last_return', 'returned_all'], 5) && s.rand() < 0.2) return 'last_return';
    return weighted(s, [['echo_tide', 1.8], ['echo_beam', 2.6], ['echo_price', 1.4], ['borrowed_seams', 1.8], ['forgotten_name', alive(s, 'party').some(p => !p.sealed) ? 1.4 : 0]].filter(([k, w]) => k !== last && w > 0));
  }
  function unreturnedPhase3(s) {
    const v = bossOf(s), last = v.lastMoves[0];
    if (s.turn >= s.flags.shiftAt + 5 && notRecent(v, ['last_return', 'returned_all'], 5) && s.rand() < 0.22) return 'last_return';
    return weighted(s, [['skyfall', 2.8], ['unmaking', 2.4], ['borrowed_seams', 2.2], ['forgotten_name', 1.2]].filter(([k]) => k !== last));
  }
  const CHOOSE = { varric: [choosePhase1, choosePhase2], guardian: [guardianPhase1, guardianPhase2], archivist: [archivistPhase1, archivistPhase2],
    collector: [collectorPhase1, collectorPhase2], unreturned: [unreturnedPhase1, unreturnedPhase2, unreturnedPhase3] };

  /* defence: 'none' | 'dodge' | 'parry'. Returns what happened, for the presentation. */
  function applyEnemyHit(s, plan, hi, defence) {
    const h = plan.hits[hi], t = s.actors[h.target], v = foeOf(s, plan.actor);
    const res = { target: t.id, dmg: 0, result: 'hit', absorbed: 0, ko: false, counter: false };
    if (t.ko) { res.result = 'miss'; return res; }
    // Moonstep: Selene slips the first dodgeable hit and answers it
    const pip = on => { if (t.pipOn === on) t.pips = Math.min(t.maxPips, t.pips + 1); };
    if (t.moonstep && h.dodge) { t.moonstep = false; res.result = 'dodge'; res.moonstep = true; res.counter = true; pip('dodge'); return res; }
    // stamina: a dodge or parry without the breath for it fails, and the blow lands
    if ((defence === 'parry' && h.parry) || (defence === 'dodge' && h.dodge)) {
      const cost = STA[defence];
      if (t.sta < cost) { res.winded = true; defence = 'none'; } else t.sta -= cost;
    }
    if (defence === 'parry' && h.parry) { res.result = 'parry'; v.brk = Math.min(v.brkMax, v.brk + (v.blades ? 5 : 10)); t.sp = Math.min(t.maxSp, t.sp + 4);
      pip('parry');
      if (v.brk >= v.brkMax && !v.broken) { breakBoss(s, v); res.broke = true; }
      return res; }
    if (defence === 'dodge' && h.dodge) { res.result = 'dodge'; pip('dodge'); return res; }
    if (plan.move.slow) { t.ct += plan.move.slow; res.slowed = plan.move.slowName || 'SLOWED'; }
    if (plan.move.seal && plan.move.sealName) res.sealName = plan.move.sealName;
    if (plan.move.ink && plan.move.inkName) res.inkName = plan.move.inkName;
    if (plan.move.undertow) { t.ct += plan.move.undertow; res.undertow = true; }
    if (plan.move.seal) { t.sealed = plan.move.seal; res.sealed = true; }
    if (plan.move.ink) { t.inked = plan.move.ink; t.inkName = plan.move.inkName || null; res.inked = true; }
    if (plan.move.bind) { t.ct += plan.move.bind; res.bound = true; }
    if (plan.move.dust) { t.ct += plan.move.dust; res.dusted = true; }
    if (plan.move.tithe) {          // the Collector's price: what it takes, the hero forgets (Crown, Edge, Echo...)
      res.taken = { pips: t.pips, sp: Math.min(t.sp, 20) }; t.pips = 0; t.sp -= res.taken.sp;
    }
    let d = h.dmg;
    if (t.guard) d = Math.round(d * 0.5);
    if (t.bulwark) { d = Math.round(d * 0.6); res.counter = true; }
    if (t.barrier > 0) { const ab = Math.min(t.barrier, d); t.barrier -= ab; d -= ab; res.absorbed = ab; }
    t.hp = Math.max(0, t.hp - d);
    res.dmg = d;
    if (t.hp === 0) { t.ko = true; res.ko = true; t.pips = 0; t.barrier = 0; t.sealed = 0; t.inked = 0; }
    // what Lys can bury
    if (d + res.absorbed > s.echoBest.dmg) s.echoBest = { dmg: d + res.absorbed, move: plan.key };
    // a heavy blow on anyone feeds a Seer's gauge (50 at the reference level; an eighth of the victim's health later)
    if (d + res.absorbed >= Math.max(50, t.maxHp * 0.125)) for (const p of alive(s, 'party')) if (p.pipOn === 'allyHurt') p.pips = Math.min(3, p.pips + 1);
    if (!t.ko) pip('hurt');
    return res;
  }

  function finishEnemyAction(s, plan) {
    const v = foeOf(s, plan.actor);
    if (plan.heal) { const t = s.actors[plan.heal.target]; if (t && !t.ko) t.hp = Math.min(t.maxHp, t.hp + plan.heal.amount); }
    for (const p of alive(s, 'party')) if (p.bulwark) p.bulwark = false;
    endTurn(s, v);
    checkLoss(s);
  }

  // counter damage when a parried chain completes or a bulwark answers
  function counterHit(s, byId, foeId) {
    const a = s.actors[byId], v = foeOf(s, foeId);
    if (!v || v.ko) return { dmg: 0, wasted: true };
    const d = Math.max(1, Math.round((a.atk * 3.0 * roll(s, 0.95, 1.05) - v.def) * (guarded(s, v) ? 0.5 : 1) * (v.ward && a.id !== 'varric' ? WARD : 1)));
    return applyPlayerHit(s, { hits: [{ dmg: d, brk: 12, target: v.id }], act: {}, target: v.id }, 0);
  }

  function enterPhase2(s) {
    const v = bossOf(s);
    s.phase = 2; s.flags.phase2Started = true;
    v.brk = 0; v.broken = 0; v.stance = null; v.charge = null;
    if (s.boss === 'guardian') { v.halo = true; v.spd = 9.6; v.atk += Math.round(7 * (v.grow || 1)); }   // the halo relights
    else if (s.boss === 'archivist') { v.book = true; v.spd = 10.4; v.atk += Math.round(6 * (v.grow || 1)); }   // the book in its chest opens
    else if (s.boss === 'unreturned') {
      s.phase = s.flags.drowned ? 3 : 2;           // the first shift drowns the crown, the second breaks it
      s.flags.shiftAt = s.turn;                    // no Last Return in the first turns of a phase
      if (s.phase === 2) { s.flags.drowned = true; v.spd = 10.8; v.atk += Math.round(10 * (v.grow || 1)); }
      else {
        // the last phase: the party takes the Skybreaker form (approved outline). The fallen rise,
        // every hero is whole enough to finish it, the pips fill
        s.phase = 3; s.skyform = true; v.spd = 11.0; v.atk += Math.round(10 * (v.grow || 1));
        for (const id of s.party) {
          const p = s.actors[id]; if (p.gone) continue;
          if (p.ko) { p.ko = false; p.hp = Math.round(p.maxHp * 0.5); }
          p.hp = Math.max(p.hp, Math.round(p.maxHp * 0.6)); p.sp = Math.max(p.sp, Math.round(p.maxSp * 0.6)); p.pips = p.maxPips;
          p.sealed = 0; p.sealedNow = false; p.inked = 0;
        }
      }
      v.ct = -1; return;
    }
    else if (s.boss === 'collector') {
      // the throne rises; Varric gives his life to break the lanterns' ward (approved outline). He
      // leaves the party for good; the blow breaks the Collector, who loses his first turn
      v.ward = false; v.throne = true; v.spd = 10.6; v.atk += Math.round(8 * (v.grow || 1));
      const vr = s.actors.varric;
      if (vr) { vr.ko = true; vr.gone = true; vr.hp = 0; vr.pips = 0; s.party = s.party.filter(id => id !== 'varric'); s.order = s.order.filter(id => id !== 'varric'); }
      v.hp = Math.max(1, v.hp - Math.round(v.maxHp * 0.06)); v.broken = 1; s.flags.sacrifice = true;
      v.ct = 40; checkLoss(s); return;      // if he was the last one standing, the fight is lost
    }
    else if (BOSSES[s.boss].p2) {                  // a boss from the bestiary: faster and harder, and its phase-two moves open
      const P2 = BOSSES[s.boss].p2;
      v.spd = P2.spd; v.atk += Math.round(P2.atk * (v.grow || 1)); s.flags.shiftAt = s.turn;
    }
    else { v.blades = 3; v.spd = 11.2; v.atk += Math.round(6 * (v.grow || 1)); }
    v.ct = -1;  // he moves first
  }

  function checkLoss(s) { if (alive(s, 'party').length === 0) s.over = 'lose'; }

  // the party member's simple AI (used by tests and by "full auto")
  // which enemy to hit: the boss, or in a group the one closest to falling that is not guarded
  // (a guarded one only when every one is); a charging one first
  function autoTarget(s) {
    if (s.boss) return bossOf(s);
    const es = alive(s, 'enemy');
    const open = es.filter(e => !guarded(s, e));
    const pool = open.length ? open : es;
    return pool.find(e => e.charge) || pool.slice().sort((a, b) => a.hp - b.hp)[0];
  }
  function autoChoice(s, id) {
    const r = autoPick(s, id), act = actOf(s, r.key);
    if (act && act.target === 'enemy' && !r.target) r.target = autoTarget(s).id;
    return r;
  }
  function autoPick(s, id) {
    const a = s.actors[id], v = autoTarget(s);
    const can = k => canUse(s, id, k) === true;
    const hurt = alive(s, 'party').filter(p => p.hp < p.maxHp * 0.45 || (p.inked && p.hp < p.maxHp * 0.7));
    if (s.skyform && can('skybreaker') && (v.broken || v.charge || s.rand() < 0.4)) return { key: 'skybreaker' };
    if (id === 'ronan') {
      if ((v.charge || v.blades) && can('thread_cut')) return { key: 'thread_cut' };
      if (v.stance === 'reversal') return { key: 'defend' };
      if (can('hundred_seams') && (v.broken || s.rand() < 0.5)) return { key: 'hundred_seams' };
      if (can('severing_arc') && s.rand() < 0.5) return { key: 'severing_arc' };
      return { key: 'lunge' };
    }
    if (id === 'lys') {
      if (hurt.length && can('mend')) return { key: 'mend', target: hurt[0].id };
      if (v.charge && can('ward')) return { key: 'ward' };
      if (can('echo_burial') && s.echoBest.dmg > 120) return { key: 'echo_burial' };
      if (can('hex_stillness') && s.rand() < 0.25) return { key: 'hex_stillness' };
      return { key: 'sigil_bolt' };
    }
    if (id === 'baird') {
      if (v.stance === 'reversal' && can('earthbreaker')) return { key: 'earthbreaker' };
      if (s.group && alive(s, 'enemy').length >= 2 && can('earthbreaker') && s.rand() < 0.6) return { key: 'earthbreaker' };
      if (can('debt_of_flesh') && a.hp > a.maxHp * 0.5) return { key: 'debt_of_flesh' };
      if (can('rising_verdict') && s.rand() < 0.3) return { key: 'rising_verdict' };
      if (hurt.length && can('intercept') && s.rand() < 0.4) return { key: 'intercept' };
      if (can('earthbreaker') && s.rand() < 0.4) return { key: 'earthbreaker' };
      return { key: 'shield_bash' };
    }
    if (id === 'varric') {
      if (can('v_king') && (v.broken || s.group || s.rand() < 0.5)) return { key: 'v_king' };
      if (can('moon_and_crown') && s.rand() < 0.3) return { key: 'moon_and_crown' };
      if (can('v_procession') && s.rand() < 0.45) return { key: 'v_procession' };
      if (can('v_cleave') && s.rand() < 0.35) return { key: 'v_cleave' };
      return { key: 'v_severance' };
    }
    if (id !== 'selene' && OWN[id]) return autoUnit(s, id, a, v, hurt);
    // from Act IV, a hero sometimes calls a partner for a combination
    if (s.act >= 4 && s.rand() < 0.22) {
      const combos = actEntries(s).filter(([k, A]) => A.combo && A.fromAct && A.owner === id && can(k)).map(e => e[0]);
      if (combos.length) return { key: combos[Math.floor(s.rand() * combos.length)] };
    }
    if (id === 'selene') {
      if (can('eclipse') && (v.broken || v.brk > v.brkMax * 0.6 || s.rand() < 0.3)) return { key: 'eclipse' };
      if (!v.mark && !v.broken && can('silver_mark') && s.rand() < 0.35) return { key: 'silver_mark' };
      if (!a.moonstep && can('moonstep') && s.rand() < 0.2) return { key: 'moonstep' };
      return { key: 'crescent_cut' };
    }
    return { key: 'defend' };
  }

  /* A roster unit's choices when the game plays it (full auto, tests, tuning): the technique when it
   * is ready, then whatever the moment asks for (raise, heal, cleanse, sever, brace), then a skill
   * it can afford, then the basic attack. */
  function autoUnit(s, id, a, v, hurt) {
    const can = k => canUse(s, id, k) === true, r = () => s.rand();
    const keys = OWN[id], atk = keys[0], tech = keys[keys.length - 1], skills = keys.slice(1, -1).filter(can).map(k => Object.assign({ id: k }, actOf(s, k)));
    const T = actOf(s, tech), down = fallen(s), es = alive(s, 'enemy');
    const worst = hurt.slice().sort((x, y) => x.hp / x.maxHp - y.hp / y.maxHp)[0];
    if (s.bondKeys && s.bondKeys.length && r() < 0.2) { const b = s.bondKeys.filter(k => s.acts[k].owner === id && can(k)); if (b.length) return { key: b[Math.floor(r() * b.length)] }; }
    if (can(tech)) {
      if (T.target !== 'enemy') { if (down.length || hurt.length >= 2 || (!T.reviveAll && r() < 0.4)) return { key: tech }; }
      else if (v.broken || (T.sweep && es.length >= 2) || v.charge || r() < 0.5) return { key: tech };
    }
    const find = f => skills.find(f);
    let k;
    if (down.length && (k = find(x => x.revive))) return { key: k.id, target: down[0].id };
    if (worst && (k = find(x => x.heal))) return { key: k.id, target: worst.id };
    if (hurt.length >= 2 && (k = find(x => x.healParty))) return { key: k.id };
    const afflicted = alive(s, 'party').find(p => p.sealed || p.inked);
    if (afflicted && r() < 0.6 && (k = find(x => x.cleanse))) return { key: k.id, target: afflicted.id };
    if ((v.charge || v.stance || v.blades || v.guardedBy) && (k = find(x => x.severs))) return { key: k.id };
    if (v.charge && (k = find(x => x.barrier || x.intercept || x.bulwark || x.barrierSelf || x.moonstep))) return { key: k.id };
    if (v.stance === 'reversal') {            // do not walk into a waiting blade: shoot, cast, or wait
      k = find(x => x.target === 'enemy' && (x.ranged || x.kind === 'mag'));
      if (k) return { key: k.id };
      const A = actOf(s, atk); if (A.kind === 'mag' || A.ranged) return { key: atk };
      k = find(x => x.target !== 'enemy'); return k ? { key: k.id, target: id } : { key: 'defend' };
    }
    if (hurt.length && r() < 0.35 && (k = find(x => x.intercept))) return { key: k.id };
    if (r() < 0.6 && skills.length) {
      // a skill worth its SP now: a sweep at a crowd, a mark or a wound not yet on the foe, a boost not yet up
      const good = skills.filter(x => x.target === 'enemy' ? (!x.mark || !v.mark) && (!x.burn || !v.burn) && (!x.weaken || !v.weaken) && (!x.sweep || es.length >= 2 || x.pow >= 1.1) && (!x.delay || !v.broken)
        : (x.buff && !a.buff) || (x.barrier && !a.barrier && r() < 0.4) || (x.spGift && alive(s, 'party').some(p => p.sp < p.maxSp * 0.4)) || (x.haste && !x.buff && r() < 0.4)
          || (x.bulwark && r() < 0.3) || (x.moonstep && !a.moonstep && r() < 0.4) || (x.barrierSelf && !a.barrier && r() < 0.3));
      if (good.length) { k = good[Math.floor(r() * good.length)]; return { key: k.id, target: k.target === 'ally' ? (worst || a).id : undefined }; }
    }
    return { key: atk };
  }

  // ===================================================================================
  // Shown names (the author, 2026-12-15): what a character is, what they wield and how strong, not a
  // fantasy name. The old name stays as trueName, for the info card. Checked against the sprites.
  const TITLES = {
    ronan: 'Basic Hero', lys: 'Powerless Mage', baird: 'Weak Knight', selene: 'Eclipse Blade', varric: 'Returning Warrior',
    isolde: 'Crescent Glaive Warrior', corin: 'Heavy Anchor Warrior', wren: 'Water Mage', fenn: 'Battle Commander', sable: 'Harpoon Hunter',
    quill: 'Forbidden Scribe', thessaly: 'Unbound Reader', bram: 'Wandering Lamplighter', odile: 'Rogue Crossbow',
    hale: 'Battle Blacksmith', cindra: 'Flame Sorcerer', ottoline: 'Combat Engineer', garrick: 'Molten Guardian', pip: 'Apprentice Mechanic',
    nettle: 'Venom Assassin', brannoch: 'Wandering Ferryman', liesel: 'Illusion Mage', dagny: 'Armored Toad Knight', moss: 'Nature Healer',
    anwen: 'Sacred Bell Priestess', tolliver: 'Beast Hunter', edda: 'Frost Sorcerer', osk: 'Ash Priest', lumi: 'Nine-Tailed Spirit',
    jory: 'Rogue Duelist', marisol: 'Musket Master', tam: 'Veteran Fisherman', pearl: 'Abyssal Witch', kit: 'Pirate Apprentice',
    asha: 'Crimson Sabre Warrior', temur: 'Mounted Archer', bao: 'War Drummer', ilsabet: 'Battle Medic', goran: 'Fortress Knight',
    lume: 'Spirit Keeper', aubrey: 'Hollow Paladin',
    vael: 'Oathbreaker Knight', soren: 'Deserter Executioner', astrid: 'Monster Hunter', seraphine: 'Fallen Guardian', aerion: 'Dragon Rider', iona: 'Island Seer',
    // enemies
    highway_bandit: 'Bandit', feral_wolf: 'Wild Wolf', fallen_adventurer: 'Corrupted Adventurer', ashen_squire: 'Ashen Knight',
    banner_shade: 'Phantom Soldier', royal_soldier: 'Royal Infantry', royal_inquisitor: 'Royal Executioner',
    vine_swinger: 'Jungle Warrior', jungle_bear: 'Wild Bear', cave_brute: 'Cave Berserker', bone_shaman: 'Bone Mage',
    drowned_sentry: 'Drowned Soldier', tide_leech: 'Abyssal Leech', ink_hound: 'Cursed Hound', page_wraith: 'Book Spirit',
    chained_reader: 'Enslaved Reader', bookbound_sentinel: 'Archive Sentinel', cinder_smith: 'Flame Blacksmith', slag_golem: 'Molten Golem',
    bellows_imp: 'Fire Imp', wisp: 'Lesser Spirit', bog_shambler: 'Swamp Monster', mirror_heron: 'Phantom Heron',
    bell_wraith: 'Cursed Bell Spirit', frost_novice: 'Apprentice Ice Mage', snow_wolf: 'Frost Wolf', wreck_crab: 'Armored Crab',
    drowned_corsair: 'Undead Pirate', lantern_jelly: 'Glowing Jellyfish', dust_rider: 'Desert Rider', banner_ghoul: 'Undead Soldier',
    war_drum: 'Cursed War Drummer', lantern_bearer: 'Wandering Spirit', moon_moth: 'Lunar Moth', hollow_knight: 'Empty Armor Knight',
    collector_mask: 'Possessed Mask', pale_echo: 'Phantom Entity', crownless_knight: 'Crownless Knight', exiled_guardian: 'Island Temple Guard', celestial_beast: 'Star Beast',
    // bosses
    gatekeeper: 'Armored Gate Guardian', crimson_stag: 'Crimson Beast', guardian: 'Ancient Guardian Ω', fire_lion: 'Infernal Lion',
    demon_gorilla: 'Demonic Ape', bell_diver: 'Abyssal Diver', tide_mother: 'Abyssal Tide Queen', the_index: 'Archive Mimic',
    erased_knight: 'Forgotten White Knight', archivist: 'Forbidden Magic Master', anvil_saint: 'Forge Titan',
    huff_and_rook: 'Twin Forge Golems', aldren: 'Ember Overlord', ferryman: 'Death Ferryman', mother_toad: 'Ancient Shrine Toad',
    hespera: 'Swamp Witch Queen', the_choir: 'Cursed Choir', white_hart: 'Glacial Spirit Beast', severin: 'Corrupted High Priest',
    figurehead: 'Haunted Figurehead', krakens_hand: 'Abyssal Kraken', maren: 'Grand Pirate Captain', the_standard: 'Cursed War Banner',
    iron_horse: 'Iron Warhorse', roderic: 'Supreme War Commander', tithe_taker: 'Moon Enforcer', moth_queen: 'Lunar Moth Empress',
    collector: 'Soul Collector', first_returner: 'Primordial Warrior', echo_king: 'Phantom King', unreturned: 'Unreturned Overlord',
    crownless_executioner: 'Royal Executioner of Old', king_malrec: 'Underground King', wingless_seraph: 'Fallen Seraph', ivory_dragon: 'Last Dragon',
  };
  const BOSS_TITLES = { varric: 'Awakened Warrior' };
  // the three starters' titles grow with their rank (one to five stars)
  const EVOLVE = {
    ronan: ['Basic Hero', 'Trained Swordsman', 'Elite Swordsman', 'Awakened Hero', 'Sword Monarch'],
    lys:   ['Powerless Mage', 'Apprentice Mage', 'Battle Mage', 'Archmage', 'Magic Sovereign'],
    baird: ['Weak Knight', 'Armored Knight', 'Elite Guardian', 'Divine Guardian', 'Immortal Fortress'],
  };
  const PHASE_TITLES = { 'The Unreturned': 'Unreturned — Ascended Form' };
  function retitle(D, title) {
    if (!D || !title || D.trueName) return;
    D.trueName = D.name;
    for (const k of ['title', 'title2', 'title3']) if (D[k] === D.name) D[k] = k === 'title3' && PHASE_TITLES[D.name] ? PHASE_TITLES[D.name] : title;
    D.name = title;
  }
  for (const id in PARTY) retitle(PARTY[id], TITLES[id]);
  for (const id in FOES) retitle(FOES[id], TITLES[id]);
  for (const id in BOSSES) retitle(BOSSES[id], BOSS_TITLES[id] || TITLES[id]);
  for (const [D, id] of [[GUARDIAN, 'guardian'], [ARCHIVIST, 'archivist'], [COLLECTOR, 'collector'], [UNRETURNED, 'unreturned']]) retitle(D, TITLES[id]);
  retitle(VARRIC, BOSS_TITLES.varric);
  // descriptions and tells that name a hero read the name they go by now
  const NAMED = /\b(Ronan|Lys|Baird|Selene|Varric)\b/g, BY = { Ronan: 'ronan', Lys: 'lys', Baird: 'baird', Selene: 'selene', Varric: 'varric' };
  const shown = t => typeof t === 'string' ? t.replace(NAMED, n => PARTY[BY[n]].name) : t;
  for (const T of [ACTIONS, MOVES]) for (const k in T) for (const f of ['desc', 'tell']) {
    const raw = T[k][f];
    if (!raw || !(Array.isArray(raw) ? raw.some(l => NAMED.test(l) || (NAMED.lastIndex = 0)) : (NAMED.lastIndex = 0, NAMED.test(raw)))) { NAMED.lastIndex = 0; continue; }
    NAMED.lastIndex = 0;
    Object.defineProperty(T[k], f, { get: () => Array.isArray(raw) ? raw.map(shown) : shown(raw), set: v => { delete T[k][f]; T[k][f] = v; }, enumerable: true, configurable: true });
  }
  // a hero's shown name at a rank (stars 1–5)
  const titleAt = (id, stars) => EVOLVE[id] ? EVOLVE[id][Math.max(1, Math.min(5, stars | 0 || 1)) - 1] : (PARTY[id] && PARTY[id].name);
  function setRank(id, stars) { if (EVOLVE[id] && PARTY[id]) PARTY[id].name = titleAt(id, stars); }

  const api = { TITLES, EVOLVE, titleAt, setRank, STA, staOf, actOf, actEntries, GROWTH, carryOut, REST, OWN, GROW, grown, fallen, rng, PARTY, ACTIONS, ITEMS, MOVES, VARRIC, GUARDIAN, ARCHIVIST, COLLECTOR, UNRETURNED, BOSSES, WARD, SKYFORM, FOES, bossOf, foeOf, guarded, create, nextActor, preview, beginTurn, endTurn, available, canUse,
    planPlayer, estimate, applyPlayerHit, finishPlayerAction, useItem, planEnemy, applyEnemyHit, finishEnemyAction, counterHit,
    enterPhase2, autoChoice, alive };
  if (typeof module !== 'undefined' && module.exports) module.exports = api; else root.Battle = api;
})(this);
