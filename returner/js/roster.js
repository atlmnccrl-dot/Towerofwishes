/* The roster beyond the first four: who each unit is, what they start with, and their actions.
 * Pure data (no DOM); battle.js folds it into its PARTY and ACTIONS tables.
 *
 * The 36 names, roles and regions are the author's (docs/EXPANSION.md, approved 2026-12-13).
 * Every action name, pip name, number and effect below is a PROPOSAL awaiting the author. */
(function (root) {
  'use strict';

  // what a role starts with at level 12 (the first four's reference values set the scale)
  const ROLE = {
    blade:    { name: 'Blade',    hp: 380, sp: 70,  maxSp: 100, atk: 50, mag: 18, def: 21, spd: 11.6, pipOn: 'parry' },
    vanguard: { name: 'Vanguard', hp: 500, sp: 56,  maxSp: 100, atk: 41, mag: 12, def: 34, spd: 8.8,  pipOn: 'hurt' },
    seer:     { name: 'Seer',     hp: 310, sp: 120, maxSp: 140, atk: 16, mag: 54, def: 15, spd: 10.6, pipOn: 'allyHurt' },
    warden:   { name: 'Warden',   hp: 350, sp: 120, maxSp: 150, atk: 30, mag: 42, def: 20, spd: 10.2, pipOn: 'aid' },
    shade:    { name: 'Shade',    hp: 335, sp: 84,  maxSp: 120, atk: 46, mag: 24, def: 17, spd: 12.8, pipOn: 'dodge' },
    ranger:   { name: 'Ranger',   hp: 330, sp: 80,  maxSp: 110, atk: 49, mag: 20, def: 17, spd: 11.4, pipOn: 'open' },
  };
  // how a hero earns the diamonds a technique needs, besides the basic attack (shown on the unit's page)
  const PIP_RULE = {
    parry: 'a parry', hurt: 'taking a hit', allyHurt: 'a heavy blow on the party', aid: 'healing or shielding',
    dodge: 'a dodge', open: 'hitting a broken or marked foe',
  };

  const UNITS = {}, ACTIONS = {};
  const REGION_ORDER = ['courtyard', 'ruins', 'archive', 'emberfall', 'marsh', 'abbey', 'vesper', 'steppe', 'crown', 'isles', 'throne'];

  /* unit(id, name, role, region, what, pipName, tweak, actions)
   * actions: [attack, skill, skill, skill, technique], each [key, name, fields] */
  function unit(id, name, role, region, what, pipName, tweak, acts) {
    const R = ROLE[role], u = Object.assign({ name, lv: 12, pips: 0, pipName, unitRole: role, region }, R, tweak || {});
    u.roleName = R.name; delete u.name; u.name = name;
    const tech = acts[4];
    u.role = what + ' — ' + tech[1];
    UNITS[id] = u;
    acts.forEach((a, i) => {
      const [key, nm, f] = a;
      const base = i === 0 ? { menu: 'attack', pip: role === 'vanguard' ? 0 : 1 } : i === 4 ? { menu: 'techniques', pipCost: 3, ult: true } : { menu: 'skills' };
      const act = Object.assign({ name: nm, owner: id, kind: 'phys', target: 'enemy' }, base, f);
      if (act.target !== 'enemy') act.kind = 'support';
      ACTIONS[key] = act;
    });
  }
  const mag = o => Object.assign({ kind: 'mag' }, o);
  const self = o => Object.assign({ target: 'self' }, o);
  const ally = o => Object.assign({ target: 'ally' }, o);
  const party = o => Object.assign({ target: 'party' }, o);

  // ---- the Courtyard ---------------------------------------------------------------------------
  unit('isolde', 'Isolde', 'blade', 'courtyard', 'Glaive-bearer', 'Guard', { hp: 396, spd: 11.2 }, [
    ['glaive_sweep', 'Glaive Sweep', { pow: 0.95, brk: 10, sweep: true }],
    ['crescent_guard', 'Crescent Guard', self({ sp: 16, bulwark: true })],
    ['moonpiercer', 'Moonpiercer', { sp: 22, pow: 1.5, brk: 20, pierces: true }],
    ['old_guards_oath', 'Old Guard’s Oath', party({ sp: 24, buff: { atk: 0.2, turns: 2 } })],
    ['moonfall', 'Moonfall', { pow: 0.7, hits: 5, brk: 8, vsBroken: 1.4 }],
  ]);
  unit('fenn', 'Fenn', 'warden', 'courtyard', 'Banner-bearer', 'Colours', { hp: 320, spd: 10.8 }, [
    ['spear_jab', 'Spear Jab', { pow: 0.8, brk: 8 }],
    ['rally', 'Rally', party({ sp: 20, buff: { atk: 0.2, turns: 2 } })],
    ['bandage', 'Bandage', ally({ sp: 22, heal: 190, cleanse: true })],
    ['stand_fast', 'Stand Fast', party({ sp: 24, barrier: 90 })],
    ['kings_colours', 'The King’s Colours', party({ healParty: 220, buff: { atk: 0.25, turns: 3 }, haste: 15 })],
  ]);
  unit('odile', 'Odile', 'ranger', 'courtyard', 'Deserter', 'Bolt', {}, [
    ['bolt', 'Bolt', { pow: 0.95, brk: 8, ranged: true }],
    ['pinning_shot', 'Pinning Shot', { sp: 18, pow: 0.6, brk: 6, delay: 30, ranged: true }],
    ['barbed_bolt', 'Barbed Bolt', { sp: 20, pow: 0.7, brk: 6, burn: [3, 0.35], burnName: 'Bleeding', ranged: true }],
    ['volley', 'Volley', { sp: 26, pow: 1.1, brk: 14, sweep: true, ranged: true }],
    ['last_bolt', 'Last Bolt', { pow: 2.8, brk: 40, ranged: true, pierces: true, vsBroken: 1.3 }],
  ]);

  // ---- the Drowned Ruins -------------------------------------------------------------------------
  unit('corin', 'Corin', 'vanguard', 'ruins', 'Anchorman', 'Weight', { hp: 520, atk: 44, spd: 8.4 }, [
    ['anchor_swing', 'Anchor Swing', { pow: 0.95, brk: 18 }],
    ['hold_the_line', 'Hold the Line', self({ sp: 14, intercept: true })],
    ['undertow_pull', 'Undertow', { sp: 22, pow: 1.1, brk: 22, delay: 20, sweep: true, ranged: true }],
    ['barnacle_hide', 'Barnacle Hide', self({ sp: 18, barrierSelf: 180 })],
    ['dead_weight', 'Dead Weight', { pow: 2.5, brk: 45, delay: 25, bulwark: true }],
  ]);
  unit('wren', 'Wren', 'warden', 'ruins', 'Tide-singer', 'Verse', {}, [
    ['shell_note', 'Shell Note', mag({ pow: 0.85, brk: 6, ranged: true })],
    ['mending_tide', 'Mending Tide', ally({ sp: 26, heal: 200, cleanse: true })],
    ['low_tide', 'Low Tide', mag({ sp: 20, pow: 0.4, brk: 4, weaken: 2, delay: 15 })],
    ['chorus', 'Chorus', party({ sp: 30, healParty: 120 })],
    ['flood_hymn', 'Flood Hymn', party({ healParty: 260, spGift: 20, cleanse: true })],
  ]);
  unit('sable', 'Sable', 'ranger', 'ruins', 'Harpooner', 'Line', { atk: 51, spd: 11.0 }, [
    ['harpoon_throw', 'Harpoon Throw', { pow: 0.95, brk: 9, ranged: true }],
    ['reel_in', 'Reel In', { sp: 18, pow: 0.7, brk: 12, mark: 2, ranged: true }],
    ['barbed_head', 'Barbed Head', { sp: 22, pow: 1.45, brk: 16, pierces: true, ranged: true }],
    ['net_of_lines', 'Net of Lines', { sp: 24, pow: 0.9, brk: 10, sweep: true, delay: 12, ranged: true }],
    ['deep_line', 'Deep Line', { pow: 0.85, hits: 3, brk: 12, ranged: true, severs: true }],
  ]);

  // ---- the Hollow Archive ---------------------------------------------------------------------------
  unit('quill', 'Quill', 'seer', 'archive', 'Runaway scribe', 'Ink', {}, [
    ['ink_dart', 'Ink Dart', mag({ pow: 0.95, brk: 6, shatters: 1, ranged: true })],
    ['blot', 'Blot', mag({ sp: 20, pow: 0.5, brk: 4, weaken: 2, burn: [3, 0.3], burnName: 'Inked' })],
    ['redact', 'Redact', mag({ sp: 24, pow: 0.8, brk: 8, severs: true })],
    ['margin_note', 'Margin Note', mag({ sp: 22, pow: 0.35, brk: 4, mark: 3, ranged: true })],
    ['final_draft', 'Final Draft', mag({ pow: 1.0, hits: 3, brk: 10, delay: 20 })],
  ]);
  unit('thessaly', 'Thessaly', 'shade', 'archive', 'Freed Reader', 'Link', {}, [
    ['page_knife', 'Page Knife', { pow: 0.9, brk: 8 }],
    ['slip_the_chain', 'Slip the Chain', self({ sp: 16, moonstep: true })],
    ['chain_snare', 'Chain Snare', { sp: 20, pow: 0.5, brk: 6, delay: 34, ranged: true }],
    ['read_ahead', 'Read Ahead', self({ sp: 22, buff: { atk: 0.3, turns: 2 }, haste: 20 })],
    ['unbound', 'Unbound', { pow: 0.55, hits: 6, brk: 6, brkScale: 0.8 }],
  ]);
  unit('bram', 'Bram', 'warden', 'archive', 'Lamplighter', 'Wick', { hp: 372, spd: 9.6 }, [
    ['pole_tap', 'Pole Tap', { pow: 0.8, brk: 10 }],
    ['lamplight', 'Lamplight', party({ sp: 24, barrier: 100 })],
    ['warm_hands', 'Warm Hands', ally({ sp: 24, heal: 200 })],
    ['trim_the_wick', 'Trim the Wick', party({ sp: 18, spGift: 12, cleanse: true })],
    ['last_lamp', 'Last Lamp', party({ reviveAll: 0.4, healParty: 150 })],
  ]);

  // ---- Emberfall ------------------------------------------------------------------------------------
  unit('hale', 'Hale', 'blade', 'emberfall', 'Forge-smith', 'Heat', { hp: 420, atk: 52, spd: 10.4 }, [
    ['hammer_blow', 'Hammer Blow', { pow: 1.0, brk: 14 }],
    ['temper', 'Temper', self({ sp: 18, buff: { atk: 0.3, turns: 2 } })],
    ['slag_strike', 'Slag Strike', { sp: 22, pow: 1.3, brk: 18, burn: [2, 0.4], burnName: 'Burning' }],
    ['quench', 'Quench', { sp: 24, pow: 1.1, brk: 30, weaken: 2 }],
    ['anvil_song', 'Anvil Song', { pow: 0.9, hits: 3, brk: 16, vsBroken: 1.5 }],
  ]);
  unit('cindra', 'Cindra', 'blade', 'emberfall', 'Brand-dancer', 'Ember', { hp: 352, spd: 12.4 }, [
    ['brand_flick', 'Brand Flick', { pow: 0.9, brk: 8 }],
    ['twin_brands', 'Twin Brands', { sp: 18, pow: 0.75, hits: 2, brk: 9, burn: [2, 0.3], burnName: 'Burning' }],
    ['cinder_step', 'Cinder Step', self({ sp: 16, moonstep: true })],
    ['fan_the_flames', 'Fan the Flames', { sp: 22, pow: 1.0, brk: 10, sweep: true, burn: [2, 0.3], burnName: 'Burning' }],
    ['wildfire', 'Wildfire', { pow: 0.5, hits: 6, brk: 6, burn: [3, 0.5], burnName: 'Burning' }],
  ]);
  unit('ottoline', 'Ottoline', 'seer', 'emberfall', 'Tinker', 'Spring', {}, [
    ['owl_peck', 'Owl Peck', mag({ pow: 0.95, brk: 6, shatters: 1, ranged: true })],
    ['overwind', 'Overwind', ally({ sp: 20, haste: 30, buff: { atk: 0.2, turns: 2 } })],
    ['spark_coil', 'Spark Coil', mag({ sp: 24, pow: 1.25, brk: 12, delay: 14 })],
    ['scatter_gears', 'Scatter Gears', mag({ sp: 26, pow: 0.95, brk: 12, sweep: true })],
    ['clockwork_flight', 'Clockwork Flight', mag({ pow: 0.7, hits: 4, brk: 9, mark: 2 })],
  ]);
  unit('garrick', 'Garrick', 'vanguard', 'emberfall', 'Slag-wall', 'Slag', { def: 37, spd: 8.4 }, [
    ['shield_shove', 'Shield Shove', { pow: 0.9, brk: 18 }],
    ['stand_behind_me', 'Stand Behind Me', self({ sp: 14, intercept: true })],
    ['slag_crust', 'Slag Crust', party({ sp: 20, barrier: 90 })],
    ['hot_iron', 'Hot Iron', { sp: 22, pow: 1.2, brk: 24, burn: [2, 0.35], burnName: 'Burning' }],
    ['molten_bulwark', 'Molten Bulwark', { pow: 2.4, brk: 42, bulwark: true, barrier: 120 }],
  ]);
  unit('pip', 'Pip', 'shade', 'emberfall', 'Bellows-boy', 'Fuse', { hp: 300, spd: 13.2 }, [
    ['firecracker', 'Firecracker', { pow: 0.88, brk: 8, ranged: true }],
    ['smoke_pop', 'Smoke Pop', self({ sp: 16, moonstep: true })],
    ['sparkler', 'Sparkler', { sp: 18, pow: 0.5, brk: 4, mark: 2, ranged: true }],
    ['string_of_nine', 'String of Nine', { sp: 24, pow: 0.42, hits: 4, brk: 8, delay: 10, ranged: true }],
    ['whole_box', 'Whole Box', { pow: 1.9, brk: 30, sweep: true, ranged: true, burn: [2, 0.4], burnName: 'Burning' }],
  ]);

  // ---- the Mirror Marsh -----------------------------------------------------------------------------
  unit('nettle', 'Nettle', 'shade', 'marsh', 'Poisoner', 'Dose', {}, [
    ['nicked_vein', 'Nicked Vein', { pow: 0.88, brk: 8, burn: [2, 0.25], burnName: 'Poisoned' }],
    ['vanish_in_mist', 'Vanish in Mist', self({ sp: 16, moonstep: true })],
    ['numbing_draught', 'Numbing Draught', { sp: 20, pow: 0.4, brk: 4, weaken: 3, delay: 16, ranged: true }],
    ['witchs_brew', 'Witch’s Brew', { sp: 24, pow: 0.6, brk: 6, burn: [4, 0.5], burnName: 'Poisoned', ranged: true }],
    ['slow_death', 'Slow Death', { pow: 0.5, hits: 5, brk: 6, burn: [4, 0.7], burnName: 'Poisoned', brkScale: 0.6 }],
  ]);
  unit('brannoch', 'Brannoch', 'vanguard', 'marsh', 'Ferryman', 'Toll', { hp: 530 }, [
    ['pole_shove', 'Pole Shove', { pow: 0.9, brk: 18 }],
    ['take_my_place', 'Take My Place', self({ sp: 14, intercept: true })],
    ['push_off', 'Push Off', { sp: 20, pow: 1.0, brk: 20, delay: 30 }],
    ['lanterns_lee', 'Lantern’s Lee', party({ sp: 22, barrier: 100 })],
    ['far_shore', 'Far Shore', { pow: 2.3, brk: 40, delay: 30, bulwark: true }],
  ]);
  unit('liesel', 'Liesel', 'seer', 'marsh', 'Mirror-mage', 'Glass', {}, [
    ['glint', 'Glint', mag({ pow: 0.95, brk: 6, shatters: 1, ranged: true })],
    ['reflect', 'Reflect', party({ sp: 22, barrier: 110 })],
    ['cracked_glass', 'Cracked Glass', mag({ sp: 20, pow: 0.5, brk: 4, weaken: 2, mark: 2 })],
    ['shatter', 'Shatter', mag({ sp: 26, pow: 1.35, brk: 20, severs: true })],
    ['other_face', 'Other Face', mag({ pow: 2.6, brk: 30, pierces: true })],
  ]);
  unit('dagny', 'Dagny', 'vanguard', 'marsh', 'Toad-knight', 'Croak', { hp: 540, spd: 9.2 }, [
    ['lance_poke', 'Lance Poke', { pow: 0.92, brk: 16 }],
    ['tongue_lash', 'Tongue Lash', { sp: 18, pow: 0.7, brk: 8, delay: 28, ranged: true }],
    ['squat', 'Squat', self({ sp: 14, intercept: true })],
    ['belly_flop', 'Belly Flop', { sp: 24, pow: 1.2, brk: 26, sweep: true, ranged: true }],
    ['great_leap', 'Great Leap', { pow: 2.6, brk: 46, bulwark: true }],
  ]);
  unit('moss', 'Moss', 'warden', 'marsh', 'Marsh healer', 'Reed', {}, [
    ['reed_switch', 'Reed Switch', { pow: 0.8, brk: 8 }],
    ['poultice', 'Poultice', ally({ sp: 22, heal: 210, cleanse: true })],
    ['marsh_mist', 'Marsh Mist', party({ sp: 24, barrier: 95 })],
    ['bitter_root', 'Bitter Root', ally({ sp: 20, buff: { atk: 0.3, turns: 2 } })],
    ['reed_song', 'Reed Song', party({ healParty: 240, reviveAll: 0.3 })],
  ]);

  // ---- the Winter Abbey -----------------------------------------------------------------------------
  unit('anwen', 'Sister Anwen', 'warden', 'abbey', 'Bell-sister', 'Peal', { hp: 366, def: 23 }, [
    ['bell_strike', 'Bell Strike', { pow: 0.85, brk: 12 }],
    ['vespers', 'Vespers', ally({ sp: 24, heal: 210 })],
    ['sanctuary', 'Sanctuary', party({ sp: 26, barrier: 110 })],
    ['toll', 'Toll', mag({ sp: 22, pow: 0.6, brk: 10, delay: 26 })],
    ['silent_peal', 'Silent Peal', party({ healParty: 230, barrier: 100 })],
  ]);
  unit('tolliver', 'Tolliver', 'ranger', 'abbey', 'Wolf-hunter', 'Arrow', {}, [
    ['loose', 'Loose', { pow: 0.97, brk: 8, ranged: true }],
    ['hunters_mark', 'Hunter’s Mark', { sp: 18, pow: 0.35, brk: 4, mark: 3, ranged: true }],
    ['broadhead', 'Broadhead', { sp: 22, pow: 1.5, brk: 16, pierces: true, ranged: true }],
    ['hail_of_arrows', 'Hail of Arrows', { sp: 26, pow: 1.05, brk: 12, sweep: true, ranged: true }],
    ['winter_hunt', 'Winter Hunt', { pow: 0.75, hits: 4, brk: 10, ranged: true, vsBroken: 1.4 }],
  ]);
  unit('edda', 'Edda', 'seer', 'abbey', 'Ice-skald', 'Rime', {}, [
    ['frost_shard', 'Frost Shard', mag({ pow: 0.95, brk: 6, shatters: 1, ranged: true })],
    ['rime', 'Rime', mag({ sp: 20, pow: 0.45, brk: 4, delay: 34 })],
    ['icicle_rain', 'Icicle Rain', mag({ sp: 26, pow: 1.0, brk: 12, sweep: true })],
    ['saga_of_iron', 'Saga of Iron', party({ sp: 22, buff: { atk: 0.2, turns: 2 } })],
    ['long_winter', 'Long Winter', mag({ pow: 1.9, brk: 26, delay: 40, weaken: 3, sweep: true })],
  ]);
  unit('osk', 'Brother Osk', 'blade', 'abbey', 'Censer-brother', 'Ash', { hp: 430, spd: 10.2 }, [
    ['censer_swing', 'Censer Swing', { pow: 1.0, brk: 12 }],
    ['incense_cloud', 'Incense Cloud', { sp: 20, pow: 0.5, brk: 6, weaken: 3, sweep: true, ranged: true }],
    ['chain_whirl', 'Chain Whirl', { sp: 22, pow: 0.7, hits: 2, brk: 12 }],
    ['penance', 'Penance', self({ sp: 16, hpCost: 0.15, buff: { atk: 0.4, turns: 2 } })],
    ['smoke_and_ash', 'Smoke and Ash', { pow: 0.85, hits: 4, brk: 12, weaken: 2 }],
  ]);
  unit('lumi', 'Lumi', 'shade', 'abbey', 'Snow-fox spirit', 'Tail', { hp: 318, mag: 40, spd: 13.4 }, [
    ['fox_bite', 'Bite', { pow: 0.9, brk: 8 }],
    ['snow_veil', 'Snow Veil', self({ sp: 14, moonstep: true })],
    ['foxfire', 'Foxfire', mag({ sp: 20, pow: 1.1, brk: 10, burn: [2, 0.35], burnName: 'Frostbitten', ranged: true })],
    ['trickster', 'Trickster', { sp: 20, pow: 0.45, brk: 4, delay: 22, mark: 2 }],
    ['nine_tails', 'Nine Tails', { pow: 0.46, hits: 7, brk: 5, brkScale: 0.8 }],
  ]);

  // ---- Port Vesper ----------------------------------------------------------------------------------
  unit('jory', 'Jory', 'blade', 'vesper', 'Duellist', 'Flourish', { spd: 12.0 }, [
    ['cut_and_thrust', 'Cut and Thrust', { pow: 1.0, brk: 9 }],
    ['riposte', 'Riposte', self({ sp: 16, moonstep: true })],
    ['feint', 'Feint', { sp: 18, pow: 0.8, brk: 10, mark: 2 }],
    ['boarding_action', 'Boarding Action', { sp: 24, pow: 0.78, hits: 2, brk: 12, pierces: true }],
    ['dead_reckoning', 'Dead Reckoning', { pow: 0.66, hits: 6, brk: 8, vsBroken: 1.35 }],
  ]);
  unit('marisol', 'Marisol', 'ranger', 'vesper', 'Gunner', 'Powder', { atk: 52, spd: 10.8 }, [
    ['shot', 'Shot', { pow: 1.0, brk: 9, ranged: true }],
    ['grapeshot', 'Grapeshot', { sp: 24, pow: 1.05, brk: 14, sweep: true, ranged: true }],
    ['called_shot', 'Called Shot', { sp: 22, pow: 1.55, brk: 14, pierces: true, ranged: true }],
    ['smoke_and_thunder', 'Smoke and Thunder', { sp: 20, pow: 0.5, brk: 6, delay: 24, weaken: 2, ranged: true }],
    ['broadside', 'Broadside', { pow: 2.2, brk: 36, sweep: true, ranged: true, pierces: true }],
  ]);
  unit('tam', 'Old Tam', 'vanguard', 'vesper', 'Old fisherman', 'Knot', { hp: 480, spd: 9.0 }, [
    ['trident_jab', 'Trident Jab', { pow: 0.92, brk: 17 }],
    ['cast_net', 'Cast Net', { sp: 20, pow: 0.5, brk: 6, delay: 34, sweep: true, ranged: true }],
    ['sea_legs', 'Sea Legs', self({ sp: 14, intercept: true })],
    ['gaff', 'Gaff', { sp: 22, pow: 1.25, brk: 26, severs: true }],
    ['full_net', 'Full Net', { pow: 2.2, brk: 40, delay: 30, sweep: true, bulwark: true }],
  ]);
  unit('pearl', 'Pearl', 'seer', 'vesper', 'Sea-witch', 'Pearl', {}, [
    ['brine_bolt', 'Brine Bolt', mag({ pow: 0.95, brk: 6, shatters: 1, ranged: true })],
    ['riptide', 'Riptide', mag({ sp: 24, pow: 1.3, brk: 14, delay: 16 })],
    ['sea_hex', 'Sea Hex', mag({ sp: 20, pow: 0.45, brk: 4, weaken: 3, mark: 2 })],
    ['black_pearl', 'Black Pearl', mag({ sp: 26, pow: 0.7, brk: 6, burn: [4, 0.5], burnName: 'Drowning' })],
    ['drowned_moon', 'Drowned Moon', mag({ pow: 2.0, brk: 28, sweep: true, weaken: 2 })],
  ]);
  unit('kit', 'Kit', 'shade', 'vesper', 'Cabin-girl', 'Hook', { hp: 312, spd: 13.0 }, [
    ['hook_swipe', 'Hook Swipe', { pow: 0.9, brk: 8 }],
    ['up_the_rigging', 'Up the Rigging', self({ sp: 14, moonstep: true })],
    ['trip_line', 'Trip Line', { sp: 18, pow: 0.5, brk: 6, delay: 30 }],
    ['pickpocket', 'Pickpocket', { sp: 10, pow: 0.6, brk: 6, spSelf: 28 }],
    ['rigging_run', 'Rigging Run', { pow: 0.5, hits: 6, brk: 7, delay: 20 }],
  ]);

  // ---- the Starless Steppe --------------------------------------------------------------------------
  unit('asha', 'Asha', 'blade', 'steppe', 'Sabre rider', 'Stride', { spd: 12.2 }, [
    ['sabre_cut', 'Sabre Cut', { pow: 1.0, brk: 9 }],
    ['riding_slash', 'Riding Slash', { sp: 18, pow: 1.35, brk: 14 }],
    ['dust_devil', 'Dust Devil', { sp: 22, pow: 0.95, brk: 10, sweep: true }],
    ['war_cry', 'War Cry', self({ sp: 18, buff: { atk: 0.3, turns: 2 }, haste: 20 })],
    ['red_wind', 'Red Wind', { pow: 0.7, hits: 5, brk: 9, vsBroken: 1.4 }],
  ]);
  unit('temur', 'Temur', 'ranger', 'steppe', 'Horse-archer', 'Quiver', { hp: 360, spd: 12.0 }, [
    ['parting_shot', 'Parting Shot', { pow: 0.97, brk: 8, ranged: true }],
    ['ride_down', 'Ride Down', { sp: 22, pow: 1.3, brk: 22 }],
    ['whistling_arrow', 'Whistling Arrow', { sp: 18, pow: 0.4, brk: 4, mark: 3, delay: 10, ranged: true }],
    ['circling_fire', 'Circling Fire', { sp: 26, pow: 0.55, hits: 3, brk: 8, ranged: true }],
    ['thunder_of_hooves', 'Thunder of Hooves', { pow: 2.3, brk: 36, sweep: true }],
  ]);
  unit('bao', 'Bao', 'warden', 'steppe', 'War-drummer', 'Beat', { hp: 400, spd: 9.8 }, [
    ['drum_thump', 'Drum Thump', { pow: 0.8, brk: 14, ranged: true }],
    ['quick_march', 'Quick March', party({ sp: 22, haste: 18 })],
    ['war_beat', 'War Beat', party({ sp: 24, buff: { atk: 0.22, turns: 2 } })],
    ['steady_beat', 'Steady Beat', party({ sp: 24, healParty: 110 })],
    ['marching_beat', 'Marching Beat', party({ haste: 30, buff: { atk: 0.3, turns: 3 }, healParty: 120 })],
  ]);
  unit('ilsabet', 'Ilsabet', 'warden', 'steppe', 'Field surgeon', 'Suture', { spd: 10.6 }, [
    ['lancet', 'Lancet', { pow: 0.85, brk: 8 }],
    ['stitch', 'Stitch', ally({ sp: 22, heal: 230, cleanse: true })],
    ['smelling_salts', 'Smelling Salts', ally({ sp: 26, revive: 0.35 })],
    ['triage', 'Triage', party({ sp: 28, healParty: 130 })],
    ['second_wind', 'Second Wind', party({ reviveAll: 0.5, healParty: 200, cleanse: true })],
  ]);
  unit('goran', 'Goran', 'vanguard', 'steppe', 'Tower-shield', 'Stone', { hp: 560, def: 38, spd: 8.0 }, [
    ['shield_ram', 'Shield Ram', { pow: 0.92, brk: 18 }],
    ['wall', 'Wall', self({ sp: 14, intercept: true })],
    ['brace', 'Brace', party({ sp: 20, barrier: 100 })],
    ['crushing_advance', 'Crushing Advance', { sp: 24, pow: 1.25, brk: 28, sweep: true, ranged: true }],
    ['last_wall', 'Last Wall', { pow: 2.2, brk: 40, bulwark: true, barrier: 150 }],
  ]);

  // ---- the Black Crown (Chapter Nine; names and roles from the expansion brief; every move is a PROPOSAL) ----
  unit('vael', 'Vael', 'blade', 'crown', 'The Oathbreaker', 'Oath', { spd: 11.8 }, [
    ['broken_oath', 'Broken Oath', { pow: 1.0, brk: 10 }],
    ['chain_lash', 'Chain Lash', { sp: 18, pow: 0.55, hits: 2, brk: 10, delay: 12 }],
    ['prisoners_rage', 'Prisoner’s Rage', self({ sp: 18, buff: { atk: 0.35, turns: 2 } })],
    ['vael_unbound', 'Unbound', { sp: 24, pow: 1.4, brk: 16, vsBroken: 1.4 }],
    ['oath_of_none', 'Oath of None', { pow: 0.62, hits: 5, brk: 9, vsBroken: 1.4 }],
  ]);
  unit('soren', 'Soren', 'vanguard', 'crown', 'Deserted executioner', 'Block', { hp: 540, def: 34, spd: 8.6 }, [
    ['headsman', 'Headsman’s Chop', { pow: 0.98, brk: 20 }],
    ['stand_between', 'Stand Between', self({ sp: 14, intercept: true })],
    ['torn_mark', 'Torn Mark', { sp: 20, pow: 0.5, brk: 6, weaken: 3 }],
    ['wide_swing', 'Wide Swing', { sp: 24, pow: 1.15, brk: 26, sweep: true, ranged: true }],
    ['last_sentence', 'Last Sentence', { pow: 2.3, brk: 42, bulwark: true, barrier: 140 }],
  ]);
  unit('astrid', 'Astrid', 'ranger', 'crown', 'Monster hunter', 'Trophy', { hp: 360, spd: 11.8 }, [
    ['hunters_shot', 'Hunter’s Shot', { pow: 0.97, brk: 8, ranged: true }],
    ['tracking', 'Tracking', { sp: 16, pow: 0.4, brk: 4, mark: 3, ranged: true }],
    ['barbed_arrow', 'Barbed Arrow', { sp: 22, pow: 0.7, brk: 8, burn: [3, 0.4], burnName: 'Bleeding', ranged: true }],
    ['twin_draw', 'Twin Draw', { sp: 24, pow: 0.6, hits: 3, brk: 8, ranged: true }],
    ['the_kill', 'The Kill', { pow: 2.4, brk: 34, ranged: true, vsBroken: 1.3 }],
  ]);

  // ---- the Exiled Isles (Chapter Ten; names and roles from the expansion brief; every move is a PROPOSAL) ----
  unit('seraphine', 'Seraphine', 'warden', 'isles', 'Fallen guardian', 'Lantern', { spd: 10.4 }, [
    ['lantern_strike', 'Lantern Strike', { pow: 0.85, brk: 8, ranged: true }],
    ['dim_halo', 'Dim Halo', ally({ sp: 22, heal: 240, cleanse: true })],
    ['lantern_light', 'Lantern Light', party({ sp: 26, healParty: 130 })],
    ['last_grace', 'Last Grace', ally({ sp: 26, revive: 0.4 })],
    ['halo_rekindled', 'Halo Rekindled', party({ reviveAll: 0.5, healParty: 210, cleanse: true })],
  ]);
  unit('aerion', 'Aerion', 'vanguard', 'isles', 'Last dragon rider', 'Scale', { hp: 520, def: 34, spd: 9.4 }, [
    ['fang_lance', 'Fang Lance', { pow: 0.95, brk: 18 }],
    ['scale_guard', 'Scale Guard', self({ sp: 14, intercept: true })],
    ['riders_wall', 'Rider’s Wall', party({ sp: 20, barrier: 110 })],
    ['skyfall', 'Skyfall', { sp: 24, pow: 1.3, brk: 28 }],
    ['dragon_dive', 'Dragon Dive', { pow: 2.3, brk: 40, sweep: true, bulwark: true, barrier: 140 }],
  ]);
  unit('iona', 'Iona', 'seer', 'isles', 'Heir of the isles', 'Pearl', {}, [
    ['pearl_light', 'Pearl Light', mag({ pow: 0.95, brk: 6, shatters: 1, ranged: true })],
    ['tide_sigil', 'Tide Sigil', mag({ sp: 22, pow: 1.2, brk: 12, delay: 18 })],
    ['sea_glass', 'Sea Glass', mag({ sp: 24, pow: 0.95, brk: 10, sweep: true })],
    ['old_song', 'Old Song', party({ sp: 22, buff: { atk: 0.2, turns: 2 } })],
    ['the_lost_isles', 'The Lost Isles', mag({ pow: 2.0, brk: 28, sweep: true, weaken: 2 })],
  ]);

  // ---- the Moon-Throne ------------------------------------------------------------------------------
  unit('lume', 'Lume', 'seer', 'throne', 'Lantern Bearer', 'Memory', {}, [
    ['lantern_flare', 'Lantern Flare', mag({ pow: 0.95, brk: 6, shatters: 1, ranged: true })],
    ['give_back', 'Give Back', party({ sp: 22, spGift: 22 })],
    ['remembered_light', 'Remembered Light', mag({ sp: 26, pow: 1.3, brk: 14, pierces: true })],
    ['hush', 'Hush', mag({ sp: 20, pow: 0.45, brk: 4, delay: 28, weaken: 2 })],
    ['what_was_taken', 'What Was Taken', mag({ pow: 2.4, brk: 30, pierces: true, healParty: 100 })],
  ]);
  unit('aubrey', 'Ser Aubrey', 'vanguard', 'throne', 'Hollow Knight', 'Oath', { atk: 45 }, [
    ['broken_sword', 'Broken Sword', { pow: 0.95, brk: 16 }],
    ['shield_the_living', 'Shield the Living', self({ sp: 14, intercept: true })],
    ['grave_thrust_a', 'Grave Thrust', { sp: 22, pow: 1.4, brk: 22, pierces: true }],
    ['hollow_guard', 'Hollow Guard', self({ sp: 20, barrierSelf: 200, bulwark: true })],
    ['one_more_return', 'One More Return', { pow: 2.3, brk: 40, bulwark: true, healSelf: 0.4 }],
  ]);

  // the first four, for the roster's pages (their numbers live in battle.js)
  const FIRST = { ronan: { unitRole: 'blade', region: 'courtyard', pipOn: 'parry' }, lys: { unitRole: 'seer', region: 'courtyard', pipOn: 'allyHurt' },
    baird: { unitRole: 'vanguard', region: 'courtyard', pipOn: 'hurt' }, selene: { unitRole: 'shade', region: 'ruins', pipOn: 'dodge' } };

  // ---- what an action does, in words (no flavour text: only its effects) ------------------------------
  const powWord = p => p >= 2 ? 'crushing' : p >= 1.25 ? 'heavy' : p >= 0.85 ? 'moderate' : p >= 0.55 ? 'light' : 'slight';
  function describe(act) {
    const L = [];
    if (act.target === 'enemy') {
      const n = act.hits || 1, kind = act.kind === 'mag' ? 'magic ' : '';
      L.push((n > 1 ? '{' + n + '} ' + kind + 'hits, {' + powWord(act.pow) + '} each' : '{' + powWord(act.pow).replace(/^./, c => c.toUpperCase()) + '} ' + kind + 'damage') + (act.sweep ? ', to {every} foe' : '') + '.');
      const x = [];
      if (act.brk >= 28) x.push('{Crushing} Break'); else if (act.brk >= 15) x.push('{Heavy} Break');
      if (act.pierces) x.push('cuts through {wards}');
      if (act.severs) x.push('{severs} charges and guards');
      if (act.delay) x.push('{delays} the foe');
      if (act.weaken) x.push('{weakens} its blows');
      if (act.mark) x.push('{marks} it for Break');
      if (act.burn) x.push('leaves it {' + (act.burnName || 'Burning') + '}');
      if (act.vsBroken) x.push('more to a {Broken} foe');
      if (act.brkScale) x.push('harder the more {Break} it has');
      if (act.ranged && !x.length) x.push('from range: no counter catches it');
      if (x.length) L.push(x.slice(0, 2).join(', ').replace(/^./, c => c.toUpperCase()) + '.');
      if (x.length > 2) L.push(x.slice(2, 4).join(', ').replace(/^./, c => c.toUpperCase()) + '.');
    }
    const who = act.target === 'party' ? 'the party' : act.target === 'ally' ? 'one ally' : 'herself or himself';
    const s = [];
    if (act.heal) s.push('Restores {' + act.heal + '} HP to one ally');
    if (act.healParty) s.push('Restores {' + act.healParty + '} HP to everyone');
    if (act.revive) s.push('{Raises} a fallen ally at ' + Math.round(act.revive * 100) + '%');
    if (act.reviveAll) s.push('{Raises} the fallen at ' + Math.round(act.reviveAll * 100) + '%');
    if (act.barrier) s.push('A {' + act.barrier + '} point {barrier} on everyone');
    if (act.barrierSelf) s.push('A {' + act.barrierSelf + '} point {barrier} on the user');
    if (act.buff) s.push('{+' + Math.round(act.buff.atk * 100) + '%} damage for ' + (act.target === 'self' ? 'the user' : who) + ', {' + act.buff.turns + '} turns');
    if (act.haste) s.push((act.target === 'self' ? 'The user acts' : act.target === 'party' ? 'Everyone acts' : 'That ally acts') + ' {sooner}');
    if (act.spGift) s.push('{+' + act.spGift + ' SP} to everyone');
    if (act.spSelf) s.push('Takes {' + act.spSelf + ' SP} for the user');
    if (act.cleanse) s.push('{Cleanses} ink and seals');
    if (act.intercept) s.push('Takes the others’ hits until the next turn, at {70%}');
    if (act.moonstep) s.push('The next hit is {dodged} and {countered}');
    if (act.bulwark) s.push('Braced this round: takes {60%} and {counters}');
    if (act.hpCost) s.push('Costs {' + Math.round(act.hpCost * 100) + '%} of the user’s health');
    if (act.healSelf) s.push('Restores {' + Math.round(act.healSelf * 100) + '%} of the user’s health');
    for (const t of s) L.push(t + '.');
    return L.slice(0, 4);
  }
  for (const k in ACTIONS) ACTIONS[k].desc = describe(ACTIONS[k]);

  const api = { ROLE, PIP_RULE, UNITS, ACTIONS, FIRST, REGION_ORDER, describe };
  if (typeof module !== 'undefined' && module.exports) module.exports = api; else root.Roster = api;
})(typeof window !== 'undefined' ? window : globalThis);
