// The separate test page of the new road: the game's own files copied to a folder, with TEST_BUILD set in the copy
// (js/version.js: the title says TEST, the first door has a shortcut, the saves have their own keys).
//   node bellmourn/tools/test-build.mjs <folder>
import fs from 'fs'; import path from 'path'; import url from 'url';
const root = path.resolve(path.dirname(url.fileURLToPath(import.meta.url)), '..'); const out = process.argv[2]; if (!out) { console.error('give a folder'); process.exit(1); }
const files = []; const walk = (d) => { for (const f of fs.readdirSync(path.join(root, d))) { const p = d + '/' + f; if (fs.statSync(path.join(root, p)).isDirectory()) walk(p); else if (f.endsWith('.js')) files.push(p); } }; walk('js'); walk('vendor');
for (const f of files) { fs.mkdirSync(path.dirname(path.join(out, f)), { recursive: true }); fs.copyFileSync(path.join(root, f), path.join(out, f)); }
const v = path.join(out, 'js/version.js'), s = fs.readFileSync(v, 'utf8'), t = s.replace('TEST_BUILD = false', 'TEST_BUILD = true'); if (t === s) throw new Error('js/version.js has no TEST_BUILD to set'); fs.writeFileSync(v, t);
const page = fs.readFileSync(path.join(root, 'index.html'), 'utf8').replace('<!doctype html>', '<!DOCTYPE html>').replace(/<script type="importmap">.*?<\/script>\n/s, '')
  .replace('<title>Bellmourn</title>', '<title>Bellmourn test: The Sevenfold Prison</title>\n<meta name="claude:search" content="A test version of Bellmourn, a dark gothic action roguelite drawn in pixels and seen from above. The player fights through a cursed city, opens the first of seven doors and faces its new boss. Played sideways on a phone with touch controls, or with a keyboard.">');
fs.writeFileSync(path.join(out, 'index.html'), page); files.push('index.html');
fs.writeFileSync(path.join(out, 'files.json'), JSON.stringify(files)); console.log(files.length + ' files in ' + out);
