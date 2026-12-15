/* What a mission holds, as a few symbols for its panel on the map: no pictures of the foes, only
 * what their moves do and the colour of their light. Pure (no DOM): reads the missions (world.js)
 * and the moves, foes and bosses (battle.js). The symbols are assets/ui/hints.png (one square per tag, in TAGS order)
 * (tools/pack_vfx.py), loaded by the engine as E.img['hint_' + tag].
 *
 * Hints.forMission(id) -> [{ tag, label }], at most six, most important first: the boss, then the
 * threats, then the elements. */
(function (root) {
  'use strict';
  const need = (g, f) => root[g] || (typeof globalThis !== 'undefined' && globalThis[g]) || (typeof require !== 'undefined' ? require(f) : null);
  const B = need('Battle', './battle.js');
  const WD = need('World', './world.js');

  const LABEL = {
    boss: 'A ruler waits', undodgeable: 'Can’t be dodged', unblockable: 'Can’t be parried', sure: 'Sure strikes',
    charge: 'Charges up', seal: 'Seals skills', ink: 'Lasting wounds', slow: 'Slows you', heals: 'Heals itself',
    tight: 'Hard to read', many: 'Many foes',
    fire: 'Fire', frost: 'Frost', lightning: 'Lightning', crimson: 'Crimson', cyan: 'Cyan', violet: 'Shadow', white: 'Pale light', gold: 'Gold',
  };
  // the rarer a threat, the earlier it shows (most foes have a blow that can't be parried)
  const THREATS = ['undodgeable', 'sure', 'charge', 'seal', 'ink', 'slow', 'heals', 'many', 'tight', 'unblockable'];
  const TAGS = ['boss'].concat(THREATS, ['fire', 'frost', 'lightning', 'crimson', 'cyan', 'violet', 'white', 'gold']);

  // an element from the words the moves are named with (the colour family alone can't tell fire from blood)
  const FIRE = /\b(fire|flames?|embers?|burning|cinders?|sun|molten|hot|slag|wildfire|sparkler|firecracker|brands?|ember\w*)\b|foxfire|emberfall/i;
  const NOT_FIRE = /crossfire|circling fire/i;
  const FROST = /\b(frost\w*|ice|icicles?|rime|snow\w*|winter|hoarfrost|cold)\b/i;
  const BLOOD = /\b(blood|bleed\w*)\b/i;
  function elementOf(name, m) {
    const n = (name || '') + ' ' + ((m && m.inkName) || '');
    if (FIRE.test(n) && !NOT_FIRE.test(n)) return 'fire';
    if (FROST.test(n) || /FROSTBITTEN/.test(n)) return 'frost';
    if (BLOOD.test(n)) return 'blood';
    return null;
  }

  // every move a foe kind or a boss can throw
  function movesOf(kind, boss) {
    const out = [];
    for (const k in B.MOVES) {
      const m = B.MOVES[k];
      if (boss ? m.boss === kind || (kind === 'varric' && !m.boss && !m.foe) : m.foe === kind) out.push(m);
    }
    const D = boss ? B.BOSSES[kind] : B.FOES[kind];
    for (const [k] of (D && D.moves) || []) if (B.MOVES[k] && !out.includes(B.MOVES[k])) out.push(B.MOVES[k]);
    return out;
  }

  function threatsOf(moves, add) {
    for (const m of moves) {
      const hits = m.hits || [];
      if (hits.some(h => h.dodge === false && h.parry)) add('undodgeable');
      if (m.unblockable || hits.some(h => h.parry === false && h.dodge !== false)) add('unblockable');
      if (m.focus) add('sure');
      if (m.charge) add('charge');
      if (m.seal) add('seal');
      if (m.ink) add('ink');
      if (m.slow || m.bind || m.undertow || m.dust) add('slow');
      if (m.heals || m.mend) add('heals');
      if (hits.some(h => h.tight)) add('tight');
    }
  }

  // a foe's element: fire or frost by its moves' names, else the colour family of its light
  function elementsOf(kind, boss, moves) {
    const D = boss ? B.BOSSES[kind] : B.FOES[kind];
    const els = new Set();
    for (const m of moves) { const e = elementOf(m.name, m); if (e === 'fire' || e === 'frost') els.add(e); }
    if (!els.size && D && D.fx) els.add(D.fx);
    return [...els];
  }

  function forMission(id) {
    const M = WD.MISSIONS[id]; if (!M) return [];
    const threat = new Set(), elCount = {}, bossEls = [];
    const add = t => threat.add(t);
    let inkNames = new Set();
    const look = (kind, boss) => {
      const ms = movesOf(kind, boss);
      threatsOf(ms, add);
      for (const m of ms) if (m.ink) inkNames.add(m.inkName || 'INK');
      const els = elementsOf(kind, boss, ms);
      for (const e of els) { elCount[e] = (elCount[e] || 0) + (boss ? 10 : 1); if (boss) bossEls.push(e); }
    };
    for (const st of M.stages) {
      if (st.boss) look(st.boss, true);
      for (const k of st.foes || []) look(k, false);
      if ((st.foes || []).length >= 3) add('many');
    }
    const els = Object.keys(elCount).sort((a, b) => elCount[b] - elCount[a]);
    const label = t => {
      if (t !== 'ink') return LABEL[t];
      const n = [...inkNames];
      return n.length === 1 && n[0] === 'BURNING' ? 'Burns' : n.length === 1 && n[0] === 'BLEEDING' ? 'Bleeds' : LABEL.ink;
    };
    const out = [];
    if (M.boss) out.push('boss');
    const room = 6 - out.length - Math.min(2, els.length);
    out.push(...THREATS.filter(t => threat.has(t)).slice(0, room));
    out.push(...els.slice(0, 6 - out.length));
    return out.map(tag => ({ tag, label: label(tag) }));
  }

  const api = { forMission, elementOf, TAGS, LABEL };
  if (typeof module !== 'undefined' && module.exports) module.exports = api; else root.Hints = api;
})(typeof window !== 'undefined' ? window : globalThis);
