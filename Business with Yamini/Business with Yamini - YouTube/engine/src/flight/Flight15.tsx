// Business with Yamini reel 15: why flight prices rise (fare buckets). 1080x1920, 30 fps, 65.6 s.
// Rules (Ali 2026-12-21): real varied scenes every line; math/mechanism motion graphics ONLY on the price lines,
// layered over a scene. No captions, no SFX, no music. All cue times = global seconds from r15_words.json.
import React from "react";
import { AbsoluteFill, Audio, Img, OffthreadVideo, Sequence, interpolate, random, staticFile, useCurrentFrame } from "remotion";
import { theme, inr } from "../lib/theme";
import { clamp, prog, Grain, fitClip } from "../lib/fx";

export const FPS = 30;
export const TOTAL_SEC = 65.6;
const f = (s: number) => Math.round(s * FPS);
const C = { bg: "#05070B", ivory: "#F4F1EA", dim: "#9AA3B2", sky: "#7FC4FF" };
// fare buckets, cheapest first (example prices)
const BK = [
  { p: 3000, c: "#4BD38A" },
  { p: 4500, c: "#F5C84B" },
  { p: 6000, c: "#FF9A3D" },
  { p: 8000, c: "#FF4F5E" },
];
const FT = (n: string) => `flight/footage/${n}`;
const num = (size: number, color = C.ivory): React.CSSProperties => ({
  fontFamily: theme.fonts.display, fontWeight: 800, fontSize: size, color, letterSpacing: "-0.04em",
  lineHeight: 1, fontVariantNumeric: "tabular-nums", textShadow: "0 8px 36px rgba(0,0,0,0.7)",
});
const small = (size: number, color = C.dim): React.CSSProperties => ({
  fontFamily: theme.fonts.serif, fontStyle: "italic", fontSize: size, color, textShadow: "0 2px 12px rgba(0,0,0,0.8)",
});

/* ---------- shared ---------- */

const Clip: React.FC<{ src: string; from?: number; dim?: number; blur?: number; zoom?: [number, number]; pos?: string; secs?: number }> = ({
  src, from = 0, dim = 0, blur = 0, zoom = [1.03, 1.1], pos = "center", secs = 5,
}) => {
  const frame = useCurrentFrame();
  const fit = fitClip(src, from, secs, 1);
  const s = interpolate(frame, [0, f(secs)], zoom, { ...clamp, easing: theme.ease.soft });
  return (
    <AbsoluteFill style={{ overflow: "hidden", background: C.bg }}>
      <OffthreadVideo src={staticFile(FT(src))} startFrom={Math.round(fit.from * FPS)} playbackRate={fit.rate} muted
        style={{ width: "100%", height: "100%", objectFit: "cover", objectPosition: pos, transform: `scale(${s})`,
          filter: `saturate(1.08) contrast(1.05)${blur ? ` blur(${blur}px)` : ""}` }} />
      {dim > 0 && <AbsoluteFill style={{ background: `rgba(5,7,11,${dim})` }} />}
    </AbsoluteFill>
  );
};

const Example: React.FC<{ top?: number }> = ({ top = 150 }) => {
  const frame = useCurrentFrame();
  return <div style={{ position: "absolute", left: 70, top, ...small(34), opacity: prog(frame, 0, 12) * 0.9 }}>example</div>;
};

/** Counts between two rupee values over [a,b] frames. */
const tick = (frame: number, a: number, b: number, v0: number, v1: number) =>
  Math.round((v0 + (v1 - v0) * prog(frame, a, b, theme.ease.inOut)) / 100) * 100;

/* ---------- B1 0.0-5.2: two neighbours, two prices; one is half the other ---------- */
const Hook: React.FC = () => {
  const frame = useCurrentFrame();
  const a = prog(frame, f(0.7), f(1.1));
  const b = prog(frame, f(2.55), f(2.95));
  const half = prog(frame, f(3.3), f(3.8));
  // head positions in the frame (1080x1920), measured on the clip
  // A = grey-haired man, B = the bald man in the seat right next to him. A's price sits above, B's below.
  const P = [
    { x: 265, y: 1030, v: 8000, on: a, col: C.ivory, up: true },
    { x: 100, y: 1115, v: 4000, on: b, col: BK[0].c, up: false },
  ];
  return (
    <AbsoluteFill>
      <Clip src="cabin-full-32654548.mp4" zoom={[1.0, 1.035]} secs={5.2} />
      <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(5,7,11,0.15), transparent 30%, transparent 60%, rgba(5,7,11,0.35))" }} />
      {P.map((p, i) => (
        <React.Fragment key={i}>
          <div style={{ position: "absolute", left: p.x - 9, top: p.y - 9, width: 18, height: 18, borderRadius: 9, background: p.col,
            boxShadow: `0 0 0 6px ${p.col}44, 0 0 30px ${p.col}`, opacity: p.on, transform: `scale(${0.4 + 0.6 * p.on})` }} />
          <div style={{ position: "absolute", left: p.x - 1.5, top: p.up ? p.y - 260 * p.on : p.y + 14, width: 3, height: 260 * p.on,
            background: `linear-gradient(${p.up ? 0 : 180}deg, ${p.col}, ${p.col}00)`, opacity: 0.9 }} />
          <div style={{ position: "absolute", left: p.x - 40, top: p.up ? p.y - 260 - 150 : p.y + 290, ...num(140, p.col), opacity: p.on,
            transform: `translateY(${(1 - p.on) * (p.up ? 40 : -40)}px)` }}>₹{inr(p.v)}</div>
        </React.Fragment>
      ))}
      <div style={{ position: "absolute", right: 70, top: 1590, ...num(110, BK[0].c), opacity: half, transform: `scale(${0.8 + 0.2 * half})`, transformOrigin: "right center" }}>
        ½
      </div>
      <Example top={160} />
    </AbsoluteFill>
  );
};

/* ---------- Seat map (11.9-17.6 and 19.0-22.6): one plane, seats split into price buckets ---------- */
const ROWS = 26, COLS = 6;
// a fixed random bucket for every seat: few cheap seats, most expensive ones
const SEATS = Array.from({ length: ROWS * COLS }, (_, i) => {
  const r = random(`seat${i}`);
  return { i, row: Math.floor(i / COLS), col: i % COLS, b: r < 0.12 ? 0 : r < 0.38 ? 1 : r < 0.7 ? 2 : 3, k: random(`k${i}`) };
});

const SeatMap: React.FC<{ t0: number; bg: string; bgFrom?: number }> = ({ t0, bg, bgFrom = 0 }) => {
  const frame = useCurrentFrame();
  const T = t0 + frame / FPS; // global seconds
  const G = (s: number) => f(s) - f(t0); // global second -> local frame
  const show = prog(frame, 0, 12);
  const colour = (b: number) => prog(frame, G(12.6 + b * 0.32), G(12.6 + b * 0.32 + 0.35));
  const focus = prog(frame, G(14.4), G(14.9)); // only bucket 1 stays lit
  const W = 540, x0 = 540 - W / 2, top = 360, rowH = 50, seat = 66, aisle = 60;
  const sold = (s: (typeof SEATS)[0]) => (s.b === 0 ? prog(frame, G(18.1 + s.k * 1.0), G(18.1 + s.k * 1.0 + 0.15)) : 0);
  const open2 = prog(frame, G(20.6), G(21.0));
  const price = T < 21.6 ? BK[0].p : tick(frame, G(21.6), G(22.2), BK[0].p, BK[1].p);
  const priceCol = T < 21.6 ? BK[0].c : BK[1].c;
  const priceOn = prog(frame, G(16.5), G(16.9)) || (T > 19 ? 1 : 0);
  return (
    <AbsoluteFill>
      <Clip src={bg} from={bgFrom} dim={0.62} blur={8} zoom={[1.08, 1.14]} secs={6} />
      <Example />
      <div style={{ opacity: show, transform: `scale(${0.96 + 0.04 * show})`, position: "absolute", inset: 0 }}>
        {/* fuselage */}
        <div style={{ position: "absolute", left: x0 - 50, top: top - 170, width: W + 100, height: ROWS * rowH + 260,
          borderRadius: "300px 300px 60px 60px", border: "3px solid rgba(244,241,234,0.35)", background: "rgba(10,14,22,0.55)",
          boxShadow: "0 40px 90px rgba(0,0,0,0.6)" }} />
        {SEATS.map((s) => {
          const c = colour(s.b);
          const lit = s.b === 0 ? 1 : s.b === 1 ? Math.max(1 - focus, open2) : 1 - focus * 0.8;
          const sd = sold(s);
          const col = s.col < 3 ? s.col : s.col + 0; const xs = x0 + col * (seat + 4) + (s.col >= 3 ? aisle - 12 : 0);
          const base = BK[s.b].c;
          return (
            <div key={s.i} style={{ position: "absolute", left: xs, top: top + s.row * rowH, width: seat, height: rowH - 10, borderRadius: "10px 10px 6px 6px",
              background: sd > 0.5 ? "rgba(120,128,140,0.55)" : c > 0 ? base : "rgba(244,241,234,0.22)",
              opacity: (c > 0 ? 0.25 + 0.75 * lit : 1) * (0.35 + 0.65 * Math.min(1, c + 0.3)),
              boxShadow: s.b === 0 && focus > 0 && sd < 0.5 ? `0 0 ${18 * focus}px ${base}` : "none" }}>
              {sd > 0 && <div style={{ position: "absolute", left: "50%", top: "50%", width: 20, height: 20, marginLeft: -10, marginTop: -10, borderRadius: 10,
                background: C.ivory, opacity: sd, transform: `scale(${sd})` }} />}
            </div>
          );
        })}
        {/* the four bucket prices, written once at the side */}
        {BK.map((k, b) => (
          <div key={b} style={{ position: "absolute", right: 22, top: 560 + b * 150, ...num(46, k.c), opacity: colour(b) * (b === 0 ? 1 : b === 1 ? Math.max(1 - focus, open2) : 1 - focus * 0.75), textAlign: "right" }}>
            ₹{inr(k.p)}
          </div>
        ))}
      </div>
      {/* the price you would pay now */}
      <div style={{ position: "absolute", width: "100%", top: 1720, textAlign: "center", ...num(150, priceCol), opacity: priceOn }}>₹{inr(price)}</div>
    </AbsoluteFill>
  );
};

/* ---------- Staircase: each sold-out bucket is a step up ---------- */
const Stairs: React.FC<{ t0: number; bg: string; steps: number[]; final?: number }> = ({ t0, bg, steps, final }) => {
  const frame = useCurrentFrame();
  const G = (s: number) => f(s) - f(t0);
  const show = prog(frame, 0, 12);
  const sw = 210, sh = 190, x0 = 120, y0 = 1560;
  const reached = steps.map((s) => prog(frame, G(s), G(s) + 8, theme.ease.out));
  const lvl = reached.reduce((a, b) => a + b, 0) - 1; // 0..3
  const top = final !== undefined ? prog(frame, G(final), G(final) + 10, theme.ease.in) : 0;
  const pos = final !== undefined ? 3 * top : Math.max(0, lvl);
  const i0 = Math.floor(pos), fr = pos - i0;
  // the marker sits on the step (its price label is higher up), hopping between steps
  const mx = x0 + sw * (i0 + fr) + sw / 2, my = y0 - sh * (i0 + fr) - sh * 0.5 * Math.sin(Math.PI * fr) + 50;
  const cur = Math.min(3, Math.round(pos));
  return (
    <AbsoluteFill>
      <Clip src={bg} dim={0.55} blur={6} zoom={[1.06, 1.12]} />
      <Example />
      <div style={{ opacity: show }}>
        {BK.map((k, i) => {
          const on = final !== undefined ? 1 : reached[i];
          return (
            <React.Fragment key={i}>
              <div style={{ position: "absolute", left: x0 + sw * i, top: y0 - sh * i, width: sw, height: sh * (i + 1) + 20,
                background: `linear-gradient(180deg, ${k.c}, ${k.c}33)`, opacity: 0.25 + 0.75 * on, borderTop: `4px solid ${k.c}` }} />
              <div style={{ position: "absolute", left: x0 + sw * i, width: sw, top: y0 - sh * i - 80, textAlign: "center", ...num(52, k.c), opacity: 0.3 + 0.7 * on }}>
                ₹{inr(k.p)}
              </div>
            </React.Fragment>
          );
        })}
        <div style={{ position: "absolute", left: mx - 26, top: my - 26, width: 52, height: 52, borderRadius: 26, background: C.ivory,
          boxShadow: `0 0 0 8px ${BK[cur].c}55, 0 0 40px ${BK[cur].c}` }} />
        {final !== undefined && (
          <div style={{ position: "absolute", width: "100%", top: 330, textAlign: "center", ...num(200, BK[3].c), opacity: top, transform: `scale(${1.2 - 0.2 * top})` }}>
            ₹{inr(BK[3].p)}
          </div>
        )}
      </div>
    </AbsoluteFill>
  );
};

/* ---------- B 29.9-33.3: everyone books at once; cheap seats run out in hours ---------- */
const RunOut: React.FC<{ t0: number }> = ({ t0 }) => {
  const frame = useCurrentFrame();
  const G = (s: number) => f(s) - f(t0);
  const on = prog(frame, G(30.4), G(30.8));
  const left = Math.round(interpolate(frame, [G(30.6), G(32.9)], [18, 0], { ...clamp, easing: theme.ease.in }));
  const hrs = interpolate(frame, [G(30.6), G(32.9)], [0, 1], clamp);
  return (
    <AbsoluteFill>
      <Clip src="crowd-gate-35904845.mp4" zoom={[1.02, 1.08]} secs={3.4} />
      <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(5,7,11,0.75), rgba(5,7,11,0.1) 38%, transparent)" }} />
      <div style={{ position: "absolute", left: 80, top: 210, opacity: on }}>
        <div style={{ ...num(230, left === 0 ? BK[3].c : BK[0].c) }}>{left}</div>
        <div style={{ ...small(40, C.ivory), marginTop: 10 }}>cheap seats left</div>
      </div>
      {/* a clock hand sweeping the hours */}
      <div style={{ position: "absolute", right: 90, top: 230, width: 200, height: 200, borderRadius: 100, border: `4px solid ${C.ivory}`, opacity: on * 0.9 }}>
        <div style={{ position: "absolute", left: 98, top: 20, width: 4, height: 80, background: C.ivory, transformOrigin: "50% 100%", transform: `rotate(${hrs * 720}deg)` }} />
        <div style={{ position: "absolute", left: 98, top: 50, width: 4, height: 50, background: BK[2].c, transformOrigin: "50% 100%", transform: `rotate(${hrs * 60}deg)` }} />
      </div>
    </AbsoluteFill>
  );
};

/* ---------- B 41.0-43.3: the government does not set the fare ---------- */
const Govt: React.FC<{ t0: number }> = ({ t0 }) => {
  const frame = useCurrentFrame();
  const G = (s: number) => f(s) - f(t0);
  const on = prog(frame, 0, 12);
  const off = prog(frame, G(42.8), G(43.2));
  return (
    <AbsoluteFill>
      <Clip src="gate-wide-36130121.mp4" from={3.6} dim={0.55} blur={10} zoom={[1.12, 1.16]} secs={2.4} />
      <AbsoluteFill style={{ alignItems: "center", justifyContent: "center" }}>
        <div style={{ background: "#FFFFFF", padding: "40px 46px", borderRadius: 22, boxShadow: "0 40px 90px rgba(0,0,0,0.6)", opacity: on,
          transform: `translateY(${(1 - on) * 40}px)`, filter: `grayscale(${off}) brightness(${1 - 0.35 * off})` }}>
          <Img src={staticFile("flight/brand/moca.png")} style={{ width: 780, display: "block" }} />
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

/* ---------- B 44.8-47.9: fares climb freely; only in an emergency the govt puts a ceiling ---------- */
const Cap: React.FC<{ t0: number }> = ({ t0 }) => {
  const frame = useCurrentFrame();
  const G = (s: number) => f(s) - f(t0);
  const draw = prog(frame, 0, G(47.0), theme.ease.inOut);
  const cap = prog(frame, G(47.05), G(47.4), theme.ease.out);
  const capY = 820;
  const pts = Array.from({ length: 60 }, (_, i) => {
    const x = 90 + (900 * i) / 59;
    const free = 1500 - Math.pow(i / 59, 2.2) * 1000 - Math.sin(i * 0.9) * 25;
    return { x, y: free };
  });
  const n = Math.max(2, Math.round(draw * 60));
  // once the cap lands, the part of the line above it is pressed down to the ceiling (+ a small gap)
  const d = pts.slice(0, n).map((p, i) => `${i ? "L" : "M"}${p.x},${Math.max(p.y, p.y + (capY + 30 - p.y) * cap)}`).join(" ");
  return (
    <AbsoluteFill>
      <Clip src="board-34782548.mp4" dim={0.6} blur={5} zoom={[1.05, 1.1]} secs={3.1} />
      <svg width={1080} height={1920} style={{ position: "absolute", inset: 0 }}>
        <defs>
          <linearGradient id="ln" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stopColor={BK[0].c} /><stop offset="1" stopColor={BK[3].c} /></linearGradient>
        </defs>
        <path d={d} fill="none" stroke="url(#ln)" strokeWidth={12} strokeLinecap="round" strokeLinejoin="round" style={{ filter: "drop-shadow(0 0 14px rgba(255,90,90,0.5))" }} />
      </svg>
      <div style={{ position: "absolute", left: 60, right: 60, top: capY - 10 - (1 - cap) * 500, height: 14, borderRadius: 7, background: C.ivory,
        opacity: cap, boxShadow: `0 0 40px ${C.sky}` }} />
      <div style={{ position: "absolute", left: 66, top: capY - 80 - (1 - cap) * 500, ...small(44, C.ivory), opacity: cap }}>price cap</div>
    </AbsoluteFill>
  );
};

/* ---------- B 47.9-50.6: the real IndiGo plane (CC BY-SA 4.0, Md Shaifuzzaman, Wikimedia Commons) ---------- */
const IndiGo: React.FC = () => {
  const frame = useCurrentFrame();
  const t = interpolate(frame, [0, f(2.7)], [0, 1], clamp);
  return (
    <AbsoluteFill style={{ background: C.bg, overflow: "hidden" }}>
      <Img src={staticFile("flight/brand/indigo.jpg")} style={{ position: "absolute", width: "100%", height: "100%", objectFit: "cover", filter: "blur(30px) brightness(0.55)", transform: "scale(1.2)" }} />
      <div style={{ position: "absolute", left: 0, top: 680, width: 1080, height: 560, overflow: "hidden", boxShadow: "0 40px 100px rgba(0,0,0,0.6)" }}>
        <Img src={staticFile("flight/brand/indigo.jpg")} style={{ width: "100%", height: "100%", objectFit: "cover", transform: `scale(${1.0 + 0.06 * t})`, transformOrigin: "62% 55%" }} />
      </div>
    </AbsoluteFill>
  );
};

/* ---------- timeline ---------- */
type Beat = { a: number; b: number; el: (t0: number) => React.ReactNode };
const BEATS: Beat[] = [
  { a: 0.0, b: 5.2, el: () => <Hook /> },
  { a: 5.2, b: 7.6, el: () => <Clip src="engine-runway-13024020.mp4" zoom={[1.0, 1.06]} secs={2.4} /> },
  { a: 7.6, b: 11.9, el: () => <Clip src="checkin-queue-34782566.mp4" zoom={[1.02, 1.1]} secs={4.3} /> },
  { a: 11.9, b: 17.6, el: (t) => <SeatMap t0={t} bg="seats-orange-40161283.mp4" /> },
  { a: 17.6, b: 19.0, el: () => <Clip src="phone-man-8526600.mp4" from={6} zoom={[1.04, 1.08]} secs={1.4} /> },
  { a: 19.0, b: 22.6, el: (t) => <SeatMap t0={t} bg="phone-man-8526600.mp4" bgFrom={8} /> },
  { a: 22.6, b: 26.9, el: (t) => <Stairs t0={t} bg="terminal-34782577.mp4" steps={[22.7, 23.3, 24.0, 24.8]} /> },
  { a: 26.9, b: 28.4, el: () => <Clip src="diwali-8810997.mp4" zoom={[1.0, 1.05]} secs={1.5} /> },
  { a: 28.4, b: 29.9, el: () => <Clip src="beach-31727957.mp4" zoom={[1.0, 1.05]} secs={1.5} /> },
  { a: 29.9, b: 33.3, el: (t) => <RunOut t0={t} /> },
  { a: 33.3, b: 34.6, el: () => <Clip src="refuel-27916367.mp4" zoom={[1.0, 1.05]} secs={1.3} /> },
  { a: 34.6, b: 35.5, el: () => <Clip src="walkway-13790667.mp4" zoom={[1.0, 1.04]} secs={0.9} /> },
  { a: 35.5, b: 37.4, el: () => <Clip src="seats-empty-34769092.mp4" zoom={[1.0, 1.06]} secs={1.9} /> },
  { a: 37.4, b: 41.0, el: () => <Clip src="gate-wide-36130121.mp4" zoom={[1.0, 1.1]} secs={3.6} /> },
  { a: 41.0, b: 43.3, el: (t) => <Govt t0={t} /> },
  { a: 43.3, b: 44.8, el: () => <Clip src="gate-plane-3645615.mp4" zoom={[1.0, 1.05]} secs={1.5} /> },
  { a: 44.8, b: 47.9, el: (t) => <Cap t0={t} /> },
  { a: 47.9, b: 50.6, el: () => <IndiGo /> },
  { a: 50.6, b: 52.8, el: () => <Clip src="wing-earth-18934517.mp4" zoom={[1.0, 1.05]} secs={2.2} /> },
  { a: 52.8, b: 55.2, el: () => <Clip src="phone-bed-7195465.mp4" zoom={[1.02, 1.08]} secs={2.4} /> },
  { a: 55.2, b: 57.7, el: () => <Clip src="late-walk-30641139.mp4" zoom={[1.0, 1.05]} secs={2.5} /> },
  { a: 57.7, b: 59.3, el: (t) => <Stairs t0={t} bg="terminal-34782577.mp4" steps={[0, 0, 0, 0]} final={58.3} /> },
  { a: 59.3, b: 62.3, el: () => <Clip src="wing-sky-19917421.mp4" zoom={[1.0, 1.06]} secs={3} /> },
  { a: 62.3, b: TOTAL_SEC, el: () => <Clip src="friends-7950953.mp4" zoom={[1.0, 1.06]} secs={3.3} /> },
];

export const Flight15: React.FC = () => (
  <AbsoluteFill style={{ background: C.bg }}>
    {BEATS.map((bt, i) => (
      <Sequence key={i} from={f(bt.a)} durationInFrames={f(bt.b) - f(bt.a)}>
        {bt.el(bt.a)}
      </Sequence>
    ))}
    <AbsoluteFill style={{ pointerEvents: "none", background: "linear-gradient(180deg, rgba(0,0,0,0.2), transparent 16%, transparent 82%, rgba(0,0,0,0.28))" }} />
    <Grain />
    <Audio src={staticFile("flight/audio/r15.wav")} />
  </AbsoluteFill>
);
