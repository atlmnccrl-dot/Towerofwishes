// A co-op session: the lobby, then a host-authoritative expedition. The host runs the one real game (its sim,
// encounters, bosses, rewards); each guest sends its inputs and shows the host's snapshots (codec.js).
// Messages (JSON, version PROTO):
//   guest -> host: hello { name, hero, look, mastery, v }, ready { on }, hero { hero, look }, inp { i }, bye
//   host -> guest: welcome { you, host }, lobby { players }, start, level { id, you, host }, snap { s }, end { outcome, xp }, bye { why }
import { Packer } from './codec.js';

export const PROTO = 1;
const PRESS = ['attack', 'dash', 'ult', 'heal'];
const SNAP_HZ = 20;

export class CoopSession {
  constructor(game, transport, role, me) {
    this.g = game; this.tr = transport; this.role = role; this.me = { ...me }; this.peers = new Map(); this.hostInfo = null;
    this.found = []; this.snaps = []; this.status = ''; this.phase = 'lobby'; this.evq = []; this.acc = 0; this.ready = false; this.closed = false; this.rtt = 0;
    transport.onPeer = (p) => this.onPeer(p);
    transport.onMessage = (p, m) => { try { this.onMsg(p, m); } catch (e) { console.error('bellmourn: co-op message', e); } };
    transport.onClose = (p, why) => this.onClose(p, why);
  }
  get isHost() { return this.role === 'host'; }
  send(peer, m) { if (!this.closed) this.tr.send(peer, m); }
  toHost(m) { if (this.hostInfo) this.send(this.hostInfo.id, m); }
  players() { const host = this.isHost ? { name: this.me.name, hero: this.me.hero, ready: true, host: true } : this.hostInfo && { name: this.hostInfo.name, hero: this.hostInfo.hero, ready: true, host: true };
    const list = this.isHost ? [...this.peers.values()].map((p) => ({ name: p.name, hero: p.hero, ready: p.ready })) : (this.lobby || []).filter((p) => !p.host); return [host, ...list].filter(Boolean); }

  // ---- host
  async startHosting() { this.status = 'OPENING THE GATE...'; try { await this.tr.host(this.me.name); this.status = 'WAITING FOR A WARDEN'; } catch (e) { this.status = 'COULD NOT HOST: ' + String(e.code || e.message || e).toUpperCase(); } } // PROPOSAL
  // ---- guest
  async find() { this.found = []; this.status = 'SEARCHING THIS NETWORK...'; try { await this.tr.discover((g) => { if (!this.found.some((x) => x.id === g.id)) this.found.push(g); }); } catch (e) { this.status = 'COULD NOT SEARCH: ' + String(e.code || e.message || e).toUpperCase(); } } // PROPOSAL
  async join(target) { this.status = 'JOINING ' + String(target.name || '').toUpperCase() + '...'; this.target = target; try { await this.tr.join(target); } catch (e) { this.status = 'COULD NOT JOIN: ' + String(e.code || e.message || e).toUpperCase(); } } // PROPOSAL

  onPeer(p) {
    if (this.isHost) { if (this.peers.size >= 1 && !this.peers.has(p)) { this.send(p, { t: 'bye', why: 'full' }); return; } this.peers.set(p, { id: p, name: '...', hero: null, ready: false, packer: new Packer(), pend: null, ent: null }); }
    else { this.hostInfo = { id: p, name: this.target ? this.target.name : 'HOST', hero: null }; this.send(p, { t: 'hello', v: PROTO, name: this.me.name, hero: this.me.hero, look: this.me.look, mastery: this.me.mastery | 0 }); this.status = 'JOINED'; } // PROPOSAL
  }
  onClose(p, why) {
    if (this.isHost) { const P = this.peers.get(p); if (!P) return; this.peers.delete(p); this.status = 'YOUR PARTNER LEFT' + (why && why !== 'left' ? ' (' + String(why).toUpperCase() + ')' : ''); if (this.g.coopPeerLost) this.g.coopPeerLost(P); this.broadcastLobby(); } // PROPOSAL
    else if (this.hostInfo && (p === this.hostInfo.id || p === null)) { this.status = 'THE HOST IS GONE'; this.phase = 'lost'; if (this.g.coopHostLost) this.g.coopHostLost(why); } // PROPOSAL
  }
  onMsg(p, m) {
    if (!m || !m.t) return;
    if (this.isHost) {
      const P = this.peers.get(p); if (!P) return;
      if (m.t === 'hello') { if (m.v !== PROTO) { this.send(p, { t: 'bye', why: 'version' }); return; } Object.assign(P, { name: String(m.name || 'WARDEN').slice(0, 16), hero: m.hero, look: m.look || null, mastery: m.mastery | 0 }); this.send(p, { t: 'welcome', host: { name: this.me.name, hero: this.me.hero } }); this.broadcastLobby(); }
      else if (m.t === 'ready') { P.ready = !!m.on; this.broadcastLobby(); }
      else if (m.t === 'hero') { P.hero = m.hero; P.look = m.look || null; P.ready = false; this.broadcastLobby(); }
      else if (m.t === 'inp') this.mergeInput(P, m.i || {});
      else if (m.t === 'bye') this.onClose(p, 'left');
    } else {
      if (m.t === 'welcome') { this.hostInfo.name = m.host.name; this.hostInfo.hero = m.host.hero; }
      else if (m.t === 'lobby') { this.lobby = m.players; const h = m.players.find((x) => x.host); if (h) this.hostInfo.hero = h.hero; }
      else if (m.t === 'start') { this.phase = 'play'; if (this.g.coopGuestStart) this.g.coopGuestStart(); }
      else if (m.t === 'level') { this.snaps = []; if (this.g.coopGuestLevel) this.g.coopGuestLevel(m); }
      else if (m.t === 'snap') this.snaps.push(m.s);
      else if (m.t === 'end') { this.phase = 'over'; if (this.g.coopGuestEnd) this.g.coopGuestEnd(m); }
      else if (m.t === 'bye') { this.status = m.why === 'full' ? 'THAT GAME IS FULL' : m.why === 'version' ? 'DIFFERENT GAME VERSIONS' : 'THE HOST CLOSED THE GAME'; this.phase = 'lost'; if (this.g.coopHostLost) this.g.coopHostLost(m.why); } // PROPOSAL
    }
  }
  broadcastLobby() { if (!this.isHost) return; const players = this.players(); for (const P of this.peers.values()) this.send(P.id, { t: 'lobby', players }); }
  allReady() { return this.peers.size > 0 && [...this.peers.values()].every((p) => p.ready && p.hero); }
  setReady(on) { this.ready = on; this.toHost({ t: 'ready', on }); }
  setHero(hero, look) { this.me.hero = hero; this.me.look = look; if (this.isHost) this.broadcastLobby(); else { this.ready = false; this.toHost({ t: 'hero', hero, look }); } }

  // ---- the host during play: inputs in, snapshots out
  // a guest's input: the stick and held buttons are the latest; presses are kept until the sim has used them once
  mergeInput(P, i) { const q = P.pend || (P.pend = { mx: 0, mz: 0 }); q.mx = +i.mx || 0; q.mz = +i.mz || 0; q.attackDown = !!i.attackDown; for (const k of PRESS) if (i[k + 'Pressed']) q[k + 'Pressed'] = true; }
  takeInput(P) { const q = P.pend; if (!q) return null; const out = { ...q }; for (const k of PRESS) q[k + 'Pressed'] = false; return out; }
  queueEvents(evs) { if (this.isHost && this.phase === 'play') for (const e of evs) this.evq.push(e); if (this.evq.length > 300) this.evq.splice(0, this.evq.length - 300); }
  hostTick(dt, world, extra = {}) {
    if (!this.isHost || this.phase !== 'play' || !world) return;
    this.acc += dt; if (this.acc < 1 / SNAP_HZ) return; this.acc = 0;
    const evs = this.evq; this.evq = [];
    for (const P of this.peers.values()) { if (!P.ent) continue; const s = P.packer.pack(world, evs, extra); this.send(P.id, { t: 'snap', s }); }
  }
  sendLevel(levelId, hostEnt) { for (const P of this.peers.values()) { P.packer.reset(); this.send(P.id, { t: 'level', id: levelId, you: P.ent ? P.ent.id : null, host: hostEnt ? hostEnt.id : null }); } }
  sendStart() { this.phase = 'play'; for (const P of this.peers.values()) this.send(P.id, { t: 'start' }); }
  sendEnd(outcome, xp, info = {}) { this.phase = 'over'; for (const P of this.peers.values()) this.send(P.id, { t: 'end', outcome, xp: xp | 0, hero: P.hero, kills: info.kills | 0, bosses: info.bosses || [] }); }
  // ---- the guest during play: input out
  // at most 30 a second; a press is never lost (it is held for the next send)
  sendInput(i) {
    const q = this.outPend || (this.outPend = {}); for (const k of PRESS) if (i[k + 'Pressed']) q[k + 'Pressed'] = true;
    const now = (typeof performance !== 'undefined' ? performance.now() : Date.now()); if (now - (this.lastSend || 0) < 33 && !Object.keys(q).length) return;
    this.lastSend = now; i = { ...i, ...q }; this.outPend = {};
    this.toHost({ t: 'inp', i: { mx: Math.round((i.mx || 0) * 1000) / 1000, mz: Math.round((i.mz || 0) * 1000) / 1000, attackDown: !!i.attackDown, attackPressed: !!i.attackPressed, dashPressed: !!i.dashPressed, ultPressed: !!i.ultPressed, healPressed: !!i.healPressed } }); }

  close() { if (this.closed) return; try { if (this.isHost) for (const P of this.peers.values()) this.send(P.id, { t: 'bye', why: 'closed' }); else this.toHost({ t: 'bye' }); } catch (e) { /* */ } this.closed = true; try { this.tr.close(); } catch (e) { /* */ } }
}
