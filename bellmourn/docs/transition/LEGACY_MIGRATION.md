# Legacy migration: where everything in version 25 goes

**PROPOSAL.** Checkpoint: commit `86860121` (playable version 25). Facts in this file come from the game's own modules
through `node tools/legacy-audit.mjs`, which writes [legacy-manifest.mjs](legacy-manifest.mjs). Nothing has been moved yet.

## Counts, code against the story PDF

25 bosses plus the Crow-Masked Warden and the Hollow Warden; 31 maps; 68 foes; 9 wardens; 45 weapons. These match the
handoff. 68 events = 49 templates + 19 quest steps.

**In the code but not in the story PDF, and kept as they are:** 87 boons in 7 Resonances, 27 abilities, 14 relics, 14 boss echoes,
45 traits, 54 challenges, 57 area conditions, 54 codex pages, 20 Tolls, the daily Tolling, the boss rush, co-op, autoplay, the
store and reminders. No change to money, ads, store or accounts is planned.

## Bosses

"Now" is how often an area deals this boss today. Ids, bodies, attacks, sounds, codex pages and rewards do not change.

| Id | Boss | Now | Gives today | New tier | New place | Must stay true |
|---|---|---|---|---|---|---|
| crow | The Crow-Masked Warden | tutorial | - | Tutorial | Old Road | Still beats you, as now. Returns later for a second duel. |
| gaoler | The Gaoler | Gallows Gate 100% | kestrel_gaoler: warden kestrel; boss_gaoler_bram: boon duo_wrath; scene recruit.kestrel; its Echo | District | Gallows Gate | Always there on the first visit. Kestrel’s meeting and challenge. |
| tallow | Mother Tallow | Lantern Row 67% | ash_tallow: warden lamplighter; boss_tallow_ash: look lamplighter/tallow; scene recruit.ash; its Echo | District | Lantern Row | Always there on the first visit. Sister Ash’s meeting and challenge. |
| harbormaster | The Harbormaster | Mirewater Docks 50% | scene recruit.hollis; its Echo | District | Mirewater Docks | Always there on the first visit. Hollis’s meeting. First clue to Veyr. |
| deacon | The Drowned Deacon | Drowned Nave 67% | scene recruit.wren; its Echo | District | Drowned Nave | Always there on the first visit. Mother Wren’s meeting. |
| ossuary | The Ossuary Knight | Undercroft 33% | its Echo | District | Undercroft | Wall of Names: the first clue to Athoth. |
| founder | The Bellfounder | Bell Foundry 67% | scene founder.post; scene founder.pre; its Echo | District | Bell Foundry | Both Foundry scenes; Bram’s mould. |
| regent | The Pale Regent | Crown Heights 33% | scene regent.post; opens expedition vault; its Echo | District | Crown Heights | Regent’s scene; still opens the Gilded Vault. |
| silence | Saint Silence | Belfry 100% | odran_silence: warden penitent; boss_silence: echo silence+; scene belfry.bell; scene silence.pre; opens expedition carillon; its Echo | District (story) | Belfry | Orrin. Opens the First Name door, still opens the Carillon, still counts for Odran. |
| kingcrab | The Drowned King-Crab | Mirewater Docks 50% | hollis_crab: warden hollis; boss_crab_kestrel: look kestrel/harbour | Hunt | Sunken Coast | Beating it anywhere still counts for Hollis. |
| sandwyrm | Ashmaw | Ash Dunes 100% | its Echo | Hunt | Ash Wastes | Ashmaw stays an animal. No link to any god. |
| smiling | The Smiling Guest | Lantern Row 33%, Drowned Nave 33% | boss_smiling: event guest_letter; boss_guest_wren: boon duo_eclipse | Secret | Lantern Row and Nave, as a rare sighting | Never replaces a story boss again. Guest’s Letter and Wren’s boon kept. |
| hollowmother | The Hollow Mother | Undercroft 67% | boss_mother: crown boons of blight; boss_mother_vesper: look huntress/bone | Secret | Sealed nursery under the Undercroft | Blight crown boons and Vesper’s look kept. Foreshadows Adonin. |
| pyresaint | The Pyre Saint | Bell Foundry 33% | boss_saint: crown boons of ember; boss_saint_hollis: boon duo_firedamp | Trial | Shrine under the Foundry | Ember crown boons and Hollis’s boon kept. |
| ronin | The Stilled Ronin | Crown Heights 50% | boss_ronin: crown boons of silence; boss_ronin_carmine: look warden/petal | Trial | A duel that wanders the city | Silence crown boons and Carmine’s look kept. |
| chancellor | The Gilded Chancellor | Crown Heights 17% | - | Trial | Gilded Vault | Leaves the Crown Heights pool. Proof of Eloaios. |
| frostgiant | The Hoarfrost King | Frostmarch 100% | its Echo | Trial | Vaelgard ruin, Frostmarch | A cursed king, not wildlife. |
| lich | Abbot Morrow | Catacombs 100% | its Echo | Trial | Catacombs | Abbot Morrow. Evidence for Astaphaios. |
| archon | The Hollow Archon | Abyss 100% | boss_archon: echo archon+; scene archon.post; its Echo | Trial | Abyss | “Archon” is a title he gave himself. His echo reward kept. |
| bogmother | The Bog Mother | Weeping Marsh 100% | its Echo | Trial | Weeping Marsh | A person, not a beast hunt. |
| clockmaster | The Clockmaster | Clockwork Spire 100% | its Echo | Trial | Clockwork Spire | Evidence for Eloaios. |
| wheel | The Wheel | Empyrean 100% | scene wheel.post; opens Act IV | Trial | Empyrean | A local machine. Its first fall keeps its old flag. |
| seraph | The Last Seraph | Broken Halo 100% | scene seraph.post; opens Act V | Trial | Broken Halo | Guards the road to the Refuge. Can be talked down later. |
| firstfounder | The First Founder | Cradle of Bronze | scene firstfounder.post; opens Act VI | Trial | Cradle of Bronze | Whether he is really there stays open. |
| god | The Voice | Throne of the Toll | - | Trial | Throne of the Toll | A rescue. Dawn, Silence and New Song endings stay here. |
| carillonneur | The Carillonneur | Drowned Carillon | odran_carillon: warden penitent | Expedition | Drowned Carillon | Expedition reward and Odran’s challenge kept. |
| rival | The Hollow Warden | any run | - | Rival | Every run, as now | Nine ranks kept. Gets his own body, not the Ronin’s. |

## Maps

All 31 keep their id, layout, conditions and quests. A hunt variant is a new condition of the same map with its own foes; it never replaces the original.

| Id | Map | Act now | New use | Hunt variant |
|---|---|---|---|---|
| abyss | Abyss | 2 | Road to Yao | - |
| ashdunes | Ash Dunes | 2 | Road to Astaphaios | Ash Wastes |
| belfry | Belfry | 1 | City, every run | - |
| bellreef | Bell Reef | 7 | Veyr expedition | Sunken Coast, The Deep |
| carillon | Drowned Carillon | 7 | Veyr expedition | - |
| catacombs | Catacombs | 2 | Road to Astaphaios | - |
| choir | Sunken Choir | 4 | Road to Sabaoth | - |
| counting | Counting Halls | 8 | Vault expedition | - |
| cradle | Cradle of Bronze | 5 | Trial | - |
| docks | Mirewater Docks | 1 | City district | Sunken Coast |
| echoes | Hall of Echoes | 4 | Road to Athoth | - |
| empyrean | Empyrean | 3 | Road to Sabbataios | - |
| foundry | Bell Foundry | 1 | City district | - |
| frostmarch | Frostmarch | 2 | Road to Adonin | Frozen Wilds |
| gate | Gallows Gate | 1 | City, every run | - |
| halo | Broken Halo | 4 | Road to Sabaoth | - |
| heights | Crown Heights | 1 | City district | - |
| market | Lantern Row | 1 | City district | - |
| marsh | Weeping Marsh | 3 | Road to Adonin | Rotwood |
| nave | Drowned Nave | 1 | City district | - |
| orchard | Glass Orchard | 4 | Road to Yao | - |
| prologue | Old Road | - | Old Road, tutorial | - |
| ribs | Ribcage Cathedral | 5 | Road to Athoth | - |
| spire | Clockwork Spire | 3 | Road to Eloaios | - |
| throne | Throne of the Toll | 6 | Trial | - |
| tidestair | Tide Stair | 7 | Veyr expedition | - |
| treasury | Treasury of Years | 8 | Vault expedition | - |
| unborn | Sea of Unborn Days | 5 | Road to Eloaios | - |
| undercroft | Undercroft | 1 | City district | Rotwood (props) |
| veyr | Sunken Streets | 7 | Veyr expedition | The Deep |
| wake | Waking City | 5 | Road to Sabbataios | - |

New maps, one per Authority plus the last: Cathedral of the First Name, Palace of Measured Years, Archive of Unwritten History, The Seven Gates, Garden of Second Bodies, The Seventh Refuge, Furnace of the False Dawn, Throne Beyond the Firmament.

## Foes

All 68, by the group each already has in the codex. None changes id, body or tuning.

| Group | Foes | Use |
|---|---|---|
| The hollow choir | acolyte, chanter, choirmask, choirwraith, cultist | Where they are now |
| The deep | angler | The Deep |
| Ortheon | automaton, chronoknight, gearspider | Where they are now |
| Wildlife | bat, cryptspider, rat | Where they are now, and in the hunts |
| Veyr | belljelly, cantor, crab, diver, ringer | Veyr; the crab, diver and angler also on the Sunken Coast |
| The unmarked lands | bogtroll, leech, marshwitch, wisp | Marsh. Trolls and witches are people: never hunt targets |
| The hushed | bomber, drowned, ghoul, hushed, spitter | Where they are now |
| The testament | bonecaster, bronzecopy, homunculus | Where they are now |
| The last rite | brute | Where they are now |
| The chancery | collector, tallyclerk | Where they are now |
| The crown | crossbow, knight | Where they are now |
| The voice | dawnbell, duskbell | Where they are now |
| The dream | dawnling, memoryknight, nightmare, sleepwalker, thought | Where they are now |
| The tyrant's brood | demon, hellhound, imp | Where they are now |
| Caelorum | drownedangel, gildedknight, glasshound, glassknight, hollowangel, shardswarm | Where they are now |
| Memory | echoknight, mirrorknight | Where they are now |
| Vaelgard | frostwolf, icewraith, yeti | Frostmarch; wolf and yeti in the Frozen Wilds |
| Altered by the bell | gargoyle | Where they are now |
| Unknown | guestmask | Where they are now |
| The restless dead | hound, shade, skeleton, slime, slimelet | Where they are now |
| Azareth | mummy, sandworm, scorpion | Ash Dunes; sandworm and scorpion in the Ash Wastes |
| The foundry | sentinel | Where they are now |
| Divine dominion | seraph | Where they are now |
| The wardens | warden | Where they are now |

## Wardens, weapons and challenges

- Nine wardens, 45 weapons, every look, trait and mastery level: no change.
- Challenges count a **boss id**, not a place, so a boss keeps paying out wherever it stands. Checked in
  `js/game/challenges.js`. Hollis still needs the King-Crab, so the Sunken Coast hunt must open before anyone can miss it:
  it opens with the first visit to the Docks.
- "Reach Act II", "reach Act III", quest steps, prices and echo counts read the **act number**. The highest any of them
  uses is 4 (Isolde's last step). The new route keeps those numbers: city 1, first door 2, second door 3, third door 4,
  the Throne 6. Nothing needs rewriting.
- **Loose end found:** eight lines still promise perfect dodges (five traits, a boon, Saint Silence's Echo, and the challenge
  BETWEEN THE BLOWS). You had perfect dodges removed; the hidden rule still works, so nothing is impossible, but the
  player is never told. They need new wording or a new effect.

## Saves

| Saved in | Holds | Plan |
|---|---|---|
| `meta.codex.bosses[id]` | how often it fell. Opens Acts IV-VI and both expeditions; decides whether it "remembers" you; weights the echoes | Read as it is, never rewritten |
| `meta.done / meta.challenges` | finished challenges by id: wardens, looks, boons and echoes come from here | Read as it is, never rewritten |
| `meta.story.seen[scene]` | which scenes have played (once a save) | Read as it is, never rewritten |
| `meta.codex.lore[page]` | codex pages | Read as it is, never rewritten |
| `run.stats.bosses` | this run's fallen, paid into the codex at its end | Read as it is, never rewritten |
| `run.map / run.at / run.act` | the dealt route: areas and act numbers, kept while a run is open | Read as it is, never rewritten |
| `meta.firmament` (new) | Authorities beaten and how, clues, refuge, hunts, choices | Added beside the rest. Version 25 keeps unknown fields when it loads a profile, so going back is safe |
| `bellmourn.run.v4` (new key) | A run on the new road | Its own key. Version 25 drops a run it does not know, so the two must never share one |

- A profile where Saint Silence has fallen starts with the First Name door open.
- Old endings, wardens, looks and Tolls stay earned. No Authority is marked as beaten: nobody has met them.
- A run in progress in version 25 finishes on the old road.
- **Rollback:** the old campaign stays playable from the title screen as its own entry, and `86860121` stays the
  checkpoint. Its public link is not replaced until the creator says so.

## Tests before anything ships

Fixtures made by version 25's own code are in `test/fixtures/v25.mjs` (`node tools/v25-fixtures.mjs`): fresh, city run in
progress, Act III run in progress, every warden, both expeditions, all endings, and an old version 2 save.

1. Each fixture loads in the new build with nothing lost, and still loads in version 25 afterwards.
2. All 27 encounters can be reached, and each pays its challenge from its new place.
3. The first visit to each of the six districts always fields its own boss; no recruit can be skipped (seeded sweep).
4. Every challenge, quest step and look can still be earned.
5. Every existing test still passes, and the old campaign still plays from start to each ending.
6. A run on the new road, by phone-sized touch, with frame times compared against version 25.

