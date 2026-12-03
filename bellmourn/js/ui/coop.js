// CoopScreen({ session(), heroes, transportKind }, { host(), find(), join(target), hero(dir), ready(on), start(), back() }):
// the co-op lobby, in the game's own iron-and-candle look. Two columns, one per warden: their portrait, name and
// title, the player's name and READY. Before a game: HOST A GAME / JOIN A GAME. Hosting: the host waits for a
// warden on the same Wi-Fi (or the host's hotspot) and starts when they are ready. Joining: the games found on this
// network, tap one. Arrows under YOUR column change your warden. Everything shown comes from the live session.
import { Screen, PAL, button, fit, alpha, iron } from './kit.js';
import { portrait, heroColour } from './portraits.js';
import { HEROES } from '../game/heroes.js';

export class CoopScreen extends Screen {
  onOpen() { this.focusId = null; }
  get S() { const f = this.data.session; return typeof f === 'function' ? f() : null; }
  onBack() { this.call('back'); }
  onTap(id) {
    if (id === 'host') { this.sound('uiOk'); this.call('host'); }
    else if (id === 'find') { this.sound('uiOk'); this.call('find'); }
    else if (id === 'start') { const S = this.S; if (!S || !S.allReady()) { this.deny(this.items.find((x) => x.id === 'start')); return; } this.sound('special'); this.call('start'); }
    else if (id === 'ready') { const S = this.S; if (S) { this.sound('uiOk'); this.call('ready', !S.ready); } }
    else if (id === 'prev' || id === 'next') { this.sound('ui'); this.call('hero', id === 'prev' ? -1 : 1); }
    else if (id.startsWith('game:')) { const S = this.S; const g = S && S.found[+id.slice(5)]; if (g) { this.sound('uiOk'); this.call('join', g); } }
    else if (id === 'back') this.call('back');
  }
  card(ui, x, y, w, h, p, mine, label) {
    iron(ui, x, y, w, h, { fill: '#0d0f14' });
    ui.text(label, x + 6, y + 5, { color: PAL.dim, shadow: false });
    if (!p || !p.hero || !HEROES[p.hero]) { ui.text(mine ? '...' : 'WAITING FOR A WARDEN', x + w / 2, y + h / 2 - 4, { align: 'center', color: PAL.faint, shadow: false }); return; } // PROPOSAL
    const D = HEROES[p.hero]; const ph = Math.min(h - 50, w - 20);
    portrait(ui, p.hero, Math.round(x + (w - ph) / 2), y + 16, ph, ph);
    let ty = y + 18 + ph; ui.text(D.name, x + w / 2, ty, { align: 'center', color: '#ffffff', scale: 1 }); ty += 10;
    ui.text(fit(ui, D.title, w - 12), x + w / 2, ty, { align: 'center', color: heroColour(p.hero), shadow: false }); ty += 10;
    const r = p.host ? 'HOST' : (p.ready ? 'READY' : 'NOT READY'); ui.text(r, x + w / 2, y + h - 11, { align: 'center', color: p.host ? PAL.gold : (p.ready ? PAL.ok : PAL.faint), shadow: false }); // PROPOSAL
  }
  render(ui) {
    const W = ui.w, H = ui.h, B = this.box(ui); const S = this.S;
    ui.rect(0, 0, W, H, 'rgba(4,5,8,0.78)');
    ui.text('CO-OP', B.L, B.T, { color: PAL.text, scale: 2 }); ui.rect(B.L, B.T + 15, 34, 1, PAL.blood); // PROPOSAL
    ui.text('TWO WARDENS AGAINST THE NIGHT', B.L + ui.measure('CO-OP', 2) + 10, B.T + 5, { color: PAL.dim, shadow: false }); // PROPOSAL
    const bh = 16, by = B.B - bh;
    const sb = this.hit('back', B.L, by, 56, bh); button(ui, { x: B.L, y: by, w: 56, h: bh }, S ? 'LEAVE' : 'BACK', sb); // PROPOSAL
    const status = S ? S.status : (this.data.transportKind === 'local' ? 'DEVELOPER BUILD: CO-OP BETWEEN TABS OF THIS BROWSER' : 'BOTH PHONES ON THE SAME WI-FI OR HOTSPOT'); // PROPOSAL
    const sx0 = B.L + 62, sx1 = B.R - 102; ui.text(fit(ui, status, sx1 - sx0), Math.round((sx0 + sx1) / 2), by + 5, { align: 'center', color: PAL.goldHi, shadow: false });
    if (!S) { // choose: host or join
      const bw = 150, x = Math.round(W / 2 - bw / 2), y0 = Math.round(H * 0.38);
      let st = this.hit('host', x, y0, bw, 20); button(ui, { x, y: y0, w: bw, h: 20 }, 'HOST A GAME', st, { primary: true }); // PROPOSAL
      st = this.hit('find', x, y0 + 26, bw, 20); button(ui, { x, y: y0 + 26, w: bw, h: 20 }, 'JOIN A GAME', st); // PROPOSAL
      return;
    }
    const players = S.players(); const me = S.isHost ? players.find((p) => p.host) : { name: S.me.name, hero: S.me.hero, ready: S.ready };
    const other = S.isHost ? players.find((p) => !p.host) : players.find((p) => p.host);
    // a guest still choosing a game: the games found
    if (!S.isHost && !S.hostInfo) {
      ui.text('GAMES ON THIS NETWORK', W / 2, B.T + 28, { align: 'center', color: PAL.soft, shadow: false }); // PROPOSAL
      if (!S.found.length) alpha(ui, 0.6 + 0.4 * Math.sin(this.t * 3), () => ui.text('SEARCHING...', W / 2, B.T + 50, { align: 'center', color: PAL.dim, shadow: false })); // PROPOSAL
      S.found.slice(0, 5).forEach((g, i) => { const bw = 180, x = Math.round(W / 2 - bw / 2), y = B.T + 42 + i * 22; const st = this.hit('game:' + i, x, y, bw, 18); button(ui, { x, y, w: bw, h: 18 }, String(g.name || 'A WARDEN').toUpperCase(), st, { primary: i === 0 }); });
      return;
    }
    const cw = Math.min(150, Math.floor((W - 40) / 2) - 6), ch = by - B.T - 30; const x0 = Math.round(W / 2 - cw - 6), x1 = Math.round(W / 2 + 6), y = B.T + 22;
    this.card(ui, x0, y, cw, ch, me, true, 'YOU'); this.card(ui, x1, y, cw, ch, other, false, S.isHost ? 'PARTNER' : 'HOST'); // PROPOSAL
    // your warden: arrows
    const ay = y + 16 + Math.min(ch - 46, cw - 20) / 2 - 8;
    let st = this.hit('prev', x0 + 2, ay, 18, 18); button(ui, { x: x0 + 2, y: ay, w: 18, h: 18 }, '<', st);
    st = this.hit('next', x0 + cw - 20, ay, 18, 18); button(ui, { x: x0 + cw - 20, y: ay, w: 18, h: 18 }, '>', st);
    // start (host, when the partner is ready) or ready (guest)
    const bw = 96; const rx = B.R - bw;
    if (S.isHost) { const can = S.allReady(); st = this.hit('start', rx, by, bw, bh, { disabled: !can }); button(ui, { x: rx, y: by, w: bw, h: bh }, 'BEGIN', st, { primary: can }); } // PROPOSAL
    else { st = this.hit('ready', rx, by, bw, bh); button(ui, { x: rx, y: by, w: bw, h: bh }, S.ready ? 'NOT READY' : 'READY', st, { primary: !S.ready }); } // PROPOSAL
  }
}
