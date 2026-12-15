// The mission hints (js/hints.js): symbols for what a mission holds, from the data alone.
const H = require('../js/hints.js');
const W = require('../js/world.js');
const fs = require('fs'), path = require('path');
let fails = 0;
const ok = (c, msg) => { if (!c) { fails++; console.log('FAIL', msg); } else console.log('ok  ', msg); };
const tags = id => H.forMission(id).map(h => h.tag);

ok(!tags('frontier_1').includes('boss'), 'frontier_1 has no boss');
const stag = Object.keys(W.MISSIONS).find(id => W.MISSIONS[id].boss === 'crimson_stag');
ok(tags(stag).includes('undodgeable'), "the Crimson Stag's mission (" + stag + ') warns that a blow can\'t be dodged');
ok(tags('jungle_3').includes('fire') && tags('jungle_3').includes('boss'), 'jungle_3: the Fire Lion — boss and fire');
ok(tags('jungle_3')[0] === 'boss', 'the boss comes first');
let bad = [];
for (const id of W.ORDER) {
  const h = H.forMission(id);
  if (!h.length || h.length > 6 || h.some(x => !x.label || !H.TAGS.includes(x.tag)) || new Set(h.map(x => x.tag)).size !== h.length) bad.push(id);
  for (const x of h) if (!fs.existsSync(path.join(__dirname, '..', 'assets', 'ui', 'hints', x.tag + '.png'))) bad.push(id + ':' + x.tag);
}
ok(!bad.length, 'every mission: 1–6 distinct known tags, each with its symbol on disk' + (bad.length ? ' ' + bad.join(',') : ''));
ok(H.forMission('nope').length === 0, 'an unknown mission has no hints');
console.log(fails ? fails + ' FAILED' : 'all passed');
process.exit(fails ? 1 : 0);
