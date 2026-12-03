// How co-op messages travel between devices. Two transports with one shape:
//   new X(...) -> { id, kind, host(name), discover(onFound), join(target), send(peer, obj), broadcast(obj), close(),
//                   onPeer(peer, info), onMessage(peer, obj), onClose(peer, why) }
//
// NativeLan (Android app): the host opens a TCP server on the local network and announces it with Network Service
// Discovery (mDNS, "_bellmourn._tcp"); guests on the same Wi-Fi or the host's mobile hotspot find it in a list and
// connect directly. No server, no account, no internet. (android/.../NetManager.kt)
//
// LocalChannel (development only): BroadcastChannel between tabs of one browser on one computer, so the whole co-op
// flow can be played and tested without two phones. It never crosses devices. A plain browser has no API that can
// discover or open local network connections, so the web build offers no co-op (WebRTC with copied codes is a
// possible later addition).
import { call, on } from '../platform/bridge.js';

const rid = () => Math.random().toString(36).slice(2, 8);

class Base {
  constructor() { this.id = rid(); this.onPeer = null; this.onMessage = null; this.onClose = null; this.onFound = null; }
  _peer(p, info) { if (this.onPeer) this.onPeer(p, info); }
  _msg(p, m) { if (this.onMessage) this.onMessage(p, m); }
  _close(p, why) { if (this.onClose) this.onClose(p, why); }
}

export class LocalChannel extends Base {
  constructor() { super(); this.kind = 'local'; this.ch = new BroadcastChannel('bellmourn-coop'); this.role = null; this.hostId = null; this.peers = new Set();
    this.ch.onmessage = (ev) => this._in(ev.data); }
  _in(d) {
    if (!d || d.from === this.id || (d.to && d.to !== this.id)) return;
    if (d.k === 'announce' && this.role === 'finding' && this.onFound) this.onFound({ id: d.from, name: d.name });
    if (d.k === 'find' && this.role === 'host') this.ch.postMessage({ k: 'announce', from: this.id, name: this.name });
    if (d.k === 'join' && this.role === 'host') { this.peers.add(d.from); this.ch.postMessage({ k: 'joined', from: this.id, to: d.from }); this._peer(d.from, {}); }
    if (d.k === 'joined' && this.role === 'joining') { this.role = 'guest'; this.hostId = d.from; this._peer(d.from, {}); }
    if (d.k === 'msg') this._msg(d.from, d.m);
    if (d.k === 'bye') { this.peers.delete(d.from); this._close(d.from, 'left'); }
  }
  host(name) { this.role = 'host'; this.name = name; this.ch.postMessage({ k: 'announce', from: this.id, name }); return Promise.resolve({ name }); }
  discover(onFound) { this.role = 'finding'; this.onFound = onFound; this.ch.postMessage({ k: 'find', from: this.id }); this.findT = setInterval(() => this.ch.postMessage({ k: 'find', from: this.id }), 1500); return Promise.resolve(); }
  stopDiscover() { clearInterval(this.findT); }
  join(target) { this.stopDiscover(); this.role = 'joining'; this.ch.postMessage({ k: 'join', from: this.id, to: target.id }); return Promise.resolve(); }
  send(peer, m) { this.ch.postMessage({ k: 'msg', from: this.id, to: peer, m }); }
  broadcast(m) { for (const p of this.peers) this.send(p, m); }
  close() { this.stopDiscover(); try { this.ch.postMessage({ k: 'bye', from: this.id }); this.ch.close(); } catch (e) { /* */ } }
}

export class NativeLan extends Base {
  constructor() {
    super(); this.kind = 'lan'; this.peers = new Set();
    this.off = on('net', (d) => {
      if (d.type === 'found' && this.onFound) this.onFound({ id: d.host + ':' + d.port, name: d.name, host: d.host, port: d.port });
      if (d.type === 'peer') { this.peers.add(d.peer); this._peer(d.peer, d); }
      if (d.type === 'closed') { this.peers.delete(d.peer); this._close(d.peer, d.why || 'closed'); }
      if (d.type === 'error') this._close(d.peer || null, d.message || 'error');
    });
    // messages arrive straight (not through the request bridge): window.__bmNet(peer, text)
    globalThis.__bmNet = (peer, text) => { let m; try { m = JSON.parse(text); } catch (e) { return; } this._msg(peer, m); };
  }
  host(name) { return call('net.host', { name }, 8000); }
  discover(onFound) { this.onFound = onFound; return call('net.discover', {}, 8000); }
  stopDiscover() { return call('net.stopDiscover', {}, 3000).catch(() => {}); }
  join(target) { return call('net.join', { host: target.host, port: target.port }, 10000); }
  send(peer, m) { try { window.BMNative.netSend(String(peer), JSON.stringify(m)); } catch (e) { /* the connection is gone: onClose follows */ } }
  broadcast(m) { const t = JSON.stringify(m); for (const p of this.peers) { try { window.BMNative.netSend(String(p), t); } catch (e) { /* */ } } }
  close() { if (this.off) this.off(); call('net.close', {}, 3000).catch(() => {}); }
}

// the transport this build can offer, or null (the web build: no co-op)
export function makeTransport(platform) {
  if (platform.native && typeof window !== 'undefined' && window.BMNative && typeof window.BMNative.netSend === 'function') return new NativeLan();
  if (platform.dev && platform.dev.on && typeof BroadcastChannel !== 'undefined') return new LocalChannel();
  return null;
}
