// Business with Yamini reel 16: current bill, one extra unit. 1080x1920, 30 fps, 52.4 s.
// Real scene on every line; number graphics only on the maths lines, over the scene. Tiny captions = exact script.
// All cue times are global seconds from words.json (forced alignment of the locked script).
import React from "react";
import { AbsoluteFill, Audio, Img, OffthreadVideo, Sequence, interpolate, staticFile, useCurrentFrame } from "remotion";
import { loadFont } from "@remotion/google-fonts/NotoSansTelugu";
import { theme, inr } from "../lib/theme";
import { clamp, prog, Grain } from "../lib/fx";
import WORDS from "./words.json";
import DUR from "./durations.json";

const telugu = loadFont("normal", { weights: ["500"], subsets: ["telugu", "latin"] }).fontFamily;
export const FPS = 30;
export const TOTAL_SEC = 52.4;
const f = (s: number) => Math.round(s * FPS);
const C = { ivory: "#F7F3EA", green: "#5BE08F", red: "#FF5A4D", dim: "#D5DAE2" };
const num = (size: number, color = C.ivory): React.CSSProperties => ({
  fontFamily: theme.fonts.display, fontWeight: 800, fontSize: size, color, letterSpacing: "-0.04em", lineHeight: 1,
  fontVariantNumeric: "tabular-nums", textShadow: "0 6px 30px rgba(0,0,0,0.75), 0 2px 6px rgba(0,0,0,0.5)", whiteSpace: "nowrap",
});
const unit = (size: number, color = C.dim): React.CSSProperties => ({ ...num(size, color), fontWeight: 600, letterSpacing: "-0.02em" });
const abs = (left: number, top: number): React.CSSProperties => ({ position: "absolute", left, top });
/** global-time progress, for overlays that live on the whole timeline */
const useG = () => { const fr = useCurrentFrame(); return { t: fr / FPS, p: (a: number, d = 0.35, e = theme.ease.out) => prog(fr, f(a), f(a + d), e) }; };
const during = (t: number, a: number, b: number) => t >= a && t < b;

/* ---------- scenes ---------- */
const Clip: React.FC<{ src: string; secs: number; from?: number; dim?: number; blur?: number; zoom?: [number, number]; pos?: string; bright?: number }> = ({ bright = 1, src, secs, from = 0, dim = 0, blur = 0, zoom = [1.02, 1.07], pos = "center" }) => {
  const fr = useCurrentFrame();
  const d = (DUR as Record<string, number>)[`${src}.mp4`] - 0.15;
  const start = Math.max(0, Math.min(from, d - secs));
  const s = interpolate(fr, [0, f(secs)], zoom, clamp);
  return (
    <AbsoluteFill style={{ overflow: "hidden", background: "#000" }}>
      <OffthreadVideo src={staticFile(`bill/footage/${src}.mp4`)} startFrom={f(start)} playbackRate={Math.min(1, d / secs)} muted
        style={{ width: "100%", height: "100%", objectFit: "cover", objectPosition: pos, transform: `scale(${s})`, filter: `brightness(${bright}) saturate(1.08) contrast(1.05)${blur ? ` blur(${blur}px)` : ""}` }} />
      {dim > 0 && <AbsoluteFill style={{ background: `rgba(6,9,14,${dim})` }} />}
    </AbsoluteFill>
  );
};

/* seven-segment digits, drawn into the real meter's own display */
const SEG: Record<string, string> = { "0": "abcdef", "1": "bc", "2": "abged", "3": "abgcd", "4": "fgbc", "5": "afgcd", "6": "afgedc", "7": "abc", "8": "abcdefg", "9": "abcdfg" };
const PATH: Record<string, string> = {
  a: "M6 0H42L35 8H13Z", d: "M6 92H42L35 84H13Z", g: "M9 46L14 41.5H34L39 46L34 50.5H14Z",
  f: "M4 3L12 11V38L6 44H4Z", b: "M44 3L36 11V38L42 44H44Z", e: "M4 89L12 81V54L6 48H4Z", c: "M44 89L36 81V54L42 48H44Z",
};
const Lcd: React.FC<{ value: string }> = ({ value }) => (
  <div style={{ ...abs(610, 804), width: 458, height: 140, transform: "rotate(0.85deg)", transformOrigin: "0 0", background: "linear-gradient(100deg, rgba(120,215,255,0.5), rgba(190,238,255,0.22) 45%, rgba(130,215,255,0.35))", mixBlendMode: "multiply" }}>
    <svg width={458} height={140} viewBox="0 0 458 140">
      {value.split("").map((ch, i) => (
        <g key={i} transform={`translate(${62 + i * 62} 24) skewX(-3)`}>
          {"abcdefg".split("").map((s) => <path key={s} d={PATH[s]} fill="#0E3A55" opacity={SEG[ch].includes(s) ? 0.92 : 0.035} />)}
        </g>
      ))}
      <text x={384} y={114} fontSize={30} fontFamily="Arial" fontWeight={700} fill="#0E3A55" opacity={0.85}>kWh</text>
    </svg>
  </div>
);
/** The real Indian meter photo with a live reading. cam = [centre x, centre y, scale] in photo pixels. */
const Meter: React.FC<{ value: string; a: number[]; b: number[]; secs: number; w?: number; h?: number; blur?: number; dim?: number }> = ({ value, a, b, secs, w = 1080, h = 1920, blur = 0, dim = 0 }) => {
  const fr = useCurrentFrame();
  const k = interpolate(fr, [0, f(secs)], [0, 1], { ...clamp, easing: theme.ease.soft });
  const [x, y, s] = a.map((v, i) => v + (b[i] - v) * k);
  return (
    <div style={{ position: "relative", width: w, height: h, overflow: "hidden", background: "#111", filter: blur ? `blur(${blur}px)` : undefined }}>
      <div style={{ ...abs(0, 0), width: 1920, height: 2560, transformOrigin: "0 0", transform: `translate(${w / 2 - x * s}px, ${h / 2 - y * s}px) scale(${s})` }}>
        <Img src={staticFile("bill/img/meter.jpg")} style={{ width: 1920, height: 2560, display: "block" }} />
        <Lcd value={value} />
      </div>
      {dim > 0 && <AbsoluteFill style={{ background: `rgba(6,9,14,${dim})` }} />}
    </div>
  );
};
const Hook: React.FC = () => <Meter value={useCurrentFrame() < f(1.42) ? "06424" : "06425"} a={[800, 960, 1.42]} b={[838, 905, 1.82]} secs={2.5} />;
const Board: React.FC = () => {
  const fr = useCurrentFrame();
  const x = interpolate(fr, [0, f(2.1)], [-900, -1720], { ...clamp, easing: theme.ease.inOut });
  return <AbsoluteFill style={{ overflow: "hidden" }}><Img src={staticFile("bill/img/board.jpg")} style={{ ...abs(x, 0), height: 1960, width: "auto", maxWidth: "none" }} /></AbsoluteFill>;
};
/* the phone takes the photo; the meter is live in its viewfinder, then frozen */
const Snap: React.FC = () => {
  const fr = useCurrentFrame(); const G = (s: number) => f(s) - f(36.2);
  const up = prog(fr, 0, 14);
  const press = interpolate(fr, [G(37.1), G(37.18), G(37.3)], [0, 1, 0], clamp);
  const flash = interpolate(fr, [G(37.16), G(37.2), G(37.5)], [0, 0.95, 0], clamp);
  const saved = prog(fr, G(37.45), G(37.85), theme.ease.inOut);
  return (
    <AbsoluteFill>
      <Meter value="06225" a={[850, 1100, 1.0]} b={[850, 1100, 1.03]} secs={2.2} blur={14} dim={0.25} />
      <div style={{ ...abs(200, 250), width: 680, height: 1200, borderRadius: 86, background: "#0B0C0E", border: "5px solid #4a4d52", boxShadow: "0 60px 120px rgba(0,0,0,0.65), inset 0 0 0 3px #1d1f22", transform: `translateY(${(1 - up) * 1500}px) rotate(${(1 - up) * 5}deg)`, overflow: "hidden" }}>
        <div style={{ ...abs(16, 16), width: 638, height: 1158, borderRadius: 68, overflow: "hidden", background: "#000" }}>
          <div style={{ ...abs(0, 110), width: 638, height: 800, overflow: "hidden" }}>
            <Meter value="06225" a={[850, 960, 1.0]} b={[850, 940, 1.05]} secs={0.9} w={638} h={800} />
            <AbsoluteFill style={{ background: "#fff", opacity: flash }} />
          </div>
          <div style={{ ...abs(264, 975), width: 110, height: 110, borderRadius: 60, border: "6px solid #fff" }} />
          <div style={{ ...abs(277, 988), width: 84, height: 84, borderRadius: 50, background: "#fff", transform: `scale(${1 - 0.18 * press})` }} />
          <div style={{ ...abs(56, 985), width: 90, height: 90, borderRadius: 14, overflow: "hidden", opacity: saved, transform: `scale(${1.5 - 0.5 * saved})` }}>
            <Meter value="06225" a={[840, 880, 0.2]} b={[840, 880, 0.2]} secs={1} w={90} h={90} />
          </div>
          <div style={{ ...abs(254, 20), width: 130, height: 34, borderRadius: 20, background: "#0b0b0b" }} />
        </div>
      </div>
    </AbsoluteFill>
  );
};

type Beat = [number, number, React.ReactNode];
const clip = (a: number, b: number, src: string, o: object = {}): Beat => [a, b, <Clip src={src} secs={b - a} {...o} />];
const BEATS: Beat[] = [
  [0, 2.5, <Hook />],
  clip(2.5, 6.1, "bill-man-7125823"),
  clip(6.1, 7.55, "hyd-metro-40574293", { from: 8, zoom: [1.0, 1.05] }),
  clip(7.55, 9.4, "kitchen-9347896", { dim: 0.42, blur: 3 }),
  clip(9.4, 11.8, "bill-man2-7125829", { dim: 0.42, blur: 3, from: 2 }),
  clip(11.8, 15.5, "night-windows-6016323", { zoom: [1.05, 1.12], bright: 2.1 }),
  clip(15.5, 17.4, "street-poles-37081874", { from: 1 }),
  [17.4, 19.5, <Board />],
  clip(19.5, 22.2, "fan-wall-39000394", { dim: 0.45 }),
  clip(22.2, 24.9, "iron-36302139", { dim: 0.5 }),
  clip(24.9, 28.6, "family-sofa-9346273"),
  clip(28.6, 30.65, "hyd-roofs-30704433", { from: 14 }),
  clip(30.65, 34.2, "kitchen-worry-9346247"),
  [34.2, 36.2, <Meter value="06225" a={[930, 1250, 0.79]} b={[870, 1080, 0.98]} secs={2} />],
  [36.2, 38.4, <Snap />],
  clip(38.4, 39.7, "diary-35332817", { from: 2.6 }),
  [39.7, 43.0, <Meter value="06355" a={[840, 1230, 1.25]} b={[840, 1190, 1.35]} secs={3.3} />],
  clip(43.0, 43.95, "bucket-4159571", { from: 1.5 }),
  clip(43.95, 44.68, "ac-fan-room-34010378"),
  clip(44.68, 46.0, "ac-remote-6658327", { from: 4 }),
  clip(46.0, 47.75, "man-phone-desk-7125838", { from: 1 }),
  clip(47.75, 48.9, "couple-phone-8811028", { from: 6 }),
  clip(48.9, TOTAL_SEC, "family-smile-9346271", { from: 1, zoom: [1.0, 1.08] }),
];

/* ---------- maths layers (global time) ---------- */
/** 4.6: what one unit really costs */
const Plus220: React.FC = () => {
  const { t, p } = useG(); if (!during(t, 4.5, 6.1)) return null;
  const n = Math.round(220 * p(4.6, 0.7)); const o = p(4.55, 0.2);
  return <><AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(6,9,14,0.7), transparent 34%)", opacity: o }} />
    <div style={{ ...abs(0, 135), width: 1080, textAlign: "center", ...num(200, C.red), opacity: o }}>+₹{n}</div></>;
};

/** The real bill curve, 101-201 units (1 kW home). Climbs gently, then goes straight up at unit 201. */
const bill = (u: number) => 340 + 4.8 * (u - 100) + 10 + 0.06 * u + 90;
const Curve: React.FC = () => {
  const { t, p } = useG(); if (!during(t, 7.55, 15.5)) return null;
  const draw = p(7.6, 1.6, theme.ease.inOut), zoom = p(11.75, 0.7, theme.ease.inOut), jump = p(12.75, 0.45, theme.ease.inOut), gap = p(14.95, 0.3);
  // camera: from the whole curve to the last step at 200
  const sx = 7.4 + zoom * 9, sy = 0.62 + zoom * 1.25;                 // px per unit, px per rupee
  const ox = 850 - zoom * 330, oy = 1000 + zoom * 30;                  // where (200 units, Rs 932) sits
  const X = (u: number) => ox + (u - 200) * sx, Y = (r: number) => oy - (r - bill(200)) * sy;
  const u = 101 + 99 * draw;
  const line = Array.from({ length: 34 }, (_, i) => 101 + ((u - 101) * i) / 33).map((v, i) => `${i ? "L" : "M"}${X(v)},${Y(bill(v))}`).join("");
  const top = 1150, now = bill(200) + (top - bill(200)) * jump;
  const step = 34;                                                    // one unit to the right
  const dx = X(u) + step * jump, dy = draw < 1 ? Y(bill(u)) : Y(now);
  const base = 1330;
  return (
    <AbsoluteFill style={{ opacity: p(7.55, 0.2) }}>
      <svg width={1080} height={1920} style={{ position: "absolute" }}>
        <defs><linearGradient id="ar" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stopColor={C.green} stopOpacity="0.38" /><stop offset="1" stopColor={C.green} stopOpacity="0" /></linearGradient></defs>
        <path d={`${line}L${X(u)},${base}L${X(101)},${base}Z`} fill="url(#ar)" />
        <path d={line} fill="none" stroke={C.green} strokeWidth={11} strokeLinecap="round" />
        {draw >= 1 && jump > 0 && <path d={`M${X(200)},${Y(bill(200))}L${X(200) + step * Math.min(1, jump * 3)},${Y(bill(200))}L${dx},${dy}`} fill="none" stroke={C.red} strokeWidth={14} strokeLinecap="round" strokeLinejoin="round" />}
        <line x1={dx} x2={dx} y1={dy + 24} y2={base} stroke={C.ivory} strokeWidth={2.5} strokeDasharray="4 12" opacity={0.6} />
        <circle cx={dx} cy={dy} r={19} fill={C.ivory} stroke={jump > 0.1 ? C.red : C.green} strokeWidth={9} />
      </svg>
      <div style={{ ...abs(dx - 200, base + 14), width: 400, textAlign: "center", ...unit(54, C.ivory) }}>{jump > 0.15 ? 201 : Math.round(u)} units</div>
      <div style={{ ...abs(0, 0), width: 1080, height: 1920 }}>
        <div style={{ position: "absolute", right: 1080 - (X(200) + 60 - zoom * 90), top: Y(bill(200)) - 190 + zoom * 40, ...num(150 - 40 * zoom, C.green), opacity: p(9.95, 0.3) }}>₹930</div>
        <div style={{ position: "absolute", left: dx - 250, width: 500, textAlign: "center", top: Y(top) - 230, ...num(190, C.red), opacity: p(14.0, 0.3), transform: `translateY(${(1 - p(14.0, 0.4)) * 50}px)` }}>₹1,150</div>
        <div style={{ ...abs(X(200) + step + 44, (Y(bill(200)) + Y(top)) / 2 - 42), ...num(84, C.ivory), opacity: gap }}>+₹220</div>
      </div>
    </AbsoluteFill>
  );
};

/** 19.6: the same 200 units, repriced. Old rates roll to 5.10 on "rate మారిపోతుంది". */
const Roll: React.FC<{ from: string; to: string; k: number; size: number }> = ({ from, to, k, size }) => (
  <span style={{ display: "inline-block", height: size * 1.12, overflow: "hidden", verticalAlign: "top", padding: "0 6px" }}>
    <span style={{ display: "block", transform: `translateY(${-k * size * 1.12}px)` }}>
      <span style={{ display: "block", height: size * 1.12, color: C.green }}>{from}</span>
      <span style={{ display: "block", height: size * 1.12, color: C.red }}>{to}</span>
    </span>
  </span>
);
const Rates: React.FC = () => {
  const { t, p } = useG(); if (!during(t, 19.7, 24.9)) return null;
  const all = p(22.3, 0.35), r1 = p(23.7, 0.4, theme.ease.inOut), r2 = p(23.85, 0.4, theme.ease.inOut);
  const row = (y: number, o: number, l: string, rate: React.ReactNode, amt: React.ReactNode) => (
    <div style={{ ...abs(80, y), width: 920, opacity: o, transform: `translateX(${(1 - o) * -40}px)` }}>
      <div style={{ ...unit(46) }}>{l}</div>
      <div style={{ ...num(124), marginTop: 14, display: "flex", justifyContent: "space-between" }}><span>{rate}</span><span>{amt}</span></div>
    </div>
  );
  return (
    <AbsoluteFill>
      {row(420, all, "100 units", <Roll from="₹3.40" to="₹5.10" k={r1} size={124} />, <Roll from="₹340" to="₹510" k={r1} size={124} />)}
      {row(700, all, "100 units", <Roll from="₹4.80" to="₹5.10" k={r2} size={124} />, <Roll from="₹480" to="₹510" k={r2} size={124} />)}
      {row(980, p(20.1, 0.35), "+1 unit", <span style={{ color: C.red, padding: "0 6px" }}>₹7.70</span>, null)}
    </AbsoluteFill>
  );
};

/** 25.8: zero bill, until one unit more */
const Zero: React.FC = () => {
  const { t, p } = useG(); if (!during(t, 25.75, 34.2)) return null;
  const over = t >= 31.08, n = Math.round((1150 * p(32.0, 1.3, theme.ease.inOut)) / 10) * 10;
  const units = p(28.75, 0.3);
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{ background: "linear-gradient(180deg, transparent 50%, rgba(6,9,14,0.72) 70%, rgba(6,9,14,0.5))", opacity: p(25.75, 0.25) }} />
      <div style={{ ...abs(0, 1080), width: 1080, textAlign: "center", ...unit(64, over ? C.red : C.ivory), opacity: units }}>{over ? 201 : 200} units</div>
      <div style={{ ...abs(0, 1165), width: 1080, textAlign: "center", ...num(250, n > 0 ? C.red : C.green), opacity: p(25.8, 0.25), transform: `scale(${0.9 + 0.1 * p(25.8, 0.35)})` }}>₹{inr(n)}</div>
    </AbsoluteFill>
  );
};

/** 40.9: today's reading minus the photo = units used so far */
const Minus: React.FC = () => {
  const { t, p } = useG(); if (!during(t, 40.2, 43.0)) return null;
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{ background: "linear-gradient(180deg, transparent 42%, rgba(6,9,14,0.8) 58%, rgba(6,9,14,0.7))", opacity: p(40.2, 0.3) }} />
      <div style={{ ...abs(0, 1030), width: 1080, textAlign: "center", ...num(104) }}>
        <span style={{ opacity: p(40.3, 0.3) }}>6355</span><span style={{ opacity: p(40.75, 0.3), color: C.dim }}> − 6225</span>
      </div>
      <div style={{ ...abs(0, 1165), width: 1080, textAlign: "center", ...num(210, C.red), opacity: p(41.45, 0.25), transform: `translateY(${(1 - p(41.45, 0.35)) * 40}px)` }}>130 <span style={{ ...unit(74, C.ivory) }}>units</span></div>
    </AbsoluteFill>
  );
};

/* ---------- tiny captions: the script, word for word ---------- */
type W = { word: string; start: number; end: number };
const LINES = (() => {
  // phrases end at the script's own punctuation; long ones are cut into even pieces, so no word is left alone
  const all = WORDS as W[]; const groups: W[][] = []; let cur: W[] = [];
  const size = (g: W[]) => g.map((x) => x.word).join(" ").length;
  all.forEach((w) => { cur.push(w); if (/[?.,]$/.test(w.word)) { groups.push(cur); cur = []; } });
  if (cur.length) groups.push(cur);
  const parts = groups.flatMap((g) => {
    const n = Math.ceil(size(g) / 38), target = size(g) / n; const out: W[][] = [[]];
    g.forEach((w) => { const last = out[out.length - 1]; if (last.length && out.length < n && size(last) + w.word.length / 2 > target) out.push([w]); else last.push(w); });
    return out;
  });
  return parts.map((g, i) => ({ text: g.map((x) => x.word).join(" "), a: g[0].start, b: parts[i + 1]?.[0].start ?? TOTAL_SEC }));
})();
const Captions: React.FC = () => {
  const t = useCurrentFrame() / FPS; const l = LINES.find((x) => t >= x.a - 0.03 && t < x.b - 0.03); if (!l) return null;
  return <div style={{ ...abs(0, 1490), width: 1080, textAlign: "center", fontFamily: `${telugu}, ${theme.fonts.display}`, fontWeight: 500, fontSize: 40, lineHeight: 1.4, color: "#fff", textShadow: "0 0 10px rgba(0,0,0,0.9), 0 2px 5px rgba(0,0,0,0.95)" }}>{l.text}</div>;
};

export const Bill16: React.FC = () => (
  <AbsoluteFill style={{ background: "#000" }}>
    {BEATS.map(([a, b, el], i) => <Sequence key={i} from={f(a)} durationInFrames={f(b) - f(a)}>{el}</Sequence>)}
    <Plus220 /><Curve /><Rates /><Zero /><Minus />
    <Grain />
    <AbsoluteFill style={{ background: "linear-gradient(180deg, transparent 73%, rgba(0,0,0,0.38) 79%, transparent 87%)" }} />
    <Captions />
    <Audio src={staticFile("bill/audio/r16.wav")} />
  </AbsoluteFill>
);
