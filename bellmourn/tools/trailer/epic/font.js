// the game's own 5x7 letters -> font.json (read by comp.py): node font.js
const fs = require('fs'), path = require('path'); const s = fs.readFileSync(path.join(__dirname, '../../../js/engine/ui.js'), 'utf8');
const a = s.indexOf('const G = {') + 10, b = s.indexOf('\n};', a) + 2; fs.writeFileSync('font.json', JSON.stringify(eval('(' + s.slice(a, b) + ')')));
