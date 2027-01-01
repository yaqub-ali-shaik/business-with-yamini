// IPL video graphics, part B: central money math -> own money -> rain -> costs -> SRH -> global -> value -> loop.
import React from "react";
import { AbsoluteFill, interpolate, random, useCurrentFrame } from "remotion";
import { theme, inr, TEAM_COLOURS } from "../lib/theme";
import { Footage, Plate, Stage, Label, numStyle, prog, clamp, ExitWrap } from "../lib/fx";
import { Count, Rise, Rain, Pulse } from "../lib/kit";
import { WORLD_D, proj } from "../lib/worldPath";
import { Logo, Photo, B } from "../lib/brand";
import { Img } from "remotion";

const C = theme.colors;
const F = (n: string) => `ipl/footage/${n}`;
const unit = (s: number) => ({ fontSize: s, fontWeight: 600 as const, letterSpacing: "-0.01em" });

/* 13. The central-money ledger: 48,000 ÷ 5 → 9,700 · ½ → 4,800 · ÷ 10 → 480 per team. */
export const Ledger: React.FC<{ c: number[] }> = ({ c }) => {
  const frame = useCurrentFrame();
  const [t48, t5, t9700, tHalf, tTen, t480] = c;
  const steps = [
    { at: t5, op: "÷ 5 years", val: 9700, show: t9700 },
    { at: tHalf, op: "½ to teams", val: 4800, show: tHalf + 30 },
    { at: tTen, op: "÷ 10 teams", val: 480, show: t480 },
  ];
  const lines = 1 + steps.filter((s) => frame >= s.at).length;
  const scroll = interpolate(lines, [1, 4], [0, 0], clamp);
  return (
    <AbsoluteFill>
      <Plate src={F("note-machine-b-31597204.mp4")} dim={0.83} blur={16} />
      <ExitWrap>
        <div style={{ position: "absolute", left: 330, top: 170 - scroll, width: 1260 }}>
          <Rise at={t48}>
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "baseline" }}>
              <Label style={{ fontSize: 44 }}>match rights</Label>
              <div style={numStyle(110)}>₹48,000<span style={unit(52)}> Cr</span></div>
            </div>
          </Rise>
          {steps.map((s, i) => {
            const p = prog(frame, s.at, s.at + 20);
            const pv = prog(frame, s.show, s.show + 16);
            const last = i === steps.length - 1;
            const old = i < steps.length - 1 && frame >= steps[i + 1].at;
            return (
              <div key={i} style={{ marginTop: 34, opacity: p, transform: `translateY(${(1 - p) * 30}px)` }}>
                <div style={{ height: 2, background: C.line, width: `${100 * p}%`, marginBottom: 30 }} />
                <div style={{ display: "flex", justifyContent: "space-between", alignItems: "baseline", opacity: old ? 0.45 : 1 }}>
                  <div style={{ ...numStyle(64, C.textDim), fontWeight: 600 }}>{s.op}</div>
                  <div style={{ opacity: pv, transform: `scale(${0.94 + 0.06 * pv})`, transformOrigin: "right center" }}>
                    <Count to={s.val} from={i === 0 ? 48000 : steps[i - 1].val} at={s.show} dur={28} suf={last ? "Cr / team / yr" : "Cr"} size={last ? 130 : 110} color={last ? C.hero : C.text} glow={last} />
                  </div>
                </div>
              </div>
            );
          })}
          {/* ten team dots on the last step */}
          <div style={{ display: "flex", gap: 18, marginTop: 40, justifyContent: "flex-end" }}>
            {TEAM_COLOURS.map((col, i) => {
              const p = prog(frame, tTen + 6 + i * 3, tTen + 20 + i * 3);
              return <div key={i} style={{ width: 34, height: 34, borderRadius: 17, background: col, opacity: p, transform: `scale(${p})` }} />;
            })}
          </div>
        </div>
      </ExitWrap>
    </AbsoluteFill>
  );
};

/* 14. A total that splits into equal yearly slices (Tata title deal). */
export const FiveSplit: React.FC<{ c: number[]; total: number; parts: number; label: string; each: string; clip: string; logos?: string[] }> = ({ c, total, parts, label, each, clip, logos = [] }) => {
  const frame = useCurrentFrame();
  const [tT, tS] = c;
  const s = prog(frame, tS, tS + 30, theme.ease.inOut);
  const W = 1300, gap = 26 * s, w = (W - gap * (parts - 1)) / parts;
  return (
    <AbsoluteFill>
      <Plate src={F(clip)} dim={0.8} blur={12} />
      <ExitWrap>
        <div style={{ position: "absolute", right: 300, top: 190, display: "flex", gap: 40 }}>
          {logos.map((l, i) => <Logo key={l} src={l} at={tT - 6 + i * 5} size={200} />)}
        </div>
        <div style={{ position: "absolute", left: 310, top: 270 }}>
          <Rise at={tT}><Count to={total} at={tT} dur={36} suf="Cr" size={130} /></Rise>
          <Label style={{ marginTop: 10, opacity: prog(frame, tT + 10, tT + 26) }}>{label}</Label>
        </div>
        <div style={{ position: "absolute", left: 310, top: 560, display: "flex", gap }}>
          {Array.from({ length: parts }).map((_, i) => {
            const p = prog(frame, tT + 4, tT + 30, theme.ease.inOut);
            const hi = i === 0 && s > 0.5;
            return <div key={i} style={{ width: w * p, height: 120, background: hi ? C.hero : "rgba(244,239,230,0.22)", borderRadius: 6, boxShadow: hi ? `0 0 40px ${C.glow}` : "none" }} />;
          })}
        </div>
        <div style={{ position: "absolute", left: 310, top: 720, opacity: prog(frame, tS + 20, tS + 36) }}>
          <div style={numStyle(96, C.hero)}>{each}</div>
        </div>
      </ExitWrap>
    </AbsoluteFill>
  );
};

/* 15. Ring share: e.g. ~80% of ticket money to the home team. */
export const ShareRing: React.FC<{ c: number[]; pct: number; label: string; clip?: string; photo?: string; logo?: string; color?: string }> = ({ c, pct, label, clip, photo, logo, color = C.hero }) => {
  const frame = useCurrentFrame();
  const [t] = c;
  const p = prog(frame, t, t + 40, theme.ease.inOut);
  const R = 230, circ = 2 * Math.PI * R;
  return (
    <AbsoluteFill>
      {photo ? <Photo src={photo} move="in" dim={0.45} /> : <Footage src={F(clip!)} move="in" dim={0.55} />}
      <AbsoluteFill style={{ background: "linear-gradient(90deg, rgba(6,8,12,0.9) 20%, transparent 75%)" }} />
      <ExitWrap>
        <svg width={1920} height={1080} style={{ position: "absolute" }}>
          <circle cx={520} cy={540} r={R} stroke={C.line} strokeWidth={34} fill="none" />
          <circle cx={520} cy={540} r={R} stroke={color} strokeWidth={34} fill="none" strokeDasharray={circ} strokeDashoffset={circ * (1 - (pct / 100) * p)} transform="rotate(-90 520 540)" style={{ filter: `drop-shadow(0 0 18px ${C.glow})` }} />
        </svg>
        <div style={{ position: "absolute", left: 320, top: 470, width: 400, textAlign: "center" }}>
          <div style={numStyle(140, C.text)}>~{Math.round(pct * p)}%</div>
        </div>
        <div style={{ position: "absolute", left: 830, top: 500, opacity: prog(frame, t + 24, t + 40) }}><Label style={{ fontSize: 48, color: C.text }}>{label}</Label></div>
        {logo && <div style={{ position: "absolute", left: 830, top: 300 }}><Logo src={logo} at={t + 20} size={170} /></div>}
      </ExitWrap>
    </AbsoluteFill>
  );
};

/* 16. Jersey: every patch is sold space. Drawn shirt, zones light up. */
export const JerseyZones: React.FC<{ c: number[] }> = ({ c }) => {
  const frame = useCurrentFrame();
  const [tF, tB, tH] = c;
  const shirt = "M760 250 L880 210 Q960 250 1040 210 L1160 250 L1290 380 L1210 470 L1150 420 L1150 860 L770 860 L770 420 L710 470 L630 380 Z";
  const zones = [
    { at: tF, x: 830, y: 420, w: 260, h: 110 },
    { at: tF + 10, x: 865, y: 560, w: 190, h: 60 },
    { at: tB, x: 700, y: 330, w: 80, h: 60 },
    { at: tB + 8, x: 1140, y: 330, w: 80, h: 60 },
    { at: tH, x: 860, y: 680, w: 200, h: 60 },
  ];
  const breathe = Math.sin(frame / 22) * 4;
  return (
    <AbsoluteFill>
      <Stage tint={C.srh} />
      <ExitWrap>
        <svg width={1920} height={1080} style={{ position: "absolute", transform: `translateY(${breathe}px)` }}>
          <defs>
            <linearGradient id="sh" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#FF7A1A" /><stop offset="1" stopColor="#D2520A" /></linearGradient>
            <clipPath id="shc"><path d={shirt} /></clipPath>
          </defs>
          <path d={shirt} fill="url(#sh)" opacity={prog(frame, 0, 16)} />
          <g clipPath="url(#shc)" opacity={prog(frame, 0, 16)}>
            <path d="M600 200 L880 200 L800 470 L600 470 Z" fill="#111" />
            <path d="M1320 200 L1040 200 L1120 470 L1320 470 Z" fill="#111" />
            <rect x={760} y={800} width={400} height={70} fill="#111" />
          </g>
          <path d="M880 210 Q960 290 1040 210" fill="none" stroke="#111" strokeWidth={14} />
          {zones.map((z, i) => {
            const p = prog(frame, z.at, z.at + 14);
            return <rect key={i} x={z.x} y={z.y} width={z.w} height={z.h} rx={8} fill={`rgba(244,239,230,${0.9 * p})`} stroke={C.hero} strokeWidth={4 * p} style={{ filter: p > 0.5 ? `drop-shadow(0 0 16px ${C.glow})` : undefined }} />;
          })}
        </svg>
        <div style={{ position: "absolute", left: 1030, top: 268, transform: `translateY(${breathe}px)` }}><Logo src="logo-srh.png" at={8} size={84} /></div>
      </ExitWrap>
    </AbsoluteFill>
  );
};

/* 17. Two horizontal bars compared. */
type Row = { v: number; lab: string; col: string; logo?: string; photo?: string };
export const VsBars: React.FC<{ c: number[]; a: Row; b: Row; max: number; plate: string; verdict?: string }> = ({ c, a, b, max, plate, verdict }) => {
  const frame = useCurrentFrame();
  const [tA, tB, tV] = c;
  const L = 430, W = 1120;
  const row = (r: Row, at: number, y: number, hero: boolean) => {
    const p = prog(frame, at, at + 34, theme.ease.inOut);
    return (
      <div style={{ position: "absolute", left: L, top: y }}>
        {r.logo && <div style={{ position: "absolute", left: -190, top: 20 }}><Logo src={r.logo} at={at} size={150} /></div>}
        {r.photo && <div style={{ position: "absolute", left: -195, top: 18, width: 156, height: 156, borderRadius: 78, overflow: "hidden", border: `3px solid ${C.hero}`, opacity: prog(frame, at, at + 16), transform: `scale(${0.85 + 0.15 * prog(frame, at, at + 18)})` }}><Img src={B(r.photo)} style={{ width: "100%", height: "100%", objectFit: "cover", objectPosition: "50% 18%" }} /></div>}
        <Label style={{ marginBottom: 14, opacity: prog(frame, at, at + 14) }}>{r.lab}</Label>
        <div style={{ display: "flex", alignItems: "center", gap: 30 }}>
          <div style={{ width: (W * r.v / max) * p, height: 100, background: r.col, borderRadius: 6, boxShadow: hero ? `0 0 50px ${C.glow}` : "none" }} />
          <div style={{ opacity: prog(frame, at + 10, at + 24) }}><Count to={r.v} at={at + 4} dur={30} suf="Cr" size={90} color={hero ? C.hero : C.text} /></div>
        </div>
      </div>
    );
  };
  return (
    <AbsoluteFill>
      <Plate src={F(plate)} dim={0.82} blur={14} />
      <ExitWrap>
        {row(a, tA, 260, false)}
        {row(b, tB, 520, true)}
        {verdict && tV !== undefined && (
          <div style={{ position: "absolute", left: L, top: 790, opacity: prog(frame, tV, tV + 16) }}><Label style={{ fontSize: 50, color: C.text }}>{verdict}</Label></div>
        )}
      </ExitWrap>
    </AbsoluteFill>
  );
};

/* 18. Rain over the stadium + loss counter. phase: loss (−100–125) | net (−60 after insurance) */
export const RainLoss: React.FC<{ c: number[]; phase: "loss" | "net" }> = ({ c, phase }) => {
  const frame = useCurrentFrame();
  const [t] = c;
  const fl = 0.85 + 0.15 * Math.sin(frame / 3) * Math.sin(frame / 7);
  return (
    <AbsoluteFill>
      <Footage src={F(phase === "loss" ? "stadium-night-aerial-a-11755921.mp4" : "stadium-glow-aerial-40962361.mp4")} move="in" dim={0.4} saturate={0.5} />
      <AbsoluteFill style={{ background: "#0B1626", mixBlendMode: "multiply", opacity: 0.55 * fl }} />
      <Rain amount={260} />
      <ExitWrap>
        <AbsoluteFill style={{ alignItems: "center", justifyContent: "center", flexDirection: "column" }}>
          <Rise at={t}>
            {phase === "loss" ? (
              <div style={{ ...numStyle(160, C.loss), textShadow: "0 0 50px rgba(255,91,79,0.4)" }}>
                −₹{inr(100 * prog(frame, t, t + 36))}–{inr(125 * prog(frame, t + 8, t + 44))}<span style={unit(76)}> Cr</span>
              </div>
            ) : (
              <Count to={60} at={t} dur={34} pre="−₹" suf="Cr" size={190} color={C.loss} />
            )}
          </Rise>
          <div style={{ marginTop: 24, opacity: prog(frame, t + 28, t + 44) }}>
            <Label style={{ fontSize: 48, color: C.text }}>{phase === "loss" ? "lost, for one washed-out match" : "net loss per match, even after insurance"}</Label>
          </div>
        </AbsoluteFill>
      </ExitWrap>
    </AbsoluteFill>
  );
};

/* 19. Growth line: 2012 → 2025. */
export const GrowthLine: React.FC<{ c: number[] }> = ({ c }) => {
  const frame = useCurrentFrame();
  const [t85, t660, tCmp] = c;
  const x0 = 300, x1 = 1500, yB = 860, yTop = 240;
  const y = (v: number) => yB - ((v) / 700) * (yB - yTop);
  const p = prog(frame, t660 - 30, t660 + 20, theme.ease.inOut);
  const pts = [0, 0.15, 0.3, 0.45, 0.6, 0.75, 0.9, 1].map((k, i) => ({ x: x0 + (x1 - x0) * k, v: [85, 95, 130, 170, 260, 330, 480, 660][i] }));
  const d = pts.map((q, i) => `${i ? "L" : "M"}${q.x} ${y(q.v)}`).join(" ");
  const len = 1800;
  const ratio = prog(frame, tCmp, tCmp + 30);
  return (
    <AbsoluteFill>
      <Stage tint={C.srh} />
      <ExitWrap>
        <svg width={1920} height={1080} style={{ position: "absolute" }}>
          <line x1={x0} y1={yB} x2={x1 + 60} y2={yB} stroke={C.line} strokeWidth={2} />
          <path d={`${d} L${x1} ${yB} L${x0} ${yB} Z`} fill={C.srh} opacity={0.12 * p} />
          <path d={d} fill="none" stroke={C.srh} strokeWidth={7} strokeDasharray={len} strokeDashoffset={len * (1 - p)} strokeLinejoin="round" />
          <circle cx={x0} cy={y(85)} r={14} fill={C.text} opacity={prog(frame, t85, t85 + 12)} />
          {p > 0.98 && <Pulse x={x1} y={y(660)} r={14} color={C.hero} at={t660 + 20} />}
        </svg>
        <div style={{ position: "absolute", left: x0 - 40, top: yB + 24 }}><div style={numStyle(44, C.textDim)}>2012</div></div>
        <div style={{ position: "absolute", left: x1 - 60, top: yB + 24, opacity: p }}><div style={numStyle(44, C.textDim)}>2025</div></div>
        <div style={{ position: "absolute", left: x0 - 20, top: y(85) - 330, display: "flex", gap: 26 }}><Logo src="logo-suntv.png" at={t85 - 10} size={130} /><Logo src="logo-srh.png" at={t85 - 4} size={130} /></div>
        <div style={{ position: "absolute", left: x0 + 30, top: y(85) - 150 }}><Rise at={t85}><div style={numStyle(90)}>₹85<span style={unit(44)}> Cr / yr</span></div><Label style={{ fontSize: 34 }}>to buy the team</Label></Rise></div>
        <div style={{ position: "absolute", left: x1 - 500, top: y(660) - 60, textAlign: "right", width: 440 }}>
          <Rise at={t660}><Count to={660} at={t660} dur={30} suf="Cr" size={110} color={C.hero} glow /><Label style={{ fontSize: 34 }}>cricket revenue, one year</Label></Rise>
        </div>
        <div style={{ position: "absolute", left: 760, top: 560, opacity: ratio }}>
          <div style={numStyle(130, C.text)}>~8×</div>
        </div>
      </ExitWrap>
    </AbsoluteFill>
  );
};

/* 20. World map: IPL owners' teams abroad. */
type Pin = { lon: number; lat: number; at: number; label: string; col: string; dy?: number; dx?: number; logo?: string };
export const WorldTeams: React.FC<{ s0: number; pins: Pin[]; tags?: { at: number; text: string }[] }> = ({ s0, pins: rawPins, tags: rawTags = [] }) => {
  const frame = useCurrentFrame();
  const L = (t: number) => Math.round((t - s0) * 30);
  const pins = rawPins.map((p) => ({ ...p, at: L(p.at) }));
  const tags = rawTags.map((t) => ({ ...t, at: L(t.at) }));
  const home = proj(78.5, 17.4); // Hyderabad
  const zoom = interpolate(frame, [0, 400], [1.06, 1.0], { ...clamp, easing: theme.ease.soft });
  const tag = [...tags].reverse().find((t) => frame >= t.at);
  return (
    <AbsoluteFill>
      <Stage />
      <ExitWrap>
        <AbsoluteFill style={{ transform: `scale(${zoom})` }}>
          <svg width={1920} height={1080} style={{ position: "absolute" }}>
            <defs>
              <pattern id="dots" width="9" height="9" patternUnits="userSpaceOnUse"><circle cx="4.5" cy="4.5" r="2.1" fill="rgba(244,239,230,0.28)" /></pattern>
            </defs>
            <path d={WORLD_D} fill="url(#dots)" opacity={prog(frame, 0, 20)} />
            <Pulse x={home.x} y={home.y} r={12} color={C.srh} at={0} />
            {pins.map((p, i) => {
              const q = proj(p.lon, p.lat);
              const k = prog(frame, p.at, p.at + 26, theme.ease.inOut);
              const mx = (home.x + q.x) / 2, my = Math.min(home.y, q.y) - 160 - Math.abs(home.x - q.x) * 0.12;
              return (
                <g key={i}>
                  <path d={`M${home.x} ${home.y} Q${mx} ${my} ${q.x} ${q.y}`} fill="none" stroke={p.col} strokeWidth={3} strokeDasharray={1600} strokeDashoffset={1600 * (1 - k)} opacity={0.9} />
                  {k > 0.95 && <Pulse x={q.x} y={q.y} r={10} color={p.col} at={p.at + 24} />}
                </g>
              );
            })}
          </svg>
          {pins.map((p, i) => {
            const q = proj(p.lon, p.lat);
            return (
              p.logo
                ? <div key={i} style={{ position: "absolute", left: q.x - 55 + (p.dx ?? 0), top: q.y - 125 + (p.dy ?? 0) }}><Logo src={p.logo} at={p.at + 18} size={110} /></div>
                : <div key={i} style={{ position: "absolute", left: q.x + 22, top: q.y - 22 + (p.dy ?? 0), opacity: prog(frame, p.at + 24, p.at + 38), fontFamily: theme.fonts.display, fontWeight: 700, fontSize: 30, color: C.text, whiteSpace: "nowrap", textShadow: "0 2px 12px #000" }}>{p.label}</div>
            );
          })}
        </AbsoluteFill>
        {tag && (
          <div key={tag.at} style={{ position: "absolute", left: 120, bottom: 110, opacity: prog(frame, tag.at, tag.at + 14) }}>
            <div style={numStyle(96, C.hero)}>{tag.text}</div>
          </div>
        )}
      </ExitWrap>
    </AbsoluteFill>
  );
};

/* 21. A year strip: 2 IPL months vs 10 empty months, then filled by other leagues. */
export const YearStrip: React.FC<{ c: number[] }> = ({ c }) => {
  const frame = useCurrentFrame();
  const [t2, t10, tFill] = c;
  const M = ["J", "F", "M", "A", "M", "J", "J", "A", "S", "O", "N", "D"];
  const ipl = [2, 3]; // Mar-Apr ~ IPL window (approx)
  return (
    <AbsoluteFill>
      <Stage />
      <ExitWrap>
        <div style={{ position: "absolute", left: 210, top: 420, display: "flex", gap: 16 }}>
          {M.map((m, i) => {
            const isIpl = ipl.includes(i);
            const p = prog(frame, t2 + i * 2, t2 + 16 + i * 2);
            const fill = isIpl ? 1 : prog(frame, tFill + (i % 6) * 5, tFill + 18 + (i % 6) * 5);
            const empty = !isIpl && frame >= t10;
            return (
              <div key={i} style={{ width: 113, textAlign: "center", opacity: p }}>
                <div style={{ height: 200, borderRadius: 10, background: isIpl ? C.hero : fill > 0 ? `rgba(242,101,34,${0.75 * fill})` : "rgba(244,239,230,0.07)", border: empty && fill === 0 ? `2px dashed ${C.line}` : "2px solid transparent", boxShadow: isIpl ? `0 0 40px ${C.glow}` : "none" }} />
                <div style={{ ...numStyle(40, C.textDim), marginTop: 18, fontWeight: 600 }}>{m}</div>
              </div>
            );
          })}
        </div>
        <div style={{ position: "absolute", left: 210, top: 260, opacity: prog(frame, t2, t2 + 16) }}><div style={numStyle(96, C.hero)}>2 months</div></div>
        <div style={{ position: "absolute", right: 210, top: 260, opacity: prog(frame, t10, t10 + 16) * (1 - prog(frame, tFill, tFill + 10)) }}><div style={numStyle(96, C.textDim)}>10 months idle</div></div>
        <div style={{ position: "absolute", right: 210, top: 260, opacity: prog(frame, tFill + 10, tFill + 26) }}><div style={numStyle(96, C.srh)}>12 months</div></div>
      </ExitWrap>
    </AbsoluteFill>
  );
};

/* 22. Price paid for one team, three bars (vertical). */
export const TeamPrices: React.FC<{ c: number[] }> = ({ c }) => {
  const frame = useCurrentFrame();
  const items = [
    { lab: "Lucknow · 2021", v: 7090, col: C.lsg, logo: "logo-lsg.png" },
    { lab: "Ahmedabad · 2021", v: 5625, col: C.gt, logo: "logo-gt.png" },
    { lab: "RCB · 2026", v: 16660, col: C.rcb, logo: "logo-rcb.png" },
  ];
  const base = 900, H = 560, max = 16660;
  return (
    <AbsoluteFill>
      <Stage />
      <ExitWrap>
        {items.map((it, i) => {
          const p = prog(frame, c[i], c[i] + 34, theme.ease.inOut);
          const h = (it.v / max) * H * p;
          const x = 400 + i * 420;
          const hero = i === 2;
          return (
            <React.Fragment key={i}>
              <div style={{ position: "absolute", left: x, top: base - h, width: 230, height: h, background: it.col, borderRadius: "6px 6px 0 0", boxShadow: hero ? `0 0 60px rgba(215,25,43,0.5)` : "none" }} />
              <div style={{ position: "absolute", left: x - 100, width: 430, textAlign: "center", top: base - h - 110, opacity: prog(frame, c[i] + 8, c[i] + 22) }}>
                <Count to={it.v} at={c[i] + 4} dur={34} suf="Cr" size={hero ? 92 : 72} color={hero ? C.hero : C.text} />
              </div>
              <div style={{ position: "absolute", left: x - 100, width: 430, textAlign: "center", top: base + 24, opacity: prog(frame, c[i], c[i] + 14) }}><Label style={{ fontSize: 34 }}>{it.lab}</Label></div>
              <div style={{ position: "absolute", left: x + 115 - 60, top: base - h - 250 }}><Logo src={it.logo} at={c[i] + 6} size={120} /></div>
            </React.Fragment>
          );
        })}
        <div style={{ position: "absolute", left: 300, right: 300, top: base, height: 2, background: C.line }} />
      </ExitWrap>
    </AbsoluteFill>
  );
};

/* 23. Supply: ten fixed plots, buyers keep coming, price rises. */
export const Supply: React.FC<{ c: number[] }> = ({ c }) => {
  const frame = useCurrentFrame();
  const [t10, tBuy, tPrice] = c;
  const buyers = Math.floor(interpolate(frame, [tBuy, tBuy + 150], [0, 70], clamp));
  return (
    <AbsoluteFill>
      <Footage src={F("villas-aerial-30216904.mp4")} move="in" dim={0.7} saturate={0.7} />
      <ExitWrap>
        <div style={{ position: "absolute", left: 360, top: 360, display: "grid", gridTemplateColumns: "repeat(5, 150px)", gap: 24 }}>
          {TEAM_COLOURS.map((col, i) => {
            const p = prog(frame, t10 + i * 3, t10 + 18 + i * 3);
            const lift = prog(frame, tPrice, tPrice + 60) * 30 * Math.sin(i + 1);
            return <div key={i} style={{ width: 150, height: 150, borderRadius: 12, background: col, opacity: p * 0.95, transform: `scale(${0.7 + 0.3 * p}) translateY(${-Math.abs(lift)}px)` }} />;
          })}
        </div>
        <svg width={1920} height={1080} style={{ position: "absolute" }}>
          {Array.from({ length: buyers }).map((_, i) => {
            const x = 1250 + random(`bx${i}`) * 520, y = 200 + random(`by${i}`) * 680;
            return <circle key={i} cx={x} cy={y} r={9} fill={C.text} opacity={0.75} />;
          })}
        </svg>
        <div style={{ position: "absolute", left: 360, top: 200, opacity: prog(frame, t10, t10 + 16) }}><div style={numStyle(96, C.text)}>10 teams. Only.</div></div>
      </ExitWrap>
    </AbsoluteFill>
  );
};

/* 24. Total business value with a 2008 origin. */
export const TotalValue: React.FC<{ c: number[] }> = ({ c }) => {
  const frame = useCurrentFrame();
  const [t, t2008] = c;
  return (
    <AbsoluteFill>
      <Footage src={F("stadium-night-aerial-b-32136468.mp4")} move="out" dim={0.62} />
      <ExitWrap>
        <AbsoluteFill style={{ alignItems: "center", justifyContent: "center", flexDirection: "column" }}>
          <Rise at={t}><Count to={155000} at={t} dur={60} suf="Cr" size={210} color={C.hero} glow /></Rise>
          <div style={{ marginTop: 28, opacity: prog(frame, t + 30, t + 46) }}><Label style={{ fontSize: 50, color: C.text }}>IPL's total business value</Label></div>
          <div style={{ marginTop: 60, display: "flex", gap: 40, alignItems: "center", opacity: prog(frame, t2008, t2008 + 18) }}>
            <div style={numStyle(60, C.textDim)}>2008</div>
            <div style={{ width: 400 * prog(frame, t2008 + 6, t2008 + 40, theme.ease.inOut), height: 2, background: C.hero }} />
            <div style={numStyle(60, C.text)}>today</div>
          </div>
        </AbsoluteFill>
      </ExitWrap>
    </AbsoluteFill>
  );
};
