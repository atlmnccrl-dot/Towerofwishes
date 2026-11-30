// The bridge to the native app. On Android the WebView exposes window.BMNative (android/app/src/main/java/.../
// NativeBridge.kt): info() -> JSON and post(json); the app answers through window.__bmRecv(message).
// Messages: requests { id, cmd, args } -> replies { id, ok, data | error }; events { event, data }.
// Off Android there is no store and no ads: a request is refused ('unavailable'). On a developer's own machine
// (localhost with ?dev=1) a simulated provider stands in so the flows can be played; it is never used anywhere
// else and it never pretends to be Google Play (every reply says simulated: true).
const listeners = new Map(); let seq = 0; const pending = new Map();

export function on(event, fn) { if (!listeners.has(event)) listeners.set(event, new Set()); listeners.get(event).add(fn); return () => listeners.get(event).delete(fn); }
function emit(event, data) { for (const fn of listeners.get(event) || []) { try { fn(data); } catch (e) { console.error('bellmourn: bridge listener', e); } } }

export function receive(msg) {
  if (typeof msg === 'string') { try { msg = JSON.parse(msg); } catch (e) { return; } }
  if (!msg) return;
  if (msg.id && pending.has(msg.id)) { const p = pending.get(msg.id); pending.delete(msg.id); clearTimeout(p.timer); if (msg.ok) p.resolve(msg.data ?? {}); else p.reject(Object.assign(new Error(String((msg.error && msg.error.message) || msg.error || 'error')), { code: msg.error && msg.error.code })); return; }
  if (msg.event) emit(msg.event, msg.data || {});
}
globalThis.__bmRecv = receive;

const native = () => (typeof window !== 'undefined' && window.BMNative && typeof window.BMNative.post === 'function') ? window.BMNative : null;
export function nativeInfo() { const n = native(); if (!n || typeof n.info !== 'function') return null; try { return JSON.parse(n.info()); } catch (e) { return null; } }

let sim = null; // the developer's simulated provider (web, localhost, ?dev=1 only)
export function useSimulator(s) { sim = s; }
export const mode = () => (native() ? 'native' : (sim ? 'simulated' : 'none'));

// a request; timeoutMs 0 waits for ever (a purchase flow, a consent form)
export function call(cmd, args = {}, timeoutMs = 15000) {
  const n = native();
  if (!n && !sim) return Promise.reject(Object.assign(new Error('not available here'), { code: 'unavailable' }));
  const id = 'r' + (++seq);
  return new Promise((resolve, reject) => {
    const timer = timeoutMs ? setTimeout(() => { if (pending.has(id)) { pending.delete(id); reject(Object.assign(new Error('timed out'), { code: 'timeout' })); } }, timeoutMs) : 0;
    pending.set(id, { resolve, reject, timer });
    try { if (n) n.post(JSON.stringify({ id, cmd, args })); else sim.post({ id, cmd, args }, receive); }
    catch (e) { pending.delete(id); clearTimeout(timer); reject(e); }
  });
}
