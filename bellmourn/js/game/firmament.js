// THE SEVENFOLD PRISON: the rules of the new road (docs/transition/README.md). Pure data and pure functions.
//
// A run on this road (run.road === 'seven') is the city as it always was, then up to three doors out of the seven
// that stand in the sky behind Orrin. Behind a door: two old places, then the Authority that keeps it. The first
// door nobody has opened is always the one that lights up, so the story never waits on luck.
// The old campaign (Acts I to VI) is its own entry on the title and none of this touches it.
//
// What a save remembers of it lives in meta.firmament, beside everything else:
//   { v, seen: { area: true }, clues: { id: true }, authorities: { type: times }, hunts: { id: times }, doors: { id: true } }
// PROPOSAL: every name and line in this file.

export const SEVEN = 'seven';
export const onSeven = (run) => !!(run && run.road === SEVEN);
export const MAX_DOORS = 3; // the doors one run may pass through

// --------------------------------------------------------------- the doors
// Shaped like an act of run.js (pool, rows, tiers), because the rest of the game reads acts. `boss`: the area the
// Authority stands in. A door is only ever offered when that area is built.
export const DOORS = {
  firstname: { id: 'firstname', door: 1, name: 'THE FIRST DOOR', head: 'DOOR I', road: 'THE ROAD OF THE FIRST NAME', pool: ['ribs', 'echoes'], rows: [1, 1], boss: 'firstname', authority: 'athoth', tiers: { rows: [8.5, 10], boss: 11 } },
};
export const DOOR_ORDER = ['firstname']; // the other six are designed, not built (docs/transition/BOSSES.md)
export const DOORS_TOTAL = 7;
export const isDoorBoss = (area) => DOOR_ORDER.some((d) => DOORS[d].boss === area);
export const doorOf = (run) => (onSeven(run) && run.act > 1 && run.doors ? DOORS[run.doors[run.act - 2]] || null : null);
// the next door for this run: the first one this save has never closed behind it, else one it has not passed tonight
export function nextDoor(run, meta, playable = () => true) {
  if (!onSeven(run)) return null; const been = run.doors || []; if (been.length >= MAX_DOORS) return null;
  const open = DOOR_ORDER.filter((d) => !been.includes(d) && playable(DOORS[d].boss)); if (!open.length) return null;
  return open.find((d) => !authorityBeaten(meta, DOORS[d].authority)) || open[(run.seed >>> 0) % open.length];
}

// --------------------------------------------------------------- what the save remembers
export function firmament(meta) {
  const F = meta.firmament && typeof meta.firmament === 'object' ? meta.firmament : (meta.firmament = {});
  F.v = F.v || 1; for (const k of ['seen', 'clues', 'authorities', 'hunts', 'doors']) if (!F[k] || typeof F[k] !== 'object') F[k] = {};
  return F;
}
const peek = (meta, k) => (meta && meta.firmament && meta.firmament[k]) || {};
export const authorityBeaten = (meta, type) => (peek(meta, 'authorities')[type] | 0) > 0;
export const anyAuthority = (meta) => Object.values(peek(meta, 'authorities')).some((n) => n > 0);

// --------------------------------------------------------------- an area shows its own keeper first
// Until an area's own boss has fallen once, it is the one standing there: nobody waiting behind them can be hidden by
// the dice (Kestrel behind the Gaoler, Hollis behind the Harbormaster, Mother Wren behind the Deacon, Ash behind
// Tallow). After that the rarer ones may turn up, except those who now have a place of their own on the map.
export const ELSEWHERE = ['kingcrab', 'ronin', 'chancellor']; // the hunt, the duel, the Gilded Vault
export const fallen = (meta, type, run = null) => !!((meta && meta.codex && meta.codex.bosses && (meta.codex.bosses[type] | 0) > 0) || (run && run.stats && (run.stats.bosses || []).includes(type)));
export function roadBoss(own, pool, meta, run, roll = 0) {
  if (!own || !fallen(meta, own, run)) return own;
  const P = (pool || []).filter((t) => !ELSEWHERE.includes(t)); return P.length ? P[roll % P.length] : own;
}
// who waits behind an area's own keeper: the map marks the area until they have been met
export const WAITING = { gaoler: 'kestrel', tallow: 'lamplighter', harbormaster: 'hollis', deacon: 'wren' };
export const unmet = (meta, run, own) => !!(WAITING[own] && run && run.hero !== WAITING[own] && !fallen(meta, own, run) && !((meta && meta.friends) || []).includes(WAITING[own]) && !((meta && meta.unlocked) || []).includes(WAITING[own]));

// --------------------------------------------------------------- hunts and the duel
// A place of its own on the map, one boss and nothing else: always there once it has been opened and until the boss
// has fallen once, now and then after that. `act`: which stretch of the road it stands on. `opens`: what opens it.
export const HUNTS = {
  crab: { id: 'crab', kind: 'hunt', boss: 'kingcrab', area: 'sunkencoast', act: 1, name: 'THE SUNKEN COAST', opens: 'docks', again: 0.35, news: 'SOMETHING HUGE HAS GONE OUT WITH THE TIDE. THE SUNKEN COAST IS ON YOUR MAP.', tagline: 'THE TIDE WENT OUT AND DID NOT COME BACK. SOMETHING STAYED.' },
  ashmaw: { id: 'ashmaw', kind: 'hunt', boss: 'sandwyrm', area: 'ashdunes', act: 2, name: 'THE ASH WASTES', again: 0.35, tagline: 'NOT CURSED. NOT A GOD. JUST VERY OLD, AND HUNGRY.', start: { x: 4.4, z: -37.4, face: Math.PI } },
  ronin: { id: 'ronin', kind: 'duel', boss: 'ronin', area: 'heights', act: 1, name: 'A DUEL IN THE RAIN', chance: 0.5, again: 0.25, tagline: 'HE DOES NOT ATTACK. HE WAITS FOR YOU TO DRAW.', start: { x: -2.6, z: -33.6, face: Math.PI } },
};
export const SIDE_KINDS = ['hunt', 'duel'];
export const isSide = (n) => !!n && SIDE_KINDS.includes(n.kind);
export const huntOpen = (H, meta) => !H.opens || !!peek(meta, 'seen')[H.opens] || fallen(meta, H.boss) || fallen(meta, 'harbormaster');
// the hunts and duels this stretch of the road carries (rng: the map's own, separate from the road's)
export function sideNodes(meta, act, rng, playable = () => true) {
  const out = [];
  for (const H of Object.values(HUNTS)) {
    const r = rng(); if (H.act !== act || !playable(H.area) || !huntOpen(H, meta)) continue;
    const odds = (fallen(meta, H.boss) ? H.again : H.chance) ?? 1; if (r < odds) out.push(H);
  }
  return out;
}
export const huntNode = (H) => ({ kind: H.kind, hunt: H.id, area: H.area, boss: H.boss, label: H.name, icon: H.kind });
// The level a hunt or duel is fought in: the place, its weather and its boss, with no one else in it.
export function huntDef(base, n) {
  const H = HUNTS[n.hunt]; if (!H || !base) return base;
  const gates = new Set(base.gatesOpen || []); if (H.area !== 'sunkencoast') for (const e of base.encounters || []) for (const g of [...(e.gates || []), ...(e.opens || [])]) gates.add(g);
  const own = H.area === 'sunkencoast'; // built for this hunt alone: it keeps its small game on the way
  return { ...base, name: titleCase(H.name), tagline: H.tagline || base.tagline, foes: own ? base.foes : [], encounters: own ? base.encounters : [], hints: own ? base.hints : [], items: own ? base.items : [], start: H.start || base.start, gatesOpen: [...gates], variants: undefined };
}
const titleCase = (s) => String(s).toLowerCase().replace(/(^|\s)\S/g, (c) => c.toUpperCase());

// ---- an old place met early. The areas of the last acts were built for a warden forty boons deep: seven rooms, sixty to
// seventy foes, where an area of Act II has twenty. Behind an early door they keep every room, gate and kind of foe, and
// lose the crowd: two waves of three to a room, three foes in the rooms off the way, two waves of four at the end.
// Those foes are also heavier for their size (a blow of theirs takes 45-70 where Act II's takes 20-50, measured), so
// they hit and stand a little less (EARLY); and at most two of the area's returning bosses come, none from Act III and none in the first room.
export const EARLY = { hp: 0.85, dmg: 0.68 };
export const THIN_GAP = 5; // how far below its own depth an area must stand before this applies
export function thinned(def, own = 0) {
  if (own - (def.tier || 0) < THIN_GAP || !(def.encounters || []).length) return def;
  const few = (foes, n) => { const out = [], kinds = new Set(); for (const f of foes) if (!kinds.has(f.t)) { kinds.add(f.t); out.push(f); } for (const f of foes) if (!out.includes(f)) out.push(f); return foes.filter((f) => out.slice(0, n).includes(f)); };
  const last = def.encounters.length - 1;
  const encounters = def.encounters.map((e, i) => { const aside = i < last && (e.opens || []).every((g) => (e.gates || []).includes(g)); return { ...e, waves: e.waves.slice(0, aside ? 1 : 2).map((w) => ({ ...w, foes: few(w.foes, i === last ? 4 : 3) })) }; });
  const z = def.encounters[0].zone, inFirst = (m) => !!z && m.x >= z[0] && m.z >= z[1] && m.x <= z[2] && m.z <= z[3]; const back = (def.minibosses || []).filter((m) => m.from !== 'act3' && !inFirst(m)); const minibosses = back.length > 2 ? [back[0], back[back.length - 1]] : back;
  return { ...def, encounters, minibosses, early: EARLY };
}

// --------------------------------------------------------------- the clues
// What a warden can find out about the seven before a door is opened, and how far to trust it: PROOF is a thing you
// can put your hand on, RUMOUR is what people say, OPINION is what someone with a reason to say it says. `at`: the
// boss whose fall, the event whose card, or the area whose crossing leaves it. `for`: the Authority it points to.
export const CLUE_KIND = {
  proof: { name: 'PROOF', col: '#e8c860', say: 'YOU COULD PUT YOUR HAND ON IT.' },
  rumour: { name: 'RUMOUR', col: '#8fb8d0', say: 'IT IS ONLY WHAT PEOPLE SAY.' },
  opinion: { name: 'OPINION', col: '#c89ac0', say: 'SOMEONE BELIEVES IT. THEY HAVE A REASON TO.' },
};
export const CLUES = {
  gaol_register: { for: 'athoth', kind: 'proof', at: { boss: 'gaoler' }, title: 'THE GAOL REGISTER', text: 'A SMALL TABLET IS NAILED INSIDE THE COVER. SEVEN NOTCHES, ONE CUT DEEP. THE REGISTER IS OLDER THAN THE GAOL.' },
  lantern_names: { for: 'athoth', kind: 'rumour', at: { boss: 'tallow' }, title: 'WHO NAMED US', text: 'IN LANTERN ROW THEY SAY THE FIRST FAMILIES NEVER CHOSE THEIR NAMES. SOMEONE TALL CAME TO THE DOOR AND READ THEM OUT.' },
  wall_of_names: { for: 'athoth', kind: 'proof', at: { event: 'ossuary_names' }, title: 'THE WALL OF NAMES', text: 'EVERY NAME ON THE WALL HAS A SMALL MARK BESIDE IT. FARMER. MOTHER. THIEF. THE MARKS WERE CUT FIRST. THE NAMES CAME AFTER.' },
  choir_shepherd: { for: 'athoth', kind: 'opinion', at: { boss: 'deacon' }, title: 'THE DEACON\'S SERMON', text: '"BEFORE THE BELL TOOK YOU, SOMETHING HAD ALREADY COUNTED YOU. ASK WHY THE COUNT CAME OUT RIGHT." THE CHOIR WANTS THE BELL BLAMED FOR LESS.' },
  orrin_doors: { for: 'athoth', kind: 'opinion', at: { boss: 'silence' }, title: 'WHAT ORRIN SAW', text: '"THERE WERE DOORS BEHIND ME THE WHOLE TIME. I THOUGHT IF I KEPT STILL, NOBODY WOULD OPEN THEM." HE HAS EVERY REASON TO WANT ANOTHER CULPRIT.' },
  rib_marks: { for: 'athoth', kind: 'proof', at: { area: 'ribs' }, title: 'NOTCHES IN THE BONE', text: 'THE RIBS OF THE CATHEDRAL ARE NOTCHED IN SEVENS, HIGH UP, WHERE NO MASON COULD REACH. THE GAOL\'S TABLET FITS THE LOWEST ONE.' },
  wrist_tag: { for: 'athoth', kind: 'proof', at: { area: 'echoes' }, title: 'A CHILD\'S WRIST TAG', text: 'IT LIES IN THE WATER, NOTCHED LIKE THE REST. IT SAYS: CHOIR CHILD, VOICES HELD: ONE. SOMEONE HAS SCRATCHED BESIDE IT, IN SMALL LETTERS: FORTY-TWO.' },
};
export const CLUE_ORDER = Object.keys(CLUES);
export const clueKnown = (meta, id) => !!peek(meta, 'clues')[id];
// what this moment leaves behind: the clues found now for the first time (they are saved at once)
export function findClues(meta, where) {
  const got = []; const F = firmament(meta);
  for (const id of CLUE_ORDER) { const at = CLUES[id].at; if (F.clues[id]) continue; if (Object.keys(at).some((k) => where[k] && where[k] === at[k])) { F.clues[id] = true; got.push(id); } }
  return got;
}

// --------------------------------------------------------------- the Authorities, once they are met
// Three names for each (docs/transition/SYMBOLS.md): the title everyone sees, the name earned by winning, and what is
// learned. The names are borrowed from old books; the characters are not, and the codex says so.
// the gifts (boon families, boons.js) this save's fallen Authorities have given up: a run on the new road carries them
export const giftsOf = (meta) => Object.values(AUTHORITIES).filter((A) => A.gift && authorityBeaten(meta, A.type)).map((A) => A.gift);
// the codex pages the new road itself opens (game.js), when the seven doors are first seen
export const ROAD_PAGES = ['lore.doors'];
export const AUTHORITIES = {
  athoth: { type: 'athoth', door: 'firstname', title: 'THE FIRST SHEPHERD', name: 'ATHOTH', keeps: 'NAMES', gift: 'voice',
    believed: 'ORRIN BETRAYED THE CITY.', learned: 'PEOPLE WERE SORTED LONG BEFORE HE TOUCHED THE BELL.',
    origin: 'THE NAME ATHOTH IS OLD. IT COMES FROM THE SECRET BOOK OF JOHN, A GNOSTIC TEXT, WHERE IT IS ONLY A NAME AND A SHEEP\'S FACE. THE SHEPHERD ITSELF IS THIS STORY\'S INVENTION.' },
};
// how a boss is called on the bar: the title until the name has been won
export function bossName(meta, def) {
  const A = def && AUTHORITIES[def.type || def.authorityId || '']; if (!A) return null;
  return authorityBeaten(meta, A.type) ? { name: A.name, title: A.title } : { name: A.title, title: '' };
}
// a hunt, an Authority: counted the moment it falls, whatever becomes of the run
export function bankFall(meta, type) {
  const F = firmament(meta); const H = Object.values(HUNTS).find((h) => h.boss === type); let first = false;
  if (AUTHORITIES[type]) { first = !(F.authorities[type] | 0); F.authorities[type] = (F.authorities[type] | 0) + 1; F.doors[AUTHORITIES[type].door] = true; }
  if (H) F.hunts[H.id] = (F.hunts[H.id] | 0) + 1;
  return first;
}
