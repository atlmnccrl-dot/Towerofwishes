# The Sevenfold Prison: change brief (Phase A)

**PROPOSAL, 22 December 2026. Nothing in the game has changed.** The playable build is still version 25, commit
`86860121`, and its link has not been touched. Waiting at the creator's review gate.

| Document | What it holds |
|---|---|
| [BOSSES.md](BOSSES.md) | The eight new bosses: look, motive, fight, arena, clues, consequences |
| [LEGACY_MIGRATION.md](LEGACY_MIGRATION.md) | Where all 27 old encounters, 31 maps and 68 foes go; saves; rollback; tests |
| [SYMBOLS.md](SYMBOLS.md) | Which names and marks are historical, what was checked, what is ours |
| [legacy-manifest.mjs](legacy-manifest.mjs) | Every id and what depends on it, read from the code |

## What the audit found

1. **Recruits really can be missed.** Areas swap their boss at random. Over 6,000 simulated city runs that all reach
   Orrin, the Regent turns up in 17%, the Harbormaster in 24%, Tallow and the Deacon in 33%. Meeting those four takes a
   median of 7 full city runs, and 15 for the unlucky tenth.
2. **One small rule fixes it:** an area shows its own boss until that boss has fallen once; the others appear after. The
   same simulation then gives a median of 3 runs, and 4 for the unlucky tenth if the map marks the district you still need.
3. **All the chapters do not fit in one run** as a straight line. A full run is 17 fights today. The city, seven doors of
   three fights and the Throne would be 27.
4. **Challenges follow the boss, not the place,** so old bosses can move without breaking an unlock.

## The route: three doors a run

- **The city**, as now: Gallows Gate, three districts, Orrin in the Belfry. 5 fights.
- **The crossroads.** Behind Orrin stand seven doors. A run passes through up to **three**. The first unopened door is
  always one of them, so the story always moves forward and never depends on luck.
- **Behind a door:** two old maps, then its Authority. 3 fights. On each step you may take a marked hunt, trial or old
  boss instead.
- **After the seventh door**, the Throne Beyond the Firmament can end a run. 1 fight.
- A full run is **15 fights**, two shorter than today. Beating an Authority once is saved for good; meeting it again is an
  echo that remembers you.
- Act numbers stay as the code expects: city 1, doors 2, 3 and 4, the Throne 6. Quests, prices and challenges need no
  rewriting.

| Door | Authority | Old maps on the road | You arrive believing | You leave knowing |
|---|---|---|---|---|
| 1 | Athoth, The First Shepherd | Ribcage Cathedral, Hall of Echoes | Orrin betrayed the city. | People were sorted long before he touched the Bell. |
| 2 | Eloaios, The Collector of Hours | Clockwork Spire, Sea of Unborn Days | The Bell is one city’s crime. | It is a branch office. |
| 3 | Astaphaios, The Hound of the Veil | Catacombs, Ash Dunes | The Founder caused everything. | Every witness was edited. |
| 4 | Yao, The Seven-Headed Threshold | Abyss, Glass Orchard | Heaven is far away. | Heaven is a wall. |
| 5 | Adonin, The Architect of Flesh | Frostmarch, Weeping Marsh | The gods made us well. | We were a draft. |
| 6 | Sabaoth, The Rebel of the Veil | Sunken Choir, Broken Halo | All seven must die. | One of them already quit. |
| 7 | Sabbataios, The Undying Sun | Waking City, Empyrean | Free the Dawnbringer and it is over. | Other places live by that light too. |

## Where the new story meets the current lore

The master story set of 15 December stays until the creator replaces it. Places where the two disagree or touch:

| Current lore | Handoff | Recommended |
|---|---|---|
| No god knows how creation began; every origin story contradicts the others | Yaldabaoth made the enclosure | Keep both. He **claims** it; Sophia's fragments dispute it; the game never confirms |
| The Sovereign: head of the gods, ringed by crowns, no face, fate unknown | Yaldabaoth crowned himself | The Sovereign is the mask mortals were shown. **Approved by the creator, 22 December 2026** |
| The Pale Shepherd, god of death, cannot reach the souls Bellmourn keeps | Athoth, the First Shepherd | Make the echo mean something: the Pale Shepherd cannot call them because Athoth never gave their names back |
| Who forged the evidence that began the war is **Open** | Astaphaios censors history | It hid the forgery. Who asked for it stays Open |
| The Weaver built the Wheel | Eloaios owns time | The Weaver made the machine; Eloaios charges for it |
| The Unborn King, a prophecy | The Unborn Heir | The same rumour seen from two sides, not two characters |
| The Unremembered, the relic, the Founder's fate, the Smiling Guest: **Open** | Also kept open | Stay open. Nothing here answers them |

## The first playable slice (Phases B and C together)

1. The first-visit rule, and encounter tiers for the Gaoler, Tallow, the Ronin, the King-Crab and Ashmaw.
2. Orrin opens the first door every time. Clues are kept in the codex as evidence, rumour or opinion.
3. The Cathedral of the First Name and Athoth, complete: arena, entrance, three stages, sound motif, portrait.
4. One hunt: the King-Crab on the Sunken Coast.
5. The old campaign as its own entry on the title screen. All of it goes in a **separate test build**, not the current
   link.

Not started, and not designed beyond the handoff's own words: the five new apex beasts, Abrasax, Paimon, Buer, Chnoubis
and the Unborn Heir. They come after the slice is approved.

## Decided by the creator (22 December 2026)

1. **The eight designs** are approved as they are.
2. **Three doors a run**: approved. A run is the city, then up to three doors, each ending with an Authority; the first
   door nobody has opened is always the one that lights.
3. **Names are earned**: the boss bar shows only the title until the fight has been won once. The codex then gives the
   name, where it comes from, and says that the character is invented.
4. **The Sovereign is Yaldabaoth's public face**: yes. Canon now (docs/lore/MYTHOLOGY.md).
5. **The boss camera may pull back a little** for these eight fights, and no others.

## State of the slice

Built, in the repository and in the separate test build only; the current link is still version 25.

| Part | Where |
|---|---|
| The road's rules: doors, first visits, hunts, the duel, clues, gifts | `js/game/firmament.js`, `run.js`; `test/firmament-test.mjs` |
| Athoth: body, brain, three stages, entrance, sounds, codex portrait | `beasts8.js`, `athoth.js`, `fx_register.js`, `entrances.js`, `photo.js` |
| The Cathedral of the First Name | `levels/firstname.js`, `props/firstname.js`, `kit4.js` |
| Three new scenes: the seven doors, the night before the first, the register going dark | `scenes/seven.js` |
| The King-Crab's hunt on the Sunken Coast; Ashmaw's on the Ash Wastes; the Ronin's duel at the Crown Heights | `levels/sunkencoast.js`, `firmament.js` HUNTS |
| Clues in the codex, as proof, rumour or opinion | `codex.js` |
| First Voice, an eighth boon family, offered only on the new road and only once Athoth has fallen | `boons.js`, `sim_boons.js` |
| The Haven afterwards: three of the freed by the fire, each with a name | `haven.js` |
| THE OLD CAMPAIGN, its own entry on the title | `game.js` |

The other six doors, the Unborn Heir and the finale are designed and not built: with one door built, a run on the new
road is the city and that door.

### Old places met early

The areas of the last acts were built for a warden forty boons deep: seven rooms and 57 to 68 foes, where an area of Act II
has about twenty. Measured with the bot, the first door was far harder than Act II. Behind an early door (`thinned` in
`firmament.js`) such an area keeps every room, gate and kind of foe, and: two waves of three to a room (four at the end,
one wave in the rooms off the way), foes at 85% health and 68% damage, at most two returning bosses, none from Act III and
none in the first room. The old campaign plays these areas exactly as before.

### The test page

`node bellmourn/tools/test-build.mjs <folder>` copies the game and sets `TEST_BUILD` in the copy (`js/version.js`). Only
there: the title says TEST, STRAIGHT TO THE FIRST DOOR sets a warden down as they would stand after the city (its depth,
seven boons, 400 embers; no boss is marked as beaten), and the saves use their own keys, so the real game's save is never
touched. In the repository `TEST_BUILD` stays false (`test/platform-test.mjs` checks it).

## The clean pass: road, boons, resting place, picture

Asked for by the author after playing the test page: cleaner and clearer to look at, a new road map, simpler boons, no
tempering, and the resting place kept but simple. It holds for both roads. PROPOSAL: all new words and numbers.

| What | Before | Now |
|---|---|---|
| The road | a 3D diorama under a web of lines | WHERE NEXT?: one to five picture cards, what each gives, one line of progress (`ui/map.js`) |
| Elements | seven invented names | FIRE, FROST, POISON, LIGHTNING, BLOOD, LIGHT, VOID (and VOICE); the ids are unchanged |
| What a place gives | three boons of anything | the road names an element (`roadRes`); two of the three cards are of it |
| Strength | rarity, raised one boon at a time for embers | LEVEL I to IV; an element GROWS as a whole: a card from two boons held, a resting place, some events, the merchant's whetstone (`growRes`) |
| How many | a boon after every fight | the same in areas of up to four fights; every other fight, and always the last, in longer ones (`boonFight`) |
| Resting place | four priced rows | one free choice: REST or GROW, kept with the run (`run.rested`) |
| Rerolls | sold at the shrine | sold by the merchant |
| A VOID mark | nothing without a second boon | the marked take 10% more |

Measured (400 simulated runs of each, a player who follows a chain): about 30% fewer boons after Act I and 45% fewer after Act V, and the sum of
their levels within about 10% of the old rules in every act. Old saves keep working: boon ids and stored rarities are the same.

**The picture.** The place is drawn twice as fine as the menus (`setDetail(2)`), on the SHARP setting only.

| What | Before | Now |
|---|---|---|
| A foe struck | the whole body turned white | light on the side the blow came from, 0.17 s, at most once per 0.36 s (a boss 0.5 s) |
| Warnings on the ground | glowing: pink on snow, white under effects | painted red with a clear edge, above every glow; no other ring is red |
| Frost | white, many particles, bursts on bursts | blue, few particles, bursts at one spot merge |
| Requiem, Storm of Cuts, Long Penance | the hero blinked, the camera chased each leap | still copies; the camera holds on the middle |
| Damage numbers | up to 18, every crit twice the size | up to 10, two big ones at a time |
| The hero in a crowd | lost in dark places | a thin pale ring at the feet while foes are near (PROPOSAL) |
| PIXELS setting | 200 / 175 / 150 tall | SHARP 200 fine, BALANCED 200, FAST 150 without shadows |
| A slow device | shadows, then picture height | the fine picture goes first (and is remembered, `settings.coarse`), then shadows, then height |

Flashing, as the share of the picture that flashes more than three times in a second during an ultimate with eight foes
near: Kestrel 6.3% to 0.1%, Penitent 7.4% to 0%, Warden 5.7% to 0.8%, Bellbreaker 8.1% to 1.5%, the others under 1%.
The fine picture costs about 1.45 times the coarse one per frame in software rendering; not timed on a phone.

A full-screen menu with its own background sets `covers`, and the place behind it is then not drawn (`game.covered`).
