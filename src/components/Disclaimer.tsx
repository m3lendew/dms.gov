import { useCallback, useEffect, useRef, useState } from 'react';

/*
 * The opening. A corridor whose lights fail one section at a time while the notice
 * is read. It is the only part of the site that behaves like fiction.
 */
const FRAMES = [0, 1, 2, 3, 4, 5].map((n) => `assets/exhibits/opening-${n}.jpg`);
/** How long each frame is held before the next section goes out, in ms. */
const HOLD = [4200, 4200, 4000, 3800, 4600];
const LAST = FRAMES.length - 1;

/** A mains hum that arrives slowly, and a breaker for each section of lights. */
function makeSound() {
  const Ctx = window.AudioContext ?? (window as unknown as { webkitAudioContext?: typeof AudioContext }).webkitAudioContext;
  if (!Ctx) return null;
  const ctx = new Ctx();
  const out = ctx.createGain();
  out.gain.setValueAtTime(0.0001, ctx.currentTime);
  out.gain.exponentialRampToValueAtTime(0.05, ctx.currentTime + 14);
  out.connect(ctx.destination);
  for (const [f, g] of [[60, 1], [120, 0.45], [180, 0.12], [241.5, 0.05]]) {
    const o = ctx.createOscillator();
    const v = ctx.createGain();
    o.frequency.value = f;
    v.gain.value = g;
    o.connect(v).connect(out);
    o.start();
  }
  const clunk = (level: number) => {
    const t = ctx.currentTime;
    const buf = ctx.createBuffer(1, Math.floor(ctx.sampleRate * 0.5), ctx.sampleRate);
    const d = buf.getChannelData(0);
    for (let i = 0; i < d.length; i += 1) d[i] = (Math.random() * 2 - 1) * Math.exp(-i / (ctx.sampleRate * 0.045));
    const src = ctx.createBufferSource();
    src.buffer = buf;
    const lp = ctx.createBiquadFilter();
    lp.type = 'lowpass';
    lp.frequency.value = 420;
    const v = ctx.createGain();
    v.gain.value = level;
    src.connect(lp).connect(v).connect(ctx.destination);
    src.start(t);
    const o = ctx.createOscillator();
    const og = ctx.createGain();
    o.frequency.setValueAtTime(74, t);
    o.frequency.exponentialRampToValueAtTime(34, t + 0.25);
    og.gain.setValueAtTime(level * 0.8, t);
    og.gain.exponentialRampToValueAtTime(0.0001, t + 0.4);
    o.connect(og).connect(ctx.destination);
    o.start(t);
    o.stop(t + 0.45);
  };
  const silence = () => {
    out.gain.cancelScheduledValues(ctx.currentTime);
    out.gain.setValueAtTime(0, ctx.currentTime);
  };
  return { clunk, silence, close: () => void ctx.close() };
}

type Phase = 'reading' | 'dark' | 'there' | 'gone';

export default function Disclaimer({ onDone }: { onDone: () => void }) {
  const [frame, setFrame] = useState(0);
  const [phase, setPhase] = useState<Phase>('reading');
  const sound = useRef<ReturnType<typeof makeSound>>(null);
  const still = useRef(window.matchMedia('(prefers-reduced-motion: reduce)').matches);

  // Browsers allow sound only after the visitor has touched the page.
  const wake = useCallback(() => {
    sound.current ??= makeSound();
  }, []);

  useEffect(() => {
    window.addEventListener('pointerdown', wake);
    window.addEventListener('keydown', wake);
    return () => {
      window.removeEventListener('pointerdown', wake);
      window.removeEventListener('keydown', wake);
      sound.current?.close();
      sound.current = null;
    };
  }, [wake]);

  useEffect(() => {
    if (phase !== 'reading' || still.current || frame >= LAST - 1) return;
    const t = window.setTimeout(() => {
      sound.current?.clunk(0.16 + frame * 0.05);
      setFrame((f) => f + 1);
    }, HOLD[frame]);
    return () => window.clearTimeout(t);
  }, [frame, phase]);

  useEffect(() => {
    if (phase === 'reading') return;
    const next: Record<Exclude<Phase, 'reading'>, [number, () => void]> = {
      dark: [still.current ? 500 : 1500, () => (still.current ? onDone() : setPhase('there'))],
      there: [1500, () => setPhase('gone')],
      gone: [1100, onDone],
    };
    const [ms, go] = next[phase];
    const t = window.setTimeout(go, ms);
    return () => window.clearTimeout(t);
  }, [phase, onDone]);

  const leave = () => {
    if (phase !== 'reading') return;
    wake();
    sound.current?.silence();
    sound.current?.clunk(0.5);
    setPhase('dark');
  };

  const shown = phase === 'reading' ? frame : phase === 'there' ? LAST : -1;

  return (
    <div className={`opening phase-${phase}`} role="dialog" aria-modal="true" aria-labelledby="opening-title">
      <div className="opening-view" aria-hidden="true">
        {FRAMES.map((src, i) => (
          <img key={src} src={src} alt="" className={i === shown ? 'on' : ''} />
        ))}
      </div>
      <div className="opening-text">
        <h1 id="opening-title">This is a work of fiction.</h1>
        <p>
          The Department of Metaphysical Sciences does not exist. This website is not connected with the United States Government or any real agency. It is an unofficial fan work.
          The documents, people and deaths in it are invented, although some real events are mentioned.
        </p>
        <p>It describes murder, medical abuse, confinement and harm to children, and contains disturbing pictures. This page has sound.</p>
        <button type="button" onClick={leave}>
          Continue
        </button>
      </div>
    </div>
  );
}
