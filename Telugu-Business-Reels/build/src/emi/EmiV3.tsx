// Reel 12 v3: real 3D scenes (Blender, public/emi/bg3.mp4) carry the reel; the math is laid on top ONLY on the math lines.
import React from 'react';
import {AbsoluteFill, Audio, Img, interpolate, OffthreadVideo, Sequence, staticFile} from 'remotion';
import {At, Big, clamp, Counter, DrawLine, Enter, f, Finish, Fonts, rupee, Tag, theme, useRamp, useSpring, useT} from './kit';

const C = theme.colors;
export const EMI3_TOTAL = 43.92;

/** soft dark falloff behind the numbers so they read on any scene (no box, no card) */
const Scrim: React.FC<{y: number; h?: number; dur: number; strength?: number}> = ({y, h = 900, dur, strength = 0.62}) => {
  const t = useT();
  const o = Math.min(interpolate(t, [0, 0.3], [0, 1], clamp), interpolate(t, [dur - 0.25, dur], [1, 0], clamp));
  return <AbsoluteFill style={{opacity: o, background: `radial-gradient(ellipse 85% ${h / 2}px at 50% ${y}px, rgba(8,6,4,${strength}), transparent 100%)`}} />;
};

/** whole overlay fades out at its end */
const Out: React.FC<{dur: number; children: React.ReactNode}> = ({dur, children}) => {
  const t = useT();
  const o = interpolate(t, [dur - 0.22, dur], [1, 0], {...clamp, easing: theme.ease.in});
  return <AbsoluteFill style={{opacity: o}}>{children}</AbsoluteFill>;
};

/* 0.40-3.10  hook: the 0% claim flips to the hidden interest on "ఉంటుంది" (2.28) */
const M1: React.FC = () => {
  const t = useT();
  const tag = useSpring(0.0, 'bouncy');
  const flip = interpolate(t, [1.82, 2.1], [0, 180], {...clamp, easing: theme.ease.inOut});
  const back = flip > 90;
  return (
    <Out dur={2.7}>
      <Scrim y={430} h={700} dur={2.7} strength={0.45} />
      <At y={430}>
        <div style={{opacity: tag, transform: `perspective(900px) rotateX(${flip}deg) scale(${0.6 + 0.4 * tag})`}}>
          {back ? (
            <div style={{transform: 'rotateX(180deg)', display: 'flex', flexDirection: 'column', alignItems: 'center'}}>
              <Big size={170} color={C.cost} glow>+₹1,500</Big><Tag color={C.text} style={{marginTop: 14}}>interest</Tag>
            </div>
          ) : (
            <div style={{display: 'flex', flexDirection: 'column', alignItems: 'center'}}>
              <Big size={210} color={C.save} glow>0%</Big><Tag color={C.text} style={{marginTop: 10}}>interest</Tag>
            </div>
          )}
        </div>
      </At>
    </Out>
  );
};

/* 5.40-8.80  RBI: real photo, 0% slams on "zero" (7.40), struck on "ఇవ్వలేవు" (8.38) */
const M2: React.FC = () => {
  const t = useT();
  const z = interpolate(t, [0, 3.4], [1.0, 1.14], {...clamp, easing: theme.ease.inOut});
  const pin = interpolate(t, [0, 0.2], [0, 1], clamp);
  const slam = useSpring(1.98, 'heavy');
  const strike = useRamp(2.95, 3.2, 'out');
  return (
    <AbsoluteFill style={{opacity: pin}}>
      <AbsoluteFill style={{overflow: 'hidden'}}>
        <Img src={staticFile('emi/rbi.jpg')} style={{position: 'absolute', height: 1920, left: '50%', transform: `translateX(-50%) scale(${z})`,
          filter: 'saturate(1.05) contrast(1.08) brightness(0.85)'}} />
      </AbsoluteFill>
      <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(13,10,7,0.6), transparent 35%, transparent 62%, rgba(13,10,7,0.85))'}} />
      <At y={1640}><Enter at={0.2}><Tag size={32} color={C.text}>Reserve Bank of India · Mumbai</Tag></Enter></At>
      <At y={520}>
        <div style={{position: 'relative', opacity: slam, transform: `scale(${2.4 - 1.4 * slam})`, filter: `blur(${(1 - slam) * 12}px)`}}>
          <Big size={300} color={strike > 0.5 ? C.dim : C.gold} glow={strike < 0.5}>0%</Big>
          <div style={{position: 'absolute', left: -30, top: '50%', height: 22, width: `${strike * 112}%`, background: C.cost, borderRadius: 11,
            transform: 'rotate(-10deg)', transformOrigin: 'left center', boxShadow: `0 0 30px ${C.cost}aa`}} />
        </div>
        <Enter at={2.2}><Tag size={38} color={C.text} style={{marginTop: 20}}>interest loan</Tag></Enter>
      </At>
    </AbsoluteFill>
  );
};

/* 8.95-11.55  ₹30,000 ÷ 6 = ₹5,000 a month (over the counter shot) */
const M3: React.FC = () => (
  <Out dur={2.6}>
    <Scrim y={400} h={760} dur={2.6} />
    <At y={300}><Counter a={0.0} b={0.8} from={0} to={30000} size={140} /></At>
    <At y={440}><Enter at={0.95} cfg="snappy"><Big size={90} color={C.text} style={{opacity: 0.85}}>÷ 6 months</Big></Enter></At>
    <At y={590}><Enter at={1.55} cfg="bouncy"><Big size={150} color={C.gold} glow>₹5,000<span style={{fontSize: 56, color: C.text}}> /month</span></Big></Enter></At>
  </Out>
);

/* 12.70-13.70  the bank adds interest: +₹1,500 drops onto the bank */
const M4: React.FC = () => {
  const p = useSpring(0, 'heavy');
  return (
    <Out dur={1.0}>
      <Scrim y={420} h={560} dur={1.0} strength={0.5} />
      <At y={420}>
        <div style={{opacity: p, transform: `translateY(${(1 - p) * -220}px) scale(${1.3 - 0.3 * p})`}}>
          <Big size={170} color={C.cost} glow>+ ₹1,500</Big>
        </div>
        <Enter at={0.2}><Tag color={C.text} style={{marginTop: 12}}>bank interest</Tag></Enter>
      </At>
    </Out>
  );
};

/* 13.70-20.70  the ledger over the keeper: 30,000 + 1,500 ... seller's −1,500 (17.50) ... they cancel (18.0-18.4) = 30,000,
   and the result rides into the wide street shot ("same price") */
const M5: React.FC = () => {
  const t = useT();
  const L = (s: number) => s - 13.70;
  const neg = useSpring(L(17.45), 'snappy');
  const meet = useRamp(L(17.95), L(18.35), 'inOut');
  const flash = interpolate(t, [L(18.3), L(18.42), L(18.6)], [0, 1, 0], clamp);
  const total = t < L(17.95) ? 31500 : interpolate(t, [L(18.05), L(18.45)], [31500, 30000], {...clamp, easing: theme.ease.out});
  const done = t > L(18.4);
  const rowsOut = interpolate(t, [L(18.62), L(18.85)], [1, 0], clamp); // when the street shot starts, only the total stays
  const slide = interpolate(t, [L(18.62), L(19.0)], [0, 1], {...clamp, easing: theme.ease.inOut});
  return (
    <Out dur={7.0}>
      <Scrim y={420 + 260 * slide} h={760} dur={7.0} />
      <div style={{opacity: rowsOut}}>
        <At y={190}><Enter at={0}><Big size={110}>₹30,000</Big></Enter></At>
        <At x={540 - 150 * meet} y={330 + 70 * meet}>
          <Enter at={0.1}><div style={{opacity: 1 - meet}}><Big size={96} color={C.cost} glow>+ ₹1,500</Big></div></Enter>
        </At>
        <At x={540 + 150 * meet} y={460 - 60 * meet}>
          <div style={{opacity: neg * (1 - meet), transform: `translateX(${(1 - neg) * 300}px)`}}><Big size={96} color={C.save} glow>− ₹1,500</Big></div>
        </At>
        <At y={400}><div style={{width: 360, height: 360, borderRadius: '50%', border: `6px solid ${C.gold}`, opacity: flash, transform: `scale(${0.4 + flash})`}} /></At>
        <DrawLine x1={300} y1={545} x2={780} y2={545} a={0.2} b={0.5} color="rgba(246,239,230,0.45)" />
      </div>
      <At y={640 + 40 * slide}><Big size={150 + 30 * slide} color={done ? C.gold : C.text} glow={done}>{rupee(total)}</Big></At>
    </Out>
  );
};

/* 23.30-26.84  ₹1,500 × 18% = ₹270 over the bill (18 at 23.88, మీరే 25.14) */
const M7: React.FC = () => {
  const L = (s: number) => s - 23.30;
  const p18 = useSpring(L(23.86), 'heavy');
  return (
    <Out dur={3.54}>
      <Scrim y={420} h={820} dur={3.54} strength={0.7} />
      <At y={230}><Enter at={0}><Big size={120}>₹1,500</Big></Enter></At>
      <At y={390}>
        <div style={{opacity: p18, transform: `scale(${2.4 - 1.4 * p18})`, filter: `blur(${(1 - p18) * 12}px)`}}><Big size={150} color={C.gold} glow>× 18%</Big></div>
        <Enter at={L(24.6)}><Tag color={C.gold} style={{marginTop: 8}}>GST</Tag></Enter>
      </At>
      <DrawLine x1={300} y1={540} x2={780} y2={540} a={L(24.9)} b={L(25.2)} color="rgba(246,239,230,0.5)" />
      <At y={650}><Enter at={L(25.0)}><Counter a={L(25.0)} b={L(25.6)} from={0} to={270} size={170} color={C.cost} prefix="+ " /></Enter></At>
    </Out>
  );
};

/* 27.10-28.50  processing fee as the card goes in */
const M8: React.FC = () => {
  const s = useSpring(0.15, 'heavy');
  return (
    <Out dur={1.4}>
      <Scrim y={420} h={560} dur={1.4} strength={0.5} />
      <At y={400}>
        <div style={{opacity: s, transform: `scale(${1.9 - 0.9 * s}) rotate(${-6 + 2 * s}deg)`}}><Big size={180} color={C.cost} glow>+ ₹199</Big></div>
        <Enter at={0.4}><Tag color={C.text} style={{marginTop: 14}}>processing fee</Tag></Enter>
      </At>
    </Out>
  );
};

/* 28.80-33.76  cash buyer gets the discount (30.30); EMI buyer doesn't (31.44 / 32.02) */
const M9: React.FC = () => {
  const t = useT();
  const L = (s: number) => s - 28.80;
  const r1 = useSpring(L(30.5), 'bouncy');
  const away = interpolate(t, [L(31.2), L(31.6)], [0, 1], {...clamp, easing: theme.ease.inOut});
  const b = useSpring(L(31.7), 'smooth');
  const strike = useRamp(L(32.05), L(32.35), 'out');
  const more = useSpring(L(32.8), 'snappy');
  return (
    <Out dur={4.96}>
      <Scrim y={380} h={760} dur={4.96} />
      {/* cash: slides off to the left as the camera trucks to the EMI buyer */}
      <AbsoluteFill style={{transform: `translateX(${-900 * away}px)`, opacity: 1 - away}}>
        <At y={210}><Enter at={0}><Tag size={36} color={C.text}>cash</Tag></Enter></At>
        <At y={320}><Enter at={0.15}><Big size={110}>₹30,000 <span style={{color: C.save}}>− ₹1,500</span></Big></Enter></At>
        <At y={470}><div style={{opacity: r1, transform: `scale(${0.6 + 0.4 * r1})`}}><Big size={150} color={C.save} glow>₹28,500</Big></div></At>
      </AbsoluteFill>
      <AbsoluteFill style={{transform: `translateX(${900 * (1 - b)}px)`, opacity: b}}>
        <At y={210}><Tag size={36} color={C.text}>no cost EMI</Tag></At>
        <At y={320}>
          <Big size={110}>₹30,000 <span style={{position: 'relative', color: strike > 0.5 ? C.dim : C.save}}>− ₹1,500
            <span style={{position: 'absolute', left: -10, top: '52%', height: 14, width: `${strike * 108}%`, background: C.cost, borderRadius: 7}} /></span></Big>
        </At>
        <At y={470}><Big size={150}>₹30,000</Big></At>
        <At y={610}><div style={{opacity: more, transform: `translateY(${(1 - more) * 30}px)`}}><Big size={96} color={C.cost} glow>₹1,500 more</Big></div></At>
      </AbsoluteFill>
    </Out>
  );
};

/* 36.20-40.0  the real bill adds up on "interest (36.38), GST (36.98), processing fee (37.78)" */
const M10: React.FC = () => {
  const t = useT();
  const L = (s: number) => s - 36.20;
  const total = interpolate(t, [L(36.98), L(37.35), L(37.78), L(38.2)], [30000, 30270, 30270, 30469], {...clamp, easing: theme.ease.out});
  const done = t > L(38.2);
  const rows = [{n: 'interest − discount', v: '₹0', at: 36.38, c: C.text}, {n: 'GST', v: '+₹270', at: 36.98, c: C.cost}, {n: 'fee', v: '+₹199', at: 37.78, c: C.cost}];
  return (
    <Out dur={3.8}>
      <Scrim y={420} h={860} dur={3.8} strength={0.7} />
      {rows.map((r, i) => {
        const p = useSpring(L(r.at), 'bouncy');
        return (
          <div key={r.n} style={{position: 'absolute', left: 0, right: 0, top: 160 + i * 110, display: 'flex', justifyContent: 'center', gap: 30,
            opacity: Math.min(1, p), transform: `translateY(${(1 - p) * 30}px)`}}>
            <Tag size={34} color={C.text} style={{width: 470, textAlign: 'right', alignSelf: 'center', letterSpacing: '0.12em'}}>{r.n}</Tag>
            <Big size={80} color={r.c} style={{width: 270}}>{r.v}</Big>
          </div>
        );
      })}
      <DrawLine x1={260} y1={510} x2={820} y2={510} a={0.0} b={0.4} color="rgba(246,239,230,0.5)" />
      <At y={630}><Big size={190} color={done ? C.gold : C.text} glow={done}>{rupee(total)}</Big></At>
    </Out>
  );
};

const OVERLAYS: [number, number, React.FC][] = [
  [0.40, 3.10, M1], [5.40, 8.80, M2], [8.95, 11.55, M3], [12.70, 13.70, M4], [13.70, 20.70, M5],
  [23.30, 26.84, M7], [27.10, 28.50, M8], [28.80, 33.76, M9], [36.20, 40.0, M10],
];

export const EmiV3: React.FC = () => (
  <AbsoluteFill style={{background: C.bg}}>
    <Fonts />
    <OffthreadVideo src={staticFile('emi/bg3.mp4')} muted />
    {OVERLAYS.map(([a, b, M], i) => (
      <Sequence key={i} from={f(a)} durationInFrames={f(b) - f(a)}><M /></Sequence>
    ))}
    <Finish />
    <Audio src={staticFile('emi/r12.wav')} />
  </AbsoluteFill>
);
