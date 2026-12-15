# Bellmourn: the campaign, the endings, the runs and the events

Part of the master story set (see [README.md](README.md)). This is the working canon of 15 December 2026.

**Rule:** emotional stakes come first and cosmic stakes later. Each act changes how the player reads the act before it.

## The structure (kept)

The acts, maps, routes, area bosses, minibosses, variants, the Haven, Boss Rush, the Tolling and the Drowned Carillon are
all unchanged.

## Prologue: the Old Road

**What the player learns:**

- Bellmourn has fallen.
- Saint Silence stopped the Great Bell.
- Dawn does not come.
- The chosen warden has a personal reason to return.

**What the player is not told:** anything about the war, the gods or the Founder.

**Kept:**

- The opening cinematic.
- The crow-masked warden and the tutorial duel.
- The short walk on later runs.

**Wired in this pass:**

- After the tutorial duel on a first run, `prologue.meet` plays. Carmine, Vesper and Bram meet. Vesper drops from the
  wall, Bram steps out of the dark, and they name their reasons.
- `haven.ash` plays on the first Haven visit. Sister Ash explains the flame and the embers.
- `prologue.road` is no longer needed. The tutorial duel replaced its crow-masked-warden confrontation and says the same
  thing. It is left in the code and documented as superseded (see the gaps table below).

## Act I: the City (the fallen kingdom)

**What the player believes:** they are saving Bellmourn from a traitor.

**What each district reveals:**

| District | Revelation (through boss lines, events and codex) |
|---|---|
| Gallows Gate | The Gaol's cells are "full of voices". The Gaoler sold prisoners |
| Lantern Row | Tallow burns voices to keep the sanctuary flame alive |
| Mirewater Docks | Ships took emptied people out to sea |
| The Drowned Nave | The Choir knew the truth before anyone. Its Stillness wants everything silent |
| The Undercroft | A wall of names someone tried to erase |
| The Bell Foundry | The Bell was recast. Bram's master kept the mould |
| Crown Heights | The court bought the endless night so its ball would never end |
| The Belfry | Orrin: "I finally looked at what we were protecting." |

**Kept at the end:** the Bell is rung three times, dawn comes for a moment, Tam, the crack, "IT HEARD YOU. NOW IT IS
COMING."

**What that ending means now:** forcing the old system for one more dawn showed its cost, and woke the Dawnbringer in
its chains.

**Recruit scenes (wired in this pass):** each plays the first time its boss falls in a save. The meeting happens there
even if the warden is not yet unlocked: the scene introduces them, and the challenge still decides when they can be
played. Kestrel meets you at Gallows Gate, Ash at Lantern Row, Hollis at the Docks and Wren at the Nave.

## Act II: Beyond the Walls (the forgotten kingdoms)

The Frostmarch, the Ash Dunes, the Catacombs and the Abyss. The player learns that other civilisations had their own
disasters. Vaelgard froze itself, Azareth is buried and Veyr drowned. This is not the first end of the world.

- **Abbot Morrow:** someone knew and did nothing.
- **The Hollow Archon:** history was rewritten (the Great Revision), the Wheel exists, a god is held in the system, and
  there is writing under Azareth that no one can read.

## Act III: the Wheel (the machinery of eternity)

- **The Weeping Marsh:** the Bog Mother and the Unmarked Lands. Old, wild, and not Bellmourn's.
- **The Clockwork Spire:** the Clockmaster (Envy) keeps the Wheel's time for the Ascendants.
- **The Empyrean:** the Wheel. Kept: the befriended wardens arrive during the fight.

**The revelation:** the Bell takes and the Wheel moves the cost elsewhere. Bellmourn's wealth was paid for by other
places. When the Wheel falls, the Dawnbringer starts to wake. Breaking the prison does not fix what it was holding up.

## Act IV: the Drowned Heaven (the death of heaven)

- **Places:** the Sunken Choir, the Glass Orchard, the Hall of Echoes, the Broken Halo.
- **What is there:** Caelorum's homes, graves and gardens. Ordinary celestials were victims too.
- **Kept:** the returning boss Echoes.
- **The Last Seraph:** she guards the last celestial refugees, not a door. She lets the wardens pass into the Dream
  because she can no longer protect anyone by standing still. Her post-fight scene is rewritten in this pass to say so.

## Act V: the God's Dream (the original sin)

The Ribcage Cathedral, the Sea of Unborn Days, the Waking City and the Cradle of Bronze. The player walks through the
Dawnbringer's dream and its memories:

- the sanctuary;
- the voluntary Casting;
- the Accord;
- the invitation;
- the betrayal.

**The First Founder fight is kept.** His post-fight lines are rewritten in this pass. He no longer claims to have caught
a dying god's breath. He tells his own version, the saviour's version, and the player has already seen the truth. **Open:**
whether this is the Founder.

## Act VI: the Throne (the last judgment)

The Throne of the Toll, the Dawn Bell, the Dusk Bell and the Voice. Every phase is kept.

The Dawnbringer defended mortals, and mortals caged and drained it for a thousand years. Its hatred is earned. But
punishing the descendants for their ancestors' crimes is how the War of Broken Oaths began.

**finale.choice is rewritten in this pass.** It no longer names the Wheel as the pressure; the Wheel is already broken.
The pressure is now that the Bell is cracked and the city cannot hold.

## The three endings (all kept; their meaning deepened)

| Ending | Id | What happens | What it means |
|---|---|---|---|
| RING, the Dawn | dawn | The wardens bind the Voice into the Bell again. The rain stops and the city lives | Bittersweet: the old injustice goes on, and now the wardens are its keepers. "THEN WE KEEP IT." becomes a burden, not a triumph |
| SILENCE, the End | silence | The player does not fight. The Voice is let go, and Bellmourn's borrowed existence ends. The lamps go out | Tragic: innocent people end with the guilty. Never presented as simple mercy |
| SING, the New Song | song | The freed voices sing with the Dawnbringer. It chooses to be the dawn, not the Bell | The world goes on. The dead can rest. Gods and mortals get another chance. Not every wound heals |

**The true ending's requirement is kept:** the seven story wardens befriended and fourteen Echoes found. Odran and Isolde
add lines to SING when their quests are complete; they add no new requirement. The ending still closes with the return to
Gallows Gate at sunrise.

## Death and runs: the rules of returning

1. The Haven flame was lit from the Great Bell's forge, the same fire that cast the Bell.
2. Everything the Bell touched is half outside time while the Wheel turns wrong.
3. When a warden falls, the broken Wheel reaches for their years. The flame catches them first and relights them on
   the Hundredth Night, at the gate.
4. The flame keeps what is bound to it: mastery, Echoes (the memory of a fallen boss), codex knowledge, and the bonds
   between wardens. It cannot keep what was only carried: gear, boons, embers. Embers fed to the fire stay as its
   strength (the shop and upgrades).
5. Bosses tied to the Bell or the Wheel half-remember earlier attempts. Independent creatures do not.
6. The Hollow Warden is anchored to the Wheel, not the flame, so he remembers everything.
7. **Why death still costs something:** every relighting burns some of the flame. Embers, the freed voices, are what
   keep it burning. **Open:** whether the flame could run out.

The game never explains all of this in one place. The codex pages "THE FLAME REMEMBERS" and "AGAIN" (added in this pass)
and the repeat-run boss lines carry it.

## The Drowned Carillon (Veyr)

- **Kept:** all three maps, the foes and the Carillonneur.
- **Veyr's own tragedy:** it begged the Deep Father for protection, and he took the city under.
- **The link to Bellmourn:** for centuries the Rite's emptied dead were dropped on the reef. The Carillonneur rang for
  every one of them, and he remembers Odran's boat.
- **Built in this pass:**
  - A fourth map, the Sunken Streets of Veyr (`veyr`): a drowned street of house fronts, the record house, and a
    merchant ship broken across the square, its cargo of bells spilled.
  - The route now offers a choice between the Bell Reef and the Sunken Streets.
  - A deep creature, the Reef Angler (`js/game/veyr.js`). It bites forward down a marked line, and its lure is a light
    under you that tugs you toward its middle, then snaps shut.
  - Three Veyr events, which the expedition now deals: the Record House (sunken records), the Bell Ship (a lost ship)
    and the Drowned Daughter's Shrine.
  - Two codex pages: the Record House and the Drowned Daughter. Whether she went down with the city or took it down is
    left open.
- **Still proposed:** Veyran relics as their own items, and a fight with the Deep Father or the Drowned Daughter.

## The events: what each one now tells (all 46 kept, mechanics unchanged)

Event texts are kept. A new codex page is unlocked by some events (implemented in this pass, see `EVENT_LORE` in
`js/game/lore.js`); the rest are reread in place.

| Event | What it now shows |
|---|---|
| The Toll Collector | A Hushed still doing his old job: the Hushed were people with trades |
| The Boy Under the Canal | A child Hushed; the Wheel collects from everyone |
| The Backwards Choir | The Listeners' hymn: give the voices back |
| A Lamplighter's Lamp | The Lamplighters' older faith, the Lantern Keeper |
| The Gibbet Cage | The Gaol's dead, emptied before they hanged |
| The Candle-Wife | A voice inside a candle remembers her husband |
| The Court of Rats | Just rats. Not everything is a curse |
| The Hanged Man's Coat | A Rite victim's coat; a Brotherhood seal on the cuff |
| The Fish That Speaks | Veyr's sea still talks |
| The Ship With No Crew | One of the Harbormaster's ships, back from the reef |
| The Tide Bell | A Veyran bell washed up in Bellmourn |
| The Masquerade | The Regent's court cannot leave |
| The Regent's Ledger | The years were bought with the Chancellor's coin |
| The Wall of Names | The Nameless Graves |
| The Forge Still Warm | The Second Casting's furnace |
| The Crow-Masked Rider | The Oath-Sworn are not all cruel |
| The Oath Stone | The Thousand-Eyed Judge watches broken oaths |
| The Well of Voices | Stolen voices pooled under the city |
| The Mirror in the Rain | A reflection that is out of step: the Unremembered, maybe |
| The Lost Child | A family's Hushed child: the personal cost |
| The Apprentice | Another Bram |
| The Procession | The Hushed walk to the Belfry out of habit |
| The Frozen Pilgrims | The Pilgrim's road; Vaelgard's faith |
| The Hoarfrost Bargain | The cold the last king chose |
| A Bell in the Snow | Even the north had bells, cast by Bellmourn's guild |
| The Buried Market | Azareth's everyday life |
| The Glass Field | The weapons of the Red Century melted the sand |
| The Abbot's Prayer | Morrow's refusal to act |
| The Saint's Sarcophagus | The First Flame's martyrs |
| The Chained Angel | A Living Reliquary |
| The Archon's Contract | The Archon trades in truths |
| The Well at the Edge | Something older under the world |
| The Black Sun Shrine | Azareth's star-worship, and the Starless One |
| The Drowned Bells | The Bog Mother's hoard |
| The Bog Wedding | The Nameless Bride |
| The Clockmaker's Offer | Envy's bargain |
| The Gear That Sings | A voice trapped in Ortheon clockwork |
| A Door of Light | The Dawnbringer, dreaming |
| The Voice Whispers | It is tired |
| Feathers Falling | Caelorum's dead |
| The Merchant of Shadows | Things no living craft made |
| A Warden's Memory | The warden's past |
| A Lamplighters' Shrine | The seven lamps |
| The Crow | An Oath-Sworn's messenger |
| A Wounded Oath-Sworn | Orrin's followers are suffering too |
| The Dead at Dice | The Laughing God's games |

The quest steps (15) are kept, and new steps are added for Odran (2) and Isolde (2) in this pass.

## The codex (expanded in this pass)

- The LORE tab gains categories, shown as the subtitle: THE WORLD BEFORE, GODS, CIVILISATIONS, FACTIONS, THE SEVEN
  SINNERS, ARTIFACTS, ACCOUNTS, MEMORIES.
- **Conflicting accounts:** three pages describe the Founder (the statue's inscription, the Cathedral's scripture, a
  victim's testimony). They disagree, on purpose.
- The FOES tab shows each creature's origin under its combat tip.
- The BOSSES tab shows each boss's story line instead of repeating its title.

## The known gaps from the 15 December audit and what this pass does

| Gap | Kind | This pass |
|---|---|---|
| The opening and recruit scenes are unwired | Incomplete content | `prologue.meet`, `haven.ash` and the four recruit scenes are wired. `prologue.road` is superseded by the duel; documented, left in code |
| Odran and Isolde have no story | Incomplete content | Quests, memories, armour names, ally entrances, SING lines |
| Seven quests for nine wardens | Incomplete content | Nine quests |
| Missing bestiary text | Incomplete content | All 65 foes have an origin line; the 5 without tips get one |
| Unlocks against story recruitment | Design inconsistency | Recruit scenes are meetings, not unlocks |
| finale.choice still blames the Wheel | Bug (stale text) | Rewritten |
| Endings staged in the Empyrean, not the Throne | Deliberate fallback (the staging uses the Empyrean set) | Documented; not changed (visuals are out of scope) |
| Act IV–V pool areas have no area bosses | Incomplete content | Not changed in this pass (each needs a new fight) |
| NG+ is only a flag plus Toll 15 Ascended bosses | Partially implemented | Documented; `ngplus` stays unwired (no separate mode exists to start) |
| Ten bosses drop no Echo | Incomplete content | Not changed in this pass: an Echo is a gameplay effect, and the true ending counts Echoes. Proposed for a balance pass |
| The Bell Tower and shards are off | Deliberately disabled | Not reactivated |
| No Sinner of Greed in the game | Missing content (the brief) | The Gilded Chancellor is implemented: an alternate boss of the Gilded Frost, an Echo from Act II, with codex pages and return lines. He drops no Echo (the true ending's count is unchanged) |
| The Drowned Carillon is three maps with no Veyr story | Missing content (the brief) | Expanded: the Sunken Streets map (a choice with the Bell Reef), the Reef Angler, three Veyr events, two codex pages |
| The Chancellor's treasury under Crown Heights | Missing content (the brief) | Implemented: the Gilded Vault, an expedition from the title once the Pale Regent has fallen. It has two maps (the Counting Halls, the Treasury of Years) and two new foes (the Debt-Collector, the Tally Clerk) |
| Found in testing: an event's codex page crashed `applyChanges` | Bug (introduced earlier in this pass, fixed) | Fixed. Before the fix, event rewards did not apply in the game. The error was caught and logged |
| Found in testing: the shrine menu opened under Sister Ash's scene | Bug (introduced earlier in this pass, fixed) | The menu now waits for the scene to end |
| Found in testing: resting at the Haven restores full health, not the stated percentage | Bug (existed before this pass) | **Not changed** (it affects balance). The warden's body in the Haven always has full health, and every save copies it into the run. Needs the author's decision |
