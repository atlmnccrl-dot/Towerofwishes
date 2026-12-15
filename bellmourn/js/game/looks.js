// Warden looks (the wardrobe): a look is laid over a warden's own colours in heroes.js. Pure data and functions
// (no DOM): the select screen, the shop and the view (js/actors/view.js) read it; Node tests check it.
//   free looks:    the colours the challenges have always promised (challenges.js rewards { colour: { hero, id } }):
//                  until now they had an id and nothing behind it; here they get their colours.
//   regalia:       one premium look per warden, sold in the shop (js/platform/catalog.js, product regalia_<name>):
//                  a whole new palette, a glow on the cloth, an aura at the feet, motes rising off them and a
//                  weapon trail in its own colour. Cosmetic only: nothing here touches a stat.
// A look: { id, name, colors (merged over look.colors), top-level look keys (blade, orb, skirt, ruff, eyes,
// barnacles, cloakGlow, guard), aura (hex: the ring and halo at the feet), motes (hex), trail ([r,g,b] bright) }.
// PROPOSAL: every look's name and colours.

export const DEFAULT_LOOK = 'default';
export const REGALIA = 'regalia';

const L = (name, colors = {}, extra = {}) => ({ name, colors, ...extra });

export const LOOKS = {
  warden: {
    ashen: L('ASHEN', { cloak: 0x6a6a70, cloakDark: 0x4e4e54, tunic: 0x2a2a2e, belt: 0x3a3a3e }),
    gold: L('GILDED', { cloak: 0xc8a040, cloakDark: 0x9a7a2c, tunic: 0x3a2e1c, belt: 0x5a4424 }, { cloakGlow: 0x2a1a04 }),
    petal: L('PETAL', { cloak: 0xd88aa0, cloakDark: 0xb06a80, tunic: 0x3a2a30 }),
    regalia: L('THE MOURNING BELL', { cloak: 0x14121a, cloakDark: 0x0c0a10, tunic: 0x1a1620, pants: 0x121016, hair: 0xf0ece4, belt: 0x8a6a2a, glove: 0x14121a },
      { cloakGlow: 0x3a1a00, blade: 0xffd890, guard: 0xc8a040, aura: 0xffb040, motes: 0xffc060, trail: [3.0, 2.2, 0.8] }),
  },
  huntress: {
    dusk: L('DUSK', { cloak: 0x5a3a6a, cloakDark: 0x422a50, hood: 0x5a3a6a, tunic: 0x3a2a44 }),
    bone: L('BONE', { cloak: 0xc8c0aa, cloakDark: 0xa49c88, hood: 0xc8c0aa, tunic: 0x5a5444 }),
    regalia: L('MOONLIT', { cloak: 0x1c2a52, cloakDark: 0x121c3a, hood: 0xd8dce8, tunic: 0x2a3a66, pants: 0x161e36, hair: 0xe8eaf2, belt: 0x8a9ab8 },
      { cloakGlow: 0x0a1a3a, aura: 0x9ab8ff, motes: 0xc8d8ff, trail: [2.2, 2.6, 3.2] }),
  },
  bellbreaker: {
    iron: L('IRON', { tunic: 0x3a3e46, pants: 0x24262c, shoulder: 0x6a7280, belt: 0x2a2c30 }),
    dawn: L('DAWN', { tunic: 0xa86a3a, shoulder: 0xd8b070, belt: 0x6a4424 }),
    regalia: L('FOUNDRY-FIRE', { tunic: 0x2a1a14, pants: 0x1a120e, shoulder: 0xff7a20, belt: 0x8a3a10, hair: 0x2a1a10, glove: 0x3a1a0c },
      { cloakGlow: 0x401000, aura: 0xff6a20, motes: 0xff9040, trail: [3.2, 1.4, 0.4] }),
  },
  lamplighter: {
    tallow: L('TALLOW', { tunic: 0xd8c8a0, pants: 0x8a7a5a, hood: 0xf0e4c4, glove: 0x8a7a5a }, { skirt: 0xb8a47a }),
    seven: L('THE SEVEN', { tunic: 0x3a2a5a, hood: 0xe8e0ff, pants: 0x2a2040 }, { skirt: 0x5a3a8a, orb: 0xb070ff }),
    regalia: L('THE LAST LAMP', { tunic: 0xece6d8, pants: 0xc8bfa8, hood: 0xfff8e8, glove: 0xb89a50, boots: 0x3a2e1c },
      { skirt: 0xd8cfb8, orb: 0xffe090, aura: 0xffd070, motes: 0xffe8a0, trail: [3.2, 2.8, 1.6] }),
  },
  kestrel: {
    harbour: L('HARBOUR', { cloak: 0x2a5a7a, cloakDark: 0x1e4258, trim: 0x2a3a46 }),
    white: L('WHITE', { cloak: 0xe8e4dc, cloakDark: 0xc0bab0, tunic: 0x4a4648 }),
    night: L('NIGHT', { cloak: 0x1a1a24, cloakDark: 0x101016, tunic: 0x141418, trim: 0x2a2a3a }),
    regalia: L('GAOL-BREAKER', { cloak: 0x7a3ab8, cloakDark: 0x5a2a8a, tunic: 0x1a1420, pants: 0x120e16, trim: 0xb070ff, shoulder: 0x2a1e36, hair: 0x1a1420 },
      { cloakGlow: 0x1a0a30, blade: 0xd8b8ff, aura: 0xb050ff, motes: 0xc890ff, trail: [2.2, 1.2, 3.2] }),
  },
  hollis: {
    coral: L('CORAL', { tunic: 0x9a4a3a, shoulder: 0xc86a52, sleeve: 0x7a3a30, trim: 0xe8a080 }),
    storm: L('STORM', { tunic: 0x3a4250, shoulder: 0x5a6476, sleeve: 0x2e3440, trim: 0xb8c8e0 }),
    regalia: L('THE DROWNED CHOIR', { tunic: 0x0e2a36, shoulder: 0x1a4a5a, sleeve: 0x0a1e28, trim: 0x40e0e0, hair: 0x0a1a1e, skin: 0x7a9a98 },
      { eyes: 0x40ffff, barnacles: 0x60e8d8, aura: 0x30d8e0, motes: 0x70f0f0, trail: [1.0, 2.8, 3.0] }),
  },
  wren: {
    vesper: L('VESPER', { tunic: 0x2a3a5a, sleeve: 0x1e2a44, trim: 0x6a8ab8, belt: 0x3a4a6a }, { skirt: 0x1e2a44 }),
    choir: L('CHOIR', { tunic: 0xd8d0c4, sleeve: 0xb8aea0, trim: 0xe8c860, belt: 0x8a7a50 }, { skirt: 0xa89e8e, ruff: 0xffffff }),
    regalia: L('HOLLOW HYMN', { tunic: 0x5a0e16, sleeve: 0x3a0a10, trim: 0xff4050, belt: 0x1a0a0c, pants: 0x1a0a0e, hair: 0x2a2228 },
      { skirt: 0x2a0a0e, ruff: 0x1a1414, orb: 0xff3048, aura: 0xff2040, motes: 0xff6070, trail: [3.2, 0.8, 0.9] }),
  },
  penitent: {
    regalia: L('SACKCLOTH AND EMBER', { tunic: 0x1e1a16, pants: 0x14120e, hood: 0x2a2018, shoulder: 0x3a1a0c, belt: 0xc85a18, glove: 0x2a1a12, hair: 0x14100c },
      { skirt: 0x241c14, eyes: 0xff8a30, blade: 0xff7a28, cloakGlow: 0x401404, aura: 0xff5a18, motes: 0xff9a48, trail: [3.2, 1.2, 0.3] }),
  },
  bellchoir: {
    regalia: L('MIDNIGHT OFFICE', { tunic: 0x1a2240, sleeve: 0x141a32, pants: 0x10142a, trim: 0xc8d8ff, belt: 0x8a9ac8, hair: 0xe8e8f0 },
      { skirt: 0x161c38, ruff: 0xdce4ff, blade: 0xd8e4ff, orb: 0xa8c0ff, aura: 0x8aa8ff, motes: 0xc0d0ff, trail: [2.0, 2.4, 3.2] }),
  },
};

// the entitlement a premium look needs (js/platform/catalog.js grants it)
export const lookEntitlement = (heroId, lookId) => 'look:' + heroId + ':' + lookId;
export const isPremium = (lookId) => lookId === REGALIA;
export const lookDef = (heroId, lookId) => (lookId && lookId !== DEFAULT_LOOK && LOOKS[heroId] && LOOKS[heroId][lookId]) || null;

// every look a warden has, in order: their own, the free colours, the regalia. unlockedFree: the colour ids the
// challenges have given this warden (challengeUnlocks(meta).colours[heroId]); owns(entitlement) -> bool.
export function looksFor(heroId, unlockedFree = [], owns = () => false) {
  const out = [{ id: DEFAULT_LOOK, name: 'THEIR OWN', unlocked: true, premium: false }]; // PROPOSAL
  const defs = LOOKS[heroId] || {};
  for (const id of Object.keys(defs)) {
    const premium = isPremium(id);
    out.push({ id, name: defs[id].name, premium, unlocked: premium ? !!owns(lookEntitlement(heroId, id)) : unlockedFree.includes(id), aura: defs[id].aura || null, swatch: swatchOf(heroId, id) });
  }
  out[0].swatch = swatchOf(heroId, DEFAULT_LOOK);
  return out;
}
// the look a warden wears: the chosen one if they may wear it, else their own (a refunded regalia falls back)
export function wornLook(heroId, chosen, unlockedFree = [], owns = () => false) {
  if (!chosen || chosen === DEFAULT_LOOK || !lookDef(heroId, chosen)) return DEFAULT_LOOK;
  const ok = isPremium(chosen) ? owns(lookEntitlement(heroId, chosen)) : unlockedFree.includes(chosen);
  return ok ? chosen : DEFAULT_LOOK;
}
// a warden's look with a look laid over it (base: heroes.js look, with the weapon's look already merged)
export function applyLook(base, heroId, lookId) {
  const d = lookDef(heroId, lookId); if (!d) return base;
  const { name, colors, ...extra } = d;
  return { ...base, ...extra, colors: { ...(base.colors || {}), ...(colors || {}) }, lookId };
}
// the two colours a swatch shows: the cloak (or tunic) and the trim (or belt)
import { HEROES } from './heroes.js';
export function swatchOf(heroId, lookId) {
  const base = (HEROES[heroId] && HEROES[heroId].look) || { colors: {} }; const L2 = applyLook(base, heroId, lookId); const C = L2.colors || {};
  return [C.cloak ?? C.tunic ?? 0x444444, C.trim ?? C.belt ?? C.hood ?? C.shoulder ?? 0x222222];
}
