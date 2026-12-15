# Bellmourn: characters, the Seven Sinners and every boss

Part of the master story set (see [README.md](README.md)). This is the working canon of 15 December 2026. **Open**
marks mysteries that are kept open on purpose. Dates use AT / BT (see MYTHOLOGY.md).

## The First Founder

**Before his fall.** He was a mortal governor of a small walled town, not a chosen one and not born great. When the
Great Exodus reached his walls (BT 18), he opened the gates to everyone: mortal refugees, wounded celestials, enemies of
both sides. "An innocent mortal and an innocent god are owed the same roof." He swore the first Wardens to guard people
with nowhere else to go. He acquired the broken relic, had it rebuilt by mortal and divine smiths together, and hosted
the Final Accord under it. All of this is true, and it is why what follows is horrifying.

**His descent.**

| Stage | When | What happened |
|---|---|---|
| The Saviour | BT 18 to AT 0 | The sanctuary, the Wardens, the Casting, the Accord |
| The King | AT 0 to 30 | Statues, histories and pilgrims. He began to enjoy it |
| The Fear | about AT 30 | His companions aged and died. He saw he would be replaced, and remembered wrongly |
| The Obsession | AT 30 to 52 | Longevity research on war remains. Rejuvenation that faded |
| The Betrayal | AT 52 | He invited the Dawnbringer, the Accord's divine architect, to renew the peace. He imprisoned it under the Belfry and blamed divine extremists. Over time its deeds were credited to him |
| The Eternal Crown | AT 52 to 412 | Centuries of extraction. The Atrocities (below). The sanctuary became a fortress and the Wardens became its enforcers |
| The Apotheosis | AT 412 | He tried to anchor his mind in every prayer, statue, record and memory of him, so that he could not be destroyed without erasing him from history. Then he disappeared |

**The Atrocities.** They are told through implication, documents, places and character reactions, never through gore.

- **The Nameless Graves.** His opponents were executed and erased from the records. (The Ossuary, the Shades, the Wall
  of Names event.)
- **The Second Casting.** The Bell was recast around unwilling subjects. (The Bell Foundry, Bram's quest.)
- **The Stolen Voices.** Prisoners' voices, memories and years were rung out of them. These were the first Hushed. (The
  Gaol, Kestrel's quest.)
- **The Living Reliquaries.** Captured celestials were kept alive as sources of power. (The Chained Angel event, the
  Hollow Angels.)
- **The Severed Bloodline.** He had his own heirs killed when they threatened his rule. (Proposed: the Pale Regent is
  descended from the one heir who was hidden.)
- **The Great Revision.** Archives were burned and rewritten to glorify him. (The Hollow Archon's discovery.)
- **The Unwritten Children.** Children born with divine traces were taken and experimented on. The practice survived
  him: Isolde is one of the last. (The Hollow Mother, the Lost Child event.)

**Open:** what happened at the Apotheosis. The theories are all kept open:

- he ascended;
- he died;
- his mind broke into pieces across everyone who remembers him;
- he is trapped in the Dawnbringer's dream;
- something else replaced him.

The First Founder the player fights in the Cradle of Bronze may be him, an echo, a memory, a piece of him, or an
impostor. The game must never settle it.

## The Seven Sinners

They are seven people, not seven demons. They come from different centuries and peoples and are not one
organisation. Their stories are connected through forbidden documents (proposed: "the Seven Seals" codex chain, below).
None introduces an eighth sin.

| Sin | Sinner | Titles | Belief | Era | Encounter |
|---|---|---|---|---|---|
| Pride | The First Founder | Humanity's Saviour, the Eternal King, the Forgotten God | The world cannot be trusted to go on without him | BT 18 to AT 412 | Act V, the Cradle of Bronze (`firstfounder`) |
| Greed | The Gilded Chancellor (Ambrose Vell) | The Collector of Years, the Merchant King | Everything has a price | AT 430 to now | **New** (`chancellor`, a Treasury under Crown Heights) |
| Wrath | The Stilled Ronin | The Last Blade of Shinkara, the Man Without a Country | No peace while the guilty live | BT 140 to now | Alternate boss (`ronin`) |
| Envy | The Clockmaster | The False Creator, the Architect of Tomorrow | Mortals deserve everything the gods have | about AT 200 to now | Act III, the Clockwork Spire (`clockmaster`) |
| Gluttony | Mother Tallow | The Devouring Saint, the Mother of the Endless Flame | There is no such thing as enough | about AT 1010 to now | Act I, Lantern Row (`tallow`) |
| Lust | The Pale Regent | The Queen of the Endless Masquerade | What I desire belongs to me | about AT 740 to now | Act I, Crown Heights (`regent`) |
| Sloth | Abbot Morrow | The Sleeping Saint, the Keeper Who Turned Away | Suffering is inevitable; intervening only makes more | about AT 680 to now | Act II, the Catacombs (`lich`) |

### Greed: the Gilded Chancellor, Ambrose Vell (new)

- **Origin.** He was a Chancery clerk who found the Founder's extraction ledgers after the Apotheosis. Where the
  Testament saw scripture, he saw a market. He sold years: the rich bought decades; the poor sold their futures to clear
  debts; prisoners sold theirs for release, and the Gaoler supplied them. He grew so rich that money stopped meaning
  anything, and he kept collecting anyway. He has bought about six hundred years for himself.
- **Look.** Ceremonial gold over a starved body, a coat of stitched contracts, chains of coin, a ledger chained to his
  wrist. His coinage is stamped with the Golden Hand.
- **Fight (implemented in this pass; `js/game/chancellor.js`).** He fights on the frozen Crown Heights (the Gilded
  Frost variant), drawn half the time instead of the Stilled Ronin. He also returns as an Echo from Act II on.
  His home is **the Gilded Vault**, an expedition from the title that opens once the Pale Regent has fallen (act 8,
  like the Drowned Carillon's act 7). It has two maps: the Counting Halls (`counting`), then a shrine or merchant, then
  the Treasury of Years (`treasury`), where he fights on his own floor. His keepers there are new foes
  (`js/game/vault.js`):
  - The Debt-Collector swings a weighted chain round up close and throws it down a marked line from further off.
  - The Tally Clerk throws three coins at marked spots, and now and then places a lien under you: a gold circle that
    closes a moment later.
  - Part one, a clerk with a gilded cane: a cane cut, a fan of coins thrown at marked spots, the ledger's chain whipped
    forward in a line, and Pale Knights called as debt-collectors.
  - At half health he pays with his own years. He loses 4% of his health on the spot and moves faster, and says
    "EVERYTHING HAS A PRICE. EVEN THIS." Gold then rains on marked spots near you, and the audit rolls out from him in
    rings with a gap to step through.
  - Every blow is marked first.
  - Simulated (6 seeds, tier 6): the skilled bot wins 67-100% with every warden. The button-masher wins rarely with most
    wardens, but often with Hollis, the tank.
- **Lines.**
  - Intro: "EVERYTHING HAS A PRICE, WARDEN. LET US DISCUSS YOURS."
  - Fall: "I CAN PAY... I CAN STILL PAY..."
- **Ties.**
  - The Gaoler sold him prisoners.
  - The Pale Regent's endless masquerade is paid for in his coin.
  - The Restorationists are funded by him.

### Wrath: the Stilled Ronin

- **Origin.** He was a sworn blade of a Shinkaran house, and in the war he watched his homeland burn. He began by
  hunting the gods and generals responsible. He went on to hunt their allies, then their descendants, then whole
  peoples. A forbidden Shinkaran stillness technique stops his body between breaths; he has lived about 1180 years one
  held breath at a time.
- **In Bellmourn.** He came hunting the Founder's line and has stood unmoving for a hundred nights since the Bell
  stopped, because the Founder's line is still there and he cannot decide whom to kill first.
- **Lines.** "I STOOD STILL SO I WOULD NOT FORGET ONE NAME." / "ONE NAME... LEFT..."
- **Proposed later content.** A Shinkara expedition.

### Envy: the Clockmaster

- **Origin.** An Ortheon scholar of the broken empire who wanted to free mortals from needing gods. He came to need to
  surpass every divine work. He replaced his body with clockwork and built automata and alternate versions of himself.
- **In Bellmourn.** The Ascendants hired him to keep the Wheel's time. He no longer wants to improve mortals; he wants
  to replace them with something he thinks deserves godhood.
- **Fight.** The Act III boss is unchanged.

### Gluttony: Mother Tallow

- **Origin.** She was prioress of the Lamplighters and kept the sanctuary flames that sheltered refugees. When the
  flames began to die (the Great Decay), she found that stolen voices kept them burning. It was little at first, then
  everyone who came for shelter. Now she eats voices directly, and with them their memories and feelings. Hundreds speak
  through her; none of them can speak alone.
- **Sister Ash.** Ash was her novice and the closest thing she had to a daughter. Tallow taught her that "a flame is a
  promise kept". Their bond is the centre of the fight.
- **Fight.** Lantern Row, unchanged.

### Lust: the Pale Regent

- **Origin.** She is descended (proposed) from the one heir the Founder failed to kill. She became obsessed with a
  courtier who refused her and tried to leave her court. She bound him with forbidden magic paid for in the
  Chancellor's years, then bound the whole court so no one could ever leave her again. The masquerade has run for three
  centuries. Every bow and every compliment in it is compelled.
- **Her old lines, recontextualised.** "Up here we paid for the night to stay" is literal: her court bought the endless
  night from the Chancellor so the ball would never have to end at dawn.
- **Fight.** Crown Heights, unchanged.

### Sloth: Abbot Morrow

- **Origin.** He was an abbot of the Preservers who found the full record of the Founder's crimes in the Catacombs
  archive (about AT 680). He had the standing to expose it and chose not to, again and again, for the sake of
  "stability". He withdrew among the dead he could have saved and made himself a lich to keep from having to decide.
- **Fight.** Act II, unchanged. The internal key `lich` is unchanged.

**Proposed optional storyline: "The Seven Seals".** Each Sinner leaves one sealed document (a codex chain). Reading all
seven unlocks a reward and a secret encounter (Proposal, not built).

## Saint Silence (Orrin)

He was the most respected Warden of his generation, keeper of the Great Bell, and Carmine's master. The Hollow Choir
told him half the truth. He found the rest himself:

- the Dawnbringer chained under the Belfry;
- the Stolen Voices and the bought years;
- the Testament's hand on the Crown.

He took it to the Crown and the Cathedral, and they refused to end it. He decided that keeping Bellmourn prosperous meant
keeping its crimes going, and he stopped the Bell (AT 1043). He did not understand how badly the city depended on it.
His choice made people suffer at once, and he has watched it every night since. He is not a villain and not a saint.

The Act I fight is preserved, as is the mentor and apprentice core. Working dialogue for `silence.pre` (adapted from the
master direction):

> CARMINE: YOU SWORE TO PROTECT THESE PEOPLE. / SILENCE: I DID. / CARMINE: THEN LOOK AT WHAT YOU'VE DONE. /
> SILENCE: I HAVE. EVERY NIGHT. / CARMINE: WHY? / SILENCE: BECAUSE I FINALLY LOOKED AT WHAT WE WERE PROTECTING.

After the fight, these are preserved: the Bell rung three times, the dawn returning for a moment, Tam, the crack. They
now mean that the old system can be forced to run for one more dawn, and that the cost shows at once.

## The nine wardens

Their looks, weapons, skills, ultimates, mastery, traits, unlocks and cosmetics are unchanged. The armour-name ladders
for Odran and Isolde are added in this pass. They do not all agree about the ending (see CAMPAIGN.md).

| Warden | Id | Wants | Flaw | Thread with the others |
|---|---|---|---|---|
| Carmine, the Bell-Warden (blade; pronouns are the player's choice) | warden | To understand why Orrin did it | Still loves him | Unknowingly stood guard at Gaol and Foundry doors on the Testament's nights |
| Vesper, the Night Huntress (crossbow) | huntress | Tam back, before anything else | Trusts no one | Learns Tam was taken by the Gaol's sweeps, signed by the Gaoler |
| Bram, the Bellbreaker (hammer) | bellbreaker | To break what he helped make | Guilt makes him reckless | Poured the handbells used in the Last Rite, Isolde's among them |
| Sister Ash, the Lamplighter (lantern staff) | lamplighter | To keep faith in the flame without keeping faith in Tallow | Believes she must carry everyone | Tallow was mother to her |
| Kestrel, the Gaoler's Daughter (twin knives) | kestrel | To undo her father's work, and to decide if he can be forgiven | Anger | Recognises Hushed faces from her father's cells |
| Hollis, the Drowned Bellman (anchor) | hollis | To remember what happened under the water | Half of him is still there | Rang the harbour bell over the Harbormaster's ships and never asked what they carried |
| Mother Wren, the Choir-Witch (choir fork, hymns) | wren | To give the stolen voices back | Her old hymns still answer her | Her emptying hymns were sung at the Last Rite |
| Odran, the Penitent (censer-flail) | penitent | Penance that does not pretend to be forgiveness | Thinks he deserves nothing | Escorted Isolde to her rite |
| Isolde, the Bell-Choir (handbell) | bellchoir | To give each of the voices in her a name | She is not sure which thoughts are hers | Odran walked her to the block; Bram's foundry cast her bell |

### Odran, the Penitent (new narrative)

- **Past.** For twenty years he was a hooded executioner of the Brotherhood of the Last Rite. He believed the Rite was
  sacred: a handbell was rung over the condemned to "free their sins" before the block. He did not know the bell took
  their voices and years for the Crown. After the Rite, the emptied bodies were shipped to the Bell Reef and dropped into
  Veyr's drowned city, which is why he has to go there.
- **Turning.** On the Night of Silence the Bell stopped, and the reef rang back. He heard every voice he had silenced.
  He put away his axe, took up the Rite's censer as a flail, and walked into the sea to find them.
- **The Drowned Carillon link.** The Carillonneur has rung for every body that came down for a thousand years. He
  remembers Odran's boat. (This is why the expedition is part of Odran's unlock.)
- **Quest, "The Censer's Ashes".**
  - Step 1, "The Ledger of the Rite": a Brotherhood record listing the names he condemned.
  - Step 2, "The Reef Remembers": the reef rings every name back.
  - It ends at the fire, where he says them aloud.
- **Memory.** "ODRAN, HOODED, HANDING A FRIGHTENED GIRL A HANDBELL. 'HOLD THIS. IT WILL BE OVER SOON.'"
- **Armour ladder:** SACKCLOTH ROBE / RITE-KEEPER'S HABIT / ASH-STAINED MAIL / VESTMENT OF THE LAST RITE.
- **Ending.** He does not ask to be forgiven. In SING, he rings the reef bells for the last time so the drowned can
  rest.

### Isolde, the Bell-Choir (new narrative)

- **Past.** She is one of the Unwritten Children: born with a trace of divine essence, taken from her family at seven,
  and raised in a Testament house. At fifteen she was brought to the Last Rite as a "vessel": the Restorationists wanted
  to see whether a child with divine traces could hold the voices taken in a Rite without dying. Odran walked her to it.
  The headsman's stroke never came, because the Rite-master wanted the vessel alive. She survived holding forty-one
  stolen voices. Odran never knew she lived.
- **Now.** She hears the forty-one constantly. Her powers are their voices: when she rings, they sing. She has escaped,
  and she does not know which of her thoughts are her own.
- **Unlocks.** Unchanged: the Tolling and Boss Rush challenges. In the story, she finds the wardens because the Tolling
  draws her, and every daily toll is a voice she is trying to return.
- **Quest, "Forty-One Names".**
  - Step 1, "The Vessel's Record": her own file from the Testament house.
  - Step 2, "The Name That Was Mine": in the Glass Orchard, the one voice of the forty-two that is hers.
- **Memory.** "ISOLDE AT SEVEN, SINGING A COUNTING SONG. THE MEN AT THE DOOR COUNTED WITH HER."
- **Armour ladder:** NOVICE'S SHIFT / VESSEL'S ROBE / CHOIR OF FORTY-ONE / VESTMENT OF THE FORTY-TWO.
- **Ending.** In SING, the forty-one leave her for the new song, one by one, and she is the forty-second voice, singing
  alone for the first time.

### Story-warden additions (existing quests kept; endings deepened)

- **Carmine:** Orrin's Letter now ends with the last page: "I LOOKED AT WHAT WE WERE PROTECTING. IF YOU LOOK TOO, DO
  NOT LOOK ALONE."
- **Vesper:** Tam's Toy Bell is unchanged. New tension: when she learns that the Gaol's sweeps took Tam, she wants the
  Gaoler's daughter, Kestrel, to answer for him. They do not settle it.
- **Bram:** The Last Mould is unchanged. The Bellfounder kept the mould of the Second Casting, not only of the silent
  bell.
- **Sister Ash:** The Seven Lamps is unchanged. The last lamp holds a lamplighter's prayer to the Lantern Keeper, older
  than Tallow's rule.
- **Kestrel:** Her Father's Last Cell is unchanged. Cell 901 held one of the Living Reliquaries. Kestrel's choice about
  her father is left to her ending line.
- **Hollis:** The Harbour Clapper is unchanged. He finally remembers the ships he rang for.
- **Wren:** The Backwards Hymn is unchanged. The hymn sung backwards is the Listeners' "Returning".

## The Hollow Warden (rival)

The adaptive rival and its nine ranks are kept exactly as they are.

**What the player can learn:**

- He is a Warden who remembers every attempt, runs included, more clearly than the player does.
- His bell never rang. Every original Warden was given a bell at the Founding, and his is cracked and silent.
- He is less sure every time that the player can save anyone.
- He adapts because he remembers.

**Dialogue by rank.** Implemented in this pass: one line per rank, shown when he appears. In order:

1. "AGAIN, WARDEN?"
2. "YOU DODGED LEFT LAST TIME TOO."
3. "I HAVE WATCHED YOU DIE ON THIS STREET."
4. "THE FLAME KEEPS BRINGING YOU BACK. IT NEVER ASKS YOU."
5. "MY BELL NEVER RANG. DID YOU KNOW THAT?"
6. "I WAS SWORN BEFORE THE BELL WAS CAST."
7. "I HAVE SEEN HOW EVERY ROAD ENDS. ALL THREE OF THEM."
8. "STOP. I AM TRYING TO SPARE YOU THE LAST ONE."
9. "THEN RING IT. AND REMEMBER ME WHEN IT DOES."

**His identity.**

- **Working interpretation**, not stated in the game: he is the first Warden the governor swore at BT 18, who gave his
  whole life at the Casting. His years are in the Bell, so he is anchored to the Wheel, not the Haven flame. That is why
  he remembers everything and cannot rest.
- **Open:** his name, and whether he wants to stop the player or push them toward SING.
- **Proposed, not built:** an optional final duel, and a playable form.

**The "parry" tracking.** The audit flagged it as unused. It is used: `rival.js` fills the `parry` habit from perfect
dodges (there is no parry in the fight sim) and uses it to choose his feinting style. The name is misleading, but
nothing is broken, so the code is left as it is and no parry was added.

## The bosses (24 existing + 1 new)

The internal ids, phases, Ascended forms, interludes, arenas and moves are all unchanged. These are the new
backgrounds; the codex and boss lines in the game are updated in this pass.

| Boss | Id | Story role |
|---|---|---|
| The Gaoler | gaoler | Kestrel's father. Ran the Gaol that supplied the Rite, and sold prisoners to the Chancellor. Half-remembers past runs ("I WATCHED THEM BURY YOU") |
| Mother Tallow | tallow | Gluttony. See above |
| The Harbormaster | harbormaster | Shipped the emptied condemned out to the Bell Reef. "The tide brings me the drowned" |
| The Drowned Deacon | deacon | Leader of the Choir's Stillness. Discovered the truth and concluded nothing should ever sound again |
| The Ossuary Knight | ossuary | Guardian of the Nameless Graves: he keeps the erased names, on Crown orders, so nobody can read them. "Your name was not here yesterday" |
| The Bellfounder | founder | Bram's master. Guild keeper of the Second Casting's secret. Poured the silent bell for Orrin. (The id `founder` means the Bellfounder, not the First Founder) |
| The Pale Regent | regent | Lust. See above |
| Saint Silence | silence | See above |
| The Hoarfrost King | frostgiant | Vaelgard's last king; his spell froze his capital to keep it from dying |
| Ashmaw | sandwyrm | An ancient wyrm, a natural species far older than Azareth. It eats what the sand buries. Not cursed, just hungry |
| Abbot Morrow | lich | Sloth. See above |
| The Hollow Archon | archon | An Azarethi scholar from the war era who found Unremembered writing under Azareth and the Founder's original records under Bellmourn. He knows about the Great Revision ("the false world") and the Wheel. His title is his own boast: that he "tolled" the real history back into the world. The Hollowing follows him |
| The Bog Mother | bogmother | An ancient being of the Unmarked Lands. She hoards drowned bells because the voices in them talk to her. Not Bellmourn's creature |
| The Clockmaster | clockmaster | Envy. See above |
| The Wheel | wheel | The Weaver's machine, rebuilt by Ortheon hands for the Testament: the Dawnbringer's jailer |
| The Drowned King-Crab | kingcrab | An independent, territorial ancient beast of the harbour mud |
| The Hollow Mother | hollowmother | Made of the grief of the Unwritten Children's mothers; it nurses the dark like a child |
| The Stilled Ronin | ronin | Wrath. See above |
| The Smiling Guest | smiling | **Open.** Something learning to be a person from the outside. Possibly an Unremembered imitation |
| The Pyre Saint | pyresaint | The last martyr of the First Flame's faith, suppressed in the Great Revision. Burned herself for the truth, and now demands that others burn too |
| The Last Seraph | seraph | Guardian of Caelorum's last ordinary celestials, hidden in the Broken Halo. She guards the way to the Dawnbringer because it is the last god who protected her people. Not the Founder's herald |
| The First Founder | firstfounder | Pride. See above. His real state is **Open** |
| The Voice | god | The Dawnbringer, after about 990 years of being drained. Its anger is earned |
| The Carillonneur | carillonneur | Veyr's last bell-player. He rang the bells as the Deep Father took the city down, and has rung for everything that has sunk since, the Rite's dead included |
| **The Gilded Chancellor** | chancellor | **New.** Greed. See above |

**Repeat-run lines (implemented in this pass).** Bosses tied to the Bell or the Wheel half-remember earlier runs. Each
says a different line the second and later times the player meets it in a save:

- **The Gaoler:** "YOU AGAIN? NO... I WATCHED THEM BURY YOU."
- **The Pale Regent:** "HOW MANY TIMES MUST WE HAVE THIS DANCE?"
- **The Ossuary Knight:** "YOUR NAME WAS NOT HERE YESTERDAY."
- **Saint Silence:** "WE HAVE STOOD HERE BEFORE. I STILL HAVE NOT CHANGED MY MIND."
- **Mother Tallow:** "I REMEMBER THE TASTE OF YOU."
- **The Bellfounder:** "I'VE POURED YOU BEFORE, BOY. YOU COOLED WRONG."
- **The Clockmaster:** "THIS HOUR AGAIN. I HAVE COUNTED THEM."
- **The First Founder:** "THEY REMEMBER ME. DO THEY REMEMBER YOU?"
- **The Wheel:** "AGAIN. AGAIN. AGAIN."

Independent creatures do not remember: Ashmaw, the Bog Mother, the King-Crab and the Hoarfrost King.
