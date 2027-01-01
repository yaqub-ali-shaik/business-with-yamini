// Part A: hook, how UPI works, why it is free, customer side, speaker.
import React from "react";
import { AbsoluteFill, Img, interpolate, random, staticFile, useCurrentFrame } from "remotion";
import { theme, inr } from "../lib/theme";
import { ExitWrap, clamp, prog, numStyle } from "../lib/fx";
import { Count, Rise, Until } from "../lib/kit";
import { At, Bg, Big, Btn, C, Coin, L, LG, Lab, PPHead, PURPLE, Phone, SH, Side, Still, Svg, T, along } from "./kit";
type P = { c: number[] };
const E = theme.ease;

/* Logo over a real scene. */
export const LogoOver: React.FC<P & { logo: string; bg: string; w?: number; dim?: number; from?: number; y?: number }> = ({ c, logo, bg, w = 620, dim = 0.45, from, y = 540 }) => (
  <AbsoluteFill><Bg src={bg} dim={dim} blur={2} from={from} /><ExitWrap><At x={960} y={y} center><LG n={logo} at={c[0]} w={w} /></At></ExitWrap></AbsoluteFill>
);

/* One number over a real scene. */
export const NumOver: React.FC<P & { bg: string; txt?: string; unit?: string; to?: number; pre?: string; suf?: string; lab?: string; mode?: any; color?: string; size?: number; pos?: "left" | "right" | "bottom"; dim?: number; from?: number }> = ({ c, bg, txt, unit, to, pre = "₹", suf, lab, mode = "rise", color = C.hero, size = 210, pos = "right", dim = 0.12, from }) => (
  <AbsoluteFill>
    <Bg src={bg} dim={dim} blur={0} from={from} />
    <Side s={pos} a={0.8} />
    <ExitWrap>
      <div style={{ position: "absolute", ...(pos === "left" ? { left: 130, top: 400 } : pos === "right" ? { right: 130, top: 400, textAlign: "right" } : { left: 0, right: 0, bottom: 110, textAlign: "center" }) }}>
        {to !== undefined ? <Rise at={c[0] - 4}><Count to={to} at={c[0]} dur={26} pre={pre} suf={suf} size={size} color={color} style={{ textShadow: SH, whiteSpace: "nowrap" }} /></Rise>
          : <Big at={c[0]} size={size} color={color} mode={mode} unit={unit}>{txt}</Big>}
        {lab && <Rise at={c[0] + 8}><Lab style={{ marginTop: 14 }}>{lab}</Lab></Rise>}
      </div>
    </ExitWrap>
  </AbsoluteFill>
);

/* Hook: sending money on the phone. c: [fee, ten, tenThousand] */
export const PaySend: React.FC<P> = ({ c }) => {
  const f = useCurrentFrame();
  const amt = f < c[1] ? 500 : f < c[2] ? 10 : interpolate(f, [c[2], c[2] + 16], [10, 10000], { ...clamp, easing: E.out });
  return (
    <AbsoluteFill>
      <Phone>
        <PPHead title="Send money" />
        <div style={{ textAlign: "center", paddingTop: 58 }}>
          <div style={{ width: 84, height: 84, borderRadius: 42, margin: "0 auto", background: "#EDE4FA", color: "#5F259F", fontSize: 38, fontWeight: 700, lineHeight: "84px" }}>R</div>
          <div style={{ fontSize: 21, marginTop: 14, color: "#5B5670" }}>To Ravi</div>
          <div style={{ fontSize: 66, fontWeight: 800, marginTop: 44, letterSpacing: "-0.03em" }}>₹{inr(amt)}</div>
        </div>
        <Btn>PAY</Btn>
      </Phone>
      <ExitWrap>
        <At x={1130} y={330}><Rise at={c[0] - 10}><Lab size={54}>PhonePe takes</Lab></Rise><Big at={c[0]} size={330} color={C.hero} mode="slam">₹0</Big></At>
      </ExitWrap>
    </AbsoluteFill>
  );
};

/* April..September fill up, total lands, then one day. c: [months, total, perDay] */
export const SixMonths: React.FC<P & { total: number; unit?: string; day?: string; bg: string; color?: string; lab?: string }> = ({ c, total, unit = "crore", day, bg, color = C.hero, lab = "revenue · 6 months" }) => {
  const f = useCurrentFrame();
  const M = ["Apr", "May", "Jun", "Jul", "Aug", "Sep"];
  const up = day ? prog(f, c[2] - 8, c[2] + 10, E.inOut) : 0;
  return (
    <AbsoluteFill><Bg src={bg} dim={0.58} blur={3} />
      <ExitWrap>
        <AbsoluteFill style={{ transform: `translateY(${-up * 150}px) scale(${1 - up * 0.18})` }}>
          <At x={960} y={400} center><Rise at={c[1] - 6}><Count to={total} at={c[1] - 4} dur={30} size={250} color={color} suf={unit} style={{ textShadow: SH, whiteSpace: "nowrap" }} /></Rise><Rise at={c[1] + 10}><Lab>{lab}</Lab></Rise></At>
          <Svg>{M.map((m, i) => { const p = prog(f, c[0] + i * 5, c[0] + i * 5 + 14); const x = 420 + i * 190; return <g key={m} opacity={p}><rect x={x} y={700} width={150 * p} height={10} rx={5} fill={color} /><T x={x + 75} y={764} s={40} serif fill="#D9D6CE">{m}</T></g>; })}</Svg>
        </AbsoluteFill>
        {day && <At x={960} y={850} center><Big at={c[2]} size={170} mode="rise">{day}<span style={{ fontSize: 74, fontWeight: 600 }}> crore / day</span></Big></At>}
      </ExitWrap>
    </AbsoluteFill>
  );
};

/* The payment speaker on a shop counter, sound rings leave the grille. */
export const Speaker: React.FC<P & { amount?: string; lab?: string; free?: boolean; z0?: number; z1?: number }> = ({ c, amount, lab, z0 = 1.02, z1 = 1.12 }) => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill><Still src="scenes/soundbox-clean.jpg" z0={z0} z1={z1} fx={0.33} fy={0.55} />
      <Svg>{[0, 1, 2, 3].map((i) => { const t = (f - c[0] - i * 9) / 34; return t > 0 && t < 1 ? <path key={i} d={`M ${890 + t * 260} ${580 - 110 - t * 150} Q ${960 + t * 340} 580 ${890 + t * 260} ${580 + 110 + t * 150}`} fill="none" stroke={C.hero} strokeWidth={9 * (1 - t) + 2} strokeLinecap="round" opacity={(1 - t) * 0.9} /> : null; })}</Svg>
      <ExitWrap>{amount && <At x={1230} y={440}><Big at={c[0] + 6} size={190} color={C.hero} mode="slide">{amount}</Big>{lab && <Rise at={c[0] + 14}><Lab>{lab}</Lab></Rise>}</At>}</ExitWrap>
    </AbsoluteFill>
  );
};

/* Tea shop: people think money goes through PhonePe; it goes bank to bank. c: [wrong, cross, right] */
export const MoneyRoute: React.FC<P> = ({ c }) => {
  const f = useCurrentFrame();
  const w = prog(f, c[0], c[0] + 24, E.inOut), x = prog(f, c[1], c[1] + 10), r = prog(f, c[2], c[2] + 26, E.inOut);
  const A: [number, number] = [380, 700], B: [number, number] = [1540, 700], M: [number, number] = [960, 260];
  const [cx, cy] = along([[470, 632], M, [1450, 632]], ((f - c[0]) % 70) / 60);
  return (
    <AbsoluteFill><Bg src="scenes/teastall-clean.jpg" dim={0.72} blur={10} />
      <ExitWrap>
        <Svg>
          <g opacity={1 - x * 0.75}>
            <path d={`M 480 625 L 880 312 M 1040 312 L 1440 625`} fill="none" stroke={x > 0.3 ? C.loss : "#D9D6CE"} strokeWidth={6} strokeDasharray="4 18" strokeLinecap="round" pathLength={undefined} opacity={w} />
            {f > c[0] + 10 && f < c[1] && <Coin x={cx} y={cy} r={34} />}
          </g>
          {x > 0 && <g stroke={C.loss} strokeWidth={16} strokeLinecap="round" opacity={x * (1 - r * 0.7)}><line x1={890} y1={190} x2={890 + 140 * x} y2={190 + 140 * x} /><line x1={1030} y1={190} x2={1030 - 140 * x} y2={190 + 140 * x} /></g>}
          {r > 0 && <line x1={A[0] + 110} y1={A[1]} x2={A[0] + 110 + (B[0] - A[0] - 220) * r} y2={A[1]} stroke={C.hero} strokeWidth={10} strokeLinecap="round" />}
          {f > c[2] + 20 && [0, 1, 2].map((i) => { const t = (((f - c[2] - 20) + i * 22) % 66) / 66; return <Coin key={i} x={490 + 940 * t} y={700} r={32} o={Math.min(1, t * 8, (1 - t) * 8)} />; })}
          {[A, B].map((p, i) => <g key={i} opacity={prog(f, 4 + i * 6, 20 + i * 6)} transform={`translate(${p[0]} ${p[1]})`} fill={C.text} style={{ filter: "drop-shadow(0 8px 20px rgba(0,0,0,.7))" }}>
            <path d="M -78 -28 L 0 -78 L 78 -28 Z" /><rect x={-66} y={-18} width={18} height={62} /><rect x={-24} y={-18} width={18} height={62} /><rect x={18} y={-18} width={18} height={62} /><rect x={48} y={-18} width={18} height={62} /><rect x={-80} y={52} width={160} height={16} /></g>)}
          <T x={A[0]} y={835} s={46} serif>your bank</T><T x={B[0]} y={835} s={46} serif>shop's bank</T>
        </Svg>
        <At x={960} y={260} center style={{ opacity: 1 - x * 0.55 }}><LG n="phonepe-icon" at={c[0] - 14} w={170} /></At>
      </ExitWrap>
    </AbsoluteFill>
  );
};

/* The apps are vehicles on the UPI road: logos ride over real traffic. */
export const RoadApps: React.FC<P> = ({ c }) => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill><Bg src="flyover-night-31153703.mp4" dim={0.3} blur={0} />
      <ExitWrap>{["phonepe", "gpay", "paytm"].map((n, i) => {
        const p = prog(f, c[i], c[i] + 26); const dx = (1 - p) * -900 + (f - c[i]) * 0.9;
        return <div key={n} style={{ position: "absolute", left: 250 + i * 520 + dx, top: 700 - i * 210, opacity: Math.min(1, p * 2), filter: `blur(${(1 - p) * 12}px)` }}><Img src={L(n)} style={{ width: 400, filter: "drop-shadow(0 10px 30px rgba(0,0,0,.9))" }} /></div>;
      })}</ExitWrap>
    </AbsoluteFill>
  );
};

/* 45% of all UPI, then "1 of every 2". c: [45, two, one] */
export const Share45: React.FC<P> = ({ c }) => {
  const f = useCurrentFrame();
  const p = prog(f, c[0], c[0] + 34, E.out), q = prog(f, c[1], c[1] + 16, E.inOut), on = prog(f, c[2], c[2] + 12);
  const R = 250, len = 2 * Math.PI * R;
  return (
    <AbsoluteFill><Bg src="crowd-cross-30279182.mp4" dim={0.6} blur={4} />
      <ExitWrap>
        <AbsoluteFill style={{ opacity: 1 - q, transform: `scale(${1 - q * 0.1})` }}>
          <Svg><circle cx={960} cy={540} r={R} fill="none" stroke="rgba(244,239,230,.22)" strokeWidth={54} /><circle cx={960} cy={540} r={R} fill="none" stroke={PURPLE} strokeWidth={54} strokeDasharray={`${len * 0.45 * p} ${len}`} transform="rotate(-90 960 540)" /></Svg>
          <At x={960} y={520} center><div style={{ ...numStyle(150, C.text), textShadow: SH }}>{Math.round(45 * p)}%</div></At>
          <At x={960} y={625} center><LG n="phonepe" at={c[0] + 10} w={230} /></At>
        </AbsoluteFill>
        <AbsoluteFill style={{ opacity: q }}>
          {[0, 1].map((i) => { const a = i === 1 ? on : 0; return (
            <div key={i} style={{ position: "absolute", left: 470 + i * 540, top: 300, width: 440, height: 440, borderRadius: 220, transform: `scale(${0.8 + 0.2 * prog(f, c[1] + i * 8, c[1] + 18 + i * 8)}) rotateY(${a * 180}deg)`, background: a > 0.5 ? "#5F259F" : C.hero, boxShadow: "inset 0 0 0 16px rgba(0,0,0,.14), 0 30px 60px rgba(0,0,0,.55)", display: "flex", alignItems: "center", justifyContent: "center" }}>
              {a > 0.5 ? <Img src={L("phonepe-icon")} style={{ width: 330, transform: "scaleX(-1)" }} /> : <span style={{ ...numStyle(230, "#3A2600") }}>₹</span>}
            </div>); })}
        </AbsoluteFill>
      </ExitWrap>
    </AbsoluteFill>
  );
};

/* Shop fee drops to zero in 2020. c: [year, zero] */
export const FeeZero: React.FC<P> = ({ c }) => {
  const f = useCurrentFrame(); const p = prog(f, c[1], c[1] + 14, E.inOut);
  return (
    <AbsoluteFill><Bg src="ipl:india-govt-20794145.mp4" dim={0.3} blur={0} /><Side s="right" a={0.8} />
      <ExitWrap>
        <At x={1130} y={250}><Big at={c[0]} size={120} mode="drop">2020</Big></At>
        <At x={1130} y={430}><Rise at={c[0] + 8}><Lab size={54}>UPI shop fee</Lab></Rise>
          <div style={{ position: "relative", height: 300 }}>
            <div style={{ ...numStyle(260, C.loss), position: "absolute", opacity: prog(f, c[0] + 10, c[0] + 22) * (1 - p), transform: `translateY(${p * 120}px)`, textShadow: SH }}>%</div>
            <div style={{ ...numStyle(300, C.hero), position: "absolute", opacity: p, transform: `translateY(${(1 - p) * -120}px)`, textShadow: SH }}>0</div>
          </div></At>
      </ExitWrap>
    </AbsoluteFill>
  );
};

/* Processing cost of one payment: ₹2 comes off ₹800. c: [800, 2] */
export const CostSlice: React.FC<P> = ({ c }) => {
  const f = useCurrentFrame(); const s = prog(f, c[1], c[1] + 20, E.inOut);
  return (
    <AbsoluteFill><Bg src="cash-shop-18541849.mp4" dim={0.5} blur={2} />
      <ExitWrap>
        <At x={300} y={350}><Big at={c[0]} size={200} mode="rise">₹800</Big><Rise at={c[0] + 8}><Lab>one shop payment</Lab></Rise></At>
        <Svg><rect x={300} y={690} width={1220 * prog(f, c[0], c[0] + 24)} height={46} rx={6} fill={C.text} opacity={0.92} />
          <rect x={1520 + s * 70} y={690 + s * 10} width={16} height={46} rx={4} fill={C.loss} opacity={prog(f, c[0] + 20, c[0] + 28)} /></Svg>
        <At x={1390} y={390}><Big at={c[1]} size={180} color={C.loss} mode="slide">₹2</Big><Rise at={c[1] + 8}><Lab>cost to process</Lab></Rise></At>
      </ExitWrap>
    </AbsoluteFill>
  );
};

/* Loss years keep sinking, then the number. c: [years, number] */
export const LossYears: React.FC<P> = ({ c }) => {
  const f = useCurrentFrame(); const d = prog(f, c[1], c[1] + 34, E.inOut);
  return (
    <AbsoluteFill><Bg src="market-red-38209367.mp4" dim={0.5} blur={3} />
      <ExitWrap>
        <Svg><line x1={960 - 760 * prog(f, 0, 20)} x2={960 + 760 * prog(f, 0, 20)} y1={330} y2={330} stroke={C.text} strokeWidth={4} /><T x={1720} y={310} s={52} a="end" o={prog(f, 6, 18)}>₹0</T>
          <rect x={290} y={332} width={210} height={560 * d} fill={C.loss} /></Svg>
        <At x={395} y={235} center><LG n="phonepe" at={c[0] - 6} w={330} /></At>
        <At x={600} y={400 + 220 * d}><Rise at={c[1] - 2}><Count to={2800} at={c[1]} dur={34} pre="−₹" suf="crore" size={220} color={C.loss} style={{ textShadow: SH, whiteSpace: "nowrap" }} /></Rise><Rise at={c[1] + 12}><Lab>loss · last financial year</Lab></Rise></At>
      </ExitWrap>
    </AbsoluteFill>
  );
};

/* Walk down the aisle to the milk; UPI logo lands on the milk fridge. */
export const MilkAisle: React.FC<P & { upi?: boolean }> = ({ c, upi }) => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill><Still src="scenes/milk-clean.jpg" z0={upi ? 1.75 : 1.0} z1={upi ? 2.0 : 1.75} fx={0.5} fy={0.42} dim={upi ? 0.12 : 0} />
      {upi && <><AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 42%, rgba(6,8,12,.72) 0%, transparent 42%)", opacity: prog(f, c[0], c[0] + 12) }} /><At x={960} y={450} center><LG n="upi" at={c[0]} w={520} /></At></>}
    </AbsoluteFill>
  );
};

/* Commission in, platform fee in: two streams into PhonePe. c: [company, commission, us, fee] */
export const TwoStreams: React.FC<P> = ({ c }) => {
  const f = useCurrentFrame();
  const st = (at: number, y: number, dir: 1 | -1) => f > at ? [0, 1, 2].map((i) => { const t = (((f - at) + i * 18) % 54) / 54; const x0 = dir === 1 ? 460 : 1460; return <Coin key={`${y}${i}${dir}`} x={x0 + (960 - x0) * t * 0.8} y={y} r={dir === 1 ? 36 : 24} o={Math.min(1, t * 6, (1 - t) * 6)} />; }) : null;
  return (
    <AbsoluteFill><Bg src="blr-31627580.mp4" dim={0.62} blur={5} />
      <ExitWrap>
        <Svg>{st(c[1], 540, 1)}{st(c[3], 540, -1)}
          <T x={330} y={525} s={62} o={prog(f, c[0], c[0] + 14)}>Company</T><T x={330} y={590} s={46} serif fill={C.hero} o={prog(f, c[1], c[1] + 14)}>commission</T>
          <T x={1590} y={525} s={62} o={prog(f, c[2], c[2] + 14)}>You</T><T x={1590} y={590} s={46} serif fill={C.hero} o={prog(f, c[3], c[3] + 14)}>platform fee</T></Svg>
        <At x={960} y={540} center><LG n="phonepe-icon" at={c[0]} w={230} /></At>
      </ExitWrap>
    </AbsoluteFill>
  );
};

/* Recharge bill on the phone; the small fee line. c: [fee, dismiss] tip: highlights fee line, shows a cheaper total */
export const RechargeBill: React.FC<P & { tip?: boolean }> = ({ c, tip }) => {
  const f = useCurrentFrame(); const p = prog(f, c[0], c[0] + 12); const g = tip ? prog(f, c[1], c[1] + 10) : p;
  const Row = ({ a, b, o = 1, hot = 0 }: any) => <div style={{ display: "flex", justifyContent: "space-between", padding: "15px 14px", margin: "0 8px", fontSize: 21, opacity: o, background: `rgba(242,190,74,${hot * 0.45})`, fontWeight: hot ? 700 : 500 }}><span>{a}</span><span>{b}</span></div>;
  return (
    <AbsoluteFill>
      <Phone zoom={tip ? 1.3 : 1.2}>
        <PPHead title="Recharge" />
        <div style={{ padding: "34px 0 12px", textAlign: "center", fontSize: 23, fontWeight: 700 }}>Mobile recharge</div>
        <Row a="Plan" b="₹299" /><Row a="Platform fee" b="₹2" o={tip ? 1 : p} hot={g} />
        <div style={{ height: 1, background: "#DDD6EA", margin: "10px 20px" }} />
        <div style={{ display: "flex", justifyContent: "space-between", padding: "10px 22px", fontSize: 30, fontWeight: 800 }}><span>Total</span><span>₹{tip || p > 0.5 ? 301 : 299}</span></div>
        <Btn>PAY</Btn>
      </Phone>
      <ExitWrap><At x={1180} y={400}><Big at={tip ? c[1] : c[0]} size={250} color={C.hero} mode={tip ? "flip" : "slam"}>+₹2</Big></At></ExitWrap>
    </AbsoluteFill>
  );
};

/* ₹2,700 crore ÷ 6 months ÷ 26 crore people = ₹17. c: [total, div, ans] */
export const PerHead: React.FC<P> = ({ c }) => (
  <AbsoluteFill><Bg src="ipl:indian-notes-4112699.mp4" dim={0.6} blur={4} />
    <ExitWrap>
      <At x={960} y={280} center><Rise at={c[0] - 4}><Count to={2700} at={c[0]} dur={26} suf="crore" size={190} style={{ textShadow: SH, whiteSpace: "nowrap" }} /></Rise></At>
      <At x={960} y={490} center><div style={{ display: "flex", gap: 70, alignItems: "baseline" }}><Big at={c[1]} size={92} mode="slide">÷ 6 <span style={{ fontWeight: 500, fontSize: 56 }}>months</span></Big><Big at={c[1] + 14} size={92} mode="slide">÷ 26 crore <span style={{ fontWeight: 500, fontSize: 56 }}>people</span></Big></div></At>
      <At x={960} y={770} center><Big at={c[2]} size={290} color={C.hero} mode="slam">₹17</Big><Rise at={c[2] + 10}><Lab>per person · per month</Lab></Rise></At>
    </ExitWrap>
  </AbsoluteFill>
);

/* ₹17 × 26 crore people. Dots multiply into a crowd. c: [mult, ans] */
export const Multiply: React.FC<P> = ({ c }) => {
  const f = useCurrentFrame(); const n = Math.round(620 * prog(f, c[0], c[0] + 60, E.inOut));
  return (
    <AbsoluteFill><Bg src="crowd-dense-31485217.mp4" dim={0.55} blur={2} from={5} />
      <Svg>{Array.from({ length: n }).map((_, i) => { const a = i * 2.39996, r = 21 * Math.sqrt(i); const x = 960 + Math.cos(a) * r * 1.75, y = 540 + Math.sin(a) * r; return <circle key={i} cx={x} cy={y} r={6 + random(`d${i}`) * 3} fill={C.hero} opacity={0.42} />; })}</Svg>
      <ExitWrap><AbsoluteFill style={{ background: "radial-gradient(ellipse at center, rgba(6,8,12,.86), transparent 62%)" }} />
        <At x={960} y={410} center><div style={{ display: "flex", gap: 36 }}><Big at={2} size={130} mode="rise">₹17</Big><Big at={c[0]} size={130} mode="slide">× 26 crore</Big></div></At>
        <At x={960} y={620} center><Rise at={c[1]}><Count to={442} at={c[1]} dur={24} suf="crore / month" size={180} color={C.hero} style={{ textShadow: SH, whiteSpace: "nowrap" }} /></Rise></At>
      </ExitWrap>
    </AbsoluteFill>
  );
};

/* Fake screenshot: "Payment successful" that cracks into FAKE. c: [fake] */
export const FakeShot: React.FC<P> = ({ c }) => {
  const f = useCurrentFrame(); const p = prog(f, c[0], c[0] + 10);
  return (
    <Phone zoom={1.28}>
      <div style={{ position: "absolute", inset: 0, background: p > 0.5 ? "#5A1512" : "#13864B", color: "#fff", textAlign: "center", paddingTop: 170 }}>
        <svg width={130} height={130} viewBox="0 0 130 130"><circle cx={65} cy={65} r={62} fill="rgba(255,255,255,.18)" />{p > 0.5 ? <path d="M 42 42 L 88 88 M 88 42 L 42 88" stroke="#fff" strokeWidth={11} strokeLinecap="round" /> : <path d="M 36 68 L 57 88 L 95 46" fill="none" stroke="#fff" strokeWidth={11} strokeLinecap="round" />}</svg>
        <div style={{ fontSize: 26, fontWeight: 700, marginTop: 26, textDecoration: p > 0.5 ? "line-through" : "none" }}>Payment successful</div>
        <div style={{ fontSize: 62, fontWeight: 800, marginTop: 24, textDecoration: p > 0.5 ? "line-through" : "none" }}>₹500</div>
      </div>
    </Phone>
  );
};

/* Speaker rent. c: [rent, 50, 100] */
export const RentTag: React.FC<P> = ({ c }) => (
  <AbsoluteFill><Still src="scenes/soundbox-clean.jpg" z0={1.12} z1={1.2} fx={0.2} fy={0.55} />
    <Side s="right" a={0.7} />
    <ExitWrap><At x={1000} y={330}><Rise at={c[0]}><Lab size={56}>rent · every month</Lab></Rise>
      <div style={{ display: "flex", alignItems: "baseline", gap: 26, marginTop: 20 }}><Big at={c[1]} size={200} color={C.hero} mode="drop">₹50</Big><Big at={c[2]} size={110} mode="slide">to ₹100+</Big></div></At></ExitWrap>
  </AbsoluteFill>
);

/* Machines spread over India's shops at night. c: [spread, number] */
export const Machines: React.FC<P> = ({ c }) => {
  const f = useCurrentFrame(); const n = Math.round(420 * prog(f, c[0], c[0] + 110, E.inOut));
  return (
    <AbsoluteFill><Bg src="ipl:hyd-night-30739577.mp4" dim={0.25} blur={0} />
      <Svg>{Array.from({ length: n }).map((_, i) => { const x = random(`mx${i}`) * 1920, y = 80 + random(`my${i}`) * 960; const b = 0.5 + 0.5 * Math.sin(f / 9 + i); return <g key={i}><circle cx={x} cy={y} r={15} fill={PURPLE} opacity={0.18 + 0.2 * b} /><circle cx={x} cy={y} r={5} fill="#D9C6FF" /></g>; })}</Svg>
      <ExitWrap><AbsoluteFill style={{ background: "radial-gradient(ellipse at center, rgba(6,8,12,.8), transparent 60%)", opacity: prog(f, c[1] - 10, c[1] + 6) }} />
        <At x={960} y={540} center><Rise at={c[1] - 4}><Count to={90} at={c[1]} dur={24} pre="" suf="lakh machines" size={210} color={C.text} style={{ textShadow: SH, whiteSpace: "nowrap" }} /></Rise></At></ExitWrap>
    </AbsoluteFill>
  );
};

/* 90 lakh × ₹50 = ₹45 crore. c: [90, 50, 45] */
export const RentMath: React.FC<P> = ({ c }) => (
  <AbsoluteFill><Bg src="bazaar-lights-29614667.mp4" dim={0.55} blur={3} />
    <ExitWrap>
      <At x={960} y={380} center><div style={{ display: "flex", gap: 40 }}><Big at={c[0]} size={140}>90 lakh</Big><Big at={c[1]} size={140} mode="slide">× ₹50</Big></div></At>
      <At x={960} y={650} center><Rise at={c[2] - 4}><Count to={45} at={c[2]} dur={22} suf="crore / month" size={250} color={C.hero} style={{ textShadow: SH, whiteSpace: "nowrap" }} /></Rise></At>
    </ExitWrap>
  </AbsoluteFill>
);
export { interpolate };
