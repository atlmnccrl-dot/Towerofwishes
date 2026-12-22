// Add-on content registry (docs/ASCENT_DESIGN.md): each module imported here registers itself on load, by
// Object.assign into the shared tables (BOSSES2 / BOSS_AI2 from bosses2.js, ENTRANCES / ASCENDED from
// bosses4.js, UNITS / UNIT_AI from units.js, BOSS_LINES from scenes/lines.js ...). Owners append one import line
// each; keep the list in act order.
export const CONTENT = [];
import './units5.js'; // Act V foes (the God's Dream)
import './units4.js'; // Act IV foes (the Drowned Heaven)
import './act45.js'; // Acts IV and V: the drowned foes, the Last Seraph, the First Founder
import './stages_more.js'; // Act I's and the run's five bosses' stages
import './bosses8.js'; // Act VI: God and His two bells
import './carillon.js';
import './chancellor.js';
import './veyr.js'; // the Sunken Streets of Veyr: the Reef Angler
import './vault.js'; // the Gilded Vault's keepers (the Debt-Collector, the Tally Clerk)
import './athoth.js'; // the Sevenfold Prison: Athoth, the First Shepherd (the Cathedral of the First Name)
import './lore.js'; // the world's history: codex pages, origins, the lines bosses say (docs/lore/) // the Drowned Carillon (an expedition): the ringers and the Carillonneur
