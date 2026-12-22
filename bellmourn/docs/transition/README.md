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
| The Sovereign: head of the gods, ringed by crowns, no face, fate unknown | Yaldabaoth crowned himself | The Sovereign is the mask mortals were shown. **Needs the creator's yes** |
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

## Decisions for the creator

1. **The eight designs:** which ones to change before Athoth is built.
2. **Three doors a run:** yes, or another shape.
3. **Names earned, not given:** titles on the boss bar until you win (see SYMBOLS.md).
4. **The Sovereign is Yaldabaoth's public face:** yes or no.
5. **The boss camera pulls back a little** for these fights only (see BOSSES.md).
