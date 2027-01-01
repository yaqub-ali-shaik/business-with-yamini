// IPL video graphics, part A: hook -> where the money starts -> gaming ban.
// Every component gets `c`: cue frames local to its own Sequence.
import React from "react";
import { AbsoluteFill, Img, OffthreadVideo, interpolate, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { theme, inr, TEAM_COLOURS } from "../lib/theme";
import { Footage, Plate, Stage, Label, numStyle, prog, clamp, ExitWrap, fitClip } from "../lib/fx";
import { Count, Rise, Until, Hair } from "../lib/kit";
import { Logo, Photo, B, DARK_LOGOS } from "../lib/brand";

export const TEAM_LOGOS = ["srh", "csk", "rcb", "mi", "kkr", "dc", "pbks", "rr", "gt", "lsg"].map((t) => `logo-${t}.png`);

const C = theme.colors;
const F = (n: string) => `ipl/footage/${n}`;

/* 1. Hook: one ball, then one over. Footage of a ball, number to the right. */
export const BallOver: React.FC<{ c: number[] }> = ({ c }) => {
  const frame = useCurrentFrame();
  const [tBall, tOver] = c;
  const shift = prog(frame, tOver, tOver + 20, theme.ease.inOut);
  return (
    <AbsoluteFill>
      <Footage src={F("ball-dark-39959840.mp4")} move="in" dim={0.15} />
      <AbsoluteFill style={{ background: "linear-gradient(90deg, transparent 30%, rgba(6,8,12,0.88) 70%)" }} />
      <ExitWrap>
        {tBall >= 0 && <div style={{ position: "absolute", right: 150, top: 330, width: 820, textAlign: "right" }}>
          <Until at={tOver}>
            <Rise at={tBall}><Label>one ball</Label></Rise>
            <Rise at={tBall + 4}><Count to={49} from={0} at={tBall + 4} dur={30} suf="lakh" size={170} color={C.hero} glow /></Rise>
          </Until>
        </div>}
        <div style={{ position: "absolute", right: 150, top: 300, width: 900, textAlign: "right", opacity: shift }}>
          <Label>one over · six balls</Label>
          <div style={{ display: "flex", gap: 22, justifyContent: "flex-end", margin: "26px 0 30px" }}>
            {Array.from({ length: 6 }).map((_, i) => {
              const p = prog(frame, tOver + 8 + i * 7, tOver + 20 + i * 7);
              return <div key={i} style={{ width: 54, height: 54, borderRadius: 27, border: `3px solid ${C.hero}`, background: `rgba(242,190,74,${0.85 * p})`, transform: `scale(${0.6 + 0.4 * p})`, boxShadow: p > 0.5 ? `0 0 24px ${C.glow}` : "none" }} />;
            })}
          </div>
          <Count to={2.95} from={0.49} at={tOver + 10} dur={46} dec={2} suf="Cr" size={150} color={C.text} />
        </div>
      </ExitWrap>
    </AbsoluteFill>
  );
};

/* 2. Green: ₹25.2 Cr bid, ₹18 Cr to him, ₹7.2 Cr where? */
export const GreenSplit: React.FC<{ c: number[] }> = ({ c }) => {
  const frame = useCurrentFrame();
  const [t25, tSplit, tQ] = c;
  const H = 600, base = 900, x = 470, w = 200, SL = 300;
  const grow = prog(frame, t25, t25 + 34, theme.ease.out);
  const split = prog(frame, tSplit, tSplit + 18, theme.ease.inOut);
  const slide = prog(frame, tQ, tQ + 26, theme.ease.inOut);
  const h18 = (18 / 25.2) * H, h7 = H - h18;
  return (
    <AbsoluteFill>
      <Stage tint={C.kkr} />
      <div style={{ position: "absolute", right: 0, top: 0, width: 900, height: 1080, overflow: "hidden" }}>
        <Photo src="photo-green.jpg" move="in" pos="50% 22%" />
        <AbsoluteFill style={{ background: "linear-gradient(90deg, #06080C 0%, rgba(6,8,12,0.55) 30%, transparent 60%)" }} />
      </div>
      <div style={{ position: "absolute", right: 70, bottom: 60 }}><Logo src="logo-kkr.png" at={6} size={150} /></div>
      <ExitWrap>
        <div style={{ position: "absolute", left: x, top: base - h18 * grow, width: w, height: h18 * grow, background: C.hero, borderRadius: "4px 4px 0 0", boxShadow: `0 0 60px ${C.glow}` }} />
        <div style={{
          position: "absolute", left: x + slide * SL, top: base - (h18 + h7) * grow - split * 26 + slide * 26, width: w, height: h7 * grow,
          background: split > 0 ? `rgba(244,239,230,${0.15 + 0.75 * (1 - split)})` : C.hero, border: split > 0 ? `3px dashed ${C.text}` : "none", borderRadius: 6,
        }} />
        <div style={{ position: "absolute", left: x - 40, top: base + 24, width: 300, textAlign: "center" }}><Label>bid</Label></div>
        <div style={{ position: "absolute", left: 90, top: base - H - 150 }}>
          <Until at={tSplit}><Rise at={t25 + 6}><Count to={25.2} at={t25 + 6} dur={34} dec={1} suf="Cr" size={120} /></Rise></Until>
        </div>
        <div style={{ position: "absolute", left: 90, top: base - h18 / 2 - 60, opacity: split }}>
          <div style={numStyle(110, C.hero)}>₹18<span style={{ fontSize: 56, fontWeight: 600 }}> Cr</span></div>
          <Label style={{ marginTop: 10 }}>to the player</Label>
        </div>
        <div style={{ position: "absolute", left: x + SL - 10, top: base - H - 250, opacity: slide }}>
          <div style={{ display: "flex", alignItems: "baseline", gap: 20 }}><div style={numStyle(110, C.text)}>₹7.2<span style={{ fontSize: 56, fontWeight: 600 }}> Cr</span></div>
          <div style={{ ...numStyle(150, C.hero), opacity: prog(frame, tQ + 22, tQ + 36) }}>?</div></div>
        </div>
      </ExitWrap>
    </AbsoluteFill>
  );
};

/* 3. 2012 ₹85 Cr a year vs 2026 ₹16,660 Cr: the second bar leaves the frame. */
export const ValueJump: React.FC<{ c: number[] }> = ({ c }) => {
  const frame = useCurrentFrame();
  const [t85, tBig] = c;
  const base = 880;
  const scale = 1800 / 16660; // px per crore (bar goes beyond the top)
  const g1 = prog(frame, t85, t85 + 26);
  const g2 = prog(frame, tBig, tBig + 70, theme.ease.inOut);
  const cam = 0;
  return (
    <AbsoluteFill>
      <Stage tint={C.srh} />
      <ExitWrap>
        <AbsoluteFill style={{ transform: `translateY(${cam}px)` }}>
          <div style={{ position: "absolute", left: 160, right: 160, top: base, height: 2, background: C.line }} />
          <div style={{ position: "absolute", left: 520, top: base - Math.max(4, 85 * scale) * g1, width: 150, height: Math.max(4, 85 * scale) * g1, background: C.srh }} />
          <div style={{ position: "absolute", left: 470, top: base + 26, width: 250, textAlign: "center" }}><div style={numStyle(56, C.textDim)}>2012</div></div>
          <div style={{ position: "absolute", left: 360, top: base - 190 }}>
            <Rise at={t85 + 4}><div style={{ display: "flex", alignItems: "center", gap: 24 }}><Logo src="logo-srh.png" at={t85} size={120} /><div style={numStyle(96)}>₹85<span style={{ fontSize: 48 }}> Cr</span></div></div><Label>a year, Sun TV for SRH</Label></Rise>
          </div>
          <div style={{ position: "absolute", left: 1180, top: base - 16660 * scale * g2, width: 150, height: 16660 * scale * g2, background: `linear-gradient(180deg, ${C.hero}, #B8862C)`, boxShadow: `0 0 70px ${C.glow}` }} />
          <div style={{ position: "absolute", left: 1130, top: base + 26, width: 250, textAlign: "center", opacity: g2 > 0 ? 1 : 0 }}><div style={numStyle(56, C.textDim)}>2026</div></div>
        </AbsoluteFill>
        <div style={{ position: "absolute", left: 1380, top: 220, opacity: prog(frame, tBig + 10, tBig + 30) }}>
          <Logo src="logo-rcb.png" at={tBig + 10} size={150} style={{ marginBottom: 16 }} />
          <div><Count to={16660} at={tBig + 20} dur={50} suf="Cr" size={110} color={C.hero} glow /></div>
          <Label style={{ marginTop: 10 }}>RCB, sold</Label>
        </div>
      </ExitWrap>
    </AbsoluteFill>
  );
};

/* 4. Who owns IPL: BCCI on top, ten franchises below. */
export const OwnerTree: React.FC<{ c: number[] }> = ({ c }) => {
  const frame = useCurrentFrame();
  const [tTop, tTeams] = c;
  const top = { x: 960, y: 330 };
  return (
    <AbsoluteFill>
      <Plate src={F("stadium-night-aerial-a-11755921.mp4")} dim={0.74} blur={10} />
      <ExitWrap>
        <svg width={1920} height={1080} style={{ position: "absolute" }}>
          {TEAM_COLOURS.map((col, i) => {
            const x = 330 + i * 140, y = 760;
            const p = prog(frame, tTeams + i * 4, tTeams + 22 + i * 4, theme.ease.inOut);
            return (
              <g key={i}>
                <path d={`M${top.x} ${top.y + 95} C ${top.x} ${(top.y + y) / 2}, ${x} ${(top.y + y) / 2}, ${x} ${y - 46}`} stroke={C.line} strokeWidth={2} fill="none" strokeDasharray={800} strokeDashoffset={800 * (1 - p)} />
                <circle cx={x} cy={y} r={58 * prog(frame, tTeams + 14 + i * 4, tTeams + 30 + i * 4)} fill="rgba(6,8,12,0.7)" stroke={col} strokeWidth={3} />
              </g>
            );
          })}
        </svg>
        {TEAM_LOGOS.map((l, i) => (
          <div key={l} style={{ position: "absolute", left: 330 + i * 140 - 46, top: 760 - 46 }}><Logo src={l} at={tTeams + 16 + i * 4} size={92} /></div>
        ))}
        <div style={{ position: "absolute", left: top.x - 110, top: top.y - 120 }}><Logo src="logo-bcci.png" at={tTop} size={220} glow={C.glow} /></div>
        <div style={{ position: "absolute", left: 0, right: 0, top: 850, textAlign: "center", opacity: prog(frame, tTeams + 50, tTeams + 66) }}>
          <Label>10 franchises · on licence</Label>
        </div>
      </ExitWrap>
    </AbsoluteFill>
  );
};

/* 5. Five seasons sold in one deal. */
export const SeasonStrip: React.FC<{ c: number[] }> = ({ c }) => {
  const frame = useCurrentFrame();
  const [t] = c;
  return (
    <AbsoluteFill>
      <Plate src={F("phone-stream-32606402.mp4")} dim={0.8} />
      <ExitWrap>
        <div style={{ position: "absolute", left: 210, top: 450, display: "flex", gap: 28 }}>
          {[2023, 2024, 2025, 2026, 2027].map((y, i) => {
            const p = prog(frame, t + i * 6, t + 24 + i * 6);
            return (
              <div key={y} style={{ width: 272, height: 180, borderRadius: 14, border: `2px solid ${i === 0 ? C.hero : C.line}`, background: "rgba(14,19,27,0.75)", display: "flex", alignItems: "center", justifyContent: "center", opacity: p, transform: `translateY(${(1 - p) * 40}px)` }}>
                <div style={numStyle(80, C.text)}>{y}</div>
              </div>
            );
          })}
        </div>
        <div style={{ position: "absolute", left: 210, top: 680, opacity: prog(frame, t + 40, t + 56) }}><Label>TV + digital rights · 5 seasons</Label></div>
        <div style={{ position: "absolute", left: 210, top: 210 }}><Logo src="logo-ipl.png" at={t + 2} size={190} /></div>
      </ExitWrap>
    </AbsoluteFill>
  );
};

/* 6. ₹48,390 Cr — the hero number. */
export const BigRights: React.FC<{ c: number[] }> = ({ c }) => {
  const [t, t5] = c;
  const frame = useCurrentFrame();
  return (
    <AbsoluteFill>
      <Plate src={F("tv-wall-7687807.mp4")} dim={0.82} blur={18} />
      <ExitWrap>
        <AbsoluteFill style={{ alignItems: "center", justifyContent: "center", flexDirection: "column" }}>
          <Rise at={t}><Count to={48390} at={t} dur={60} suf="Cr" size={230} color={C.hero} glow /></Rise>
          <div style={{ marginTop: 34, opacity: prog(frame, t5, t5 + 14) }}><Label style={{ fontSize: 52 }}>for 5 years · 2023–2027</Label></div>
        </AbsoluteFill>
      </ExitWrap>
    </AbsoluteFill>
  );
};

/* 7. Drill-down: 5 seasons -> 1 match -> 1 over -> 1 ball. Each row zooms into a sliver of the row above. */
export const Cascade: React.FC<{ c: number[] }> = ({ c }) => {
  const frame = useCurrentFrame();
  const rows = [
    { lab: "5 seasons", val: "₹48,390 Cr", frac: 1 / 410 },
    { lab: "1 match", val: "₹118 Cr", frac: 1 / 40 },
    { lab: "1 over", val: "₹2.95 Cr", frac: 1 / 6 },
    { lab: "1 ball", val: "₹49 lakh", frac: 0 },
  ];
  const L = 520, W = 1180, y0 = 200, gap = 215, h = 56;
  return (
    <AbsoluteFill>
      <Stage />
      <ExitWrap>
        <svg width={1920} height={1080} style={{ position: "absolute" }}>
          {rows.map((r, i) => {
            const p = prog(frame, c[i], c[i] + 22, theme.ease.inOut);
            const y = y0 + i * gap;
            const sliver = Math.max(6, W * r.frac);
            const next = i < rows.length - 1 ? prog(frame, c[i + 1] - 6, c[i + 1] + 16, theme.ease.inOut) : 0;
            const last = i === rows.length - 1;
            return (
              <g key={i}>
                <rect x={L} y={y} width={W * p} height={h} rx={6} fill={last ? C.hero : "rgba(244,239,230,0.14)"} style={last ? { filter: `drop-shadow(0 0 24px ${C.glow})` } : undefined} />
                {!last && <rect x={L + W - sliver} y={y} width={sliver} height={h} rx={3} fill={C.hero} opacity={next} />}
                {!last && next > 0 && (
                  <path d={`M${L + W - sliver} ${y + h} L${L + W} ${y + h} L${L + W} ${y + gap} L${L} ${y + gap} Z`} fill={C.hero} opacity={0.10 * next} />
                )}
              </g>
            );
          })}
        </svg>
        {rows.map((r, i) => (
          <div key={i} style={{ position: "absolute", top: y0 + i * gap - 8, left: 0, width: L - 40, textAlign: "right", opacity: prog(frame, c[i] + 6, c[i] + 20) }}>
            <div style={numStyle(i === 3 ? 76 : 62, i === 3 ? C.hero : C.text)}>{r.val}</div>
            <Label style={{ fontSize: 34, marginTop: 4 }}>{r.lab}</Label>
          </div>
        ))}
      </ExitWrap>
    </AbsoluteFill>
  );
};

/* 8. The 10-second ad clock: ₹18 L, then the final at ₹50 L. */
export const AdRing: React.FC<{ c: number[] }> = ({ c }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const [t18, t50] = c;
  const run = interpolate(frame, [t18, t18 + 10 * fps], [0, 1], clamp);
  const sec = Math.max(0, 10 - Math.floor(run * 10));
  const fin = prog(frame, t50, t50 + 26);
  const R = 190, circ = 2 * Math.PI * R;
  return (
    <AbsoluteFill>
      <Plate src={F("remote-at-tv-7184588.mp4")} dim={0.72} blur={8} move="in" />
      <ExitWrap>
        <svg width={1920} height={1080} style={{ position: "absolute" }}>
          <circle cx={620} cy={540} r={R} stroke={C.line} strokeWidth={14} fill="none" />
          <circle cx={620} cy={540} r={R} stroke={fin > 0 ? C.hero : C.text} strokeWidth={14} fill="none" strokeLinecap="round"
            strokeDasharray={circ} strokeDashoffset={circ * run} transform="rotate(-90 620 540)" opacity={prog(frame, t18, t18 + 10)} />
        </svg>
        <div style={{ position: "absolute", left: 420, top: 440, width: 400, textAlign: "center", opacity: prog(frame, t18, t18 + 12) }}>
          <div style={numStyle(150)}>{sec}</div>
          <Label style={{ fontSize: 34 }}>seconds</Label>
        </div>
        <div style={{ position: "absolute", left: 960, top: 390 }}>
          <Rise at={t18 + 30}>
            <div style={{ display: "flex", alignItems: "baseline", gap: 20 }}>
              <Count to={fin > 0 ? 50 : 18} from={fin > 0 ? 18 : 0} at={fin > 0 ? t50 : t18 + 30} dur={30} suf="lakh" size={170} color={fin > 0 ? C.hero : C.text} glow={fin > 0} />
            </div>
            <Label style={{ marginTop: 16 }}>{fin > 0 ? "the same 10 seconds, in the final" : "one 10-second TV ad"}</Label>
          </Rise>
        </div>
      </ExitWrap>
    </AbsoluteFill>
  );
};

/* 9. Money chain: round live-footage nodes joined by flowing gold. Used three times, growing. */
export type Node = { clip?: string; logo?: string; photo?: string; label: string; from?: number };
export const FlowChain: React.FC<{ c: number[]; nodes: Node[]; ring?: boolean }> = ({ c, nodes, ring }) => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const n = nodes.length;
  const pos = nodes.map((_, i) => ring
    ? { x: 960 + 400 * Math.cos(-Math.PI / 2 + (i / n) * 2 * Math.PI), y: 540 + 360 * Math.sin(-Math.PI / 2 + (i / n) * 2 * Math.PI) }
    : { x: 960 + (i - (n - 1) / 2) * (1500 / Math.max(1, n - 1)), y: 500 });
  const r = ring ? 92 : 130;
  const segs = ring ? n : n - 1;
  return (
    <AbsoluteFill>
      <Stage />
      <ExitWrap>
        <svg width={1920} height={1080} style={{ position: "absolute" }}>
          {Array.from({ length: segs }).map((_, i) => {
            const a = pos[i], b = pos[(i + 1) % n];
            const t = c[Math.min(i + 1, c.length - 1)];
            const p = prog(frame, t, t + 20, theme.ease.inOut);
            const dx = b.x - a.x, dy = b.y - a.y, len = Math.hypot(dx, dy);
            const ux = dx / len, uy = dy / len;
            const ax = a.x + ux * (r + 14), ay = a.y + uy * (r + 14), bx = b.x - ux * (r + 14), by = b.y - uy * (r + 14);
            return (
              <g key={i}>
                <line x1={ax} y1={ay} x2={ax + (bx - ax) * p} y2={ay + (by - ay) * p} stroke={C.line} strokeWidth={3} />
                {p >= 1 && Array.from({ length: 4 }).map((__, k) => {
                  const q = ((frame - t) / 40 + k / 4) % 1;
                  return <circle key={k} cx={ax + (bx - ax) * q} cy={ay + (by - ay) * q} r={7} fill={C.hero} opacity={Math.sin(q * Math.PI)} style={{ filter: `drop-shadow(0 0 10px ${C.hero})` }} />;
                })}
              </g>
            );
          })}
        </svg>
        {nodes.map((nd, i) => {
          const p = prog(frame, c[i] ?? c[c.length - 1], (c[i] ?? c[c.length - 1]) + 20);
          return (
            <div key={i} style={{ position: "absolute", left: pos[i].x - r, top: pos[i].y - r, width: r * 2, opacity: p, transform: `scale(${0.85 + 0.15 * p})` }}>
              <div style={{ width: r * 2, height: r * 2, borderRadius: r, overflow: "hidden", border: `3px solid ${C.text}`, boxShadow: "0 30px 60px rgba(0,0,0,0.6)" }}>
                {nd.clip && <OffthreadVideo src={staticFile(F(nd.clip))} startFrom={Math.round(fitClip(nd.clip, nd.from ?? 0, durationInFrames / 30).from * 30)} playbackRate={fitClip(nd.clip, nd.from ?? 0, durationInFrames / 30).rate} muted style={{ width: "100%", height: "100%", objectFit: "cover" }} />}
                {nd.photo && <Img src={B(nd.photo)} style={{ width: "100%", height: "100%", objectFit: "cover", objectPosition: "50% 20%" }} />}
                {nd.logo && <div style={{ width: "100%", height: "100%", background: "radial-gradient(circle, #1B2333, #0B0F16)", display: "flex", alignItems: "center", justifyContent: "center" }}><Img src={B(nd.logo)} style={{ width: "66%", height: "66%", objectFit: "contain", filter: DARK_LOGOS.has(nd.logo) ? "brightness(0) invert(1)" : undefined }} /></div>}
              </div>
              <div style={{ textAlign: "center", marginTop: 18, fontFamily: theme.fonts.display, fontWeight: 700, fontSize: ring ? 34 : 44, color: C.text, letterSpacing: "-0.01em", whiteSpace: "nowrap", marginLeft: -60, marginRight: -60 }}>{nd.label}</div>
            </div>
          );
        })}
      </ExitWrap>
    </AbsoluteFill>
  );
};

/* 10. Share of IPL TV ad money: fantasy apps ~40%. phase show | fall | refill */
export const AdShare: React.FC<{ c: number[]; phase: "show" | "fall" | "refill" }> = ({ c, phase }) => {
  const frame = useCurrentFrame();
  const [t] = c;
  const L = 260, W = 1400, y = 470, h = 130;
  const fall = phase === "fall" ? prog(frame, t + 10, t + 40, theme.ease.in) : phase === "refill" ? 1 : 0;
  const draw = phase === "show" ? prog(frame, t, t + 30, theme.ease.inOut) : 1;
  const others = [0.13, 0.1, 0.09, 0.08, 0.07, 0.07, 0.06];
  return (
    <AbsoluteFill>
      <Plate src={F("phone-game-5843675.mp4")} dim={0.8} />
      <ExitWrap>
        <div style={{ position: "absolute", left: L, top: y, width: W * draw, height: h, borderRadius: 10, overflow: "hidden", display: "flex", background: "rgba(244,239,230,0.08)" }}>
          <div style={{ width: W * 0.4, height: h, transform: `translateY(${fall * 420}px) rotate(${fall * 7}deg)`, background: fall > 0 ? C.loss : C.hero, opacity: 1 - fall * 0.85, boxShadow: `0 0 50px ${C.glow}`, display: "flex", alignItems: "center", justifyContent: "center", gap: 40 }}>
            <Img src={B("logo-dream11.png")} style={{ height: 80, maxWidth: 230, objectFit: "contain", filter: "brightness(0) invert(0.05)" }} />
            <Img src={B("logo-my11circle.png")} style={{ height: 80, maxWidth: 230, objectFit: "contain", filter: "brightness(0) invert(0.05)" }} />
          </div>
          {others.map((o, i) => <div key={i} style={{ width: W * o, height: h, borderLeft: "3px solid #06080C", background: `rgba(244,239,230,${0.22 + (i % 3) * 0.08})` }} />)}
        </div>
        {phase === "refill" && (
          <div style={{ position: "absolute", left: L, top: y, width: W * 0.4, height: h, display: "flex" }}>
            {Array.from({ length: 9 }).map((_, i) => {
              const p = prog(frame, t + i * 4, t + 18 + i * 4);
              return <div key={i} style={{ flex: 1, height: h, borderRight: "3px solid #06080C", background: `rgba(244,239,230,${0.3 + (i % 4) * 0.1})`, transform: `translateY(${(1 - p) * -260}px)`, opacity: p }} />;
            })}
          </div>
        )}
        <div style={{ position: "absolute", left: L, top: y - 150, opacity: phase === "refill" ? 0 : 1 - fall }}>
          <Rise at={t + (phase === "show" ? 20 : 0)}><div style={numStyle(120, C.hero)}>~40%</div></Rise>
        </div>
        <div style={{ position: "absolute", left: L, top: y + h + 40, opacity: prog(frame, t + 30, t + 46) }}>
          <Label>{phase === "show" ? "of IPL TV ad money came from fantasy apps" : phase === "fall" ? "real-money gaming banned · Aug 2025" : "other brands took the slots"}</Label>
        </div>
      </ExitWrap>
    </AbsoluteFill>
  );
};

/* 11. Lost ad money a year. */
export const LossTicker: React.FC<{ c: number[] }> = ({ c }) => {
  const frame = useCurrentFrame();
  const [t] = c;
  return (
    <AbsoluteFill>
      <Plate src={F("india-govt-20794145.mp4")} dim={0.8} />
      <ExitWrap>
        <AbsoluteFill style={{ alignItems: "center", justifyContent: "center", flexDirection: "column" }}>
          <Rise at={t}>
            <div style={{ ...numStyle(170, C.loss), textShadow: "0 0 50px rgba(255,91,79,0.35)" }}>
              −₹{inr(1500 * prog(frame, t, t + 40))}–{inr(2000 * prog(frame, t + 6, t + 46))}<span style={{ fontSize: 80, fontWeight: 600 }}> Cr</span>
            </div>
          </Rise>
          <div style={{ marginTop: 26, opacity: prog(frame, t + 30, t + 46) }}><Label style={{ fontSize: 48 }}>ad money gone, every year (experts' estimate)</Label></div>
        </AbsoluteFill>
      </ExitWrap>
    </AbsoluteFill>
  );
};

/* 12. Expected crash vs what happened: the rate stayed at ₹18 L. */
export const FlatRate: React.FC<{ c: number[] }> = ({ c }) => {
  const frame = useCurrentFrame();
  const [tExp, tReal] = c;
  const x0 = 360, x1 = 1560, yR = 470, yDrop = 820;
  const e = prog(frame, tExp, tExp + 40, theme.ease.inOut);
  const r = prog(frame, tReal, tReal + 40, theme.ease.inOut);
  return (
    <AbsoluteFill>
      <Stage />
      <ExitWrap>
        <svg width={1920} height={1080} style={{ position: "absolute" }}>
          <line x1={x0} y1={880} x2={x1} y2={880} stroke={C.line} strokeWidth={2} />
          <path d={`M${x0} ${yR} L${x0 + (x1 - x0) * e} ${yR + (yDrop - yR) * e}`} stroke={C.loss} strokeWidth={5} strokeDasharray="16 14" opacity={1 - r * 0.6} />
          <path d={`M${x0} ${yR} L${x0 + (x1 - x0) * r} ${yR}`} stroke={C.hero} strokeWidth={7} style={{ filter: `drop-shadow(0 0 16px ${C.glow})` }} />
          <circle cx={x0} cy={yR} r={12} fill={C.text} />
          {r > 0.98 && <circle cx={x1} cy={yR} r={14} fill={C.hero} />}
        </svg>
        <div style={{ position: "absolute", left: x0 - 40, top: 900 }}><div style={numStyle(48, C.textDim)}>2025</div></div>
        <div style={{ position: "absolute", left: x1 - 70, top: 900 }}><div style={numStyle(48, C.textDim)}>2026</div></div>
        <div style={{ position: "absolute", left: x0, top: 300 }}><Rise at={tExp}><div style={numStyle(100)}>₹18 lakh<span style={{ fontSize: 46, fontWeight: 600, color: C.textDim }}> / 10 sec</span></div></Rise></div>
        <div style={{ position: "absolute", left: x1 - 230, top: yDrop - 110, opacity: e * (1 - r) }}><Label style={{ color: C.loss }}>expected</Label></div>
        <div style={{ position: "absolute", left: x1 - 420, top: yR - 150, opacity: prog(frame, tReal + 30, tReal + 46) }}><div style={numStyle(100, C.hero)}>₹18 lakh</div></div>
      </ExitWrap>
    </AbsoluteFill>
  );
};
