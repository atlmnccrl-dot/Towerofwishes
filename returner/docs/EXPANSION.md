# Skybreaker — the full game (approved 2026-12-13)

> **Approved by the author, 2026-12-13.** Three answers: the forge sample is the art style for the
> roster ("Yes, build in this style"); everything in this document is approved ("Approve all");
> and the old cast is redrawn too ("Redraw everyone": Ronan, Lys, Baird, Selene and every built boss
> and enemy are redrawn in the forge, one style, with real frame animation).
> What stays a proposal until the author says otherwise: skill and move names, numbers, and every
> line of dialogue (dialogue is drafted for approval before it goes in).

Asked for by the author on 2026-12-13: 40+ units, 30 bosses, multistage missions, enemies,
cutscenes, levelling systems, several regions and maps, with characters drawn from scratch.

**Status.** The plan below is approved and is being built in batches (see section 8). What is in
the game so far is listed in the README; anything not listed there is not built yet.

## 1. Art: characters drawn from scratch

`tools/forge/` is a new art tool. A character is a posed skeleton with drawn parts (hair, cloak,
plates, weapon). Every animation frame is drawn fresh at the pixel grid, shaded, outlined and
rim-lit, and saved as PNG sprite sheets. It is not an image generator: each character is designed
by hand in code, part by part.

- Sample: `docs/proposal/sample_unit.gif` (a glaive-bearer beside the reference heroes: an idle
  loop and an attack with a wind-up, a swing trail and impact effects).
- What it gives: real frames for every move (wind-up, swing, cast, hurt, fall), not a still
  picture pushed around.
- Honest limit: it is cleaner and bolder than the two reference paintings, not identical to them.
  It can be pushed further (more detail per character) at the cost of time per character.

## 2. The world: 10 regions

**Story proposal.** The Collector sold Skybreaker many times. Each returner's price erased a
place from the world's memory. In the Hollow Archive five books are chained shut: each is one of
those lands, and its returner still rules it. Breaking a book's chain brings the land back, and
its people can join the party. All five open the stair to the Moon-Throne.

| # | Region | Status | Levels |
|---|---|---|---|
| 1 | The Courtyard | built (Act I), grows | 12–14 |
| 2 | The Drowned Ruins | built (Act II), grows | 15–17 |
| 3 | The Hollow Archive | built (Act III), grows | 17–20 |
| 4 | Emberfall: a forge city under ash snow | new | 20–24 |
| 5 | The Mirror Marsh: mist, lanterns, water that shows other faces | new | 20–24 |
| 6 | The Winter Abbey: snow, bells with no sound | new | 24–28 |
| 7 | Port Vesper: a harbour of wrecks under a dusk that never ends | new | 24–28 |
| 8 | The Starless Steppe: an army that marches forever | new | 28–32 |
| 9 | The Moon-Throne | built (Act IV), grows | 32–36 |
| 10 | Inside the Moon | built (Act V), grows | 36–40 |

Regions 4–8 open after the Archivist and can be played in any order within their level band.
Later levels are re-tuned so the Moon-Throne follows them.

## 3. Missions

- Each region has its own map with **6 missions**. A mission is **2–4 stages** fought back to
  back: health and SP carry over, with a small heal between stages.
- Missions 3 and 5 end in a boss; mission 6 is the region's ruler. That makes 3 bosses a region.
- Each mission has three goals (win, nobody falls, within a turn limit) that pay extra rewards.
- Losing costs nothing. A cleared mission can be replayed.
- Cutscenes: an arrival scene per region, an intro, a phase scene and a defeat scene per boss, a
  short scene when a unit joins. Dialogue is drafted for approval before it goes in.

## 4. The 30 bosses

| Region | Boss (mission 3) | Boss (mission 5) | Ruler (mission 6) |
|---|---|---|---|
| Courtyard | The Gatekeeper: a giant knight chained to the portcullis | The Crimson Stag: grown from the red tree, antlers of branches | **Varric, the Returner** (built) |
| Drowned Ruins | The Bell Diver: a bronze diving helm, a ship's anchor | The Tide Mother: a siren of kelp and pearl | **Ancient Guardian Ω** (built) |
| Hollow Archive | The Index: a cabinet-beast that files skills away | The Erased Knight: half his page torn out | **The Archivist** (built) |
| Emberfall | The Anvil Saint: a kneeling statue that strikes like a hammer | Huff and Rook: twin bellows-golems | Aldren, the Ember King |
| Mirror Marsh | The Ferryman: a pole, a lantern, a boat of roots | Old Mother Toad: a shrine with a toad's mouth | Hespera, the Mirror Witch (copies a hero) |
| Winter Abbey | The Choir: three hooded singers, one life bar | The White Hart: a stag of frost | Abbot Severin, the Unheard |
| Port Vesper | The Figurehead: a ship's carving that walks | The Kraken's Hand: one vast arm from the harbour | Captain Maren, the Tideless |
| Starless Steppe | The Standard: a war banner that fights | The Iron Horse: a riderless armoured charger | Marshal Roderic, the Last March |
| Moon-Throne | The Tithe-Taker: the Collector's bailiff, with scales | The Moth Queen | **The Collector** (built) |
| Inside the Moon | The First Returner | Echo of the King: Varric before his returns | **The Unreturned** (built) |

5 are built, 25 are new. Each new boss gets two phases, its own moves, an intro and a defeat scene.

## 5. The 40 units

Built: Ronan, Lys, Baird, Selene. New: 36. A unit joins through its region's story (no gacha, no
purchases). The party is 4, chosen before a mission. Roles: Blade (damage), Vanguard (guard),
Seer (magic), Warden (healing and boosts), Shade (speed and weakening), Ranger (ranged).

| Region | Units that join |
|---|---|
| Courtyard | **Isolde**, glaive-bearer of the old moon guard (Blade; the sample) · **Fenn**, a boy with the king's banner-spear (Warden) · **Odile**, a crossbow deserter (Ranger) |
| Drowned Ruins | **Corin**, who swings an anchor (Vanguard) · **Wren**, a tide-singer (Warden) · **Sable**, a harpooner (Ranger) |
| Hollow Archive | **Quill**, a runaway scribe who fights with ink (Seer) · **Thessaly**, a Chained Reader set free (Shade) · **Bram**, a lamplighter (Warden) |
| Emberfall | **Hale**, a smith with a forge hammer (Blade) · **Cindra**, a dancer with two brands (Blade) · **Ottoline**, a tinker with a clockwork owl (Seer) · **Garrick**, behind a slag shield (Vanguard) · **Pip**, a bellows-boy with firecrackers (Shade) |
| Mirror Marsh | **Nettle**, a poisoner (Shade) · **Brannoch**, a ferryman's pole (Vanguard) · **Liesel**, a mirror-mage (Seer) · **Dagny**, a knight who rides a great toad (Vanguard) · **Moss**, a marsh healer in a reed mask (Warden) |
| Winter Abbey | **Sister Anwen**, with a bell-mace (Warden) · **Tolliver**, a wolf-hunter with a longbow (Ranger) · **Edda**, an ice-skald (Seer) · **Brother Osk**, who swings a censer on a chain (Blade) · **Lumi**, a snow-fox spirit (Shade) |
| Port Vesper | **Jory**, a cutlass duellist (Blade) · **Marisol**, a gunner (Ranger) · **Old Tam**, net and trident (Vanguard) · **Pearl**, a sea-witch (Seer) · **Kit**, a cabin-girl with hooks (Shade) |
| Starless Steppe | **Asha**, a sabre rider on foot (Blade) · **Temur**, a horse-archer (Ranger) · **Bao**, a war-drummer (Warden) · **Ilsabet**, a field surgeon (Warden) · **Goran**, behind a tower shield (Vanguard) |
| Moon-Throne | **Lume**, a Lantern Bearer who remembers (Seer) · **Ser Aubrey**, a Hollow Knight who stopped (Vanguard) |

Each unit: a basic attack, three skills, one technique, a small skill tree, its own portrait,
idle, attack, cast, hurt and fall animations.

## 6. Regular enemies

Built: the Archive's four and the Moon-Throne's four. New (about 20): Ashen Squire, Banner Shade
(Courtyard); Drowned Sentry, Tide Leech (Ruins); Cinder Smith, Slag Golem, Bellows Imp
(Emberfall); Wisp, Bog Shambler, Mirror Heron (Marsh); Bell Wraith, Frost Novice, Snow Wolf
(Abbey); Wreck Crab, Drowned Corsair, Lantern Jelly (Vesper); Dust Rider, Banner Ghoul, War Drum
(Steppe); Pale Echo (Inside the Moon).

## 7. Growth

Already built: levels, skill trees, gear and sets, the Moonwell Depths, Echoes, the New Moon,
training while away. Proposed additions:

- **Mastery** (in the approved outline as "skill mastery"): using a skill raises its rank I–III
  (more power, then a lower cost, then an extra effect).
- **Awakening:** each boss drops a Memory. Memories raise a unit's rank up to 3 times: better
  stats, a passive, then a stronger technique.
- **Bonds:** two units who fight together often unlock a two-hero combo (the Act IV combo
  system, extended to the roster).
- Units not in the party earn half experience, so the roster keeps up.
- No paid purchases, packs or ads.

## 8. Size and order

This is roughly ten times the current game: about 81 new characters, 5 new places, 60 missions.
It will be built and published in playable batches:

0. Foundation: the forge's part library and animation clips, frame-animated units in the engine,
   the roster and party screen, region maps, multistage missions.
1. Courtyard, Drowned Ruins and Hollow Archive grown to full regions (9 units, 6 bosses).
2. The five new lands, one at a time (each: 5 units, 3 bosses, 3 enemies, 1 place).
3. The Moon-Throne and Inside the Moon additions; Mastery, Awakening and Bonds.

## Decisions asked of the author

1. Is the sample's quality right, or should it be pushed further before the roster is made?
2. Is the content above approved (all of it, or only the structure with names reviewed per batch)?
3. Should Ronan, Lys, Baird, Selene and the built bosses be redrawn in the forge too (uniform
   style and real attack frames), or keep the look cut from the reference pictures?
