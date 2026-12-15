// The shop's catalog and the entitlements its products grant. Pure (no DOM): the shop screen, the store
// (store.js) and the tests read it. The store is the source of the truth about what is OWNED (Google Play's
// purchases, later Apple's); this file only says what each product id means.
//
// Product ids are permanent once created in Play Console: never rename one, never reuse one for something else.
// Prices are suggestions (USD); the price shown in the game always comes from the store, localised.
// kind: 'permanent' (a non-consumable one-time product) | 'consumable' (none yet: the infrastructure handles them).
// live: false keeps a product out of the shop (planned content that is not finished).
import { HERO_ORDER, HEROES } from '../game/heroes.js';
import { LOOKS, REGALIA, lookEntitlement } from '../game/looks.js';

export const ENT = { NO_ADS: 'noAds' };

const REGALIA_IDS = { warden: 'regalia_carmine', huntress: 'regalia_vesper', bellbreaker: 'regalia_bram', lamplighter: 'regalia_ash', kestrel: 'regalia_kestrel', hollis: 'regalia_hollis', wren: 'regalia_wren', penitent: 'regalia_odran', bellchoir: 'regalia_isolde' };
export const regaliaProduct = (heroId) => REGALIA_IDS[heroId] || null;
const NUM = ['NO', 'ONE', 'TWO', 'THREE', 'FOUR', 'FIVE', 'SIX', 'SEVEN', 'EIGHT', 'NINE', 'TEN', 'ELEVEN', 'TWELVE'];
const nRegalia = () => NUM[HERO_ORDER.filter((h) => REGALIA_IDS[h] && LOOKS[h] && LOOKS[h][REGALIA]).length] || 'THE';
const allRegalia = () => HERO_ORDER.filter((h) => LOOKS[h] && LOOKS[h][REGALIA]).map((h) => lookEntitlement(h, REGALIA));

// PROPOSAL: every product's name, text and suggested price
export const PRODUCTS = [
  { id: 'remove_ads', kind: 'permanent', usd: 2.99, group: 'support', name: 'SILENCE THE CRIERS',
    desc: 'NO MORE ADS BETWEEN RUNS, FOREVER. ADS YOU CHOOSE TO WATCH FOR A BONUS STAY ON OFFER.', grants: [ENT.NO_ADS], live: true },
  ...HERO_ORDER.filter((h) => REGALIA_IDS[h]).map((h) => ({
    id: REGALIA_IDS[h], kind: 'permanent', usd: 0.99, group: 'regalia', hero: h, look: REGALIA,
    name: (HEROES[h].name + ': ' + LOOKS[h][REGALIA].name),
    desc: 'A REGALIA FOR ' + HEROES[h].name + ': NEW COLOURS, A GLOW ABOUT THEM AND A TRAIL OF THEIR OWN LIGHT. LOOKS ONLY.',
    grants: [lookEntitlement(h, REGALIA)], live: true })),
  { id: 'regalia_collection', kind: 'permanent', usd: 3.99, group: 'bundle', name: 'THE FULL WARDROBE',
    desc: 'ALL ' + nRegalia() + ' REGALIA, ONE FOR EVERY WARDEN.', grants: allRegalia(), live: true },
  { id: 'bellmourn_supporter', kind: 'permanent', usd: 5.99, group: 'bundle', name: 'KEEPER OF THE BELL',
    desc: 'NO MORE ADS AND ALL ' + nRegalia() + ' REGALIA. THANK YOU FOR KEEPING THE BELL RINGING.', grants: [ENT.NO_ADS, ...allRegalia()], live: true },
];
export const productById = (id) => PRODUCTS.find((p) => p.id === id) || null;
export const liveProducts = () => PRODUCTS.filter((p) => p.live);
export const productIds = () => liveProducts().map((p) => p.id);
export const consumableIds = () => liveProducts().filter((p) => p.kind === 'consumable').map((p) => p.id);

// the entitlements a set of owned product ids gives (bundles and singles overlap: the union)
export function entitlementsOf(ownedIds = []) {
  const out = new Set(); for (const id of ownedIds) { const p = productById(id); if (p && p.kind === 'permanent') for (const g of p.grants) out.add(g); }
  return out;
}
// how much of a product is already owned: { owned: n of its grants already held, of: grants, full: all held }
export function coverage(productId, ents) {
  const p = productById(productId); if (!p) return { owned: 0, of: 0, full: false };
  const owned = p.grants.filter((g) => ents.has(g)).length; return { owned, of: p.grants.length, full: owned >= p.grants.length };
}
// may it be bought: a permanent product whose every grant is held already is not offered again
export function canBuy(productId, ownedIds, ents = entitlementsOf(ownedIds)) {
  const p = productById(productId); if (!p || !p.live) return false;
  if (p.kind === 'consumable') return true;
  if (ownedIds.includes(productId)) return false;
  return !coverage(productId, ents).full;
}

// planned products, not in the shop (no id is created in Play Console for them until they are finished)
export const PLANNED = [
  { id: 'warden_*', usd: 0.99, name: 'FIVE PREMIUM WARDENS (EACH)', kind: 'permanent', status: 'requires development' },
  { id: 'wardens_collection', usd: 2.99, name: 'ALL FIVE PREMIUM WARDENS', kind: 'permanent', status: 'requires development' },
  { id: 'expansion_*', usd: 4.99, name: 'STORY EXPANSION', kind: 'permanent', status: 'future expansion' },
];
