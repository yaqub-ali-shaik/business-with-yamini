// Part B: loans, Yes Bank day, owners, profit, UPI fee, 30% cap, three tips, close.
import React from "react";
import { AbsoluteFill, Img, interpolate, staticFile, useCurrentFrame } from "remotion";
import { theme, inr } from "../lib/theme";
import { ExitWrap, clamp, prog, numStyle } from "../lib/fx";
import { Count, Rise, Rain } from "../lib/kit";
import { At, Bg, Big, Btn, C, Coin, L, LG, Lab, PPHead, PURPLE, Phone, SH, Side, Still, Svg, T } from "./kit";
type P = { c: number[] };
const E = theme.ease;
const HIST = [38, 46, 41, 55, 62, 88, 97, 44, 52, 49, 58, 66, 92, 104, 50, 57, 54, 63, 72, 99, 112, 56, 61, 60, 70, 78, 108, 120];

/* Ramesh's QR history: one bar per day. c: [start, best day, steady] */
export const History: React.FC<P & { bg?: string }> = ({ c, bg = "kirana-b-41246669.mp4" }) => {
  const f = useCurrentFrame(); const best = prog(f, c[1], c[1] + 12), st = prog(f, c[2], c[2] + 30, E.inOut);
  return (
    <AbsoluteFill><Bg src={bg} dim={0.5} blur={2} /><Side s="bottom" a={0.85} />
      <ExitWrap><Svg>
        {HIST.map((h, i) => { const p = prog(f, c[0] + i * 4, c[0] + i * 4 + 16); const H = h * 4.2 * p; const hot = i % 7 >= 5; return <rect key={i} x={230 + i * 53} y={900 - H} width={36} height={H} rx={5} fill={hot && best > 0 ? C.hero : C.text} opacity={hot ? 0.95 : 0.8 - best * 0.3} />; })}
        <line x1={210} x2={1720} y1={902} y2={902} stroke="rgba(244,239,230,.6)" strokeWidth={3} />
        <path d="M 240 700 C 700 660, 1200 600, 1700 480" fill="none" stroke={C.gain} strokeWidth={9} strokeLinecap="round" strokeDasharray={`${1560 * st} 2000`} />
        <T x={230} y={965} s={42} serif a="start" fill="#D9D6CE">day 1</T><T x={1700} y={965} s={42} serif a="end" fill="#D9D6CE">day 28</T>
      </Svg></ExitWrap>
    </AbsoluteFill>
  );
};

/* The QR stand on the tea stall turns into a business record. c: [turn] */
export const QrRecord: React.FC<P> = ({ c }) => {
  const f = useCurrentFrame(); const t = prog(f, c[0], c[0] + 24, E.inOut);
  return (
    <AbsoluteFill><Still src="scenes/teastall-clean.jpg" z0={1.25} z1={1.5} fx={0.62} fy={0.6} dim={t * 0.45} />
      <ExitWrap><Svg>{HIST.slice(0, 21).map((h, i) => { const p = prog(f, c[0] + 6 + i * 2, c[0] + 26 + i * 2); return <rect key={i} x={250 + i * 70} y={880 - h * 5 * p} width={48} height={h * 5 * p} rx={5} fill={C.hero} opacity={0.92} />; })}</Svg></ExitWrap>
    </AbsoluteFill>
  );
};

/* Loan offer appears in the app. c: [offer] */
export const LoanOffer: React.FC<P & { day?: boolean }> = ({ c, day }) => {
  const f = useCurrentFrame(); const p = prog(f, c[0], c[0] + 16);
  return (
    <AbsoluteFill><Phone zoom={1.25}>
      <PPHead title="Business" />
      <div style={{ padding: "26px 22px 0", fontSize: 18, color: "#6B6580" }}>This month</div>
      <svg width={348} height={130}>{HIST.slice(0, 18).map((h, i) => <rect key={i} x={20 + i * 17} y={120 - h} width={11} height={h} rx={2} fill="#C9B3EE" />)}</svg>
      <div style={{ position: "absolute", left: 14, right: 14, top: 320, height: 270, borderRadius: 20, background: "linear-gradient(160deg,#6A2DB0,#4B1C80)", color: "#fff", padding: 24, opacity: p, transform: `translateY(${(1 - p) * 140}px)` }}>
        <div style={{ fontSize: 20, opacity: 0.85 }}>Loan offer</div><div style={{ fontSize: 50, fontWeight: 800, marginTop: 14 }}>₹2,00,000</div><div style={{ fontSize: 21, marginTop: 24, opacity: 0.92 }}>{day ? "₹300 / day" : "Pay back daily"}</div>
      </div><Btn>VIEW</Btn></Phone>
      {!day && <ExitWrap><At x={1150} y={420}><Big at={c[0] + 6} size={190} color={C.hero} mode="slide">₹2 lakh</Big></At></ExitWrap>}
    </AbsoluteFill>
  );
};

/* Who gives the loan: bank -> PhonePe carries -> Ramesh; commission back. c: [no, bank, carry, commission] */
export const LoanChain: React.FC<P> = ({ c }) => {
  const f = useCurrentFrame();
  const no = prog(f, c[0], c[0] + 10) * (1 - prog(f, c[1], c[1] + 10)); const bk = prog(f, c[1], c[1] + 14), cr = prog(f, c[2], c[2] + 60, E.inOut), cm = f > c[3];
  return (
    <AbsoluteFill><Bg src="kirana-c-39688924.mp4" dim={0.7} blur={6} />
      <ExitWrap><Svg>
        {cr > 0 && <line x1={480} x2={480 + 960 * cr} y1={540} y2={540} stroke={C.hero} strokeWidth={8} strokeLinecap="round" strokeDasharray="2 20" />}
        <g opacity={bk} transform="translate(330 520)" fill={C.text}><path d="M -100 -36 L 0 -98 L 100 -36 Z" /><rect x={-84} y={-22} width={22} height={80} /><rect x={-32} y={-22} width={22} height={80} /><rect x={20} y={-22} width={22} height={80} /><rect x={62} y={-22} width={22} height={80} /><rect x={-104} y={68} width={208} height={20} /></g>
        <T x={330} y={680} s={48} serif o={bk}>gives the loan</T>
        {cr > 0 && cr < 1 && <g transform={`translate(${480 + 960 * cr} 540)`}><Coin x={0} y={-10} r={54} /></g>}
        
        <T x={1590} y={705} s={48} serif o={prog(f, c[2], c[2] + 16)}>Ramesh's shop</T>
        {cm && [0, 1, 2].map((i) => { const t = ((f - c[3] + i * 14) % 42) / 42; return <Coin key={i} x={420 + 480 * t} y={420 - Math.sin(t * Math.PI) * 130} r={24} o={Math.min(1, t * 6, (1 - t) * 6)} />; })}
        {no > 0 && <g stroke={C.loss} strokeWidth={20} strokeLinecap="round" opacity={no}><line x1={850} y1={430} x2={1070} y2={650} /><line x1={1070} y1={430} x2={850} y2={650} /></g>}
      </Svg><At x={960} y={540} center><LG n="phonepe-icon" at={0} w={210} /></At>
        <At x={1590} y={510} center><Img src={staticFile("phonepe/scenes/ramesh.jpg")} style={{ width: 250, height: 250, borderRadius: 125, opacity: prog(f, c[2], c[2] + 16), transform: `scale(${0.9 + 0.1 * prog(f, c[2], c[2] + 16)})`, boxShadow: "0 20px 50px rgba(0,0,0,.7)" }} /></At>
        <At x={660} y={210} center><Rise at={c[3]}><Lab size={50} color={C.hero}>commission</Lab></Rise></At></ExitWrap>
    </AbsoluteFill>
  );
};

/* No monthly EMI: a thin slice of every day's sales. c: [emi, daily, cut] */
export const DailyCut: React.FC<P> = ({ c }) => {
  const f = useCurrentFrame(); const x = prog(f, c[0] + 8, c[0] + 18);
  return (
    <AbsoluteFill><Bg src="shop-woman-40968117.mp4" dim={0.6} blur={4} />
      <ExitWrap>
        <At x={960} y={190} center><div style={{ ...numStyle(130, C.textDim), opacity: prog(f, c[0], c[0] + 8), textShadow: SH, position: "relative" }}>EMI<div style={{ position: "absolute", left: -20, top: 62, height: 12, width: `${x * 118}%`, background: C.loss }} /></div></At>
        <Svg>{Array.from({ length: 14 }).map((_, i) => { const h = [46, 58, 52, 66, 80, 110, 122, 55, 60, 57, 70, 84, 116, 130][i] * 3.2; const p = prog(f, c[1] + i * 3, c[1] + 16 + i * 3); const s = prog(f, c[2] + i * 2, c[2] + 14 + i * 2, E.inOut); const X = 310 + i * 95; return <g key={i}><rect x={X} y={860 - h * p} width={66} height={h * p} rx={5} fill={C.text} opacity={0.88} /><rect x={X} y={860 - h * p - s * 34} width={66} height={26 * p} rx={5} fill={C.hero} opacity={s} /></g>; })}
          <line x1={280} x2={1660} y1={862} y2={862} stroke="rgba(244,239,230,.6)" strokeWidth={3} /><T x={960} y={930} s={46} serif fill="#D9D6CE" o={prog(f, c[1], c[1] + 14)}>daily QR money</T></Svg>
      </ExitWrap>
    </AbsoluteFill>
  );
};

/* Two bars, huge jump. c: [a, b, grow] */
export const Jump: React.FC<P & { a: number; b: number; la?: string; lb?: string; bg: string; ratio?: number }> = ({ c, a, b, la, lb, bg, ratio }) => {
  const f = useCurrentFrame(); const r = ratio ?? a / b; const H = 700; const g = prog(f, c[2], c[2] + 34, E.inOut);
  return (
    <AbsoluteFill><Bg src={bg} dim={0.6} blur={4} />
      <ExitWrap><Svg>
        <rect x={470} width={220} y={940 - Math.max(6, H * r) * prog(f, c[0], c[0] + 18)} height={Math.max(6, H * r) * prog(f, c[0], c[0] + 18)} rx={6} fill={C.text} opacity={0.85} />
        <rect x={1130} width={220} y={940 - H * g} height={H * g} rx={6} fill={C.hero} /><line x1={330} x2={1590} y1={942} y2={942} stroke="rgba(244,239,230,.6)" strokeWidth={3} />
        {la && <T x={580} y={1010} s={42} serif fill="#D9D6CE" o={prog(f, c[0], c[0] + 12)}>{la}</T>}{lb && <T x={1240} y={1010} s={42} serif fill="#D9D6CE" o={prog(f, c[1], c[1] + 12)}>{lb}</T>}</Svg>
        <At x={580} y={940 - Math.max(6, H * r) - 80} center><Big at={c[0]} size={100} unit="crore">₹{a}</Big></At>
        <div style={{ position: "absolute", right: 850, top: 260, textAlign: "right" }}><Rise at={c[2] + 4}><Count to={b} from={a} at={c[2]} dur={34} suf="crore" size={160} color={C.hero} style={{ textShadow: SH, whiteSpace: "nowrap" }} /></Rise></div>
      </ExitWrap>
    </AbsoluteFill>
  );
};

/* ₹18 of every ₹100. c: [100, 18] — a ₹100 coin grid, 18 light up. */
export const Of100: React.FC<P & { n: number; bg: string; big: string; lab?: string; rest?: string; hotColor?: string }> = ({ c, n, bg, big, lab, hotColor = C.hero, rest = "rgba(244,239,230,.5)" }) => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill><Bg src={bg} dim={0.64} blur={5} />
      <ExitWrap><Svg>{Array.from({ length: 100 }).map((_, i) => { const x = 250 + (i % 10) * 78, y = 190 + Math.floor(i / 10) * 78; const p = prog(f, c[0] + i * 0.25, c[0] + 10 + i * 0.25); const on = i < n ? prog(f, c[1] + i * (18 / n) , c[1] + 8 + i * (18 / n)) : 0; return <circle key={i} cx={x} cy={y} r={(26 + on * 5) * p} fill={on > 0.5 ? hotColor : rest} />; })}</Svg>
        <At x={1180} y={380}><Big at={c[1]} size={250} color={hotColor} mode="slam">{big}</Big>{lab && <Rise at={c[1] + 10}><Lab size={52}>{lab}</Lab></Rise>}</At></ExitWrap>
    </AbsoluteFill>
  );
};

/* The date. */
export const DateHit: React.FC<P & { a: string; b: string; bg: string }> = ({ c, a, b, bg }) => (
  <AbsoluteFill><Bg src={bg} dim={0.45} blur={0} /><Rain amount={160} opacity={0.35} />
    <ExitWrap><At x={960} y={540} center><div style={{ display: "flex", gap: 44, alignItems: "baseline" }}><Big at={c[1]} size={230} mode="flip">{b}</Big><Big at={c[0]} size={110} color="#D9D6CE" mode="rise">{a}</Big></div></At></ExitWrap>
  </AbsoluteFill>
);
/* RBI tower, Yes Bank named. */
export const RbiShot: React.FC<P> = ({ c }) => (
  <AbsoluteFill><Still src="brand/photo-rbi-tower.jpg" z0={1.02} z1={1.12} fy={0.2} pos="50% 25%" dim={0} /><Side s="right" a={0.55} />
    <ExitWrap><At x={1180} y={480}><LG n="yesbank" at={c[0]} w={560} /></At></ExitWrap></AbsoluteFill>
);

/* PhonePe stands on one pillar: Yes Bank. The pillar drops. c: [pp, yes, fall, ppFall] */
export const Pillar: React.FC<P> = ({ c }) => {
  const f = useCurrentFrame(); const y = prog(f, c[1], c[1] + 18), d = prog(f, c[2], c[2] + 22, E.in), q = prog(f, c[3], c[3] + 18, E.in);
  return (
    <AbsoluteFill><Bg src="server-b-1085656.mp4" dim={0.6 + d * 0.2} blur={5} />
      <AbsoluteFill style={{ transform: `translateY(${d * 700}px) rotate(${d * 7}deg)`, transformOrigin: "50% 100%" }}>
        <Svg><defs><linearGradient id="pl" x1="0" x2="1"><stop offset="0" stopColor="#1B2FB8" /><stop offset=".45" stopColor="#3C55F0" /><stop offset="1" stopColor="#14238C" /></linearGradient></defs>
          <rect x={760} y={1080 - 560 * y} width={400} height={600} fill="url(#pl)" /><rect x={725} y={1080 - 590 * y} width={470} height={44} rx={6} fill="#4C64F5" /></Svg>
        <At x={960} y={1080 - 330 * y} center><LG n="yesbank" at={c[1] + 4} w={330} /></At>
      </AbsoluteFill>
      <At x={960} y={400 - (1 - y) * 0 + q * 900} center style={{ filter: `grayscale(${d}) brightness(${1 - d * 0.4})`, rotate: `${q * 24}deg` }}><LG n="phonepe-icon" at={c[0]} w={230} /></At>
    </AbsoluteFill>
  );
};

/* 24 hours of nothing. c: [start, 24] */
export const Clock24: React.FC<P> = ({ c }) => {
  const f = useCurrentFrame(); const p = prog(f, c[0], c[1] + 14, E.soft); const len = 2 * Math.PI * 300;
  return (
    <AbsoluteFill><Bg src="shops-night-41335575.mp4" dim={0.62} blur={4} />
      <ExitWrap><Svg><circle cx={960} cy={540} r={300} fill="none" stroke="rgba(244,239,230,.2)" strokeWidth={16} /><circle cx={960} cy={540} r={300} fill="none" stroke={C.loss} strokeWidth={16} strokeDasharray={`${len * p} ${len}`} transform="rotate(-90 960 540)" />
        {Array.from({ length: 24 }).map((_, i) => <line key={i} x1={960} y1={270} x2={960} y2={i % 6 ? 284 : 300} stroke={C.text} strokeWidth={5} transform={`rotate(${i * 15} 960 540)`} opacity={0.7} />)}</Svg>
        <At x={960} y={540} center><div style={{ ...numStyle(250, C.text), textShadow: SH }}>{Math.round(24 * p)}</div><Lab>hours offline</Lab></At></ExitWrap>
    </AbsoluteFill>
  );
};

/* A lit street of shops loses its lights. c: [off] */
export const LightsOut: React.FC<P & { bg: string; from?: number }> = ({ c, bg, from }) => {
  const f = useCurrentFrame(); const flick = f > c[0] && f < c[0] + 9 ? (f % 3 === 0 ? 0.75 : 0.2) : f >= c[0] + 9 ? 0.86 : 0;
  return <AbsoluteFill><Bg src={bg} dim={0} blur={0} from={from} /><AbsoluteFill style={{ background: `rgba(3,4,8,${flick})` }} /></AbsoluteFill>;
};

/* Three founders, names only (no free-licence photos exist). */
export const Names: React.FC<P> = ({ c }) => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill><Bg src="blr-31627580.mp4" dim={0.35} blur={0} from={4} /><Side s="left" a={0.8} />
      <ExitWrap><At x={140} y={300}>{["Sameer Nigam", "Rahul Chari", "Burzin Engineer"].map((n, i) => <Big key={n} at={c[i]} size={118} mode="slide" style={{ marginBottom: 40 }} color={f > c[i] + 28 && i < 2 ? "#D9D6CE" : C.text}>{n}</Big>)}</At>
        <At x={1500} y={540} center><LG n="phonepe-icon" at={2} w={300} /></At></ExitWrap>
    </AbsoluteFill>
  );
};

/* Company inside company inside company. c: [2015, flip, walmart, ppToo] */
export const Nest: React.FC<P> = ({ c }) => {
  const f = useCurrentFrame(); const a = prog(f, c[1], c[1] + 24, E.inOut), b = prog(f, c[2], c[2] + 26, E.inOut);
  const yr = f < c[1] - 12 ? "2015" : f < c[2] - 60 ? "2016" : "2018"; const s = 1 - a * 0.12 - b * 0.2;
  return (
    <AbsoluteFill><Bg src={f < c[2] - 12 ? "blr-auto-16177442.mp4" : "usa-mall-16186329.mp4"} dim={0.6} blur={4} />
      <ExitWrap>
        <Svg><g transform={`translate(1130 540) scale(${s})`}>
          <circle r={600 * b} fill="#0053E2" opacity={0.88 * Math.min(1, b * 2)} /><circle r={390 * a} fill="#123A78" opacity={0.96 * Math.min(1, a * 2)} stroke="#F8D000" strokeWidth={6 * a} /></g></Svg>
        <At x={1130} y={540 + 60 * s * a} center><LG n="phonepe-icon" at={c[0]} w={300 * s} /></At>
        <At x={1130} y={540 - 235 * s} center><LG n="flipkart" at={c[1] + 8} w={330 * s} /></At>
        <At x={1130} y={540 - 490 * s} center><LG n="walmart" at={c[2] + 8} w={130 * s} /></At>
        <At x={130} y={450}><Big key={yr} at={yr === "2015" ? c[0] : yr === "2016" ? c[1] - 12 : c[2] - 60} size={190} color={C.hero} mode="flip">{yr}</Big></At>
      </ExitWrap>
    </AbsoluteFill>
  );
};

/* Walmart's share. c: [pct] */
export const WalShare: React.FC<P> = ({ c }) => {
  const f = useCurrentFrame(); const p = prog(f, c[0], c[0] + 30); const len = 2 * Math.PI * 230;
  return (
    <AbsoluteFill><Still src="brand/photo-walmart.jpg" dim={0.4} pos="50% 55%" z1={1.15} />
      <ExitWrap><Svg><circle cx={960} cy={540} r={300} fill="rgba(6,8,12,.55)" /><circle cx={960} cy={540} r={230} fill="none" stroke="rgba(244,239,230,.25)" strokeWidth={56} /><circle cx={960} cy={540} r={230} fill="none" stroke="#FFC220" strokeWidth={56} strokeDasharray={`${len * 0.73 * p} ${len}`} transform="rotate(-90 960 540)" /></Svg>
        <At x={960} y={510} center><Big at={c[0]} size={118}>70%+</Big></At><At x={960} y={630} center><LG n="walmart" at={c[0] + 20} w={84} /></At></ExitWrap>
    </AbsoluteFill>
  );
};

/* Red years turn into a green half-year. c: [loss, profit] */
export const ProfitFlip: React.FC<P> = ({ c }) => {
  const f = useCurrentFrame(); const dn = prog(f, c[0], c[0] + 24, E.inOut), up = prog(f, c[1], c[1] + 22, E.inOut);
  return (
    <AbsoluteFill><Bg src="sunrise-38868485.mp4" dim={0.5} blur={2} />
      <ExitWrap><Svg><line x1={200} x2={1720} y1={470} y2={470} stroke="rgba(244,239,230,.6)" strokeWidth={3} />
        <rect x={420} y={472} width={200} height={470 * dn} fill={C.loss} opacity={1 - up * 0.45} /><rect x={1200} y={470 - 34 * up} width={200} height={34 * up} fill={C.gain} />
        <T x={650} y={910} s={46} serif a="start" fill="#D9D6CE" o={dn}>last year</T><T x={1300} y={545} s={46} serif fill="#D9D6CE" o={up}>these 6 months</T></Svg>
        <At x={650} y={730}><Big at={c[0] + 8} size={110} color={C.loss} unit="crore">−₹2,800</Big></At>
        <At x={1300} y={310} center><Rise at={c[1]}><Count to={201} at={c[1]} dur={24} pre="+₹" suf="crore" size={190} color={C.gain} style={{ textShadow: SH, whiteSpace: "nowrap" }} /></Rise></At></ExitWrap>
    </AbsoluteFill>
  );
};

/* Three levers over three real scenes: up, down, off. c: [loans, ads, pincode, off] */
export const Levers: React.FC<P> = ({ c }) => {
  const f = useCurrentFrame(); const k = f < c[1] - 6 ? 0 : f < c[2] - 6 ? 1 : 2; const off = prog(f, c[3], c[3] + 10); const ad = prog(f, c[1] + 4, c[1] + 34, E.inOut);
  return (
    <AbsoluteFill>{k === 0 ? <Bg src="ipl:hands-count-notes-15534764.mp4" dim={0.3} blur={0} /> : k === 1 ? <Bg src="ipl:tv-wall-7687807.mp4" dim={0.1 + ad * 0.72} blur={0} /> : <Bg src="boxes-37208839.mp4" dim={0.35 + off * 0.45} blur={0} />}
      {k !== 1 && <Side s="right" a={0.75} />}
      <ExitWrap>
        {k === 0 && <At x={1130} y={440}><Rise at={c[0] - 8}><Count from={370} to={900} at={c[0]} dur={26} suf="crore" size={170} color={C.gain} style={{ textShadow: SH, whiteSpace: "nowrap" }} /></Rise></At>}
        {k === 2 && <At x={1330} y={540} center><div style={{ position: "relative" }}><Big at={c[2]} size={170} color={off > 0.5 ? C.textDim : C.text}>Pincode</Big><div style={{ position: "absolute", left: -20, top: 88, height: 14, width: `${off * 106}%`, background: C.loss }} /></div></At>}
      </ExitWrap>
    </AbsoluteFill>
  );
};

/* The new fee: over ₹2,000, 0.4%; ₹5,000 -> ₹20. c: [2000, 0.4, 5000, 20] */
export const FeeRule: React.FC<P> = ({ c }) => {
  const f = useCurrentFrame(); const s = prog(f, c[2] - 12, c[2] + 2, E.inOut);
  return (
    <AbsoluteFill><Bg src={"shop-cloth-41360579.mp4"} dim={0.55} blur={3} />
      <ExitWrap>
        <AbsoluteFill style={{ opacity: 1 - s, transform: `translateY(${-s * 80}px)` }}><At x={960} y={420} center><div style={{ display: "flex", gap: 50, alignItems: "baseline" }}><Big at={c[0]} size={170}>₹2,000+</Big><Big at={c[1]} size={240} color={C.hero} mode="slam">0.4%</Big></div></At></AbsoluteFill>
        <At x={960} y={400} center><div style={{ display: "flex", gap: 40, alignItems: "baseline" }}><Big at={c[2]} size={170}>₹5,000</Big><Big at={c[2] + 22} size={120} color="#D9D6CE" mode="slide">× 0.4%</Big></div></At>
        <At x={960} y={690} center><Big at={c[3]} size={290} color={C.hero} mode="drop">= ₹20</Big></At>
      </ExitWrap>
    </AbsoluteFill>
  );
};

/* Which payments stay free: a line at ₹2,000. c: [2000, small] */
export const FreeZone: React.FC<P> = ({ c }) => {
  const f = useCurrentFrame(); const pays = [120, 40, 760, 1450, 300, 90, 1900, 620, 210, 1100, 2600, 480];
  return (
    <AbsoluteFill><Bg src="veg-pack-38617561.mp4" dim={0.55} blur={3} />
      <ExitWrap><Svg>
        <line x1={220} x2={220 + 1480 * prog(f, 0, 20)} y1={330} y2={330} stroke={C.hero} strokeWidth={6} strokeDasharray="22 14" /><T x={220} y={300} s={76} a="start" fill={C.hero}>₹2,000</T>
        {pays.map((v, i) => { const p = prog(f, 6 + i * 4, 24 + i * 4); const H = (v / 2000) * 570 * p; const over = v > 2000; return <g key={i}><rect x={240 + i * 122} y={900 - H} width={78} height={H} rx={5} fill={over ? C.loss : C.gain} opacity={over ? 0.9 : 0.85} />{f > c[0] + i * 2 && !over && <T x={279 + i * 122} y={885 - H} s={34} fill={C.gain}>₹0</T>}</g>; })}
        <line x1={210} x2={1720} y1={902} y2={902} stroke="rgba(244,239,230,.6)" strokeWidth={3} /></Svg></ExitWrap>
    </AbsoluteFill>
  );
};

/* 15 October, then it is lifted off the calendar. c: [date, postponed] */
export const Postpone: React.FC<P> = ({ c }) => {
  const f = useCurrentFrame(); const p = prog(f, c[1], c[1] + 26, E.in);
  return (
    <AbsoluteFill><Bg src="paper-stack-19494262.mp4" dim={0.55} blur={3} />
      <At x={960} y={540} center><div style={{ transform: `translate(${p * 900}px, ${-p * 260}px) rotate(${p * 28}deg)` }}><Big at={c[0]} size={330} color={C.hero} mode="flip">15</Big><Rise at={c[0] - 6}><Lab size={80} color={C.text}>October</Lab></Rise></div></At>
      <At x={960} y={540} center><Big at={c[1] + 18} size={300} color="#D9D6CE" mode="rise">?</Big></At>
    </AbsoluteFill>
  );
};

/* A scary forward on WhatsApp, rejected. c: [msg, no] */
export const FakeMsg: React.FC<P> = ({ c }) => {
  const f = useCurrentFrame(); const p = prog(f, c[0], c[0] + 12), x = prog(f, c[1], c[1] + 10);
  return (
    <Phone zoom={1.3}>
      <div style={{ position: "absolute", inset: 0, background: "#E9DFD3" }}><div style={{ height: 104, background: "#0B7A64", color: "#fff", padding: "54px 20px 0", fontSize: 22, fontWeight: 700 }}>Family group</div>
        <div style={{ margin: "40px 16px", padding: 20, background: "#fff", borderRadius: 14, opacity: p, transform: `scale(${0.8 + 0.2 * p})`, transformOrigin: "0 0", boxShadow: "0 2px 6px rgba(0,0,0,.2)" }}>
          <div style={{ fontSize: 16, fontStyle: "italic", color: "#8A8A8A" }}>Forwarded many times</div><div style={{ fontSize: 25, fontWeight: 700, marginTop: 10, lineHeight: 1.3 }}>From tomorrow every UPI payment has a charge!!</div></div>
        <svg width={348} height={400} style={{ position: "absolute", top: 110, left: 0 }}><g stroke={C.loss} strokeWidth={20} strokeLinecap="round" opacity={x}><line x1={70} y1={50} x2={70 + 210 * x} y2={50 + 210 * x} /><line x1={280} y1={50} x2={280 - 210 * x} y2={50 + 210 * x} /></g></svg></div>
    </Phone>
  );
};

/* 30% limit line; PhonePe is over it. c: [30, pp, 40] */
export const Cap30: React.FC<P> = ({ c }) => {
  const f = useCurrentFrame(); const g = prog(f, c[1], c[2] + 16, E.inOut); const H = 700 * 0.45 * 2 * 0.98; const line = 900 - 700 * 0.3 * 2;
  const over = g * H > 420;
  return (
    <AbsoluteFill><Bg src="jam-night-33960206.mp4" dim={0.4} blur={3} />
      <ExitWrap><Svg>
        <rect x={840} y={900 - H * g} width={240} height={H * g} rx={6} fill={PURPLE} />{over && <rect x={840} y={900 - H * g} width={240} height={H * g - 420} rx={6} fill={C.loss} />}
        <line x1={960 - 700 * prog(f, c[0], c[0] + 22)} x2={960 + 700 * prog(f, c[0], c[0] + 22)} y1={line} y2={line} stroke={C.hero} strokeWidth={8} strokeDasharray="26 16" /><line x1={260} x2={1660} y1={902} y2={902} stroke="rgba(244,239,230,.6)" strokeWidth={3} /></Svg>
        <At x={270} y={line - 170}><Big at={c[0]} size={150} color={C.hero}>30%</Big></At><At x={1140} y={250}><Big at={c[2]} size={170} color={C.text} mode="slam">40%+</Big></At>
        <At x={960} y={830} center><LG n="phonepe" at={c[1]} w={210} /></At></ExitWrap>
    </AbsoluteFill>
  );
};

/* Same recharge, two totals. c: [own app, compare] */
export const TwoTotals: React.FC<P> = ({ c }) => {
  const f = useCurrentFrame(); const k = prog(f, c[1], c[1] + 12);
  return (
    <AbsoluteFill><Bg src="couple-phone-4326784.mp4" dim={0.6} blur={4} />
      <ExitWrap><At x={560} y={520} center><Lab size={56}>payment app</Lab><Big at={2} size={220} color={k > 0.5 ? "#B9B4AA" : C.text}>₹301</Big></At>
        <At x={1360} y={520} center><Rise at={c[0]}><Lab size={56}>company's own app</Lab></Rise><Big at={c[0]} size={220 + k * 40} color={C.gain} mode="slide">₹299</Big></At>
        <Svg><line x1={960} x2={960} y1={540 - 170 * prog(f, c[0], c[0] + 14)} y2={540 + 170 * prog(f, c[0], c[0] + 14)} stroke="rgba(244,239,230,.4)" strokeWidth={3} /></Svg></ExitWrap>
    </AbsoluteFill>
  );
};

/* What you get vs what you repay; the gap is the cost. c: [get, repay, gap] */
export const GetRepay: React.FC<P> = ({ c }) => {
  const f = useCurrentFrame(); const a = prog(f, c[0], c[0] + 22, E.inOut), b = prog(f, c[1], c[1] + 26, E.inOut), g = prog(f, c[2], c[2] + 14);
  return (
    <AbsoluteFill><Bg src="calc-b-7593891.mp4" dim={0.62} blur={4} />
      <ExitWrap><Svg>
        <rect x={280} y={330} width={1000 * a} height={130} rx={8} fill={C.gain} /><rect x={280} y={600} width={1330 * b} height={130} rx={8} fill={C.text} opacity={0.92} />
        <rect x={1280} y={600} width={330 * (b > 0.99 ? 1 : 0)} height={130} rx={8} fill={C.loss} opacity={g} />
        <line x1={1280} x2={1280} y1={330} y2={330 + 400 * g} stroke={C.text} strokeWidth={4} strokeDasharray="10 10" />
        <T x={280} y={305} s={54} serif a="start" o={a}>you get</T><T x={280} y={575} s={54} serif a="start" o={b}>you repay</T>
        <T x={1445} y={820} s={76} fill={C.loss} o={g}>real cost</T></Svg></ExitWrap>
    </AbsoluteFill>
  );
};

/* UPI PIN pad. receive: PIN not needed. pay: digits go in, money leaves. c: [a, b] */
export const PinPad: React.FC<P & { mode: "receive" | "pay" }> = ({ c, mode }) => {
  const f = useCurrentFrame(); const n = mode === "pay" ? Math.max(0, Math.min(4, Math.floor((f - c[0]) / 6) + 1)) : 0; const x = mode === "receive" ? prog(f, c[1], c[1] + 10) : 0; const out = mode === "pay" ? prog(f, c[1], c[1] + 40, E.inOut) : 0;
  return (
    <AbsoluteFill><Phone zoom={1.24}>
      <div style={{ height: 100, background: "#16264F", color: "#fff", fontSize: 21, fontWeight: 700, padding: "56px 20px 0" }}>UPI PIN</div>
      <div style={{ display: "flex", justifyContent: "center", gap: 26, padding: "90px 0 70px" }}>{[0, 1, 2, 3].map((i) => <div key={i} style={{ width: 24, height: 24, borderRadius: 12, border: "3px solid #16264F", background: i < n ? "#16264F" : "transparent" }} />)}</div>
      <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr 1fr", rowGap: 26, textAlign: "center", fontSize: 38, fontWeight: 600, color: "#16264F" }}>{[1, 2, 3, 4, 5, 6, 7, 8, 9, "", 0, "✓"].map((k, i) => <div key={i}>{k}</div>)}</div>
      {x > 0 && <div style={{ position: "absolute", inset: 0, background: `rgba(120,15,12,${0.55 * x})` }}><svg width={348} height={732}><g stroke="#fff" strokeWidth={24} strokeLinecap="round" opacity={x}><line x1={84} y1={270} x2={84 + 180 * x} y2={270 + 180 * x} /><line x1={264} y1={270} x2={264 - 180 * x} y2={270 + 180 * x} /></g></svg></div>}
    </Phone>
      <ExitWrap>{mode === "receive" ? <At x={1190} y={390}><Big at={c[0]} size={150} color={C.gain} mode="slide">+ ₹</Big><Rise at={c[0] + 6}><Lab size={60}>receiving money</Lab></Rise></At>
        : <><Svg>{[0, 1, 2, 3, 4].map((i) => { const t = Math.max(0, Math.min(1, out * 1.6 - i * 0.14)); return t > 0 && t < 1 ? <Coin key={i} x={900 + 1050 * t} y={560 - 60 * Math.sin(t * 3)} r={44} color={C.loss} /> : null; })}</Svg><At x={1190} y={300}><Big at={c[1]} size={210} color={C.loss} mode="slide">− ₹</Big></At></>}</ExitWrap>
    </AbsoluteFill>
  );
};

/* Unknown caller; the red button is pressed. c: [press] */
export const CallCut: React.FC<P> = ({ c }) => {
  const f = useCurrentFrame(); const p = prog(f, c[0], c[0] + 7), end = f > c[0] + 12; const pulse = (f % 30) / 30;
  return (
    <Phone zoom={1.3}><div style={{ position: "absolute", inset: 0, background: end ? "#1A1A20" : "linear-gradient(180deg,#26324D,#10131C)", color: "#fff", textAlign: "center" }}>
      <div style={{ paddingTop: 130, fontSize: 32, fontWeight: 700 }}>Unknown number</div><div style={{ fontSize: 20, opacity: 0.7, marginTop: 10 }}>{end ? "Call ended" : "00:42"}</div>
      <svg width={348} height={440} style={{ position: "absolute", left: 0, bottom: 0 }}><circle cx={174} cy={270} r={58 + (end ? 0 : pulse * 34)} fill={C.loss} opacity={end ? 0 : 0.35 * (1 - pulse)} /><g transform={`translate(174 270) scale(${1 - p * 0.14 + (end ? 0.14 : 0)})`} opacity={end ? 0.35 : 1}><circle r={58} fill={C.loss} /><path d="M -32 8 q 0 -24 32 -24 q 32 0 32 24 l -4 8 l -16 -4 l -2 -12 q -10 -3 -20 0 l -2 12 l -16 4 Z" fill="#fff" /></g></svg></div></Phone>
  );
};

/* Channel name, on her words. */
export const EndName: React.FC<P & { bg: string }> = ({ c, bg }) => (
  <AbsoluteFill><Bg src={bg} dim={0.45} blur={2} /><ExitWrap><At x={960} y={540} center><Big at={c[0]} size={150}>Business <span style={{ fontFamily: theme.fonts.serif, fontStyle: "italic", fontWeight: 400, color: C.hero }}>with</span> Yamini</Big></At></ExitWrap></AbsoluteFill>
);
