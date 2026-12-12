# Skybreaker — Varric, The Returner (working title)

A cinematic turn-based pixel-art boss fight built from the author's own reference image
(`art_source/ref_varric.png`). Plain JavaScript and canvas, no build step: open `index.html`
through any static web server (for example `python3 -m http.server` in this folder).
This folder is its own project. It shares no code, content or assets with Tower of Wishes.

## How it plays

Title → **the Journey** (act map, party skill trees, the Merchant's shop; see `docs/STORY.md`)
→ **the Merchant** (buy Skybreaker or leave it; the choice is saved) → Varric's entrance
→ the fight → phase two, **The Unreturned King** → victory or defeat (retry costs nothing).
Act II, **the Drowned Ruins**, opens once Varric falls: the Ancient Guardian Ω, and Selene joins
(the party becomes four). Act III, **the Hollow Archive**, opens once the Guardian falls: two
fights against the Archive's own (Ink Hounds and a Page Wraith; then two Chained Readers and a
Bookbound Sentinel), then the Archivist, whose phase two opens the book in its chest and *unwrites* a hero (skills and
techniques sealed for two turns; dodge Unwrite late to avoid it). Act IV, **the Moon-Throne**,
opens once the Archivist falls: Varric fights beside the party as a guest (five heroes), with
two-hero combos for the other pairs; two fights against the Collector's court, then the
Collector, whose lantern ward turns most blows (Varric and the piercing combos cut through it).
At half his life the throne rises and Varric gives his life to break the ward: he leaves the
party for good. Act V, **the Unreturned**, opens once the Collector falls: inside the Moon, one
fight in three phases against the Unreturned (Varric's crown, Ronan's face). At two thirds its crown
drowns and it fights with echoes of the bosses before it; at one third Skybreaker's light cracks it
open and the party takes the **Skybreaker form** (the fallen stand, every hero can use Skybreaker).
When it falls, Skybreaker breaks and the player chooses the ending: **Unreturned** (Ronan) or
**Remembered** (Selene takes his place). The choice is saved and shown on the Journey.

- **Turns:** the timeline at the top right shows who acts next (speed based).
- **Menu:** Attack / Skills / Techniques / Items / Defend, as in the reference. Techniques use
  the three diamonds on each card; two are combos with a partner.
- **Defence:** when Varric swings, a ring closes on the target. Press **J / Space** to parry at
  the moment it closes, or **K / Shift** to dodge a little earlier. Some blows can't be parried
  (dodge them), some come late or fast. A fully parried chain earns a counter. Touch: the
  PARRY / DODGE buttons.
- **Break:** filling Varric's Break bar (gold strip under his panel) staggers him.
- **The Merchant choice:** leave Skybreaker and Varric wields it (the reference's
  "You didn't buy it… now he has it."). Buy it and Ronan fights with it, and Varric brings
  grave-iron and a different move (Grave Cleave).
- **Settings** (pause button, top centre, or P): animation speed, defence timing (ring cue,
  wide windows, no cue, automatic), reduced flashes, camera shake, full auto, skip the intro,
  music and sound volume, reset the saved Merchant choice.

## Status (honest)

**Built and tested**
- The full encounter, both phases, both Merchant outcomes, win and lose, retry.
- Everything on screen is a real asset: the background plate, the four characters, every
  UI frame, portrait and icon were cut out of the reference (`tools/cut_*.py`,
  `tools/make_plate.py`); nothing is a screenshot with invisible buttons.
- 44 baked pixel effects (`tools/bake_fx.py`, PNG sheets with separate glow layers), the
  boss entrance (filmed in the courtyard: crane down, over the shoulder, a glimpse in the
  lightning, his drop and landing, then the name and Skybreaker cards), the phase-two transition, victory and defeat sequences.
- Sound: 26 effects, a wind loop and two music loops, all synthesised by `tools/make_sfx.py`
  (nothing to license).
- Tests: `node test/battle-test.js 300` (balance: about 21–25 % wins with no defence,
  62–69 % with some, 89–94 % with good timing, 0 timeouts; the Guardian at Lv 15 about
  35 / 71 / 91 / 97 %; the Archivist at Lv 17 about 53 / 78 / 90 / 98 %),
  `NODE_PATH=$(npm root -g) node test/act2-check.js OUTDIR [844x390]` (Act II in the browser:
  intro frames, the fight on full auto, a screenshot per move), `test/act3-check.js OUTDIR
  [844x390] [auto|off]` (the same for Act III; `off` lets hits land so Unwrite seals a hero) and
  `test/group-check.js OUTDIR [844x390] [archive_1|archive_2]` (an Archive group fight: the
  journey's next step, the target picker by keys and by a tap, then full auto to the end),
  `test/act4-check.js OUTDIR [844x390] [throne_1|throne_2|collector]` (an Act IV fight from the
  journey: intro, full auto, a screenshot per party and enemy move, the phase-two scene),
  `test/act5-check.js OUTDIR [844x390] [ronan|selene] [full]` (the Unreturned from the journey:
  intro, the three phases on full auto with its health cut to a quarter unless `full`, the ending
  choice, the chosen ending and the end card) and
  `NODE_PATH=$(npm root -g) node test/browser-check.js OUTDIR 40 [buy]` (plays the whole
  fight in headless Chromium on full auto, screenshots, console errors) and
  `NODE_PATH=$(npm root -g) node test/touch-check.js OUTDIR 844x390` (iPhone-sized touch run:
  taps the real menu hit areas, opens a list, attacks, checks the PARRY / DODGE size).
- **Phones:** short screens switch to the large interface (Settings → Interface size): a column
  of big buttons on the right, tall PARRY / DODGE buttons, bigger pause and full-screen buttons,
  a closer camera. The frames are stretched from the reference's own panels.

**Limits and placeholders**
- **Animation is cut-out puppetry.** The characters come from one still image, so attacks are
  moved, rotated and squashed body parts plus baked idle loops (cloth, breathing). Real
  authored frames (wind-ups, swings, hurt, death) need new art: about 6–10 clips per character.
- **Music loops are placeholders** (a synthesised drone and pulse). Swap in real tracks with
  the same names in `assets/sfx/`.
- **No merchant character or shop scene**: the Merchant is a choice card.
- **Not tested:** a real phone or tablet, Safari, and the sound by ear (it was checked by
  level and length only).
- **Act II** (from `art_source/ref_guardian.png`): the ruins plate (`tools/make_plate2.py`), the
  Guardian, the party seen from behind and Selene (`tools/build_act2.py`), their portraits
  (`tools/cut_act2_ui.py`). The field is the mirror image of that picture so the party keeps the
  right-hand side, and every sprite is flipped back so it looks as drawn. The Guardian's moves
  (Claw Sweep, Ruin Slam, Core Charge → Core Beam, Undertow, Halo Fall in phase two), its intro,
  phase two and defeat scenes, and Selene's four actions are in. Act II attacks are still
  puppetry with afterimages, like Act I. Not built yet: hero swaps and enemy groups.
- **Act III** (built from both reference pictures): the Archive plate (`tools/make_plate3.py`,
  the ruins recoloured into a library: shelves, candles, drifting pages, a reflecting floor) and
  the Archivist (`tools/build_archivist.py`: Varric's frame recoloured, the cape torn into pages,
  a blank page for a face, books and chains added in pixel work, a quill blade on his weapon
  rig, the chest book). Its moves (Quill Strike, Chain Lash, Page Storm, Ink Well → Ink Tide,
  Unwrite in phase two), intro, phase two and defeat scenes are in. New effects: pages, chains,
  ink wave, ink splash, ink sigil.
- **Act III groups:** the four regular enemies (`tools/build_archive_foes.py`, run from `tools/`):
  the Page Wraith (Varric's frame, cut into tapered strips of page below the waist), the Ink Hound
  (the Guardian scaled down and inked), the Chained Reader (Lys's frame, a chain for a staff, an open
  book) and the Bookbound Sentinel (Baird's frame in stone, a book cover for a shield). Fights can
  hold several enemies: Attack and enemy skills open a target picker (arrows, or tap an enemy),
  each enemy has a life bar overhead, the turn bar names twins A / B. Statuses: **Inked** (a Hound's
  Bite: 6 % of max HP a turn, Mend washes it out), **Bound** (a Reader's chain: the hero's next
  turn comes later), **Guarded** (a Sentinel covers an ally, who takes half until the Sentinel
  moves again; Thread Cut or a Break ends it). Earthbreaker hits every enemy of a group. The
  Journey plays Act III's three fights in order (Fight 1/3, 2/3, then the Archivist).

- **Act IV** (built from both reference pictures): the Moon-Throne plate (`tools/make_plate4.py`,
  the courtyard recoloured under a huge crimson Moon and a starfield, the falls turned to dust),
  the Collector (`tools/build_collector.py`: Varric's frame in a velvet robe and starred mantle, a
  porcelain mask, four sleeved arms each with a lantern, a segmented crimson halo and a throne as
  separate sprites) and his court (`tools/build_throne_foes.py`): the Lantern Bearer (Lys's frame,
  hooded, a crook with a lantern), the Moon Moth (Varric's cape cut into four wings), the Hollow
  Knight (Ronan in ash, faceless, his blade snapped) and the Collector's Mask. Varric fights on the
  party's side (his own sprite and moves, a card portrait cut from the reference). Rules: the
  **Ward** (the Collector takes 55 % from everything but Varric and the piercing actions), the
  **Price** (the tithe moves take a hero's pips and up to 20 SP), **Moon Dust** (slows a hero),
  a **Hollow Knight returns once** at 40 %, a **Mask weeps** to mend the most hurt of its own, and
  five combos (Sigil Edge, Crossing Moons, Silver Echo, Moonward, Moon and Crown). Each has its
  choreography; the Collector has an intro, a phase-two scene (the throne rises; Varric's Last
  Return breaks the ward and he fades into gold) and a defeat scene.

- **Act V** (built from both reference pictures): the Inside the Moon plate (`tools/make_plate5.py`:
  the ruins plate turned over so the drowned towers hang from the sky, recoloured pearl and pale
  violet, a pale sea below) and the Unreturned (`tools/build_unreturned.py`: Varric's frame in a
  pale robe and a cape of sea and light, Ronan's face from his card portrait with crimson eyes,
  Varric's crown, Skybreaker drained pale; a phase-three version cracked with gold). Rules: three
  phases (cuts at two thirds and one third), the echoes in phase two (Ink Tide, Core Beam, Price of
  Return, from the earlier bosses), the **Skybreaker form** in phase three (the fallen rise at half
  health, everyone to at least 60 % HP and SP, full pips, seals and ink cleared, +10 SP a turn,
  blows ×1.3, and Skybreaker in every hero's Techniques), the Last Return (a charge, not in the
  first turns of a phase). Each move has its choreography; the boss has an intro, two phase scenes,
  a defeat scene and the two endings with an end card.

- **Progression** (`js/progression.js`, the Journey's Gear, Moonwell Depths and New Moon
  screens): **gear** (a weapon, armour and two charms per hero; four rarities; upgrades to +10;
  three sets with 2- and 4-piece bonuses; every won fight drops a piece, a boss or every fifth
  floor two; a bag of 60, the weakest spare piece sold when it is full; spare pieces sold in
  bulk), the **Moonwell Depths** (open once Act II is cleared: endless floors of the Archive's
  and, after the Collector, the Moon-Throne's enemies, growing about 9 % in health and 6 % in
  attack a floor, in a teal drowned-library plate, `tools/make_plate6.py`; each floor pays XP,
  gold and Echoes; Farm replays the deepest floor for half the Echoes), **Echoes** (+1 % Attack,
  Magic, Health or Defence for the whole party per rank, no cap, each rank 16 % dearer), the
  **New Moon** (after the ending: the story, levels, gold, items and floors start over; gear,
  Echoes and Sigils stay; each Moon Sigil gives +2 % to every stat and +5 % XP and gold) and
  **training while away** (3 XP a minute while the game is closed, from 10 minutes up to 8 hours;
  it can be turned off under Party). Tests: `node test/progression-test.js` (gear, the Depths,
  the New Moon, training) and `NODE_PATH=$(npm root -g) node test/depths-check.js OUTDIR
  [844x390]` (the screens in the browser: training, floor one on auto, loot, wearing and
  upgrading, an Echo, the New Moon). A simulated party starting after Act II reaches about
  floor 50 in 200 fights. No paid purchases.

**Proposals awaiting the author's approval** (written for the build, not canon): the move,
skill, item and technique names (Lunge, Severing Arc, Thread Cut, Severance: Hundred Seams,
Sigil Bolt, Ward, Hex of Stillness, Mend, Echo Burial, Shield Bash, Intercept, Earthbreaker,
Debt of Flesh, Rising Verdict, Prism Lock; Crimson Tonic, Moon Ether, Ember of Return; Royal
Severance, Falling Heavens, King's Procession, Silent Reversal, Skybreak, Grave Cleave,
Spectral Procession, Gravity Rend, Heaven's Rain, Sudden Descent, The King Returns), the
phase-two name "The Unreturned King" (from the brief), the Archivist's move names (Quill
Strike, Chain Lash, Page Storm, Ink Well, Ink Tide, Unwrite; drawn from the approved outline), the
Archive enemies' move names (Rake, Paper Cut, Bite, Pounce, Read Aloud, Bind, Shield Slam, Guard),
the statuses Inked, Bound and Guarded, the two group line-ups and their hint texts, the stats, and
the title "Skybreaker". Act IV: Varric's guest moves (Royal Severance, King's Procession, Grave
Cleave, The King Returns, reused from his boss moves), the combo names (Sigil Edge, Crossing
Moons, Silver Echo, Moonward, Moon and Crown), the Collector's moves (Lantern Lash, Many Hands,
Price of Return, The Collection, Moon Tithe, Halo of Debts), the court's moves (Lantern Swing,
Gather, Wing Gust, Moon Dust, Hollow Cut, Grave Thrust, Mourning Gaze, Weep), the Ward and the
Price mechanics, "Last Return", the two line-ups (two Bearers and a Moth; two Hollow Knights and
a Mask), the hint texts, the victory line "Varric is not coming back.", and all the numbers.
Act V: the phase names "The Drowned Crown" and "The Skybreaker Form", the Unreturned's moves (Crown
Sweep, Borrowed Seams, Forgotten Name, The Last Return, Echo: Ink Tide, Echo: Core Beam, Echo: Price
of Return, Skyfall, Unmaking), the Skybreaker technique and the form's rules, the ending-choice
screen ("Ronan" / "Selene") and the ending lines and titles, the hint texts, and all the numbers.
Progression: the gear names (Oath Blade, Tide Staff, Lantern Maul, Oath Mail, Tide Robe, Lantern
Plate, Oath Sigil, Tide Pearl, Moon Feather, Lantern Ember), the rarity names and odds (Common,
Rare, Epic, Legendary), the set names and bonuses (Crimson Oath, Silver Tide, Hollow Lantern),
upgrade and sale prices, the bag size, the Depths' opening after Act II, its look, line-ups, growth
and rewards, Farm, the Echo stats and costs, what the New Moon keeps and what a Sigil gives, the
training rate and cap, and the screen labels.

## Files

| Path | Role |
|---|---|
| `js/progression.js` | Experience, levels, skill trees, gold, shop prices. Pure (`node test/progression-test.js`) |
| `js/journey.js` | The act map, party/skill-tree and shop screens |
| `js/battle.js` | Rules: party, actions, Varric's moves, turn order, Break, defence outcomes. Pure, runs in Node |
| `js/engine.js` | Canvas, asset loading, game-time tweens, hit-stop, input, audio |
| `js/scene.js` | The stage: actors (puppets), effects, lights, reflections, ambience, screen effects |
| `js/hud.js` | The interface from the reference |
| `js/moves.js` | Choreography for every action and move; defence timing |
| `js/cine.js` | Cinematics: entrance, cut-ins, phase two, victory, defeat |
| `js/game.js` | Flow, menus, settings, save |
| `tools/` | Asset pipeline (cutting, plate, rigs, idle loops, effects, line art, sounds) |
| `assets/fonts/` | Chakra Petch, Pixelify Sans, Playfair Display, Cinzel (SIL OFL, licences included) |
