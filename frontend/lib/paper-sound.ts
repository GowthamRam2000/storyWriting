/**
 * The rustle of a page held in the hand: soft noise that rises and brightens
 * with the speed of the sheet. Made here, so there is no file to fetch, and
 * started only by a hand on the page.
 */
let ctx: AudioContext | null = null;
let voice: { gain: GainNode; band: BiquadFilterNode } | null = null;

function start() {
  if (voice || typeof AudioContext === "undefined") return;
  ctx = new AudioContext();
  const buffer = ctx.createBuffer(1, ctx.sampleRate * 2, ctx.sampleRate);
  const data = buffer.getChannelData(0);
  // Uneven on purpose: fibres catch and let go, a plain hiss sounds like rain.
  let grain = 0;
  for (let i = 0; i < data.length; i++) {
    if (i % 220 === 0) grain = Math.random() ** 2;
    data[i] = (Math.random() * 2 - 1) * (0.25 + 0.75 * grain);
  }
  const noise = ctx.createBufferSource();
  noise.buffer = buffer;
  noise.loop = true;
  const band = ctx.createBiquadFilter();
  band.type = "bandpass";
  band.Q.value = 0.7;
  band.frequency.value = 1800;
  const gain = ctx.createGain();
  gain.gain.value = 0;
  noise.connect(band).connect(gain).connect(ctx.destination);
  noise.start();
  voice = { gain, band };
}

/** Call as the sheet moves; `speed` in pixels a millisecond. */
export function rustle(speed: number) {
  start();
  if (!ctx || !voice) return;
  if (ctx.state === "suspended") void ctx.resume();
  const s = Math.min(1, speed / 3);
  const now = ctx.currentTime;
  voice.gain.gain.cancelScheduledValues(now);
  voice.gain.gain.setTargetAtTime(0.05 * s, now, 0.03);
  voice.gain.gain.setTargetAtTime(0, now + 0.07, 0.06);
  voice.band.frequency.setTargetAtTime(1300 + 2600 * s, now, 0.04);
}

/** The sheet coming to rest on the others. */
export function settle() {
  if (!ctx || !voice) return;
  const now = ctx.currentTime;
  voice.gain.gain.cancelScheduledValues(now);
  voice.band.frequency.setValueAtTime(700, now);
  voice.gain.gain.setValueAtTime(0.07, now);
  voice.gain.gain.setTargetAtTime(0, now, 0.045);
}

/** Silent pages use no audio at all. */
export function hush() {
  if (ctx?.state === "running") void ctx.suspend();
}
