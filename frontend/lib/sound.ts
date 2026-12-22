/**
 * Everything audible is synthesised here, so there are no audio files to load.
 * A tanpura drone (Pa Sa Sa Sa, one slow pluck after another) under the site,
 * plus short plucks and a page rustle for things the reader does.
 */
const SA = 138.59;
const DRONE = [SA * 1.5, SA * 2, SA * 2, SA];
const STRING_GAP_S = 1.15;
/** Major pentatonic steps for the pluck when an empire lights. */
const SCALE = [1, 9 / 8, 5 / 4, 3 / 2, 5 / 3, 2, 9 / 4, 5 / 2];

let ctx: AudioContext | null = null;
let master: GainNode | null = null;
let timer: ReturnType<typeof setTimeout> | null = null;

function audio(): { ctx: AudioContext; out: GainNode } | null {
  if (typeof window === "undefined" || !window.AudioContext) return null;
  if (!ctx || !master) {
    ctx = new AudioContext();
    master = ctx.createGain();
    master.gain.value = 0.5;
    master.connect(ctx.destination);
  }
  if (ctx.state === "suspended") void ctx.resume();
  return { ctx, out: master };
}

/** A plucked string: harmonics that bloom and die at different rates give the tanpura buzz. */
function string(freq: number, at: number, seconds: number, level: number) {
  const a = audio();
  if (!a) return;
  const voice = a.ctx.createGain();
  voice.connect(a.out);
  for (let n = 1; n <= 9; n++) {
    const osc = a.ctx.createOscillator();
    const g = a.ctx.createGain();
    osc.frequency.value = freq * n * (1 + n * n * 0.00006);
    const peak = (level / Math.pow(n, 0.85)) * (n % 2 ? 1 : 0.8);
    g.gain.setValueAtTime(0.0001, at);
    g.gain.exponentialRampToValueAtTime(peak, at + 0.012 + n * 0.035);
    g.gain.exponentialRampToValueAtTime(0.0001, at + seconds / (1 + n * 0.12));
    osc.connect(g).connect(voice);
    osc.start(at);
    osc.stop(at + seconds);
  }
}

export function startDrone() {
  const a = audio();
  if (!a || timer) return;
  a.out.gain.cancelScheduledValues(a.ctx.currentTime);
  a.out.gain.setTargetAtTime(0.5, a.ctx.currentTime, 0.4);
  let i = 0;
  let next = a.ctx.currentTime + 0.1;
  const tick = () => {
    if (!ctx) return;
    // Background tabs throttle timers; never try to catch up on missed plucks.
    if (next < ctx.currentTime) next = ctx.currentTime + 0.05;
    while (next < ctx.currentTime + 1.5) {
      string(DRONE[i % DRONE.length], next, 5.5, i % DRONE.length === 3 ? 0.05 : 0.035);
      next += i % DRONE.length === 3 ? STRING_GAP_S * 1.5 : STRING_GAP_S;
      i++;
    }
    timer = setTimeout(tick, 600);
  };
  tick();
}

export function stopDrone() {
  if (timer) clearTimeout(timer);
  timer = null;
  if (ctx && master) master.gain.setTargetAtTime(0, ctx.currentTime, 0.25);
}

/** True while sound is switched on and running; effects stay silent otherwise. */
const audible = () => timer !== null;

export function pluck(step: number) {
  if (!audible() || !ctx) return;
  string(SA * 2 * SCALE[Math.abs(step) % SCALE.length], ctx.currentTime, 1.8, 0.07);
}

export function rustle() {
  if (!audible() || !ctx || !master) return;
  const len = 0.42;
  const buffer = ctx.createBuffer(1, ctx.sampleRate * len, ctx.sampleRate);
  const data = buffer.getChannelData(0);
  for (let i = 0; i < data.length; i++) {
    const t = i / data.length;
    data[i] = (Math.random() * 2 - 1) * Math.sin(Math.PI * t) ** 2 * (0.6 + 0.4 * Math.sin(t * 60));
  }
  const src = ctx.createBufferSource();
  src.buffer = buffer;
  const band = ctx.createBiquadFilter();
  band.type = "bandpass";
  band.Q.value = 0.7;
  band.frequency.setValueAtTime(1400, ctx.currentTime);
  band.frequency.linearRampToValueAtTime(4200, ctx.currentTime + len);
  const g = ctx.createGain();
  g.gain.value = 0.16;
  src.connect(band).connect(g).connect(master);
  src.start();
}
