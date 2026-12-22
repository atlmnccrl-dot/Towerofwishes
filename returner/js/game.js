/* Game flow: title, the merchant (who ends up holding Skybreaker), the Varric encounter,
 * victory/defeat, settings and saving. */
(function (root) {
  'use strict';
  const E = root.E, S = root.Scene, B = root.Battle, M = root.Moves, C = root.Cine, U = root.HUD;
  const W = E.W, H = E.H;
  const SAVE_KEY = 'returner.save.v1', SET_KEY = 'returner.settings.v1';

  function load(k, d) { try { return Object.assign({}, d, JSON.parse(localStorage.getItem(k) || '{}')); } catch (e) { return Object.assign({}, d); } }
  function store(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) { /* private mode */ } }

  const G = root.G = {
    screen: 'loading', st: null, defWin: null, blades: [], pendingPhase: false, queueCounter: null,
    save: load(SAVE_KEY, { skybreakerOwner: null, wins: 0, seenIntro: false }),
    settings: load(SET_KEY, { ui: 'auto', anim: 1, assist: 'ring', flashes: true, weather: true, tutorial: true, shake: 1, auto: false, skipIntro: false, music: 0.55, sfx: 0.9 }),
    ctxTimer: 0,
  };
  M.bind(G);
  const P = root.Prog, J = root.Journey, WD = root.World;
  G.save.prog = P.normalize(G.save.prog);
  G.store = () => store(SAVE_KEY, G.save);

  G.applySettings = function () {
    S.settings.flashes = G.settings.flashes; S.settings.weather = G.settings.weather !== false; S.settings.shake = G.settings.shake;
    E.uiPref = G.settings.ui || 'auto'; if (E.fit) E.fit();
    E.audio.vol.music = G.settings.music; E.audio.vol.sfx = G.settings.sfx; E.audio.setVol();
    store(SET_KEY, G.settings);
  };

  G.varricWeapon = function () {
    if (!G.st) return 'varric_weapon';
    if (G.st.skybreakerOwner === 'player') return 'varric_weapon_iron';
    return G.st.phase === 2 ? 'varric_weapon_p2' : 'varric_weapon';
  };
  // the music fits the fight: the rulers and bosses their own (the last acts' darker), the drowned and
  // buried places theirs; the opening duel with Varric and the plain road keep the first two themes
  G.music = function () {
    const st = G.st, MS = G.fight && G.fight.mission && WD.MISSIONS[G.fight.mission];
    let t = st && st.phase >= 2 ? 'music_p2' : 'music_p1';
    if (st && st.boss && st.boss !== 'varric') t = (MS ? MS.act >= 4 : ['collector', 'unreturned'].includes(st.boss)) ? 'commander' : 'warfare';
    else if (st && !st.boss && (S.stage === 'depths' || (MS && ['ruins', 'archive'].includes(MS.region)))) t = 'deep';
    E.audio.playMusic(t, 1200);
  };
  // a battle voice for an actor in the fight: heroes by their id, foes by their kind, the boss by its id
  G.voice = function (id, cue, opt) {
    const st = G.st, a = st && st.actors[id]; if (!a) return false;
    const who = a.side === 'party' ? id : (a.kind || st.boss || id);
    return E.audio.voice(who, cue, opt);
  };

  G.store = () => store(SAVE_KEY, G.save);
  G.setContext = function (c, ms) { U.setContext(c); G.ctxTimer = ms ? E.t + ms : 0; G.ctxSticky = !ms; };

  G.refresh = function () {
    const st = G.st; if (!st) return;
    const v = st.boss ? B.bossOf(st) : G.focusFoe(), tags = [];
    if (v.broken) tags.push({ t: 'BROKEN', c: '#ffd27a' });
    if (v.stance === 'reversal') tags.push({ t: 'REVERSAL STANCE', c: '#ffd27a' });
    if (v.charge) tags.push({ t: v.charge === 'king_returns' ? 'THE KING RETURNS' : B.MOVES[v.charge].name.toUpperCase() + ' CHARGING', c: '#ff5f97' });
    if (v.blades) tags.push({ t: 'BLADES ×' + v.blades, c: '#ffb86b' });
    if (v.halo) tags.push({ t: 'HALO LIT', c: '#8fffe8' });
    if (v.weaken) tags.push({ t: 'WEAKENED', c: '#8fe6ff' });
    if (v.mark) tags.push({ t: 'SILVER MARK', c: '#e6d2ff' });
    if (v.book) tags.push({ t: 'BOOK OPEN', c: '#8ff0ff' });
    if (v.ward) tags.push({ t: 'WARDED', c: '#ff9fbf' });
    if (v.throne) tags.push({ t: 'ON THE THRONE', c: '#ff5f97' });
    if (v.returned === false && v.kind === 'hollow_knight') tags.push({ t: 'WILL RISE AGAIN', c: '#8fffe8' });
    if (st.group) {
      if (B.guarded(st, v)) tags.push({ t: 'GUARDED', c: '#c9c3d6' });
      if (v.ko) tags.push({ t: 'FALLEN', c: '#8a8298' });
      U.boss.id = v.id; U.boss.portrait = v.kind; U.boss.name = v.name; U.boss.wields = null; U.boss.sub = G.stageName();
    } else { U.boss.id = null; U.boss.portrait = null; }
    if (G.markFx && !Object.values(st.actors).some(e => e.side === 'enemy' && e.mark && !e.ko)) { S.kill(G.markFx); G.markFx = null; }
    U.boss.tags = tags;
    // keep spectral blade props in step with the rules
    while (G.blades.length > v.blades) M.shatterBlade();
    U.setTurnOrder(B.preview(st, 5));
    // sticky context (charges) clears when its condition is gone
    if (G.ctxSticky && !v.charge && U.context && /Skybreak|King Returns|Core|Ink|Collection|Last Return/.test(U.context.title)) { U.setContext(null); G.ctxSticky = false; }
  };

  // the enemy the panel shows in a group fight: the one being picked, else the one in play, else the first standing
  G.focusFoe = function () {
    const st = G.st, tp = U.targetPick;
    if (tp && tp.foes && st.actors[tp.sel]) return st.actors[tp.sel];
    const t = G.tgt && st.actors[G.tgt];
    if (t && t.side === 'enemy' && !t.ko) return t;
    return st.enemies.map(id => st.actors[id]).find(e => !e.ko) || st.actors[st.enemies[0]];
  };

  // ---- set up the field ---------------------------------------------------------------
  // Act II: the drowned ruins, painted the other way round (Scene.mirror); the party seen from behind
  function setupRuins() {
    // the Guardian rises in the Forgotten Courtyard now (Chapter One); the ruins plate is its old field
    const MS = G.fight && G.fight.mission && WD.MISSIONS[G.fight.mission];
    S.stage = MS ? WD.REGION[MS.region].plate : 'ruins'; S.mirror = true;
    const gu = E.units.guardian;
    if (gu) {
      // the forge's redraw: the halo is in its picture, so the old halo prop only carries the light;
      // the red core sits on its chest and both claws come from its hand
      const g = addFoe('guardian', 'guardian', BOSS_HOME, 0), q = g.rig;
      q.core = q.chest; q.claws = [q.grip, q.grip];
    }
    addBackParty();
    // the halo's light above it (the halo itself is in the forge's picture): dark until phase two relights it
    G.halo = S.prop({ img: null, x: W - 510, y: 165, sx: -1, back: true, alpha: 0.4, glow: 0, light: false, lightC: 'cyan', lightR: 420, lightI: 0.7 });
    G.halo.follow = true;
    S.persistentLights = [() => {
      // the red core breathes
      const g = S.actors.guardian; if (!g || g.alpha < 0.5 || !M.core) return null;
      const c = M.core();
      return { x: c.x, y: c.y, r: 300, i: 0.35 + 0.12 * Math.sin(E.t / 500), c: [255, 50, 100], floor: g.y + 20 };
    }];
    U.boss.name = 'Ancient Guardian Ω'; U.boss.wields = null; U.boss.sub = MS ? WD.REGION[MS.region].name : 'The Drowned Ruins';
  }

  // ---- the party, drawn from the forge's sheets (assets/units) -------------------------------
  // which sheet draws a hero: Ronan carries Skybreaker if he bought it
  G.unitOf = function (id) {
    if (id === 'ronan' && G.st && G.st.skybreakerOwner === 'player' && E.units.ronan_sky) return 'ronan_sky';
    return E.units[id] ? id : null;
  };
  // where the heroes stand (logical field: the party on the left, facing right). The courtyard keeps
  // the first picture's places; every other field uses one formation, two in front and two behind
  const PARTY_SLOTS = {
    courtyard: { ronan: [717, 671], baird: [436, 572], lys: [250, 497], free: [[560, 610], [330, 690], [150, 600]] },
    field: { free: [[690, 712], [525, 604], [360, 712], [195, 604], [50, 704]] },
  };
  const PARTY_TRAIL = { ronan: '#c32f63', lys: '#59d4ff', baird: '#ffd27a', selene: '#a98cff' };
  // adds every hero that has a sheet; returns the ids it could not draw (the old puppets draw those)
  function addUnitParty(layout, skip) {
    const L = PARTY_SLOTS[layout] || PARTY_SLOTS.field, left = [];
    // a smaller party stands further back, so the open floor between the sides stays wide
    const back = layout === 'field' ? Math.max(0, 4 - G.st.party.length) * 70 : 0;
    const free = L.free.map(([x, y]) => [x - back, y]);
    for (const id of G.st.party) {
      if (skip && skip.includes(id)) continue;
      const u = G.unitOf(id); if (!u) { left.push(id); continue; }
      const home = L[id] || free.shift() || [200, 660];
      S.addActor(id, { unit: u, home: home.slice(), mir: 1, trailColor: PARTY_TRAIL[id], baseSc: layout === 'courtyard' ? 1 : 0.88 });
    }
    return left;
  }
  // the party seen from behind, as in the second reference (Acts II and III share the layout)
  function addBackParty() {
    addUnitParty('field', ['varric']);
  }
  // Act III: the Hollow Archive (built on the ruins, so the same mirrored field); the Archivist
  // stands where the Guardian rose, facing the party, the quill in its hand
  // Act III group fights: the Archive's own, spread over the floor where the Archivist will stand
  // (logical places: the field is mirrored, so a larger x is further left on screen; a larger y is nearer)
  // on the heroes' floor band (screen y 600–710), the first slot nearest the party
  const GROUP_SLOTS = { 1: [[1330, 664]], 2: [[1250, 664], [1460, 612]], 3: [[1190, 664], [1335, 604], [1455, 722]] };
  const FOE_LOOK = {
    page_wraith:        { fps: 6, baseSc: 0.62, trailColor: '#e8dcc0', shadow: 0.7 },
    ink_hound:          { fps: 8, baseSc: 0.72, trailColor: '#7a67a8', shadow: 1.3 },
    chained_reader:     { fps: 5, baseSc: 0.86, trailColor: '#8ff0ff', shadow: 0.9 },
    bookbound_sentinel: { fps: 4, baseSc: 0.92, trailColor: '#c9c3d6', shadow: 1.2 },
  };
  // Act IV: the Collector's court (a Moth and a Mask float: their rigs set the foot below the sprite)
  Object.assign(FOE_LOOK, {
    lantern_bearer: { fps: 6, baseSc: 0.92, trailColor: '#ff5f97', shadow: 0.9 },
    moon_moth:      { fps: 9, baseSc: 0.78, trailColor: '#d9c6ff', shadow: 0.7 },
    hollow_knight:  { fps: 5, baseSc: 0.86, trailColor: '#8fffe8', shadow: 1.1 },
    collector_mask: { fps: 6, baseSc: 0.92, trailColor: '#ff3d6e', shadow: 0.8 },
  });
  const STAGE_NAME = { archive: 'The Hollow Archive', throne: 'The Moon-Throne', moon: 'Inside the Moon' };
  G.stageName = () => G.fight && G.fight.mission ? WD.REGION[WD.MISSIONS[G.fight.mission].region].name : S.stage === 'depths' ? 'The Moonwell Depths · Floor ' + G.depthFloor : STAGE_NAME[S.stage] || '';
  // Varric fights beside the party in Act IV: his own sprite (it faces the enemy on this side of the
  // mirrored field), with the blade he carries by then
  G.varricUnit = () => (G.st && G.st.skybreakerOwner === 'player') || (G.save && G.save.skybreakerOwner === 'player') ? 'varric_iron' : 'varric';
  function addVarricGuest() {
    if (!G.st.actors.varric) return;
    const vu = G.varricUnit(); if (!E.units[vu]) return;
    const v = S.addActor('varric', { unit: vu, home: [820, 596], mir: 1, baseSc: 0.8, trailColor: '#ffc04a' });
    v.weapon = vu === 'varric_iron' ? 'varric_weapon_iron' : 'varric_weapon';
  }
  // a lantern's light, from a rig point (lamp kinds name the colours)
  function lampLight(id, pt, c, r, i) {
    return () => {
      const a = S.actors[id]; if (!a || a.alpha < 0.3 || a.hidden || (G.st.actors[id] && G.st.actors[id].ko)) return null;
      const rg = a.rig, x = a.x + a.ox + (pt[0] - rg.foot[0]) * a.sc * a.mir, y = a.y + a.oy - a.air + (pt[1] - rg.foot[1]) * a.sc;
      return { x, y, r, i: i + 0.08 * Math.sin(E.t / 420 + x), c: S.LIGHTCOL[c] || c, floor: a.y + 10 };
    };
  }
  function setupThroneGroup() { setupArchiveGroup('throne'); }
  function setupThrone() {
    S.stage = 'throne'; S.mirror = true;
    // the throne stands behind him, sunk below the floor until phase two raises it
    G.throne = S.prop({ img: 'ch_collector_throne', x: 0, y: 0, sx: -1, back: true, alpha: 0, ax: 0.5, ay: 1, rise: 0, glow: 0, light: false, lightC: 'crimson', lightR: 380, lightI: 0.5 });
    G.halo = S.prop({ img: 'ch_collector_halo', x: 0, y: 0, sx: -1, back: true, alpha: 0.9, glow: 0.2, light: true, lightC: 'crimson', lightR: 360, lightI: 0.45 });
    let r = E.rigs.collector; G.haloOff = false;
    if (E.units.collector) {
      // the forge's redraw carries its halo and lanterns in the picture: the old halo prop stays hidden,
      // and four lantern points hang around the head (where the lights and the lantern moves start)
      const a = addFoe('collector', 'collector', BOSS_HOME, 0), q = a.rig, c = q.crown || q.face;
      q.halo = c; q.lampKinds = E.rigs.collector.lampKinds;
      q.lamps = [[-62, 20], [62, 20], [-50, 96], [50, 96]].map(([dx, dy]) => [c[0] + dx, c[1] + dy]);
      G.halo.img = null; G.halo.alpha = 0; G.haloOff = true; r = q;
    }
    addBackParty();
    addVarricGuest();
    S.persistentLights = r.lamps.map((pt, i) => lampLight('collector', pt, r.lampKinds[i], 170, 0.5));
    U.boss.name = 'The Collector'; U.boss.wields = null; U.boss.sub = 'The Moon-Throne';
  }
  // Act V: inside the Moon. The Unreturned stands on the pale sea; no Varric (he gave his life)
  function setupMoon() {
    S.stage = 'moon'; S.mirror = true;
    const p3 = G.st.phase >= 3;
    const un = addFoe('unreturned', 'unreturned', BOSS_HOME, 0); if (p3) un.setUnit('unreturned_p3');
    addBackParty();
    G.skyAuras = [];
    S.persistentLights = [() => {
      // the crown catches the pale light; in phase three it burns gold
      const a = S.actors.unreturned; if (!a || a.alpha < 0.5 || !M.urCrown) return null;
      const c = M.urCrown(), gold = G.st && G.st.phase >= 3;
      return { x: c.x, y: c.y, r: gold ? 300 : 220, i: (gold ? 0.55 : 0.35) + 0.08 * Math.sin(E.t / 600), c: gold ? [255, 196, 90] : [230, 225, 255], floor: a.y + 20 };
    }, () => {
      // Ronan's face, with crimson eyes
      const a = S.actors.unreturned; if (!a || a.alpha < 0.5 || !M.urFace) return null;
      const f = M.urFace();
      return { x: f.x, y: f.y, r: 120, i: 0.3 + 0.1 * Math.sin(E.t / 300), c: [235, 50, 110], floor: a.y + 20 };
    }];
    U.boss.name = 'The Unreturned'; U.boss.wields = null; U.boss.sub = 'Inside the Moon';
  }
  // the Skybreaker form: a gold flame around each hero standing (phase three)
  G.skyformAuras = function () {
    (G.skyAuras || []).forEach(S.kill); G.skyAuras = [];
    for (const id of G.st.party) {
      const a = S.actors[id]; if (!a) continue;
      const f = S.play('flame_gold', a.x, a.y + 10, { scale: 0.8, ay: 1, loop: true, layer: 'back', alpha: 0.35, glow: 0.8, light: { c: 'gold', r: 200, i: 0.5 } });
      f.follow = () => { const down = G.st && G.st.actors[id].ko; f.alpha += ((down || a.hidden ? 0 : 0.35) - f.alpha) * Math.min(1, E.dt / 200); return { x: a.x + a.ox, y: a.y + 10 - a.air }; };
      G.skyAuras.push(f);
      a.glowColor = '#ffc04a'; a.glow = 0.18;
    }
  };
  function setupArchiveGroup(stage) {
    S.stage = stage || 'archive'; S.mirror = true;
    const ids = G.st.enemies, slots = GROUP_SLOTS[ids.length] || GROUP_SLOTS[3];
    ids.forEach((id, i) => {
      addFoe(id, G.st.actors[id].kind, slots[i % slots.length], i);   // the forge's redraw when its sheet is loaded
    });
    addBackParty();
    addVarricGuest();
    // the Bearers' crooks carry a crimson lantern
    const bearers = ids.filter(id => G.st.actors[id].kind === 'lantern_bearer').map(id => lampLight(id, S.actors[id].rig.lamp || E.rigs.lantern_bearer.lamp, 'crimson', 150, 0.55));
    // the Readers' open books light their faces; the Wraiths' eyes are cold points
    S.persistentLights = ids.filter(id => G.st.actors[id].kind === 'chained_reader').map(id => () => {
      const a = S.actors[id]; if (!a || a.alpha < 0.3 || G.st.actors[id].ko) return null;
      const r = a.rig, x = a.x + a.ox + (r.book[0] - r.foot[0]) * a.sc * a.mir, y = a.y + a.oy - a.air + (r.book[1] - r.foot[1]) * a.sc;
      return { x, y, r: 150, i: 0.5 + 0.1 * Math.sin(E.t / 500 + x), c: [90, 220, 255], floor: a.y + 10 };
    }).concat(ids.filter(id => G.st.actors[id].kind === 'ink_hound').map(id => () => {
      // a faint violet sheen keeps the Hounds' ink from sinking into the dark floor
      const a = S.actors[id]; if (!a || a.alpha < 0.3 || G.st.actors[id].ko) return null;
      const r = a.rig, x = a.x + a.ox + (r.chest[0] - r.foot[0]) * a.sc * a.mir, y = a.y + a.oy - a.air + (r.chest[1] - r.foot[1]) * a.sc;
      return { x, y, r: 130, i: 0.32, c: [170, 140, 255], floor: a.y + 10 };
    })).concat(bearers);
    U.boss.wields = null; U.boss.sub = G.stageName();
  }
  function setupArchive() {
    S.stage = 'archive'; S.mirror = true;
    addFoe('archivist', 'archivist', BOSS_HOME, 0);
    addBackParty();
    // the book in its chest: closed (hidden) until phase two
    G.book = S.prop({ img: 'ch_archivist_book', x: 0, y: 0, alpha: 0, glow: 0, light: false, lightC: 'cyan', lightR: 300, lightI: 0.7 });
    S.persistentLights = [() => {
      // the blank face catches the candlelight
      const a = S.actors.archivist; if (!a || a.alpha < 0.5) return null;
      const r = a.rig, x = a.x + a.ox + (r.face[0] - r.foot[0]) * a.sc * a.mir, y = a.y + a.oy - a.air + (r.face[1] - r.foot[1]) * a.sc;
      return { x, y, r: 200, i: 0.22 + 0.05 * Math.sin(E.t / 700), c: [255, 230, 190], floor: a.y + 20 };
    }];
    U.boss.name = 'The Archivist'; U.boss.wields = null; U.boss.sub = 'The Hollow Archive';
  }

  // ---- a mission's stage: the region's plate, the forge's creatures on the right, the team on the left
  const BOSS_HOME = [1170, 672];
  function addFoe(id, kind, home, i) {
    if (E.units[kind]) {
      const a = S.addActor(id, { unit: kind, home: home.slice(), mir: -1, baseSc: 0.88 });
      a.homePos = home; a.x = home[0]; a.y = home[1]; a.phase = i * 3.1;
      return a;
    }
    const a = S.addActor(id, Object.assign({ sheet: kind + '_idle', rig: kind, mir: 1 }, FOE_LOOK[kind]));
    a.homePos = home; a.x = home[0]; a.y = home[1]; a.phase = i * 3.1;
    return a;
  }
  function setupMissionField() {
    const st = G.st, R = WD.REGION[WD.MISSIONS[G.fight.mission].region];
    S.stage = R.plate; S.mirror = true;
    if (st.boss) addFoe(st.boss, st.boss, BOSS_HOME, 0);
    else { const slots = GROUP_SLOTS[st.enemies.length] || GROUP_SLOTS[3]; st.enemies.forEach((id, i) => addFoe(id, st.actors[id].kind, slots[i % slots.length], i)); }
    addBackParty();
    addVarricGuest();
    // every creature carries a little of its own light, so it reads against a dark floor
    S.persistentLights = st.enemies.map(id => () => {
      const a = S.actors[id]; if (!a || !a.unit || a.alpha < 0.3 || a.hidden || st.actors[id].ko) return null;
      const c = a.center(), F = M.fam(a);
      return { x: c.x, y: c.y, r: st.boss ? 260 : 150, i: 0.3 + 0.06 * Math.sin(E.t / 500 + c.x), c: S.LIGHTCOL[F.c] || F.c, floor: a.y + 10 };
    });
    U.boss.wields = null; U.boss.sub = R.name;
    if (st.boss) U.boss.name = B.BOSSES[st.boss].name;
  }

  function setupActors() {
    S.actors = {}; S.fx = []; S.props = []; S.rubble = []; S.pops = [];
    G.blades = []; G.pendingPhase = false; G.phaseAura = null; G.sigilStance = null; G.chargeFx = null; G.markFx = null; G.halo = null; G.book = null; G.throne = null; G.skyAuras = null; G.skyform = false; S.scr.gold = 0;
    S.scr.moon = 0; S.scr.grade = 0; S.scr.mono = 0; S.scr.dark = 0; S.scr.letterbox = 0;
    if (G.st.boss === 'guardian') return setupRuins();
    if (G.st.boss === 'archivist') return setupArchive();
    if (G.st.boss === 'collector') return setupThrone();
    if (G.st.boss === 'unreturned') return setupMoon();
    if (G.fight && G.fight.mission && !(G.st.boss === 'varric')) return setupMissionField();
    if (G.st.group && G.depthFloor) return setupArchiveGroup('depths');
    if (G.st.group) return G.st.act >= 4 ? setupThroneGroup() : setupArchiveGroup();
    S.stage = 'courtyard'; S.mirror = false;
    const owner = G.st.skybreakerOwner;
    // the forge's Varric: with Skybreaker, or (if the player bought the sword) with plain grave-iron
    { const vu = G.varricUnit(); if (E.units[vu]) { const v = S.addActor('varric', { unit: vu, home: [1190, 485], mir: -1, baseSc: 1, trailColor: '#ffc04a' }); v.weapon = vu === 'varric_iron' ? 'varric_weapon_iron' : 'varric_weapon'; } }
    addUnitParty('courtyard');
    // Skybreaker lights the courtyard (as in the reference: the gold reflection on the stone)
    S.persistentLights = [() => {
      const v = S.actors.varric; if (!v || !v.weapon || v.weapon === 'varric_weapon_iron' || v.alpha < 0.5) return null;
      const tip = v.weaponTip(), c = v.center();
      const x = (tip.x * 2 + c.x) / 3 - 40, y = (tip.y * 2 + c.y) / 3;
      const p2 = !!(G.st && G.st.phase === 2);
      return { x, y, r: 360, i: 0.55 + 0.1 * Math.sin(E.t / 400), c: p2 ? [255, 130, 190] : [255, 196, 90], floor: v.y + 30 };
    }, () => {
      // the point of the blade rests on wet stone: a hot pool of light there
      const v = S.actors.varric; if (!v || !v.weapon || v.weapon === 'varric_weapon_iron' || v.alpha < 0.5) return null;
      const tip = v.weaponTip(); const p2 = !!(G.st && G.st.phase === 2);
      return { x: tip.x, y: tip.y, r: 170, i: 0.75 + 0.12 * Math.sin(E.t / 260), c: p2 ? [255, 120, 180] : [255, 205, 110], floor: tip.y + 8 };
    }, () => {
      const r = S.actors.ronan; if (!r || (r.unit ? r.unitName !== 'ronan_sky' : r.weapon !== 'ronan_weapon_skybreaker')) return null;
      const tip = r.weaponTip(); return { x: tip.x - 40, y: tip.y, r: 240, i: 0.45, c: [255, 196, 90], floor: r.y + 20 };
    }];
    // Lys keeps her targeting sigil raised on the staff (as in the reference)
    const sig = S.play('reticle_cyan', 0, 0, { scale: 1, loop: true, layer: 'front', glow: 1.6, light: { c: 'cyan', r: 170, i: 0.8 } });
    sig.follow = () => {
      const l = S.actors.lys, down = !l || l.hidden || (G.st && G.st.actors.lys.ko) || G.cine;
      sig.alpha += ((down ? 0 : 0.95) - sig.alpha) * Math.min(1, E.dt / 200);
      if (l.unit) return l.weaponTip();
      return { x: l.x + l.ox + 43 * l.sc, y: l.y + l.oy - l.air - 207 * l.sc };
    };
    sig.alpha = 0;
    S.scr.moon = 0; S.scr.grade = 0; S.scr.mono = 0; S.scr.dark = 0; S.scr.letterbox = 0;
    U.boss.name = B.VARRIC.name + ' — The Returner';
    U.boss.wields = owner === 'player' ? 'Grave-Iron' : 'Skybreaker';
    U.boss.sub = null;
  }

  // ---- the merchant: the choice the world remembers --------------------------------------
  async function merchant() {
    G.screen = 'merchant';
    return new Promise(res => {
      G.merchantChoice = res;
      U.setMenu([{ label: 'Leave it', icon: 'defend' }, { label: 'Buy it', icon: 'items' }], 'root', 0);
      E.tween(U.show, { menu: 1 }, 300, 'out');
    });
  }

  // ---- the ending: who stays unreturned (Act V) -----------------------------------------------
  function endingChoice() {
    G.screen = 'ending';
    return new Promise(res => {
      G.endingChoice = res;
      E.tween(U.show, { top: 0, turn: 0, cards: 0 }, 300);
      U.setMenu([{ label: B.PARTY.ronan.name, icon: 'attack' }, { label: B.PARTY.selene.name, icon: 'techniques' }], 'root', 0);
      E.tween(U.show, { menu: 1 }, 300, 'out');
    });
  }

  // ---- battle -----------------------------------------------------------------------------------
  G.startBattle = async function (actId) {
    E.slowmo = 1; S.cam.punch = 0; S.rings.length = 0;
    G.fightId = actId || 'varric';
    // the Moonwell Depths: the next floor down, or the deepest cleared floor again (farming)
    const depth = /^depths/.test(G.fightId);
    // a mission: its stages are fought back to back; the party arrives at each as the last one left it
    const MS = WD.MISSIONS[G.fightId] || null;
    if (!MS) G.mission = null;
    else if (!G.mission || G.mission.id !== G.fightId) G.mission = { id: G.fightId, i: 0, carry: null, items: null, run: { ko: [], turns: 0, used: {} } };
    const F = MS ? P.missionFight(G.save.prog, G.fightId, G.mission.i, G.mission.carry)
      : depth ? P.depthFight(G.save.prog, G.fightId === 'depths_farm' ? Math.max(1, G.save.prog.depth.best) : undefined) : P.FIGHTS[G.fightId] || P.FIGHTS.varric;
    G.fight = F;
    G.depthFloor = depth ? F.depth : 0;
    // the Merchant's choice comes with Varric; before him the blade is still on the stall
    const asks = !MS || F.boss === 'varric';
    const owner = G.save.skybreakerOwner || (asks ? await merchant() : 'varric');
    if (asks) G.save.skybreakerOwner = owner;
    // the party fights with its levels, skill trees and the items it carries; Selene joins in Act II
    const prog = G.save.prog;
    for (const id of F.joins || []) P.join(prog, id);
    store(SAVE_KEY, G.save);
    // Varric appears as the first boss and, in Act IV, beside the party: Skybreaker's form, or the iron one
    const varricSheets = (F.boss === 'varric' || (F.act || 0) >= 4 || (F.party || []).includes('varric')) ? [owner === 'player' ? 'varric_iron' : 'varric'] : [];
    await E.loadUnits((F.party || []).concat(F.foes || [], varricSheets, MS && !F.stageIndex ? C.beatUnits(G.fightId) : [], F.boss ? [F.boss, F.boss + '_p2', F.boss + '_p3'] : []).filter(n => E.unitIndex.includes(n)));
    G.st = B.create(Object.assign({ seed: (Date.now() % 100000) + 1, skybreakerOwner: owner, boss: F.boss, foes: F.foes, partyIds: F.party, party: P.partyStats(prog), items: (MS && G.mission.items) || prog.items, act: F.act, foeScale: F.foeScale,
      level: F.level, ease: F.ease, bossEase: F.bossEase, carry: F.carry }, P.fightOpts(prog, F.party || [])));
    G.tgt = null; G.lastTarget = null;
    setupActors();
    G.screen = 'battle';
    U.show.menu = 0; U.show.info = 0; U.show.defense = 0; U.setContext(null);
    const seen = G.save.seen = G.save.seen || { varric: !!G.save.seenIntro };
    const unitBoss = F.boss && B.BOSSES[F.boss].unit;
    // Chapter One: a silent story beat before a mission's first stage (once; a replay goes straight in)
    if (MS && !F.stageIndex && C.hasBeat(G.fightId) && !seen['beat_' + G.fightId]) {
      G.cine = true; await C.storyBeat(G, G.fightId, false); G.cine = false;
      seen['beat_' + G.fightId] = true; store(SAVE_KEY, G.save);
    }
    if (F.foes) { G.cine = true; await C.groupIntro(G); G.cine = false; }
    else if (unitBoss) { G.cine = true; await C.unitBossIntro(G, !!(G.settings.skipIntro && seen[F.boss])); G.cine = false; seen[F.boss] = true; store(SAVE_KEY, G.save); }
    else if (!(G.settings.skipIntro && seen[F.boss])) {
      G.cine = true;
      // its old entrance was staged for the first story's four; any other party gets the forge's entrance
      if (F.boss === 'guardian') await (['ronan', 'lys', 'baird', 'selene'].every(id => S.actors[id]) ? C.guardianIntro(G) : C.unitBossIntro(G));
      else if (F.boss === 'archivist') await C.archivistIntro(G);
      else if (F.boss === 'collector') await C.collectorIntro(G);
      else if (F.boss === 'unreturned') await C.unreturnedIntro(G);
      else await C.bossIntro(G);
      G.cine = false;
      seen[F.boss] = true; G.save.seenIntro = true; store(SAVE_KEY, G.save);
    }
    E.audio.ambient('amb_wind', 0.35);
    G.music();
    // Selene steps in with her line on the first stage of a fight she is in
    if (!F.stageIndex && G.st.party.includes('selene')) setTimeout(() => G.voice('selene', 'join', { chance: 0.6 }), 700);
    U.turnSlots = [];
    G.refresh();
    E.tween(U.show, { top: 1, turn: 1, cards: 1 }, 500, 'out');
    if (MS && (F.foes || unitBoss)) G.setContext({ icon: 'attack', title: G.stageName(), sub: 'Mission ' + MS.n + '  ·  Stage ' + (F.stageIndex + 1) + ' of ' + F.stages,
      lines: F.stageIndex ? ['The party carries on as it stands.'] : F.stages > 1 ? [F.stages + ' stages, fought back to back.', 'Losing costs nothing.'] : ['Losing costs nothing.'], lineColor: '#d9cfe2' }, 5200);
    else if (depth) G.setContext({ icon: 'attack', title: 'Floor ' + F.depth, sub: G.fightId === 'depths_farm' ? 'Farming the deepest floor' : 'The Moonwell Depths', lines: ['Each floor pays Echoes and a piece of gear.', 'Losing costs nothing.'] }, 6000);
    else if (!MS && G.fightId === 'archive_1') G.setContext({ icon: 'attack', title: 'The Hollow Archive', sub: 'Pick a target for each blow', lines: ['A Hound’s bite leaves ink in the wound:', 'Mend washes it out.'] }, 7000);
    else if (!MS && G.fightId === 'archive_2') G.setContext({ icon: 'attack', title: 'The Hollow Archive', sub: 'Pick a target for each blow', lines: ['A guarded foe takes half: break the', 'Sentinel, or Thread Cut its guard.'] }, 7000);
    else if (!MS && G.fightId === 'throne_1') G.setContext({ icon: 'attack', title: B.PARTY.varric.name + ' fights with you', sub: 'Two heroes, one blow', lines: ['A Bearer’s lantern takes your pips;', 'Moth dust slows the one it falls on.'] }, 7000);
    else if (!MS && G.fightId === 'throne_2') G.setContext({ icon: 'attack', title: 'The Moon-Throne', sub: 'The hollow come back', lines: ['A Hollow Knight rises once more;', 'a Mask mends the others: cut it first.'] }, 7000);
    else if (F.boss === 'unreturned') G.setContext({ icon: 'skybreaker', title: B.BOSSES.unreturned.name, sub: 'Inside the Moon', lines: ['It fights with everything you lost.', 'Three phases: hold on to the last.'] }, 6500);
    else if (F.boss === 'collector') G.setContext({ icon: 'attack', title: B.BOSSES.collector.name, sub: 'Warded by his lanterns', lines: ['Only ' + B.PARTY.varric.name + ' and the', 'combos cut through his ward.'] }, 6500);
    else if (F.boss === 'guardian') G.setContext({ icon: 'attack', title: 'Ancient Guardian', sub: G.stageName(), lines: ['Watch the red eye:', 'break or sever it.'] }, 6000);
    else if (F.boss === 'archivist') G.setContext({ icon: 'attack', title: 'The Hollow Archive', sub: 'Every forgotten thing', lines: ['When the book opens, dodge', 'late or lose your skills.'] }, 6000);
    else if (owner === 'varric') G.setContext({ icon: 'skybreaker', title: 'Skybreaker', sub: '(Previously at Merchant)', lines: ['You didn’t buy it…', 'now he has it.'] }, 6000);
    else G.setContext({ icon: 'skybreaker', title: 'Skybreaker', sub: '(Bought at Merchant)', lines: ['It is in Ronan’s hands.', 'He came for it anyway.'] }, 6000);
    await E.wait(600);
    await loop();
  };

  // the first fights' lessons, each once, when the thing they explain first matters
  async function tips(a) {
    const L = root.Lore, st = G.st, me = st.actors[a.id];
    await L.tip(G, 'turn');
    if (st.enemies.some(id => st.actors[id].broken)) await L.tip(G, 'brk');
    else if (st.turn > 4) await L.tip(G, 'brk');
    if (!(st.locked && st.locked.skills) && me.sp >= 18 && st.turn > 2) await L.tip(G, 'skills');
    if (!(st.locked && st.locked.techniques) && me.pips >= 3) await L.tip(G, 'techniques');
  }

  async function loop() {
    const st = G.st;
    while (!st.over) {
      G.refresh();
      const a = B.nextActor(st);
      const info = B.beginTurn(st, a);
      if (info.ink) await M.inkTick(a.id, info);
      if (info.burn) await M.burnTick(a.id, info.burn);
      G.refresh();
      if (a.ko || st.over) { await E.wait(200); continue; }
      if (a.side === 'party') {
        U.active = a.id;
        if (!G.settings.auto) await tips(a);
        const choice = G.settings.auto ? B.autoChoice(st, a.id) : await command(a);
        U.active = a.id;
        E.tween(U.show, { menu: 0, info: 0 }, 220, 'in');
        E.speed = G.settings.anim;
        if (choice.item) {
          if (B.useItem(st, a.id, choice.item, choice.target)) await M.item(a.id, choice.item, choice.target);
        } else {
          if (B.canUse(st, a.id, choice.key) !== true) choice.key = 'defend';
          const plan = B.planPlayer(st, a.id, choice.key, choice.target);
          if (choice.key !== 'defend') G.setContext(null);
          G.curKey = plan.key;
          await M.player(plan);
          G.curKey = null;
          if (!plan._finished) B.finishPlayerAction(st, plan);
        }
        E.speed = 1;
        U.active = null;
      } else {
        U.active = null;
        await E.wait(250);
        const plan = B.planEnemy(st, a.id);
        G.tgt = a.id;
        G.refresh();
        if (!G.settings.auto && plan.hits && plan.hits.length) await root.Lore.tip(G, G.settings.assist === 'auto' ? 'defendAuto' : 'defend');
        await M.enemy(plan);
        B.finishEnemyAction(st, plan);
        if (st.boss && !B.bossOf(st).stance && G.sigilStance && plan.key !== 'silent_reversal') { S.kill(G.sigilStance); G.sigilStance = null; }
      }
      G.refresh();
      if (G.mission) for (const id of st.party) if (st.actors[id].ko && !st.actors[id].guest && !G.mission.run.ko.includes(id)) G.mission.run.ko.push(id);
      if (G.pendingPhase && !st.over) {
        G.pendingPhase = false;
        G.cine = true;
        if (G.sigilStance) { S.kill(G.sigilStance); G.sigilStance = null; }
        if (G.chargeFx) { G.chargeFx.forEach(S.kill); G.chargeFx = null; }
        if (st.boss === 'guardian') await C.guardianPhaseTwo(G);
        else if (st.boss === 'archivist') await C.archivistPhaseTwo(G);
        else if (st.boss === 'collector') await C.collectorPhaseTwo(G);
        else if (st.boss === 'unreturned') await (st.phase === 1 ? C.unreturnedPhaseTwo(G) : C.unreturnedPhaseThree(G));
        else if (B.BOSSES[st.boss].unit) await C.unitPhaseTwo(G);
        else await C.phaseTwo(G);
        B.enterPhase2(st);
        G.cine = false;
        G.refresh();
        G.music();
      }
      await E.wait(160);
    }
    const ms = G.mission;
    if (st.over === 'win' && ms && ms.i < G.fight.stages - 1) {
      // the stage is won: on to the next, as the party stands
      ms.run.turns += st.turn; addUsed(ms.run.used, st.used); ms.carry = B.carryOut(st); ms.items = Object.assign({}, st.items); ms.i++;
      G.cine = true; await C.stageClear(G, ms.i, G.fight.stages); G.cine = false;
      return G.startBattle(ms.id);
    }
    if (st.over === 'win') {
      // someone who has a word for it says so
      const cheer = st.party.filter(id => !st.actors[id].ko && E.audio.voices[id + '.win']);
      if (cheer.length) G.voice(cheer[Math.floor(Math.random() * cheer.length)], 'win', { chance: 0.8 });
      // the standing heroes raise their weapons, each a beat after the last
      st.party.forEach((id, i) => { const a = S.actors[id]; if (a && a.unit && !st.actors[id].ko && !a.down) setTimeout(() => { if (!a.down) a.play('win', { fps: 7, hold: 6000 }); }, 250 + i * 140); });
      let card = await C.victory(G);
      if (st.boss === 'unreturned') {
        // Skybreaker breaks and every return is undone: the player chooses who stays unreturned
        const ending = await endingChoice();
        G.save.ending = ending; store(SAVE_KEY, G.save);
        G.screen = 'battle'; G.cine = true;
        card = await C.ending(G, ending);
        G.cine = false;
      }
      if (st.boss === 'varric' && st.skybreakerOwner === 'varric') G.save.skybreakerOwner = 'player';
      G.save.wins++;
      // rewards: experience, levels, gold; the items used are spent
      const prog = G.save.prog;
      if (ms) { ms.run.turns += st.turn; addUsed(ms.run.used, st.used); }
      const r = ms ? P.grantMission(prog, ms.id, { ko: ms.run.ko, turns: ms.run.turns, used: ms.run.used, lastKo: st.party.filter(id => st.actors[id].ko) }, Math.random)
        : P.grant(prog, G.fightId || 'varric', st.party.filter(id => st.actors[id].ko), st.party, Math.random);
      prog.items = Object.assign({}, st.items);
      G.mission = null;
      store(SAVE_KEY, G.save);
      // the drops first (the best piece on top), then the levels
      const lines = (r.joined || []).map(id => B.PARTY[id].name + ' joins you.')
        .concat(r.stars ? ['Goals: ' + r.stars.map(s => s ? '\u25c6' : '\u25c7').join(' ') + (r.bonus ? '  \u00b7  +' + r.bonus + ' gold' : '')] : [])
        .concat(r.memories ? ['Found: ' + (r.memories > 1 ? r.memories + ' Memories' : 'a Memory') + '  \u00b7  ' + prog.memories + ' held'] : [])
        .concat((r.mastered || []).map(([id, k, n]) => B.PARTY[id].name + ': ' + B.ACTIONS[k].name + ' reached rank ' + P.RANK[n]))
        .concat((r.bonded || []).map(([a, b]) => B.PARTY[a].name + ' and ' + B.PARTY[b].name + ' are bonded: a combination opens.'))
        .concat(r.drops.slice().sort((a, b) => P.power(b) - P.power(a)).map(it => 'Found: ' + P.RARITY[it.rarity].name + ' ' + P.itemName(it)))
        .concat(Object.entries(r.levels).map(([id, [a, b]]) => B.PARTY[id].name + ' reached Lv ' + b + '!'));
      if (!lines.length) lines.push('Experience shared by the party.');
      endMenu(card, true);
      const best = r.drops.slice().sort((a, b) => P.power(b) - P.power(a))[0];
      if (best) E.audio.play('found', { vol: 0.7 });
      G.setContext({ icon: 'items', title: 'Rewards', sub: '+' + r.xp + ' XP  ·  +' + r.gold + ' gold' + (r.echoes ? '  ·  +' + r.echoes + ' Echoes' : ''), lines: lines.slice(0, 3),
        lineColor: best ? P.RARITY[best.rarity].color : '#ffd27a' });
    } else {
      const card = await C.defeat(G);
      endMenu(card, false);
    }
  }

  function endMenu(card, won) {
    G.screen = 'end'; G.endCard = card;
    U.setMenu([{ label: won ? (G.fightId === 'depths' ? 'Next floor' : 'Fight again') : 'Retry', icon: 'attack' }, { label: 'Journey', icon: 'techniques' }], 'root', won ? 1 : 0);
    E.tween(U.show, { menu: 1 }, 300, 'out');
    U.info = null;
  }

  // ---- player command (menus) -------------------------------------------------------------------
  const ROOT = [{ label: 'Attack', icon: 'attack', cat: 'attack' }, { label: 'Skills', icon: 'skills', cat: 'skills' },
    { label: 'Techniques', icon: 'techniques', cat: 'techniques' }, { label: 'Items', icon: 'items', cat: 'items' }, { label: 'Defend', icon: 'defend', cat: 'defend' }];
  const CAT_INFO = {
    skills: { name: 'Skills', desc: ['Spend {SP} on stronger arts.'] },
    techniques: { name: 'Techniques', desc: ['Signature powers and', '{combinations} with allies.', 'Need full {diamonds}.'] },
    items: { name: 'Items', desc: ['Tonics, ethers and', 'the {Ember of Return}.'] },
  };
  const COLOR0 = { ronan: [195, 47, 99], lys: [53, 154, 226], baird: [255, 196, 90], selene: [150, 110, 240] };
  // a hero's colour: the first four have theirs; a unit's is its own light
  const COLOR = new Proxy(COLOR0, { get(t, id) { if (t[id]) return t[id]; const u = E.units[id], h = u && u.glow;
    return h ? [parseInt(h.slice(1, 3), 16), parseInt(h.slice(3, 5), 16), parseInt(h.slice(5, 7), 16)] : undefined; } });
  const ACT_FX = { lunge: 'slash_silver', severing_arc: 'cross_crimson', thread_cut: 'cross_slash', hundred_seams: 'cross_crimson', sigil_bolt: 'sigil_cyan',
    ward: 'barrier_cyan', hex_stillness: 'lightning_cyan', mend: 'motes_cyan', echo_burial: 'spark_cyan', shield_bash: 'impact_ring', intercept: 'impact_ring_gold',
    earthbreaker: 'shockwave_violet', debt_of_flesh: 'flame_aura', rising_verdict: 'slash_silver', prism_lock: 'barrier_cyan', defend: 'impact_ring',
    crescent_cut: 'slash_silver', moonstep: 'motes_cyan', silver_mark: 'reticle_cyan', eclipse: 'cross_slash', skybreaker: 'pillar_gold' };

  const addUsed = (to, from) => { for (const id in from || {}) for (const k in from[id]) { (to[id] = to[id] || {})[k] = (to[id][k] || 0) + from[id][k]; } };
  function actionInfo(id, key) {
    const act = B.actOf(G.st, key);
    const meta = [];
    if (act.sp) meta.push(act.sp + ' SP');
    if (act.pipCost) meta.push(act.pipCost + ' ' + B.PARTY[id].pipName);
    if (act.combo) meta.push('Partner ' + act.partnerSp + ' SP');
    meta.push(act.kind === 'phys' ? 'Physical' : act.kind === 'mag' ? 'Magic' : 'Support');
    if (act.brk) meta.push('Break ' + (act.brk >= 28 ? '+++' : act.brk >= 15 ? '++' : '+'));
    return { key, name: act.name + (act.rank ? ' ' + P.RANK[act.rank] : ''), desc: act.desc, meta: meta.join('  ·  '), icon: act.menu === 'attack' ? 'attack' : act.menu === 'defend' ? 'defend' : act.menu === 'skills' ? 'skills' : 'techniques',
      owner: act.combo ? act.owner : id, fx: ACT_FX[key], color: COLOR[act.owner === 'any' ? id : act.owner || id] || [200, 160, 255],
      si: act.menu === 'skills' || act.menu === 'techniques' ? U.skillIcon(act, COLOR[act.owner === 'any' ? id : act.owner || id]) : null };
  }

  function rootInfo(id, sel) {
    const cat = ROOT[sel].cat;
    if (cat === 'attack') return actionInfo(id, Object.keys(B.ACTIONS).find(k => B.ACTIONS[k].owner === id && B.ACTIONS[k].menu === 'attack'));
    if (cat === 'defend') return actionInfo(id, 'defend');
    const ci = CAT_INFO[cat];
    if (G.st.locked && G.st.locked[cat]) return { name: ci.name + ' — locked', desc: [cat === 'skills' ? 'Learned when the Gatekeeper falls.' : 'Learned when the Courtyard is cleared.'], icon: cat, owner: id, color: COLOR[id] };
    return { name: ci.name, desc: ci.desc, icon: cat, owner: id, color: COLOR[id] };
  }

  function subItems(id, cat) {
    const st = G.st;
    if (cat === 'items') {
      return Object.entries(B.ITEMS).map(([k, it]) => ({ label: it.name, cost: '×' + st.items[k], ok: st.items[k] > 0, item: k, costCol: '#ffd27a' }))
        .concat([{ label: 'Back', back: true }]);
    }
    const list = B.actEntries(st).filter(([k, a]) => a.menu === cat && (a.owner === id || (a.partner === id && !a.bond) || (a.owner === 'any' && (!a.skyform || st.skyform))));
    return list.map(([k, a]) => {
      const ok = B.canUse(st, id, k) === true;
      const cost = a.pipCost ? a.pipCost + '◆' : a.combo ? 'Combo' : a.sp ? a.sp + ' SP' : '';
      return { label: a.name, cost, ok, why: ok ? null : B.canUse(st, id, k), key: k, costCol: a.pipCost ? '#fff4f8' : a.combo ? '#ffd27a' : '#8fe6ff',
        si: U.skillIcon(B.actOf(st, k), COLOR[a.owner === 'any' ? id : a.owner || id]) };
    }).concat([{ label: 'Back', back: true }]);
  }

  function command(a) {
    return new Promise(resolve => {
      const id = a.id;
      let mode = 'root', sel = G.lastSel && G.lastSel[id] || 0;
      const show = () => {
        let key = null;
        if (mode === 'root') { U.setMenu(ROOT, 'root', sel); U.info = rootInfo(id, sel); key = U.info.key || null; }
        else {
          const items = subItems(id, mode); U.setMenu(items, mode, sel);
          const it = items[U.menu.sel];
          if (it.back) U.info = { name: 'Back', desc: ['Return to the main menu.'], icon: 'defend', owner: id, color: COLOR[id] };
          else if (it.item) { const im = B.ITEMS[it.item]; U.info = { name: im.name, desc: im.desc, icon: 'items', owner: id, fx: im.sp ? 'motes_cyan' : 'motes_gold', color: [255, 196, 90], meta: 'Held: ' + G.st.items[it.item] }; }
          else { U.info = actionInfo(id, it.key); key = it.key; }
        }
        // the action ring (the fight's command interface): buttons round the hero, cards beside them
        U.ring = { id, mode, root: ROOT, rootSel: mode === 'root' ? U.menu.sel : ROOT.findIndex(r => r.cat === mode), key, color: COLOR[id] };
      };
      show();
      E.tween(U.show, { menu: 1, info: 1 }, 260, 'out');
      E.audio.play('ui_move', { vol: 0.5 });

      const pickAlly = (filter) => new Promise(res => {
        const ids = G.st.party.filter(filter);
        if (!ids.length) return res(null);
        U.targetPick = { ids, sel: ids.includes(id) ? id : ids[0] };
        G.pickResolve = (v) => { U.targetPick = null; G.pickResolve = null; res(v); };
      });

      // in a group fight, which enemy: arrows / A-D move along the line as the screen shows it, Enter or a tap picks
      const pickFoe = () => new Promise(res => {
        const st = G.st, ids = st.enemies.filter(x => !st.actors[x].ko)
          .sort((p, q) => S.toScreen(S.actors[p].x, 0).x - S.toScreen(S.actors[q].x, 0).x);
        if (ids.length <= 1) return res(ids[0] || null);
        const prev = G.lastTarget && ids.includes(G.lastTarget) ? G.lastTarget : ids[0];
        U.targetPick = { ids, sel: prev, foes: true };
        G.pickResolve = (v) => { U.targetPick = null; G.pickResolve = null; if (v) G.lastTarget = v; G.refresh(); res(v); };
        G.refresh();
      });

      const confirm = async () => {
        if (mode === 'root') {
          const cat = ROOT[sel].cat;
          E.audio.play('ui_ok', { vol: 0.6 });
          if (cat === 'attack') {
            const k = rootInfo(id, sel).key;
            if (G.st.group) { const t = await pickFoe(); if (!t) return; return done({ key: k, target: t }); }
            return done({ key: k });
          }
          if (cat === 'defend') return done({ key: 'defend' });
          if (G.st.locked && G.st.locked[cat]) { E.audio.play('ui_back', { vol: 0.5 }); return; }
          (G.lastSel = G.lastSel || {})[id] = sel;
          mode = cat; sel = 0; show(); return;
        }
        const items = subItems(id, mode), it = items[U.menu.sel];
        if (it.back) return back();
        if (it.ok === false) { E.audio.play('ui_back', { vol: 0.5 }); return; }
        E.audio.play('ui_ok', { vol: 0.6 });
        if (it.item) {
          const im = B.ITEMS[it.item];
          const t = await pickAlly(x => im.revive ? G.st.actors[x].ko : !G.st.actors[x].ko);
          if (!t) return;
          return done({ item: it.item, target: t });
        }
        const act = B.actOf(G.st, it.key);
        if (act.target === 'ally') {
          const t = await pickAlly(x => act.revive ? G.st.actors[x].ko : !G.st.actors[x].ko);
          if (!t) return;
          return done({ key: it.key, target: t });
        }
        if (act.target === 'enemy' && G.st.group && !(act.sweep && G.st.group)) {
          const t = await pickFoe(); if (!t) return;
          return done({ key: it.key, target: t });
        }
        done({ key: it.key });
      };
      const back = () => { if (U.targetPick) { G.pickResolve(null); return; } if (mode !== 'root') { E.audio.play('ui_back', { vol: 0.5 }); sel = ROOT.findIndex(r => r.cat === mode); mode = 'root'; show(); } };
      const move = d => { const n = U.menu.items.length; sel = (U.menu.sel + d + n) % n; E.audio.play('ui_move', { vol: 0.35 }); show(); };

      const off = E.input.on((type, p) => {
        if (G.screen !== 'battle' || G.settingsOpen) return;
        if (U.targetPick) {
          const tp = U.targetPick;
          if (type === 'key') {
            const i = tp.ids.indexOf(tp.sel);
            const prevK = p === 'ArrowLeft' || p === 'a' || (tp.foes && (p === 'ArrowUp' || p === 'w'));
            const nextK = p === 'ArrowRight' || p === 'd' || (tp.foes && (p === 'ArrowDown' || p === 's'));
            if (prevK || nextK) { tp.sel = tp.ids[(i + (prevK ? -1 : 1) + tp.ids.length) % tp.ids.length]; E.audio.play('ui_move', { vol: 0.35 }); if (tp.foes) G.refresh(); }
            else if (p === 'Enter' || p === ' ' || p === 'z') G.pickResolve(tp.sel);
            else if (p === 'Escape' || p === 'Backspace' || p === 'x') G.pickResolve(null);
            return true;
          }
          if (type === 'down') {
            const c = tp.foes ? U.hitFoe(p) : U.hitCard(p);
            if (c && tp.ids.includes(c)) G.pickResolve(c); else if (U.hitMenu(p) < 0) G.pickResolve(null);
            return true;
          }
          if (type === 'move' && tp.foes) { const c = U.hitFoe(p); if (c && tp.ids.includes(c) && c !== tp.sel) { tp.sel = c; G.refresh(); } }
          return;
        }
        if (type === 'key') {
          if (p === 'ArrowUp' || p === 'w' || p === 'ArrowLeft' || p === 'a') move(-1);
          else if (p === 'ArrowDown' || p === 's' || p === 'ArrowRight' || p === 'd') move(1);
          else if (p === 'Enter' || p === ' ' || p === 'z') confirm();
          else if (p === 'Escape' || p === 'Backspace' || p === 'x') back();
          return true;
        }
        if (type === 'move' && root.matchMedia && root.matchMedia('(hover: hover)').matches) {
          const i = U.hitMenu(p); if (i >= 0 && i !== U.menu.sel) { sel = i; show(); }
          U.hoverFoe = U.foeAt(p);
        }
        if (type === 'down') {
          // in a category, a tap on another ring button goes to it (on its own button: back)
          if (mode !== 'root') {
            const r = U.hitRingBtn(p);
            if (r >= 0) { if (ROOT[r].cat === mode) back(); else { E.audio.play('ui_move', { vol: 0.35 }); mode = 'root'; sel = r; show(); } return true; }
          }
          // a tap on a foe strikes it with the chosen action
          const f = U.foeAt(p);
          if (f && mode === 'root' && !U.aim(G.st)) { sel = 0; show(); }   // nothing aimed: a tap on a foe is a plain attack
          if (f && U.aim(G.st)) { strike(f); return true; }
          const i = U.hitMenu(p);
          if (i >= 0) { if (i === U.menu.sel) confirm(); else { sel = i; E.audio.play('ui_move', { vol: 0.35 }); show(); } return true; }
        }
      });
      function strike(t) {
        const key = U.ring && U.ring.key; if (!key || B.canUse(G.st, id, key) !== true) return;
        E.audio.play('ui_ok', { vol: 0.6 });
        if (G.st.group) G.lastTarget = t;
        done({ key, target: t });
      }
      function done(c) { off(); U.ring = null; U.hoverFoe = null; if (mode === 'root') (G.lastSel = G.lastSel || {})[id] = sel; resolve(c); }
    });
  }

  // ---- input routing outside menus ----------------------------------------------------------------
  E.input.on((type, p) => {
    if (G.settingsOpen) return;
    // the pause/settings button (top centre)
    const tb = topBtns(), inR = (b) => p.x >= b.x - 8 && p.x <= b.x + b.w + 8 && p.y <= b.y + b.h + 10;
    if (type === 'down' && inR(tb.fs) && fsAvailable() && (G.screen === 'battle' || G.screen === 'title' || G.screen === 'journey')) { toggleFullscreen(); return true; }
    if (type === 'down' && inR(tb.pause) && (G.screen === 'battle' || G.screen === 'title' || G.screen === 'journey')) { openSettings(); return true; }
    if (type === 'key' && (p === 'f' || p === 'F')) { toggleFullscreen(); return true; }
    if (type === 'key' && (p === 'p' || p === 'Escape') && G.screen === 'battle' && !U.show.menu) { openSettings(); return true; }
    if (G.screen === 'battle') {
      if (G.cine && type === 'down' || G.cine && type === 'key' && (p === 'Enter' || p === ' ')) { if (!C.skip) { C.skip = true; } return true; }
      if (type === 'key') {
        if (p === 'j' || p === ' ' || p === 'J') { if (G.defWin || U.show.defense > 0.5) { M.press('parry'); return true; } }
        if (p === 'k' || p === 'Shift' || p === 'K') { if (G.defWin || U.show.defense > 0.5) { M.press('dodge'); return true; } }
      }
      if (type === 'down') { const d = U.hitDefense(p); if (d) { M.press(d); return true; } }
    }
    if (G.screen === 'journey') return J.input(type, p);
    if (G.screen === 'title' || G.screen === 'merchant' || G.screen === 'end' || G.screen === 'ending') return menuScreen(type, p);
  });

  function menuScreen(type, p) {
    let pick = -1;
    if (type === 'key') {
      const n = U.menu.items.length;
      if (p === 'ArrowUp' || p === 'w') { U.menu.sel = (U.menu.sel - 1 + n) % n; E.audio.play('ui_move', { vol: 0.35 }); }
      if (p === 'ArrowDown' || p === 's') { U.menu.sel = (U.menu.sel + 1) % n; E.audio.play('ui_move', { vol: 0.35 }); }
      if (p === 'Enter' || p === ' ' || p === 'z') pick = U.menu.sel;
    }
    if (type === 'move' && root.matchMedia && root.matchMedia('(hover: hover)').matches) { const i = U.hitMenu(p); if (i >= 0) U.menu.sel = i; }
    if (type === 'down') { const i = U.hitMenu(p); if (i >= 0) { if (i === U.menu.sel) pick = i; else U.menu.sel = i; } }
    if (pick < 0) return true;
    E.audio.play('ui_ok', { vol: 0.6 });
    const label = U.menu.items[pick].label;
    if (G.screen === 'title') {
      if (label === 'Begin' || label === 'Continue') {
        // a new journey opens with the world before it (the author's opening), then the first choice
        if (J.needsStarter(G.save.prog)) { E.tween(U.show, { menu: 0 }, 200); root.Film.prologue(G).then(() => J.open(G, 'starter')); }
        else J.open(G, 'map');
      }
      else if (label === 'New Journey') { U.menu.items[pick].label = 'Start over? Tap again'; }
      else if (label === 'Start over? Tap again') {
        // everything starts again from one hero; settings and the skip-scenes memory of fights stay
        const train = G.save.prog && G.save.prog.train;
        G.save.prog = P.fresh(); if (train) G.save.prog.train = train;
        G.save.seen = {}; G.save.skybreakerOwner = null; store(SAVE_KEY, G.save);
        E.tween(U.show, { menu: 0 }, 200); root.Film.prologue(G).then(() => J.open(G, 'starter'));
      }
      else if (label === 'Settings') openSettings();
    } else if (G.screen === 'merchant') {
      E.tween(U.show, { menu: 0 }, 200);
      G.screen = 'battle-wait';
      G.merchantChoice(label === 'Buy it' ? 'player' : 'varric');
    } else if (G.screen === 'ending') {
      E.tween(U.show, { menu: 0 }, 200);
      G.screen = 'battle-wait';
      G.endingChoice(label === B.PARTY.selene.name ? 'remembered' : 'unreturned');
    } else if (G.screen === 'end') {
      if (G.endCard) C.drop(G.endCard);
      E.tween(U.show, { menu: 0 }, 200);
      U.setContext(null);
      if (label === 'Journey') J.open(G, 'map'); else { G.screen = 'battle-wait'; G.startBattle(G.fightId); }
    }
    return true;
  }

  G.toTitle = () => toTitle();
  function toTitle() {
    G.screen = 'title'; G.st = null;
    setupTitleScene();
    // a save with progress continues; a new journey starts over at the Adventurer's Gathering (one starter)
    const fresh = J.needsStarter(G.save.prog);
    U.setMenu(fresh ? [{ label: 'Begin', icon: 'attack' }, { label: 'Settings', icon: 'techniques' }]
      : [{ label: 'Continue', icon: 'attack' }, { label: 'New Journey', icon: 'skills' }, { label: 'Settings', icon: 'techniques' }], 'root', 0);
    E.tween(U.show, { menu: 1, top: 0, turn: 0, cards: 0 }, 400, 'out');
    E.audio.playMusic('awakening', 1500);
  }
  // the title: the three who may set out, at dusk in the frontier town (The Last Horizon's opening)
  G.setupTitleScene = () => setupTitleScene();
  function setupTitleScene() {
    G.st = B.create({ seed: 1, foes: ['highway_bandit'], partyIds: ['ronan', 'lys', 'baird'] });
    S.actors = {}; S.fx = []; S.props = []; S.rubble = []; S.pops = [];
    Object.assign(S.scr, { gold: 0, moon: 0, grade: 0, mono: 0, dark: 0, letterbox: 0 });
    S.stage = 'frontier'; S.mirror = true; S.persistentLights = [];
    addUnitParty('field');
    G.titleSt = G.st; G.st = null;
  }

  // ---- settings (DOM panel styled after the interface) ------------------------------------------------
  function openSettings() {
    G.settingsOpen = true; E.paused = G.screen === 'battle';
    const el = document.getElementById('settings');
    const s = G.settings;
    const opt = (name, key, choices) => `<div class="row"><span>${name}</span><div class="seg">${choices.map(([v, l]) => `<button data-k="${key}" data-v='${JSON.stringify(v)}' class="${JSON.stringify(s[key]) === JSON.stringify(v) ? 'on' : ''}">${l}</button>`).join('')}</div></div>`;
    el.innerHTML = `<div class="panel"><h2>Settings</h2>
      ${opt('Interface size', 'ui', [['auto', 'Auto'], ['large', 'Large'], ['standard', 'Standard']])}
      ${opt('Animation speed', 'anim', [[1, '1×'], [1.5, '1.5×'], [2, '2×']])}
      ${opt('Defence timing', 'assist', [['ring', 'Ring cue'], ['wide', 'Wide windows'], ['off', 'No cue'], ['auto', 'Automatic']])}
      ${opt('Flashes', 'flashes', [[true, 'On'], [false, 'Reduced']])}
      ${opt('Weather', 'weather', [[true, 'On'], [false, 'Off']])}
      ${opt('Camera shake', 'shake', [[1, 'Full'], [0.4, 'Reduced'], [0, 'Off']])}
      ${opt('Party control', 'auto', [[false, 'Manual'], [true, 'Full auto']])}
      ${opt('Tutorial tips', 'tutorial', [[true, 'On'], [false, 'Off']])}
      ${opt('Intro', 'skipIntro', [[false, 'Always play'], [true, 'Skip if seen']])}
      ${opt('Music', 'music', [[0, 'Off'], [0.3, 'Low'], [0.55, 'Mid'], [0.8, 'High']])}
      ${opt('Sound', 'sfx', [[0, 'Off'], [0.5, 'Low'], [0.9, 'High']])}
      <div class="row"><span>Progress</span><div class="seg"><span class="note">Skybreaker: ${G.save.skybreakerOwner === 'player' ? 'yours' : G.save.skybreakerOwner === 'varric' ? B.PARTY.varric.name + '’s' : 'at the merchant'}</span><button id="resetWorld">Reset</button></div></div>
      <div class="row"><span>How to play</span><div class="seg"><button id="replayTips">Show the tips again</button></div></div>
      <p class="keys">Menus: arrows + Enter, Esc back · Defence: J / Space parry, K / Shift dodge · P pause · F full screen</p>
      <p class="credits">Art: the author's own reference, cut and animated in tools/. Fonts: Chakra Petch, Pixelify Sans, Playfair Display, Cinzel (SIL OFL). Effects and sounds generated by tools/bake_fx.py and tools/make_sfx.py.</p>
      <p class="credits">Voices: Male Protagonist pack (Ronan); John Carroll, Warrior and Orc packs (Baird, the Cave Brute); Cici Fyre, RPG Voice Starter Pack (Lys) and Free Natural SFX Pack (menu sounds); Rando F Voices 1, Healer Fairy (Selene); Dan Bosley (@daniconshow), Generic Male Voice Pack (Varric). Music: The Awakening, Divine Warfare, Commander of the Dead, Shadows of the Deep, supplied by the author.</p>
      <div class="foot">${G.screen === 'battle' ? '<button id="restart">Restart fight</button><button id="quit">Title</button>' : ''}<button id="close">Close</button></div></div>`;
    el.style.display = 'flex';
    el.onclick = ev => {
      const b = ev.target.closest('button'); if (!b) return;
      if (b.dataset.k) { G.settings[b.dataset.k] = JSON.parse(b.dataset.v); G.applySettings(); openSettings(); return; }
      if (b.id === 'resetWorld') { G.save.skybreakerOwner = null; G.save.seenIntro = false; G.save.prog = P.fresh(); store(SAVE_KEY, G.save); if (G.screen === 'journey') J.build(); openSettings(); return; }
      if (b.id === 'replayTips') { G.save.tips = {}; G.settings.tutorial = true; G.applySettings(); store(SAVE_KEY, G.save); b.textContent = 'They will show in the next fight'; return; }
      if (b.id === 'close') return closeSettings();
      if (b.id === 'restart' || b.id === 'quit') { closeSettings(); location.hash = b.id === 'restart' ? '#fight' : ''; location.reload(); }
    };
  }
  function closeSettings() { G.settingsOpen = false; E.paused = false; document.getElementById('settings').style.display = 'none'; }

  // ---- per-frame ---------------------------------------------------------------------------------
  function update(dt) {
    S.update(dt);
    if (G.ctxTimer && E.t > G.ctxTimer) { G.ctxTimer = 0; U.setContext(null); }
    // spectral blades orbit him
    const v = S.actors.varric;
    if (v) G.blades.forEach((b, i) => {
      if (!b.orbit) return;
      const a = E.t / 1400 + i * Math.PI * 2 / 3;
      const tx = v.x - 40 + Math.cos(a) * 190, ty = v.y - 210 + Math.sin(a) * 60 - v.air;
      b.x += (tx - b.x) * Math.min(1, dt / 200); b.y += (ty - b.y) * Math.min(1, dt / 200);
      b.rot += ((-2.25 + Math.sin(a) * 0.15) - b.rot) * Math.min(1, dt / 300);
    });
    // the halo hangs above the Guardian and moves with it; once relit it breathes light
    const gu = S.actors.guardian, h = G.halo;
    if (gu && h) {
      h.x = W - 510 + gu.ox; h.y = 165 + gu.oy * 0.9 - gu.air + Math.sin(E.t / 900) * 3;
      if (G.st && G.st.boss && B.bossOf(G.st).halo) { h.light = true; h.glow += ((0.35 + 0.2 * Math.sin(E.t / 400)) - h.glow) * Math.min(1, dt / 300); }
    }
    // the chest book rides on the Archivist; once open it glows and its pages stir
    const ar = S.actors.archivist, bk = G.book;
    if (ar && bk) {
      const r = ar.rig;
      bk.x = ar.x + ar.ox + (r.chest[0] - r.foot[0]) * ar.sc * ar.mir; bk.y = ar.y + ar.oy - ar.air + (r.chest[1] - r.foot[1]) * ar.sc + Math.sin(E.t / 800) * 2;
      bk.sc = ar.sc * 1.1;
      if (G.st && G.st.boss && B.bossOf(G.st).book) { bk.light = true; bk.glow += ((0.4 + 0.2 * Math.sin(E.t / 380)) - bk.glow) * Math.min(1, dt / 300); }
    }
    // the Collector's halo hangs behind his head; the throne stands behind him once risen
    const co = S.actors.collector;
    if (co && G.halo && G.st && G.st.boss === 'collector') {
      const r = co.rig, hx = co.x + co.ox + (r.halo[0] - r.foot[0]) * co.sc * co.mir, hy = co.y + co.oy - co.air + (r.halo[1] - r.foot[1]) * co.sc;
      G.halo.x = hx; G.halo.y = hy + Math.sin(E.t / 900) * 3; G.halo.sc = co.sc * 1.05; G.halo.alpha = G.haloOff ? 0 : co.alpha * (co.hidden ? 0 : 0.92);
      G.halo.rot = E.t / 9000;
      G.halo.glow += ((G.st.phase === 2 ? 0.5 + 0.2 * Math.sin(E.t / 380) : 0.15) - G.halo.glow) * Math.min(1, dt / 300);
      if (G.throne) { const t = G.throne; t.x = co.x + co.ox * 0.3; t.y = co.y - 40 + (1 - t.rise) * 380; t.sc = co.sc * 1.05; }
    }
    if (U.show.defense > 0 && !G.defWin) { /* keep buttons while the move plays */ }
  }

  function drawTitle(ctx) {
    ctx.save(); ctx.translate(-E.OX, 0);   // hug the screen's left edge
    const g = ctx.createLinearGradient(0, 0, 980, 0);
    g.addColorStop(0, 'rgba(6,5,14,0.88)'); g.addColorStop(0.55, 'rgba(6,5,14,0.6)'); g.addColorStop(1, 'rgba(6,5,14,0)');
    ctx.fillStyle = g; ctx.fillRect(0, 0, W + 2 * E.OX, H);
    C.caText(ctx, 'SKYBREAKER', 70, 250, 118, '#f4f0ff', { spread: 3, glow: 'rgba(255,190,90,0.45)', align: 'left' });
    C.caText(ctx, 'VARRIC  \u2014  THE RETURNER', 76, 336, 30, '#ffd6e4', { font: 'Cinzel', weight: 700, spread: 0, align: 'left' });
    if (!U.kit(ctx, 'divider', 56, 344, 420, 48)) { ctx.fillStyle = 'rgba(195,47,99,0.9)'; ctx.fillRect(76, 368, 360, 2); }
    U.txt(ctx, 'The Last Horizon', 76, 394, 20, '#c9a96a');
    ctx.restore();
    torches(ctx);
  }
  // the kit's torch bracket in the top corners (the right one mirrored), its flame breathing
  function torches(ctx) {
    const m = U.kitPiece && U.kitPiece('torch'); if (!m) return;
    const k = 2, w = m.w * k, h = m.h * k, L = -E.OX, Rr = W + E.OX;
    for (const side of [1, -1]) {
      ctx.save();
      if (side < 0) { ctx.translate(Rr, 0); ctx.scale(-1, 1); } else ctx.translate(L, 0);
      U.kit(ctx, 'torch', 4, 4, w, h);
      // the flame's light: a soft warm glow that rises and falls
      const fx = 4 + 18 * k, fy = 4 + 7 * k, a = 0.22 + 0.1 * Math.sin(E.realT / 170) + 0.05 * Math.sin(E.realT / 53);
      const g = ctx.createRadialGradient(fx, fy, 0, fx, fy, 34 * k);
      g.addColorStop(0, `rgba(255,170,80,${a})`); g.addColorStop(1, 'rgba(255,120,40,0)');
      ctx.globalCompositeOperation = 'lighter'; ctx.fillStyle = g; ctx.fillRect(fx - 34 * k, fy - 34 * k, 68 * k, 68 * k);
      ctx.restore();
    }
  }
  function drawMerchant(ctx) {
    ctx.save();
    ctx.fillStyle = 'rgba(6,5,14,0.72)'; ctx.fillRect(-E.OX, 0, W + 2 * E.OX, H);
    C.caText(ctx, 'THE MERCHANT', W / 2 + 150, 170, 64, '#f4f0ff', { spread: 2 });
    if (!U.kit(ctx, 'frame', W / 2 + 150 - 330, 260, 659, 266, { k: 3 })) { ctx.save(); ctx.translate(W / 2 + 150 - 330, 260); ctx.scale(1.8, 1.8); ctx.drawImage(E.img.ui_context_panel, 0, 0); ctx.restore(); }
    const ic = E.img.ui_icon_skybreaker;
    ctx.save(); ctx.translate(W / 2 + 150 - 300, 282); ctx.scale(1.8, 1.8); ctx.drawImage(ic, 0, 0);
    ctx.globalCompositeOperation = 'lighter'; ctx.globalAlpha = 0.3 + 0.25 * Math.sin(E.realT / 300); ctx.drawImage(ic, 0, 0); ctx.restore();
    U.txt(ctx, 'Skybreaker', W / 2 + 150 - 120, 312, 40, '#efe6ee');
    U.txt(ctx, '(At the Merchant)', W / 2 + 150 - 120, 360, 26, '#a99fb8');
    U.txt(ctx, 'Buy it, and it is Ronan’s.', W / 2 + 150 - 120, 420, 28, '#ff5f97');
    U.txt(ctx, 'Leave it, and someone else', W / 2 + 150 - 120, 460, 28, '#ff5f97');
    U.txt(ctx, 'may come for it.', W / 2 + 150 - 120, 496, 28, '#ff5f97');
    ctx.restore();
  }

  function drawEnding(ctx) {
    ctx.save();
    ctx.fillStyle = 'rgba(6,5,14,0.78)'; ctx.fillRect(-E.OX, 0, W + 2 * E.OX, H);
    C.caText(ctx, 'SKYBREAKER BREAKS', W / 2 + 150, 170, 60, '#f4f0ff', { spread: 2 });
    if (!U.kit(ctx, 'frame', W / 2 + 150 - 330, 260, 659, 266, { k: 3 })) { ctx.save(); ctx.translate(W / 2 + 150 - 330, 260); ctx.scale(1.8, 1.8); ctx.drawImage(E.img.ui_context_panel, 0, 0); ctx.restore(); }
    const ic = E.img.ui_icon_skybreaker;
    ctx.save(); ctx.translate(W / 2 + 150 - 300, 282); ctx.scale(1.8, 1.8); ctx.drawImage(ic, 0, 0);
    ctx.globalCompositeOperation = 'lighter'; ctx.globalAlpha = 0.3 + 0.25 * Math.sin(E.realT / 300); ctx.drawImage(ic, 0, 0); ctx.restore();
    U.txt(ctx, 'Every return is undone', W / 2 + 150 - 120, 312, 36, '#efe6ee');
    U.txt(ctx, '(Choose the ending)', W / 2 + 150 - 120, 360, 26, '#a99fb8');
    U.txt(ctx, 'Ronan died in the courtyard.', W / 2 + 150 - 120, 420, 28, '#ff5f97');
    U.txt(ctx, 'Someone must stay unreturned:', W / 2 + 150 - 120, 460, 28, '#ff5f97');
    U.txt(ctx, 'Ronan, or Selene in his place.', W / 2 + 150 - 120, 496, 28, '#ff5f97');
    ctx.restore();
  }

  function draw() {
    const ctx = E.ctx;
    if (G.screen === 'loading') return;
    // game coordinates: the reference's 1672 px sit in the middle of a canvas as wide as the screen
    ctx.setTransform(1, 0, 0, 1, E.OX, 0);
    S.baseZoom = E.large ? 1.1 : 1; S.baseDy = E.large ? 34 : 0; S.baseDx = E.large ? 40 : 0;
    S.draw(ctx, E.dt);
    if (G.screen === 'title') drawTitle(ctx);
    if (G.screen === 'merchant') drawMerchant(ctx);
    if (G.screen === 'ending') drawEnding(ctx);
    if (G.screen === 'journey') J.draw(ctx);
    U.draw(ctx, G.st || G.titleSt);
    C.draw(ctx);
    root.Lore.drawTip(ctx);
    if (G.screen === 'lore') { root.Lore.drawBook(ctx); return; }
    // pause and full screen buttons (top centre), framed like the menu
    if ((G.screen === 'battle' && !G.cine) || G.screen === 'title' || G.screen === 'journey') {
      const tb = topBtns(), s = tb.pause.h / 40;
      const frame = (b) => { ctx.globalAlpha = 0.9; if (!U.kit(ctx, 'slot', b.x, b.y, b.w, b.h, { k: E.large ? 3 : 2 })) U.nine(ctx, E.img.ui_menu_panel, b.x, b.y, b.w, b.h, 18, E.large ? 1 : 0.5); ctx.globalAlpha = 1; };
      ctx.save(); frame(tb.pause);
      const px = tb.pause.x + tb.pause.w / 2, py = tb.pause.y + tb.pause.h / 2;
      ctx.fillStyle = '#efe6ee'; ctx.fillRect(px - 9 * s, py - 10 * s, 6 * s, 20 * s); ctx.fillRect(px + 3 * s, py - 10 * s, 6 * s, 20 * s); ctx.restore();
      if (fsAvailable()) {
        const b = tb.fs; ctx.save(); frame(b);
        ctx.strokeStyle = '#efe6ee'; ctx.lineWidth = 3 * s; ctx.beginPath();
        const inFs = !!(document.fullscreenElement || document.webkitFullscreenElement);
        const cx = b.x + b.w / 2, cy = b.y + b.h / 2, r = 14 * s, l = 8 * s;
        for (const [dx, dy] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) {
          const x = cx + dx * r, y = cy + dy * (r - 4 * s);
          if (inFs) { ctx.moveTo(x - dx * l, y); ctx.lineTo(x - dx * l, y - dy * l); ctx.lineTo(x, y - dy * l); }
          else { ctx.moveTo(x, y - dy * l); ctx.lineTo(x, y); ctx.lineTo(x - dx * l, y); }
        }
        ctx.stroke(); ctx.restore();
      }
    }
  }

  // top right, out of every title's way; on the map just left of the region's panel; hidden on the other journey pages
  function topBtns() {
    const w = E.large ? 84 : 48, h = E.large ? 70 : 40, y = E.large ? 12 : 14, gap = 8, off = { x: -9999, y: 0, w, h };
    if (G.screen === 'journey' && J.view !== 'map') return { pause: off, fs: off };
    let x = W + E.OX - 16; if (G.screen === 'journey') x = J.mapLayout().panel.x - 14;
    const fs = fsAvailable() ? { x: x - w, y, w, h } : off; if (fsAvailable()) x -= w + gap;
    return { pause: { x: x - w, y, w, h }, fs };
  }
  G.topW = () => (E.large ? 84 : 48) * (fsAvailable() ? 2 : 1) + (fsAvailable() ? 8 : 0);
  G.topBtns = topBtns;

  // ---- full screen (desktop, Android, iPad; iPhone Safari has no full screen for pages) -----------
  function fsAvailable() { return !!(document.fullscreenEnabled || document.webkitFullscreenEnabled); }
  function toggleFullscreen() {
    try {
      const d = document, el = d.documentElement;
      if (d.fullscreenElement || d.webkitFullscreenElement) (d.exitFullscreen || d.webkitExitFullscreen).call(d);
      else {
        const r = (el.requestFullscreen || el.webkitRequestFullscreen).call(el, { navigationUI: 'hide' });
        if (r && r.then) r.then(() => { try { screen.orientation && screen.orientation.lock && screen.orientation.lock('landscape').catch(() => {}); } catch (e) {} }).catch(() => {});
      }
    } catch (e) { /* the host page may not allow it */ }
    setTimeout(() => E.fit && E.fit(), 300);
  }
  G.toggleFullscreen = toggleFullscreen;

  // ---- boot ----------------------------------------------------------------------------------------
  G.boot = async function () {
    E.init(document.getElementById('game'));
    E.bindInput();
    const bar = document.getElementById('loadbar');
    try { await Promise.all(['500 24px "Pixelify Sans"', '500 24px "Chakra Petch"', '600 24px "Chakra Petch"', '900 64px "Playfair Display"', '700 30px Cinzel', 'italic 400 28px "Playfair Display"'].map(f => document.fonts.load(f))); } catch (e) {}
    E.unitCore = ['ronan', 'ronan_sky', 'lys', 'baird', 'selene', 'varric', 'varric_iron'];       // the first party's sheets and the first boss load with the game
    await E.load(k => { if (bar) bar.style.width = Math.round(k * 100) + '%'; });
    document.getElementById('loading').style.display = 'none';
    S.init();
    G.applySettings();
    E.start(update, draw);
    if (location.hash === '#fight') { location.hash = ''; G.screen = 'battle-wait'; setupTitleScene(); G.startBattle(); }
    else toTitle();
  };
  G.update = update;
})(window);
