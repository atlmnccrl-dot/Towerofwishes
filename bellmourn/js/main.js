// Boot: renderer, weather, effects, actors, UI, input, sound, then the game loop.
import { PixelRenderer, setTargetHeight } from './engine/renderer.js';
import { Atmos } from './engine/atmos.js';
import { FX } from './engine/fx.js';
import { UI } from './engine/ui.js';
import { Input } from './engine/input.js';
import { Sound } from './engine/audio.js';
import { ActorView } from './actors/view.js';
import { Game } from './game/game.js';
import { Platform } from './platform/index.js';

const r = new PixelRenderer(document.getElementById('game'));
const atmos = new Atmos(r);
const fx = new FX(r.scene);
const view = new ActorView(r.scene, fx);
const ui = new UI(document.getElementById('ui'), r);
const input = new Input(document.getElementById('ui').previousElementSibling, r);
const sound = new Sound();
input.onAny = () => sound.unlock();
const game = new Game({ r, atmos, fx, view, ui, input, sound });
window.BM = { r, game, ready: false, frames: 0 };
await game.start();
// ads, the store and consent (Android); nothing at all in a plain browser
try { Platform.init(game); Platform.subscribe(() => game.onPlatformChange()); } catch (e) { console.error('bellmourn: platform', e); }
BM.platform = Platform;
BM.ready = true;
let last = performance.now(); let slowT = 0, targetH = [200, 175, 150][game.settings.quality || 0];
function loop(now) {
  const dt = Math.min(0.05, Math.max(0, (now - last) / 1000)); last = now;
  if (Platform.ads && Platform.ads.open) { requestAnimationFrame(loop); return; } // an ad is up: the game holds still
  try { game.update(dt); } catch (e) { console.error(e); }
  BM.frames++; BM.fps = BM.fps ? BM.fps * 0.95 + (1 / Math.max(dt, 1e-3)) * 0.05 : 60;
  // a struggling device: first the moon's shadows (half the draw calls) go to every other frame, then off; then
  // bigger pixels (fewer to shade). For this session only: the PIXELS setting puts it back.
  if (!/HeadlessChrome/.test(navigator.userAgent) && game.state === 'play') {
    slowT = BM.fps < 42 ? slowT + dt : Math.max(0, slowT - dt * 0.5);
    if (slowT > 3) {
      slowT = 0;
      if (atmos.moon.castShadow && (r.shadowEvery || 1) < 2) r.shadowEvery = 2;
      else if (atmos.moon.castShadow) atmos.moon.castShadow = false;
      else if (targetH > 150) { targetH -= 25; setTargetHeight(targetH); r.resize(); }
    }
  }
  requestAnimationFrame(loop);
}
requestAnimationFrame(loop);
// leaving the page (an app switch on a phone): pause a fight and save the run where it is
document.addEventListener('visibilitychange', () => { if (!document.hidden) return; if (game.state === 'play') game.go('pause'); try { game.persist(); } catch (e) { /* */ } });
window.addEventListener('pagehide', () => { try { game.persist(); } catch (e) { /* */ } });
