// Business with Yamini reel 14: gold making charges. 1080x1920, 30 fps, 56.48 s.
// Rule (Ali 2026-12-21): the math IS the visual; a new idea every beat; no captions, no SFX, no music.
// All cue times below are global seconds taken from r14_words.json (Yamini's voice).
import React from "react";
import {
  AbsoluteFill, Audio, Img, OffthreadVideo, Sequence, interpolate, random, staticFile, useCurrentFrame,
} from "remotion";
import { theme, inr } from "../lib/theme";
import { clamp, prog, Grain, fitClip } from "../lib/fx";

export const FPS = 30;
export const TOTAL_SEC = 56.48;
const f = (s: number) => Math.round(s * FPS);
const C = { ...theme.colors, bg: "#0A0806", gold: "#F2BE4A", red: "#FF5B4F", ivory: "#F4EFE6", dim: "#9A8F80" };
const FT = (n: string) => `gold/footage/${n}`;
const num = (size: number, color = C.ivory): React.CSSProperties => ({
  fontFamily: theme.fonts.display, fontWeight: 800, fontSize: size, color, letterSpacing: "-0.04em",
  lineHeight: 1, fontVariantNumeric: "tabular-nums", textShadow: "0 10px 40px rgba(0,0,0,0.6)",
});
const serif = (size: number, color = C.dim): React.CSSProperties => ({
  fontFamily: theme.fonts.serif, fontStyle: "italic", fontSize: size, color, letterSpacing: "0.01em",
});
const GOLD_FILL = "linear-gradient(115deg, #7A4E12 0%, #C9922F 18%, #FFE29A 34%, #E2AE45 48%, #A8701F 66%, #F5CF75 82%, #8A5A17 100%)";

/* ---------- shared pieces ---------- */

/** Real footage, full frame, slow drift. `t0` = global start of its Sequence (to keep the clip continuous). */
const Clip: React.FC<{ src: string; from?: number; dim?: number; blur?: number; zoom?: [number, number]; pos?: string; rate?: number; flip?: boolean }> = ({
  src, from = 0, dim = 0, blur = 0, zoom = [1.04, 1.12], pos = "center", rate = 1, flip,
}) => {
  const frame = useCurrentFrame();
  const fit = fitClip(src.split("/").pop() ?? src, from, 5, rate);
  const s = interpolate(frame, [0, 240], zoom, { ...clamp, easing: theme.ease.soft });
  return (
    <AbsoluteFill style={{ overflow: "hidden", background: C.bg }}>
      <OffthreadVideo src={staticFile(src)} startFrom={Math.round(fit.from * FPS)} playbackRate={fit.rate} muted
        style={{ width: "100%", height: "100%", objectFit: "cover", objectPosition: pos,
          transform: `scale(${s}) ${flip ? "scaleX(-1)" : ""}`, filter: `saturate(1.08) contrast(1.06)${blur ? ` blur(${blur}px)` : ""}` }} />
      {dim > 0 && <AbsoluteFill style={{ background: `rgba(10,8,6,${dim})` }} />}
    </AbsoluteFill>
  );
};

/** Warm dark stage with a slow light pool. */
const Stage: React.FC<{ tint?: string }> = ({ tint = C.gold }) => {
  const frame = useCurrentFrame();
  const d = Math.sin(frame / 60) * 40;
  return (
    <AbsoluteFill style={{ background: `radial-gradient(ellipse at 50% 38%, #2A1D0E 0%, ${C.bg} 62%)` }}>
      <div style={{ position: "absolute", width: 1400, height: 1400, borderRadius: "50%", left: -160 + d, top: 120,
        background: `radial-gradient(circle, ${tint}26, transparent 60%)`, filter: "blur(50px)" }} />
    </AbsoluteFill>
  );
};

/** Moving light streak across a gold surface. */
const Sheen: React.FC<{ at: number; period?: number }> = ({ at, period = 75 }) => {
  const frame = useCurrentFrame();
  const t = (((frame - at) % period) + period) % period / period;
  return <AbsoluteFill style={{ background: `linear-gradient(105deg, transparent ${t * 160 - 40}%, rgba(255,250,225,0.55) ${t * 160 - 30}%, transparent ${t * 160 - 20}%)`, mixBlendMode: "screen" }} />;
};

const Example: React.FC<{ at?: number }> = ({ at = 0 }) => {
  const frame = useCurrentFrame();
  return <div style={{ position: "absolute", left: 70, top: 150, ...serif(34), opacity: prog(frame, at, at + 12) * 0.85 }}>example</div>;
};

/** Gold ingot (trapezoid) with sheen. */
const Ingot: React.FC<{ w: number; h: number; at: number; style?: React.CSSProperties }> = ({ w, h, at, style }) => (
  <div style={{ position: "absolute", width: w, height: h, ...style, filter: "drop-shadow(0 30px 40px rgba(0,0,0,0.65))" }}>
    <div style={{ position: "absolute", inset: 0, clipPath: "polygon(12% 0, 88% 0, 100% 100%, 0 100%)", background: GOLD_FILL }}>
      <div style={{ position: "absolute", left: "12%", right: "12%", top: 0, height: "38%", background: "linear-gradient(180deg, rgba(255,245,210,0.65), rgba(255,245,210,0))" }} />
      <Sheen at={at} />
      <div style={{ position: "absolute", width: "100%", top: "52%", textAlign: "center", fontFamily: theme.fonts.display, fontWeight: 800,
        fontSize: h * 0.26, color: "rgba(110,70,15,0.55)", textShadow: "1px 1px 0 rgba(255,236,180,0.6)", letterSpacing: "0.04em" }}>999.9</div>
    </div>
  </div>
);

/** A layer of the price stack, filled with a footage window (making = goldsmith hands, wastage = filing dust). */
const Layer: React.FC<{ w: number; h: number; src?: string; tint: string; fill?: string; style?: React.CSSProperties }> = ({ w, h, src, tint, fill, style }) => (
  <div style={{ position: "relative", width: w, height: h, overflow: "hidden", borderRadius: 6, background: fill ?? C.bg,
    boxShadow: `0 0 0 3px ${tint}, 0 0 40px ${tint}55`, ...style }}>
    {src && <OffthreadVideo src={staticFile(src)} muted style={{ position: "absolute", width: w, height: w * 16 / 9, top: (h - w * 16 / 9) / 2, objectFit: "cover" }} />}
    {src && <AbsoluteFill style={{ background: tint, mixBlendMode: "multiply", opacity: 0.55 }} />}
  </div>
);

/* ---------- beats ---------- */

/* B2 3.30-6.35: one ingot becomes three identical ingots; a level line proves they are the same. */
const SameRate: React.FC<{ t0: number }> = ({ t0 }) => {
  const frame = useCurrentFrame();
  const L = (s: number) => f(s - t0);
  const split = prog(frame, L(4.6), L(5.1), theme.ease.inOut);
  const line = prog(frame, L(5.45), L(6.0), theme.ease.inOut);
  const intro = prog(frame, 0, 14);
  const W = 300, H = 170, y = 860;
  return (
    <AbsoluteFill>
      <Stage />
      <div style={{ opacity: intro, transform: `scale(${0.94 + 0.06 * intro})`, position: "absolute", inset: 0 }}>
        {[-1, 0, 1].map((k) => (
          <Ingot key={k} w={W} h={H} at={L(3.3) + Math.abs(k) * 0}
            style={{ left: 540 - W / 2 + k * 330 * split, top: y, opacity: k === 0 ? 1 : split }} />
        ))}
        <div style={{ position: "absolute", left: 540 - 520 * line, width: 1040 * line, top: y - 2, height: 3,
          background: `linear-gradient(90deg, transparent, ${C.ivory}, transparent)`, boxShadow: `0 0 18px ${C.gold}` }} />
        <div style={{ position: "absolute", left: 540 - 520 * line, width: 1040 * line, top: y + H - 1, height: 3,
          background: `linear-gradient(90deg, transparent, ${C.ivory}, transparent)`, opacity: 0.6 }} />
        <div style={{ position: "absolute", width: "100%", top: y + H + 70, textAlign: "center", ...num(120, C.gold), opacity: line }}>=</div>
      </div>
    </AbsoluteFill>
  );
};

/* B3 6.35-9.95: the price stack. Gold base, then making (goldsmith hands inside), then wastage (filing dust inside). */
const StackBuild: React.FC<{ t0: number }> = ({ t0 }) => {
  const frame = useCurrentFrame();
  const L = (s: number) => f(s - t0);
  const base = prog(frame, 0, 16);
  const mk = prog(frame, L(7.6), L(8.1), theme.ease.out);
  const ws = prog(frame, L(8.75), L(9.2), theme.ease.out);
  const W = 520, x = 540 - W / 2, bottom = 1500;
  return (
    <AbsoluteFill>
      <Stage />
      <div style={{ position: "absolute", left: x, top: bottom - 620 * base, width: W, height: 620 * base, borderRadius: 8, overflow: "hidden", background: GOLD_FILL, boxShadow: "0 40px 80px rgba(0,0,0,0.6)" }}>
        <Sheen at={0} period={90} />
      </div>
      <div style={{ position: "absolute", left: x, top: bottom - 620 - 14 - 300 * mk, opacity: mk, transform: `translateY(${(1 - mk) * -120}px)` }}>
        <Layer w={W} h={300} src={FT("chain-links-39361700.mp4")} tint={C.red} />
      </div>
      <div style={{ position: "absolute", left: x, top: bottom - 620 - 14 - 300 - 14 - 170 * ws, opacity: ws, transform: `translateY(${(1 - ws) * -120}px)` }}>
        <Layer w={W} h={170} src={FT("filing-6262797.mp4")} tint="#F08A2E" />
      </div>
    </AbsoluteFill>
  );
};

/* B5 13.30-15.30: ₹1,00,000 × 3% = ₹3,000, then 3% climbs to 25% and the answer counts to ₹25,000. */
const PercentMath: React.FC<{ t0: number }> = ({ t0 }) => {
  const frame = useCurrentFrame();
  const L = (s: number) => f(s - t0);
  const a = prog(frame, 0, 10);
  const b = prog(frame, L(13.38), L(13.6));
  const climb = prog(frame, L(14.3), L(15.0), theme.ease.inOut);
  const pct = 3 + 22 * climb;
  const res = 100000 * pct / 100;
  const hot = interpolate(climb, [0, 1], [0, 1]);
  return (
    <AbsoluteFill>
      <Clip src={FT("setting-gold-6263489.mp4")} dim={0.72} blur={10} zoom={[1.1, 1.16]} />
      <Example />
      <AbsoluteFill style={{ alignItems: "center", justifyContent: "center", flexDirection: "column", gap: 40 }}>
        <div style={{ ...num(150), opacity: a, transform: `translateY(${(1 - a) * 30}px)` }}>₹{inr(100000)}</div>
        <div style={{ ...num(150, C.gold), opacity: b, transform: `scale(${0.8 + 0.2 * b})` }}>× {Math.round(pct)}%</div>
        <div style={{ width: 640 * b, height: 4, background: C.ivory, opacity: 0.5 }} />
        <div style={{ ...num(190 + 30 * hot, hot > 0.02 ? C.red : C.ivory), opacity: b }}>₹{inr(Math.round(res / 100) * 100)}</div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

/* B6 15.30-20.10: same chain, two shops, two bills. The gap is the hook made visible. */
const TwoShops: React.FC<{ t0: number }> = ({ t0 }) => {
  const frame = useCurrentFrame();
  const L = (s: number) => f(s - t0);
  const half = prog(frame, 0, 14, theme.ease.inOut);
  const top = prog(frame, L(17.2), L(17.5));
  const bot = prog(frame, L(17.85), L(18.15));
  const gap = prog(frame, L(18.7), L(19.1));
  return (
    <AbsoluteFill style={{ background: C.bg }}>
      <div style={{ position: "absolute", left: 0, top: 0, width: 1080, height: 960 * half + 960 * (1 - half) * 2, overflow: "hidden" }}>
        <Clip src={FT("ring-hand-6263178.mp4")} dim={0.25} pos="50% 45%" zoom={[1.0, 1.05]} />
      </div>
      <div style={{ position: "absolute", left: 0, top: 960 + 960 * (1 - half), width: 1080, height: 960, overflow: "hidden" }}>
        <Clip src={FT("ring-hand-6263178.mp4")} dim={0.25} pos="50% 45%" zoom={[1.0, 1.05]} flip />
      </div>
      <div style={{ position: "absolute", left: 0, top: 958, width: 1080, height: 4, background: C.bg }} />
      <Example />
      <div style={{ position: "absolute", right: 70, top: 760, ...num(130), opacity: top, transform: `translateY(${(1 - top) * 40}px)` }}>₹{inr(103000)}</div>
      <div style={{ position: "absolute", right: 70, top: 1720, ...num(130), opacity: bot, transform: `translateY(${(1 - bot) * 40}px)` }}>₹{inr(125000)}</div>
      <div style={{ position: "absolute", left: 70, top: 905, ...num(120, C.red), opacity: gap, transform: `scale(${0.7 + 0.3 * gap})`, transformOrigin: "left center" }}>
        +₹{inr(Math.round(22000 * gap / 100) * 100)}
      </div>
    </AbsoluteFill>
  );
};

/* Gold dust falling from the file (B7 overlay). */
const Dust: React.FC<{ n?: number; x: number; y: number }> = ({ n = 70, x, y }) => {
  const frame = useCurrentFrame();
  return (
    <AbsoluteFill style={{ pointerEvents: "none" }}>
      {Array.from({ length: n }).map((_, i) => {
        const born = random(`b${i}`) * 140;
        const t = (frame - born) / 60;
        if (t < 0 || t > 1.4) return null;
        const px = x + (random(`x${i}`) - 0.5) * 120 + t * (random(`v${i}`) - 0.5) * 160;
        const py = y + t * t * 900;
        const r = 2 + random(`r${i}`) * 4;
        return <div key={i} style={{ position: "absolute", left: px, top: py, width: r, height: r, borderRadius: r, background: "#FFD978",
          boxShadow: "0 0 8px #FFC94A", opacity: 1 - t / 1.4 }} />;
      })}
    </AbsoluteFill>
  );
};

/* B8 25.15-31.45: the full stack; when you sell, making and wastage fall away. */
const SellBack: React.FC<{ t0: number }> = ({ t0 }) => {
  const frame = useCurrentFrame();
  const L = (s: number) => f(s - t0);
  const intro = prog(frame, 0, 16);
  const slide = prog(frame, L(28.0), L(28.6), theme.ease.inOut);
  const drop = prog(frame, L(29.1), L(29.9), theme.ease.in);
  const dropW = prog(frame, L(29.35), L(30.15), theme.ease.in);
  const loss = prog(frame, L(30.35), L(30.6));
  const back = prog(frame, L(30.95), L(31.3));
  const W = 380, x = 90 + 40 * slide, bottom = 1520;
  const tilt = (p: number, dir: number) => `translate(${dir * 240 * p}px, ${900 * p * p}px) rotate(${dir * 38 * p}deg)`;
  return (
    <AbsoluteFill>
      <Stage />
      <Example />
      <div style={{ opacity: intro }}>
        <div style={{ position: "absolute", left: x, top: bottom - 560, width: W, height: 560, borderRadius: 8, overflow: "hidden", background: GOLD_FILL, boxShadow: "0 40px 80px rgba(0,0,0,0.6)" }}>
          <Sheen at={0} period={90} />
        </div>
        <div style={{ position: "absolute", left: x, top: bottom - 560 - 14 - 260, transform: tilt(drop, 1), opacity: 1 - drop * 0.6 }}>
          <Layer w={W} h={260} src={FT("chain-links-39361700.mp4")} tint={C.red} />
        </div>
        <div style={{ position: "absolute", left: x, top: bottom - 560 - 14 - 260 - 14 - 140, transform: tilt(dropW, -1), opacity: 1 - dropW * 0.6 }}>
          <Layer w={W} h={140} src={FT("filing-6262797.mp4")} tint="#F08A2E" />
        </div>
        <div style={{ position: "absolute", left: x + W + 40, top: bottom - 330, ...num(84, C.gold) }}>₹{inr(100000)}</div>
        <div style={{ position: "absolute", left: x + W + 40, top: bottom - 560 - 170, ...num(84, C.red), opacity: 1 - drop }}>₹{inr(25000)}</div>
        <div style={{ position: "absolute", width: "100%", top: 330, textAlign: "center", ...num(210, C.red), opacity: loss, transform: `translateY(${(1 - loss) * -70}px) scale(${1.25 - 0.25 * loss})` }}>−₹{inr(25000)}</div>
        <div style={{ position: "absolute", left: x - 20, top: bottom - 600, width: W + 40, height: 640, borderRadius: 14, border: `3px solid ${C.gold}`, opacity: back * 0.9, boxShadow: `0 0 50px ${C.gold}66` }} />
      </div>
    </AbsoluteFill>
  );
};

/* B9a 31.45-34.60: a 0% offer over a real jewellery counter. */
const ZeroOffer: React.FC<{ t0: number }> = () => {
  const frame = useCurrentFrame();
  const p = prog(frame, 4, 20, theme.ease.out);
  return (
    <AbsoluteFill>
      <Clip src={FT("women-counter-40574112.mp4")} dim={0.45} zoom={[1.06, 1.14]} />
      <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 45%, rgba(10,8,6,0.55), transparent 70%)" }} />
      <AbsoluteFill style={{ alignItems: "center", justifyContent: "center", flexDirection: "column" }}>
        <div style={{ ...num(380, C.gold), opacity: p, transform: `translateY(${(1 - p) * -260}px)`, textShadow: `0 0 60px ${C.gold}88, 0 20px 50px rgba(0,0,0,0.7)` }}>0%</div>
        <div style={{ ...serif(48, C.ivory), opacity: prog(frame, 14, 26), marginTop: 10, letterSpacing: "0.2em", fontStyle: "normal", fontFamily: theme.fonts.display, fontWeight: 600, fontSize: 36 }}>MAKING</div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

/* B9b 34.60-37.00: where the making charge hides: it slides inside the gold price. */
const Hidden: React.FC<{ t0: number }> = ({ t0 }) => {
  const frame = useCurrentFrame();
  const L = (s: number) => f(s - t0);
  const intro = prog(frame, 0, 12);
  const sink = prog(frame, L(34.95), L(35.65), theme.ease.inOut);
  const xray = prog(frame, L(35.8), L(36.2));
  const W = 360, bottom = 1480, H = 640, M = 160;
  return (
    <AbsoluteFill>
      <Stage tint={C.red} />
      <div style={{ opacity: intro }}>
        {/* the gold price column grows to swallow the red layer */}
        <div style={{ position: "absolute", left: 540 - W / 2, top: bottom - H - M * sink, width: W, height: H + M * sink, borderRadius: 8, overflow: "hidden", background: GOLD_FILL, boxShadow: "0 40px 80px rgba(0,0,0,0.6)" }}>
          <Sheen at={0} period={90} />
          <div style={{ position: "absolute", left: 0, right: 0, top: 0, height: M * sink, background: C.red, opacity: xray * 0.85, boxShadow: `inset 0 0 30px ${C.red}` }} />
        </div>
        <div style={{ position: "absolute", left: 540 - W / 2, top: bottom - H - 14 - M + M * sink * 1.1, opacity: 1 - sink }}>
          <Layer w={W} h={M} src={FT("chain-links-39361700.mp4")} tint={C.red} />
        </div>
        <div style={{ position: "absolute", width: "100%", top: 300, textAlign: "center", ...num(120, C.ivory), opacity: xray }}>
          0% <span style={{ color: C.dim, fontWeight: 600 }}>≠</span> <span style={{ color: C.red }}>₹0</span>
        </div>
      </div>
    </AbsoluteFill>
  );
};

/* B10b 39.55-44.70: a printed jeweller's bill; the three lines light up on her words. */
const Bill: React.FC<{ t0: number }> = ({ t0 }) => {
  const frame = useCurrentFrame();
  const L = (s: number) => f(s - t0);
  const intro = prog(frame, 0, 18, theme.ease.out);
  const push = interpolate(frame, [0, f(5.2)], [1.0, 1.08], clamp);
  const marks = [L(39.9), L(40.4), L(41.55)];
  const rows: [string, string, number | null][] = [
    ["Item", "Gold chain · 22K", null],
    ["Gross weight", "8.000 g", 0],
    ["Making charges", "12 %", 1],
    ["Wastage (VA)", "4 %", 2],
    ["GST", "3 %", null],
  ];
  return (
    <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 40%, #241A10, #070605 70%)" }}>
      <AbsoluteFill style={{ perspective: 1600, alignItems: "center", justifyContent: "center" }}>
        <div style={{ width: 820, padding: "70px 64px 80px", background: "linear-gradient(170deg, #FBF7EE, #EDE5D3)", borderRadius: 6,
          transform: `translateY(${(1 - intro) * 300}px) rotateX(${14 - 4 * intro}deg) rotateZ(-3deg) scale(${push})`,
          boxShadow: "0 60px 120px rgba(0,0,0,0.75)", fontFamily: theme.fonts.display, color: "#2B241B" }}>
          <div style={{ textAlign: "center", fontWeight: 800, fontSize: 44, letterSpacing: "0.18em" }}>TAX INVOICE</div>
          <div style={{ textAlign: "center", ...serif(32, "#7B6E5C"), marginTop: 8 }}>example bill</div>
          <div style={{ height: 2, background: "#2B241B33", margin: "36px 0 18px" }} />
          {rows.map(([k, v, m]) => {
            const on = m === null ? 0 : prog(frame, marks[m], marks[m] + 8, theme.ease.out);
            return (
              <div key={k} style={{ position: "relative", display: "flex", justifyContent: "space-between", fontSize: 44, padding: "22px 10px", fontWeight: m === null ? 500 : 700 }}>
                <div style={{ position: "absolute", left: -10, top: 8, bottom: 8, width: `${(100 + 3) * on}%`, background: "rgba(242,190,74,0.75)", borderRadius: 4, zIndex: 0 }} />
                <span style={{ position: "relative" }}>{k}</span><span style={{ position: "relative", fontVariantNumeric: "tabular-nums" }}>{v}</span>
              </div>
            );
          })}
          <div style={{ height: 2, background: "#2B241B33", margin: "18px 0 0" }} />
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

/* B11 44.70-48.85: extreme macro of a hallmark stamped on gold. HUID lights character by character, then the real BIS logo. */
const Hallmark: React.FC<{ t0: number }> = ({ t0 }) => {
  const frame = useCurrentFrame();
  const L = (s: number) => f(s - t0);
  const pan = interpolate(frame, [0, f(4.2)], [0, 1], { ...clamp, easing: theme.ease.soft });
  const logo = prog(frame, L(46.3), L(46.7));
  const pure = prog(frame, L(47.7), L(48.0));
  const code = "A7K2P9";
  const eng = (lit: number): React.CSSProperties => ({
    color: lit > 0 ? `rgba(255,${226 + 20 * lit},${150 + 80 * lit},1)` : "rgba(105,66,14,0.9)",
    textShadow: lit > 0 ? `0 0 ${30 * lit}px rgba(255,220,140,${lit})` : "1px 2px 0 rgba(255,236,180,0.55), -1px -1px 1px rgba(60,35,5,0.6)",
  });
  return (
    <AbsoluteFill style={{ background: C.bg, overflow: "hidden" }}>
      <AbsoluteFill style={{ transform: `scale(${1.25 - 0.12 * pan}) translateX(${40 - 80 * pan}px)` }}>
        <AbsoluteFill style={{ background: GOLD_FILL }} />
        <AbsoluteFill style={{ background: "repeating-linear-gradient(92deg, rgba(255,255,255,0.05) 0 2px, rgba(0,0,0,0.05) 2px 5px)" }} />
        <AbsoluteFill style={{ background: "radial-gradient(ellipse at 40% 30%, rgba(255,248,220,0.5), transparent 55%)" }} />
        <Sheen at={0} period={120} />
        <AbsoluteFill style={{ alignItems: "center", justifyContent: "center", flexDirection: "column", gap: 60 }}>
          <Img src={staticFile("gold/brand/logo-bis.png")} style={{ width: 300, filter: "grayscale(1) brightness(0.35) sepia(1) saturate(2.2) drop-shadow(1px 2px 0 rgba(255,236,180,0.55))", opacity: 0.85 }} />
          <div style={{ fontFamily: theme.fonts.display, fontWeight: 800, fontSize: 130, letterSpacing: "0.06em", ...eng(pure) }}>22K916</div>
          <div style={{ display: "flex", gap: 10, fontFamily: theme.fonts.display, fontWeight: 800, fontSize: 150, letterSpacing: "0.04em" }}>
            {code.split("").map((ch, i) => <span key={i} style={eng(prog(frame, L(45.95) + i * 4, L(45.95) + i * 4 + 6))}>{ch}</span>)}
          </div>
        </AbsoluteFill>
      </AbsoluteFill>
      <AbsoluteFill style={{ background: "radial-gradient(ellipse at center, transparent 50%, rgba(0,0,0,0.55) 100%)" }} />
      <div style={{ position: "absolute", left: 0, right: 0, top: 210, display: "flex", justifyContent: "center", opacity: logo,
        transform: `translateY(${(1 - logo) * 30}px) scale(${0.9 + 0.1 * logo})` }}>
        <div style={{ background: "#FFFFFF", padding: "26px 34px", borderRadius: 18, boxShadow: "0 30px 70px rgba(0,0,0,0.5)" }}>
          <Img src={staticFile("gold/brand/logo-bis.png")} style={{ width: 230, display: "block" }} />
        </div>
      </div>
    </AbsoluteFill>
  );
};

/* ---------- timeline ---------- */
type Beat = { a: number; b: number; el: (t0: number) => React.ReactNode };
const BEATS: Beat[] = [
  { a: 0.0, b: 3.3, el: () => <Clip src={FT("showroom-hand-8855209.mp4")} zoom={[1.0, 1.1]} /> },
  { a: 3.3, b: 6.35, el: (t) => <SameRate t0={t} /> },
  { a: 6.35, b: 9.95, el: (t) => <StackBuild t0={t} /> },
  { a: 9.95, b: 13.3, el: () => <Clip src={FT("chain-links-39361700.mp4")} from={2} zoom={[1.05, 1.16]} /> },
  { a: 13.3, b: 15.3, el: (t) => <PercentMath t0={t} /> },
  { a: 15.3, b: 20.1, el: (t) => <TwoShops t0={t} /> },
  { a: 20.1, b: 22.75, el: () => <><Clip src={FT("filing-6262797.mp4")} zoom={[1.08, 1.18]} /><Dust x={560} y={760} /></> },
  { a: 22.75, b: 25.15, el: () => <Clip src={FT("torch-melt-6263477.mp4")} zoom={[1.0, 1.08]} /> },
  { a: 25.15, b: 31.45, el: (t) => <SellBack t0={t} /> },
  { a: 31.45, b: 34.6, el: (t) => <ZeroOffer t0={t} /> },
  { a: 34.6, b: 37.0, el: (t) => <Hidden t0={t} /> },
  { a: 37.0, b: 39.55, el: () => <Clip src={FT("family-counter-40574113.mp4")} zoom={[1.02, 1.1]} /> },
  { a: 39.55, b: 44.7, el: (t) => <Bill t0={t} /> },
  { a: 44.7, b: 48.85, el: (t) => <Hallmark t0={t} /> },
  { a: 48.85, b: 53.0, el: () => <Clip src={FT("bride-37690650.mp4")} zoom={[1.0, 1.08]} /> },
  { a: 53.0, b: TOTAL_SEC, el: () => <Clip src={FT("showroom-hand-8855209.mp4")} zoom={[1.1, 1.0]} /> },
];

export const Gold14: React.FC = () => (
  <AbsoluteFill style={{ background: C.bg }}>
    {BEATS.map((bt, i) => (
      <Sequence key={i} from={f(bt.a)} durationInFrames={f(bt.b) - f(bt.a)}>
        {bt.el(bt.a)}
      </Sequence>
    ))}
    <AbsoluteFill style={{ pointerEvents: "none", background: "linear-gradient(180deg, rgba(0,0,0,0.22), transparent 18%, transparent 80%, rgba(0,0,0,0.3))" }} />
    <Grain />
    <Audio src={staticFile("gold/audio/r14.wav")} />
  </AbsoluteFill>
);
