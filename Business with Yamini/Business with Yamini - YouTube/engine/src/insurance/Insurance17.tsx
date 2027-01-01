// Business with Yamini reel 17: loan insurance. 1080x1920, 30 fps, 57.3 s.
// Rules: a real, different scene on every line; money graphics only on the money lines, layered over scenes.
// No captions, no SFX, no music. Cue times = global seconds from r17_align.json.
// Story thread = one sample loan paper: insurance slips in (7 s) -> find it (43 s) -> strike it out (49 s).
import React from "react";
import { AbsoluteFill, Audio, Img, OffthreadVideo, Sequence, interpolate, staticFile, useCurrentFrame } from "remotion";
import { theme, inr } from "../lib/theme";
import { clamp, prog, Grain } from "../lib/fx";

export const FPS = 30;
export const TOTAL_SEC = 57.3;
const f = (s: number) => Math.round(s * FPS);
const C = { bg: "#05070B", ivory: "#F4F1EA", red: "#FF5B4F", green: "#5FD39A", ink: "#1B2CA8" };
const P = (n: string) => staticFile(`insurance/${n}`);

const num = (size: number, color = C.ivory): React.CSSProperties => ({
  fontFamily: theme.fonts.display, fontWeight: 800, fontSize: size, color, letterSpacing: "-0.04em",
  lineHeight: 1, fontVariantNumeric: "tabular-nums", textShadow: "0 6px 30px rgba(0,0,0,0.65), 0 2px 6px rgba(0,0,0,0.45)", whiteSpace: "nowrap",
});
const unit = (size: number, color = C.ivory): React.CSSProperties => ({
  fontFamily: theme.fonts.display, fontWeight: 600, fontSize: size, color, textShadow: "0 2px 14px rgba(0,0,0,0.8)", whiteSpace: "nowrap",
});

const Clip: React.FC<{ src: string; from?: number; rate?: number; secs: number; zoom?: [number, number]; origin?: string; scrim?: string }> = ({
  src, from = 0, rate = 1, secs, zoom = [1, 1.05], origin = "50% 45%", scrim,
}) => {
  const frame = useCurrentFrame();
  const s = interpolate(frame, [0, f(secs)], zoom, clamp);
  return (
    <AbsoluteFill style={{ overflow: "hidden", background: C.bg }}>
      <OffthreadVideo src={P(`footage/${src}.mp4`)} startFrom={f(from)} playbackRate={rate} muted
        style={{ width: "100%", height: "100%", objectFit: "cover", transform: `scale(${s})`, transformOrigin: origin, filter: "saturate(1.06) contrast(1.04)" }} />
      {scrim && <AbsoluteFill style={{ background: scrim }} />}
    </AbsoluteFill>
  );
};
const TOP = "linear-gradient(180deg, rgba(5,7,11,0.78), rgba(5,7,11,0.35) 32%, transparent 52%)";
const BOTTOM = "linear-gradient(0deg, rgba(5,7,11,0.88), rgba(5,7,11,0.6) 34%, transparent 62%)";

/* ---------- the loan paper (page is 1000 x 1300, drawn flat, then laid on the desk) ---------- */
type Cam = { x: number; y: number; s: number };
const LOAN = 200000, INS = 15000;
const mix = (a: Cam, b: Cam, t: number): Cam => ({ x: a.x + (b.x - a.x) * t, y: a.y + (b.y - a.y) * t, s: a.s + (b.s - a.s) * t });

const Paper: React.FC<{ cam: Cam; tilt?: [number, number]; insert: number; total: number; circle1?: number; circle2?: number; strike?: number; sign?: boolean }> = ({
  cam, tilt = [34, -9], insert, total, circle1 = 0, circle2 = 0, strike = 0,
}) => {
  const row: React.CSSProperties = { display: "flex", justifyContent: "space-between", alignItems: "center", borderBottom: "1.5px solid #B9B6AE", padding: "0 6px", overflow: "hidden" };
  const t: React.CSSProperties = { fontFamily: "Georgia, 'Times New Roman', serif", fontSize: 38, color: "#1C1D22" };
  const dash = (p: number): React.CSSProperties => ({ strokeDasharray: 1, strokeDashoffset: 1 - p, opacity: p > 0 ? 0.92 : 0 });
  const line = (w: string, k: number) => <div key={k} style={{ height: 11, width: w, background: "#8E8C86", opacity: 0.55, borderRadius: 2, margin: "15px 0" }} />;
  return (
    <AbsoluteFill style={{ background: "#2a1a10", overflow: "hidden", perspective: 2200, perspectiveOrigin: "50% 40%" }}>
      <AbsoluteFill style={{ transformStyle: "preserve-3d", transform: `scale(${cam.s}) rotateX(${tilt[0]}deg) rotateZ(${tilt[1]}deg) translate(${-cam.x}px, ${-cam.y}px)`, transformOrigin: "540px 960px" }}>
        {/* desk */}
        <div style={{ position: "absolute", left: -1700, top: -1800, width: 4500, height: 5000, backgroundImage: `url(${P("brand/desk.jpg")})`, backgroundSize: "1500px", filter: "brightness(0.62) saturate(1.1)" }} />
        {/* page: centre of the page sits at the camera's 0,0 */}
        <div style={{ position: "absolute", left: 46, top: 316, width: 1000, height: 1300, background: "#d9d6cd", transform: "rotate(1.6deg)", boxShadow: "0 30px 60px rgba(0,0,0,0.5)" }} />
        <div style={{ position: "absolute", left: 40, top: 310, width: 1000, height: 1300, padding: "70px 84px", boxSizing: "border-box",
          background: "linear-gradient(115deg, #FBFAF5, #F1EEE5 60%, #E4E0D4)", boxShadow: "0 24px 50px rgba(0,0,0,0.45)" }}>
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "baseline" }}>
            <div style={{ ...t, fontSize: 50, fontWeight: 700 }}>Loan agreement</div>
            <div style={{ ...t, fontSize: 28, fontStyle: "italic", color: "#8A8880" }}>sample</div>
          </div>
          <div style={{ margin: "26px 0 30px" }}>{["100%", "94%", "98%", "61%"].map(line)}</div>
          <div style={{ borderTop: "3px solid #1C1D22" }}>
            <div style={{ ...row, height: 92 }}><span style={t}>Loan amount</span><span style={t}>₹{inr(LOAN)}</span></div>
            <div style={{ ...row, height: 92 * insert, borderBottomWidth: insert > 0.02 ? 1.5 : 0, background: `rgba(242,190,74,${0.3 * insert})` }}>
              <span style={{ ...t, opacity: insert }}>Insurance<span style={{ marginLeft: 44 }}>premium</span></span><span style={{ ...t, opacity: insert }}>₹{inr(INS)}</span>
            </div>
            <div style={{ ...row, height: 104, borderBottom: "3px solid #1C1D22" }}>
              <span style={{ ...t, fontWeight: 700 }}>Total loan</span><span style={{ ...t, fontWeight: 700, fontSize: 46, fontVariantNumeric: "tabular-nums" }}>₹{inr(total)}</span>
            </div>
          </div>
          <div style={{ marginTop: 34 }}>{["97%", "100%", "92%", "99%", "95%", "88%", "100%", "47%"].map(line)}</div>
          <div style={{ marginTop: 40 }}>{["99%", "93%", "100%", "96%", "58%"].map(line)}</div>
          <div style={{ position: "absolute", right: 90, bottom: 80, width: 330, borderTop: "2px solid #1C1D22", paddingTop: 10, ...t, fontSize: 26, textAlign: "center" }}>Signature</div>
          {/* pen ink. Insurance row = y 385..477 on the page */}
          <svg width={1000} height={1300} viewBox="0 0 1000 1300" style={{ position: "absolute", left: 0, top: 0 }} fill="none" stroke={C.ink} strokeWidth={6} strokeLinecap="round">
            <path pathLength={1} style={dash(circle1)} d="M250 384 C150 380 72 398 74 432 C77 474 196 482 256 462 C292 446 286 396 224 386 C200 382 176 384 158 388" />
            <path pathLength={1} style={dash(circle2)} d="M430 384 C350 382 294 402 296 434 C300 474 414 482 462 460 C490 440 474 394 410 385 C390 382 370 385 356 389" />
            <path pathLength={1} style={dash(strike)} strokeWidth={8} d="M76 438 C260 424 420 442 600 428 S860 434 926 424" />
          </svg>
        </div>
      </AbsoluteFill>
      {/* window light + lens falloff */}
      <AbsoluteFill style={{ background: "linear-gradient(120deg, rgba(255,236,200,0.16), transparent 45%, rgba(0,0,0,0.35))" }} />
      <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(0,0,0,0.3), transparent 22%, transparent 72%, rgba(0,0,0,0.5))" }} />
    </AbsoluteFill>
  );
};
const roll = (t: number, a: number, b: number) => Math.round((a + (b - a) * t) / 100) * 100;

/* 6.95-9.45 insurance is slipped into the same loan */
const PaperIn: React.FC<{ t0: number }> = ({ t0 }) => {
  const fr = useCurrentFrame(); const G = (s: number) => f(s - t0);
  const ins = prog(fr, G(7.35), G(7.85)), tot = prog(fr, G(8.3), G(8.95), theme.ease.inOut);
  const c = mix({ x: -25, y: -170, s: 1.08 }, { x: -40, y: -170, s: 1.16 }, prog(fr, 0, G(9.45), (x) => x));
  return <Paper cam={c} insert={ins} total={roll(tot, LOAN, LOAN + INS)} />;
};
/* 43.15-46.6 find the words */
const PaperFind: React.FC<{ t0: number }> = ({ t0 }) => {
  const fr = useCurrentFrame(); const G = (s: number) => f(s - t0);
  const c = mix({ x: -195, y: -200, s: 1.56 }, { x: -205, y: -205, s: 1.68 }, prog(fr, 0, G(46.6), (x) => x));
  return <Paper cam={c} tilt={[42, 7]} insert={1} total={LOAN + INS} circle1={prog(fr, G(43.3), G(43.85))} circle2={prog(fr, G(44.1), G(44.65))} />;
};
/* 48.15-50.7 struck out before signing: the total falls back */
const PaperStrike: React.FC<{ t0: number }> = ({ t0 }) => {
  const fr = useCurrentFrame(); const G = (s: number) => f(s - t0);
  const c = mix({ x: -20, y: -150, s: 1.16 }, { x: -20, y: -140, s: 1.08 }, prog(fr, 0, G(50.7), (x) => x));
  return <Paper cam={c} tilt={[24, -4]} insert={1} circle1={1} circle2={1} strike={prog(fr, G(48.75), G(49.25), theme.ease.inOut)} total={roll(prog(fr, G(49.3), G(49.85), theme.ease.inOut), LOAN + INS, LOAN)} />;
};

/* ---------- money lines ---------- */
/* 9.45-11.7 fifteen thousand, over real rupees */
const Fifteen: React.FC<{ t0: number }> = ({ t0 }) => {
  const fr = useCurrentFrame(); const p = prog(fr, f(9.56 - t0), f(9.56 - t0) + 14);
  return (
    <AbsoluteFill>
      <Clip src="rupee-19498134" from={1.2} secs={2.3} zoom={[1.02, 1.06]} scrim={TOP} />
      <div style={{ position: "absolute", top: 250, width: "100%", textAlign: "center", ...num(230), opacity: p, transform: `translateY(${(1 - p) * 60}px)` }}>₹15,000</div>
    </AbsoluteFill>
  );
};
/* 11.7-15.1 14% for 5 years = 60 months */
const Terms: React.FC<{ t0: number }> = ({ t0 }) => {
  const fr = useCurrentFrame(); const G = (s: number) => f(s - t0);
  const pc = prog(fr, G(11.8), G(12.25)), yr = prog(fr, G(13.36), G(13.7));
  return (
    <AbsoluteFill>
      <Clip src="calc-7247861" from={1.5} secs={3.5} zoom={[1.42, 1.5]} origin="60% 22%" scrim={`${TOP}, ${"linear-gradient(0deg, rgba(5,7,11,0.98), rgba(5,7,11,0.9) 27%, transparent 45%)"}`} />
      <div style={{ position: "absolute", top: 240, left: 84, display: "flex", alignItems: "baseline", gap: 26, opacity: pc }}>
        <span style={num(250)}>{Math.round(14 * pc)}%</span><span style={unit(54)}>interest</span>
      </div>
      <div style={{ position: "absolute", left: 84, right: 84, bottom: 300, opacity: yr > 0 ? 1 : 0 }}>
        <div style={{ display: "flex", alignItems: "baseline", gap: 20, opacity: yr, marginBottom: 30 }}><span style={num(130)}>5</span><span style={unit(54)}>years</span></div>
        <div style={{ display: "flex", gap: 14 }}>
          {[0, 1, 2, 3, 4].map((y) => (
            <div key={y} style={{ display: "flex", gap: 4, flex: 1 }}>
              {Array.from({ length: 12 }, (_, m) => {
                const on = prog(fr, G(13.45) + (y * 12 + m) * 0.42, G(13.45) + (y * 12 + m) * 0.42 + 5);
                return <div key={m} style={{ flex: 1, height: 62, background: C.ivory, opacity: 0.18 + 0.82 * on, transform: `scaleY(${0.35 + 0.65 * on})`, transformOrigin: "bottom" }} />;
              })}
            </div>
          ))}
        </div>
      </div>
    </AbsoluteFill>
  );
};
/* 15.1-19.35 what you pay, month by month: passes 15,000 on "kaadu", ends at 20,941 */
const EMI = 349.0238;
const Climb: React.FC<{ t0: number }> = ({ t0 }) => {
  const fr = useCurrentFrame(); const G = (s: number) => f(s - t0);
  const m = interpolate(fr, [G(15.35), G(16.95), G(17.5), G(18.75)], [0, 43, 45, 60], clamp);
  const paid = EMI * m, over = paid > 15000;
  const X = (k: number) => 84 + (912 * k) / 60, Y = (v: number) => 1660 - (v / 20941) * 640;
  const base = prog(fr, G(15.2), G(15.6)), end = prog(fr, G(18.72), G(19.0));
  const cross = 15000 / EMI;
  return (
    <AbsoluteFill>
      <Clip src="man-papers-7125823" from={2} secs={4.3} zoom={[1.16, 1.22]} origin="40% 0%" scrim={`${BOTTOM}, linear-gradient(180deg, rgba(5,7,11,0.62), transparent 30%)`} />
      <div style={{ position: "absolute", top: 215, width: "100%", textAlign: "center", ...num(184, over ? C.red : C.ivory), transform: `scale(${1 + 0.08 * end})` }}>₹{inr(Math.round(paid))}</div>
      <svg width={1080} height={1920} style={{ position: "absolute", inset: 0 }}>
        <polygon points={`84,1660 ${X(Math.min(m, cross))},${Y(Math.min(paid, 15000))} ${X(Math.min(m, cross))},1660`} fill={C.ivory} opacity={0.9} />
        {over && <polygon points={`${X(cross)},1660 ${X(cross)},${Y(15000)} ${X(m)},${Y(paid)} ${X(m)},1660`} fill={C.red} />}
        <line x1={84} x2={84 + 912 * base} y1={Y(15000)} y2={Y(15000)} stroke={C.ivory} strokeWidth={4} strokeDasharray="14 12" />
        <circle cx={X(m)} cy={Y(paid)} r={15} fill={C.ivory} />
      </svg>
      <div style={{ position: "absolute", left: 84, top: Y(15000) - 76, ...num(56), opacity: base }}>₹15,000</div>
      <div style={{ position: "absolute", left: 84, right: 84, top: 1684, display: "flex", justifyContent: "space-between", ...unit(36), opacity: base * 0.85 }}><span>month 1</span><span>month 60</span></div>
    </AbsoluteFill>
  );
};
/* 19.35-22.8 why: interest on the insurance itself */
const Why: React.FC<{ t0: number }> = ({ t0 }) => {
  const fr = useCurrentFrame(); const G = (s: number) => f(s - t0);
  const a = prog(fr, G(20.2), G(20.7)), b = prog(fr, G(21.35), G(21.95));
  const W = 912, w1 = W * (15000 / 20941), w2 = W - w1;
  return (
    <AbsoluteFill>
      <Clip src="man-read2-7125820" from={0} secs={3.5} zoom={[1.1, 1.16]} origin="35% 35%" scrim={BOTTOM} />
      <div style={{ position: "absolute", left: 84, top: 1330, width: W }}>
        <div style={{ position: "relative", height: 150 }}>
          <div style={{ position: "absolute", left: 0, bottom: 0, opacity: a }}><div style={unit(38)}>insurance</div><div style={num(92)}>₹15,000</div></div>
          <div style={{ position: "absolute", right: 0, bottom: 0, opacity: b, textAlign: "right" }}><div style={unit(38, C.red)}>interest</div><div style={num(92, C.red)}>+₹5,941</div></div>
        </div>
        <div style={{ display: "flex", marginTop: 30, height: 78 }}>
          <div style={{ width: w1 * a, background: C.ivory }} /><div style={{ width: w2 * b, background: C.red }} />
        </div>
      </div>
    </AbsoluteFill>
  );
};
/* 22.8-24.45 new year */
const NewYear: React.FC<{ t0: number }> = ({ t0 }) => {
  const fr = useCurrentFrame(); const p = prog(fr, f(23.06 - t0), f(23.6 - t0));
  return (
    <AbsoluteFill>
      <Clip src="fireworks-29999683" from={3.6} secs={1.65} zoom={[1.02, 1.08]} />
      <div style={{ position: "absolute", top: 780, width: "100%", textAlign: "center", ...num(330), mixBlendMode: "screen", textShadow: "0 0 60px rgba(150,170,255,0.7)", opacity: p, letterSpacing: `${0.06 - 0.09 * p}em` }}>2027</div>
    </AbsoluteFill>
  );
};
/* 24.45-26.2 the real RBI head office (Pinakpani, CC BY-SA 4.0) */
const Rbi: React.FC = () => {
  const t = prog(useCurrentFrame(), 0, f(1.75), (x) => x);
  return (
    <AbsoluteFill style={{ overflow: "hidden", background: C.bg }}>
      <Img src={P("brand/rbi.jpg")} style={{ position: "absolute", width: 1560, left: -200, top: -160 + 90 * t, filter: "contrast(1.08) saturate(1.12)" }} />
    </AbsoluteFill>
  );
};
/* 28.4-29.95 proof: RBI's own page, para 85V, marked with a highlighter */
export const Proof: React.FC<{ t0: number }> = ({ t0 }) => {
  const fr = useCurrentFrame(); const p = prog(fr, f(28.5 - t0), f(29.1 - t0), theme.ease.inOut);
  const t = prog(fr, 0, f(1.6), (x) => x);
  return (
    <AbsoluteFill style={{ background: "#2a1a10", overflow: "hidden" }}>
      <AbsoluteFill style={{ backgroundImage: `url(${P("brand/desk.jpg")})`, backgroundSize: "1500px", filter: "brightness(0.55)", transform: "scale(1.2)" }} />
      <div style={{ position: "absolute", inset: 0, transform: `scale(${1 + 0.05 * t}) rotate(-2.5deg)`, transformOrigin: "540px 820px" }}>
        <div style={{ position: "absolute", left: -49, top: 288, width: 1674, height: 2325, boxShadow: "0 0 70px rgba(0,0,0,0.6)" }}>
          <Img src={P("brand/rbidoc.png")} style={{ width: 1674, display: "block" }} />
          <div style={{ position: "absolute", left: 211, top: 503, width: 851 * p, height: 57, background: "#FFE24A", mixBlendMode: "multiply" }} />
        </div>
      </div>
      <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 43%, transparent 34%, rgba(12,14,20,0.6) 100%)" }} />
    </AbsoluteFill>
  );
};
/* 38.65-40.3 the money comes back */
const Refund: React.FC<{ t0: number }> = ({ t0 }) => {
  const fr = useCurrentFrame(); const p = prog(fr, f(39.0 - t0), f(39.65 - t0), theme.ease.soft);
  return (
    <AbsoluteFill>
      <Clip src="rupee-19498134" from={2.9} secs={1.65} zoom={[1.1, 1.04]} scrim={TOP} />
      <div style={{ position: "absolute", top: 250, width: "100%", textAlign: "center", ...num(196, C.green), opacity: Math.min(1, p * 4) }}>+₹{inr(Math.round((15000 * p) / 100) * 100)}</div>
    </AbsoluteFill>
  );
};

/* ---------- timeline ---------- */
type Beat = [number, number, (t0: number, d: number) => React.ReactNode];
const clip = (src: string, from = 0, x: Partial<React.ComponentProps<typeof Clip>> = {}) => (_: number, d: number) => <Clip src={src} from={from} secs={d} {...x} />;
const BEATS: Beat[] = [
  [0.0, 2.4, clip("banker-8061665", 8.6, { zoom: [1.12, 1.2], origin: "70% 45%" })], // customer: "do I have to?"
  [2.4, 4.05, clip("policy-7735908", 1.2, { zoom: [1.04, 1.1] })], // the insurance form
  [4.05, 5.0, clip("man-papers-7125823", 0, { zoom: [1.25, 1.28], origin: "35% 30%" })], // no need
  [5.0, 6.95, clip("scooter-34613981", 5.0, { zoom: [1.02, 1.08] })], // so many people
  [6.95, 9.45, (t) => <PaperIn t0={t} />],
  [9.45, 11.7, (t) => <Fifteen t0={t} />],
  [11.7, 15.1, (t) => <Terms t0={t} />],
  [15.1, 19.35, (t) => <Climb t0={t} />],
  [19.35, 22.8, (t) => <Why t0={t} />],
  [22.8, 24.45, (t) => <NewYear t0={t} />],
  [24.45, 26.2, () => <Rbi />],
  [26.2, 28.4, clip("officer-7581210", 2.6, { zoom: [1.06, 1.12] })], // bank insists
  [28.4, 29.95, (t) => <Proof t0={t} />],
  [29.95, 31.3, clip("home-39204516", 9, { zoom: [1.02, 1.06] })],
  [31.3, 32.4, clip("family-9346273", 4, { zoom: [1.02, 1.05] })],
  [32.4, 34.8, clip("laptop-7125805", 4.2, { zoom: [1.02, 1.08] })], // comparing on his own
  [34.8, 36.3, clip("sign-8061108", 0.5, { zoom: [1.04, 1.1] })],
  [36.3, 38.65, clip("man-read-7581274", 0.3, { zoom: [1.04, 1.14], origin: "48% 35%" })], // finds it later
  [38.65, 40.3, (t) => <Refund t0={t} />],
  [40.3, 41.85, clip("banker-desk-8061673", 1.6, { zoom: [1.1, 1.15], origin: "60% 45%" })],
  [41.85, 43.15, clip("pen-7579664", 0, { zoom: [1.02, 1.06] })],
  [43.15, 46.6, (t) => <PaperFind t0={t} />],
  [46.6, 48.15, clip("man-write-7125842", 4.2, { zoom: [1.04, 1.08] })], // pen down, looks up
  [48.15, 50.7, (t) => <PaperStrike t0={t} />],
  [50.7, 54.0, clip("friends-13929850", 2, { zoom: [1.0, 1.08] })],
  [54.0, 55.4, clip("officerw-7581231", 2, { zoom: [1.05, 1.09] })],
  [55.4, TOTAL_SEC, clip("phone-17781721", 0.2, { zoom: [1.0, 1.06] })],
];

export const Insurance17: React.FC = () => (
  <AbsoluteFill style={{ background: C.bg }}>
    {BEATS.map(([a, b, el], i) => (
      <Sequence key={i} from={f(a)} durationInFrames={f(b) - f(a)}>{el(a, b - a)}</Sequence>
    ))}
    <Grain />
    <Audio src={P("audio/r17.wav")} />
  </AbsoluteFill>
);
