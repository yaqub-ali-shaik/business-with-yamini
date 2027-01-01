// Reel 12 v2: No cost EMI, math-led motion graphics. Times are the voice's word times (blender/audio/emi/r12_words.json).
import React from 'react';
import {AbsoluteFill, Audio, Img, interpolate, Sequence, staticFile, useCurrentFrame} from 'remotion';
import {At, BgMesh, Big, clamp, Counter, DrawLine, Enter, f, Finish, Fonts, rupee, SceneWrap, Tag, theme, useRamp, useSpring, useT} from './kit';

const C = theme.colors;
export const EMI_TOTAL = 43.92;
// scene cuts (seconds)
const CUT = [0, 3.10, 5.40, 8.80, 11.60, 18.60, 21.06, 22.80, 26.84, 28.50, 33.76, 40.0, EMI_TOTAL];

/* 0.00 - 3.10  "No cost EMI లో interest నిజంగా ఉండదా? ఉంటుంది." */
const Hook: React.FC = () => {
  const t = useT();
  const ph = useSpring(0, 'smooth');
  const float = Math.sin(t * 2.1) * 10;
  const flip = interpolate(t, [2.22, 2.5], [0, 180], {...clamp, easing: theme.ease.inOut});
  const showBack = flip > 90;
  const tag = useSpring(0.55, 'bouncy');
  return (
    <SceneWrap dur={3.10} push={0.06}>
      <At y={640}>
        <Img src={staticFile('emi/phone_front.png')} style={{width: 1000, opacity: ph, transform: `translateY(${(1 - ph) * 120 + float}px) scale(${0.85 + 0.15 * ph})`}} />
      </At>
      <At y={1560}>
        <Enter at={0.25}><Big size={150} color={C.text} style={{opacity: 0.9}}>{rupee(30000)}</Big></Enter>
      </At>
      <At x={540} y={1260}>
        <div style={{transform: `perspective(900px) rotateX(${flip}deg) scale(${0.6 + 0.4 * tag})`, opacity: tag}}>
          {showBack ? (
            <div style={{transform: 'rotateX(180deg)', display: 'flex', flexDirection: 'column', alignItems: 'center'}}>
              <Big size={130} color={C.cost} glow>+₹1,500</Big>
              <Tag color={C.cost} style={{marginTop: 14}}>interest</Tag>
            </div>
          ) : (
            <div style={{display: 'flex', flexDirection: 'column', alignItems: 'center'}}>
              <Big size={190} color={C.save}>0%</Big>
              <Tag color={C.save} style={{marginTop: 10}}>interest</Tag>
            </div>
          )}
        </div>
      </At>
    </SceneWrap>
  );
};

/* 3.10 - 5.40  "ఎవరు pay చేస్తారు అనేదే అసలు matter." */
const WhoPays: React.FC = () => {
  const t = useT();
  const who = [{n: 'You', x: 210}, {n: 'Bank', x: 540}, {n: 'Seller', x: 870}];
  // a spotlight hops across the three while she asks
  const spot = interpolate(t, [0.35, 0.95, 1.55, 2.1], [0, 1, 2, 1], {...clamp, easing: theme.ease.inOut});
  return (
    <SceneWrap dur={2.30}>
      <At y={600}><Enter at={0} from={0.7} cfg="snappy"><Big size={200} color={C.cost} glow>₹1,500</Big></Enter></At>
      {who.map((w, i) => <DrawLine key={w.n} x1={540} y1={720} x2={w.x} y2={1080} a={0.15 + i * 0.08} b={0.6 + i * 0.08} />)}
      {who.map((w, i) => {
        const lit = Math.max(0, 1 - Math.abs(spot - i));
        return (
          <At key={w.n} x={w.x} y={1170}>
            <Enter at={0.3 + i * 0.1}>
              <div style={{width: 150, height: 150, borderRadius: '50%', margin: '0 auto 26px', background: `radial-gradient(circle at 35% 30%, ${C.text}, #6d6156)`,
                opacity: 0.35 + 0.65 * lit, boxShadow: lit > 0.5 ? `0 0 60px ${C.gold}88` : 'none'}} />
              <Tag size={40} color={lit > 0.5 ? C.gold : C.dim}>{w.n}</Tag>
            </Enter>
          </At>
        );
      })}
      <At y={1480}><Enter at={0.5}><Big size={260} color={C.text} style={{opacity: 0.12}}>?</Big></Enter></At>
    </SceneWrap>
  );
};

/* 5.40 - 8.80  "RBI rules ప్రకారం banks zero interest loan ఇవ్వలేవు." (0 at 7.40, ఇవ్వలేవు 8.38) */
const Rbi: React.FC = () => {
  const t = useT();
  const z = interpolate(t, [0, 3.4], [1.0, 1.14], {...clamp, easing: theme.ease.inOut});
  const pan = interpolate(t, [0, 3.4], [0, -40], {...clamp, easing: theme.ease.inOut});
  const slam = useSpring(2.0, 'heavy');
  const strike = useRamp(2.9, 3.15, 'out');
  return (
    <SceneWrap dur={3.40} push={0}>
      <AbsoluteFill style={{overflow: 'hidden'}}>
        <Img src={staticFile('emi/rbi.jpg')} style={{position: 'absolute', height: 1920, left: '50%', transform: `translateX(calc(-50% + ${pan}px)) scale(${z})`, filter: 'saturate(1.05) contrast(1.08) brightness(0.82)'}} />
      </AbsoluteFill>
      <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(13,10,7,0.65), transparent 35%, transparent 60%, rgba(13,10,7,0.9))'}} />
      <At y={1690}><Enter at={0.2}><Tag size={34} color={C.text}>Reserve Bank of India · Mumbai</Tag></Enter></At>
      <At y={520}>
        <div style={{position: 'relative', opacity: slam, transform: `scale(${2.4 - 1.4 * slam})`, filter: `blur(${(1 - slam) * 12}px)`}}>
          <Big size={300} color={strike > 0.5 ? C.dim : C.gold} glow={strike < 0.5}>0%</Big>
          <div style={{position: 'absolute', left: -30, top: '50%', height: 22, width: `${strike * 112}%`, background: C.cost, borderRadius: 11,
            transform: 'rotate(-10deg)', transformOrigin: 'left center', boxShadow: `0 0 30px ${C.cost}aa`}} />
        </div>
        <Enter at={2.2}><Tag size={38} color={C.text} style={{marginTop: 20}}>interest loan</Tag></Enter>
      </At>
    </SceneWrap>
  );
};

/* 8.80 - 11.60  "So మీరు ఒక phone ని no cost EMI లో కొంటే," -> 30,000 ÷ 6 = 5,000 a month */
const Split6: React.FC = () => {
  const t = useT();
  const fill = (i: number) => interpolate(t, [1.75 + i * 0.12, 2.05 + i * 0.12], [0, 1], {...clamp, easing: theme.ease.out});
  return (
    <SceneWrap dur={2.80}>
      <At x={250} y={430}><Enter at={0} dy={-40}><Img src={staticFile('emi/phone_tilt.png')} style={{width: 560}} /></Enter></At>
      <At x={700} y={430}><Counter a={0.15} b={1.0} from={0} to={30000} size={130} /></At>
      <At y={830}><Enter at={1.55}><Tag size={44} color={C.text}>÷ 6 months</Tag></Enter></At>
      {Array.from({length: 6}).map((_, i) => (
        <div key={i} style={{position: 'absolute', left: 90 + i * 155, top: 960, width: 140, height: 300, borderRadius: 18, overflow: 'hidden',
          background: 'rgba(246,239,230,0.06)'}}>
          <div style={{position: 'absolute', bottom: 0, left: 0, right: 0, height: `${fill(i) * 100}%`,
            background: `linear-gradient(180deg, ${C.gold}, #b97a1c)`}} />
        </div>
      ))}
      <At y={1440}><Enter at={2.35} cfg="snappy"><Big size={150} color={C.gold} glow>₹5,000<span style={{fontSize: 60, color: C.dim}}> /month</span></Big></Enter></At>
    </SceneWrap>
  );
};

/* 11.60 - 18.60  bank adds interest (12.86), seller's discount (16.14-17.98), they cancel */
const Ledger: React.FC = () => {
  const t = useT();
  const L = (s: number) => s - 11.60;
  const bankDrop = useSpring(L(12.80), 'heavy');
  const ghost = useSpring(L(15.10), 'smooth');           // "అంతే amount": a copy appears
  const turn = useRamp(L(17.45), L(17.75), 'out');         // becomes a discount
  const meet = useRamp(L(17.95), L(18.35), 'inOut');       // both move in and cancel
  const flash = interpolate(t, [L(18.30), L(18.45), L(18.60)], [0, 1, 0], clamp);
  const total = t < L(17.95) ? interpolate(t, [L(12.95), L(13.5)], [30000, 31500], {...clamp, easing: theme.ease.out})
    : interpolate(t, [L(18.05), L(18.45)], [31500, 30000], {...clamp, easing: theme.ease.out});
  const discX = interpolate(ghost, [0, 1], [1200, 760]);
  return (
    <SceneWrap dur={7.0} push={0.03}>
      <At y={430}><Enter at={0}><Big size={150}>{rupee(30000)}</Big></Enter><Enter at={0.1}><Tag style={{marginTop: 16}}>phone</Tag></Enter></At>
      {/* + 1,500 from the bank: drops in from above */}
      <At x={540} y={t < L(17.95) ? 620 + 200 * bankDrop - 200 : 620 + 210 * meet}>
        <div style={{opacity: bankDrop * Math.max(0, 1 - meet * 1.6), transform: `scale(${1 - 0.5 * meet})`}}>
          <Big size={140} color={C.cost} glow>+ ₹1,500</Big>
          <Tag color={C.cost} style={{marginTop: 12, textAlign: 'center'}}>bank interest</Tag>
        </div>
      </At>
      {/* the same amount, from the brand / seller, turns into a discount */}
      {t > L(15.10) && t < L(17.4) ? (
        <At x={discX} y={1100}>
          <div style={{opacity: ghost}}>
            <Big size={140} color={C.text} style={{opacity: 0.55}}>₹1,500</Big>
            <Enter at={L(16.10)}><Tag color={C.text} style={{marginTop: 12}}>brand / seller</Tag></Enter>
          </div>
        </At>
      ) : null}
      {t >= L(17.4) ? (
        <At x={760 - 220 * turn} y={t < L(17.95) ? 1100 - 140 * turn : 960 - 130 * meet}>
          <div style={{opacity: Math.max(0, 1 - meet * 1.6), transform: `scale(${1 + 0.1 * turn - 0.5 * meet})`}}>
            <Big size={140} color={C.save} glow>− ₹1,500</Big>
            <Tag color={C.save} style={{marginTop: 12, textAlign: 'center'}}>discount</Tag>
          </div>
        </At>
      ) : null}
      {/* cancel flash */}
      <At y={830}><div style={{width: 520, height: 520, borderRadius: '50%', border: `6px solid ${C.gold}`, opacity: flash, transform: `scale(${0.4 + flash})`}} /></At>
      <DrawLine x1={160} y1={1330} x2={920} y2={1330} a={L(12.9)} b={L(13.3)} />
      <At y={1480}><Big size={170} color={t > L(18.3) ? C.gold : C.text} glow={t > L(18.3)}>{rupee(total)}</Big></At>
    </SceneWrap>
  );
};

/* 18.60 - 21.06  "Total చూస్తే same price లా కనిపిస్తుంది." */
const Same: React.FC = () => {
  const eq = useSpring(1.35, 'bouncy');
  return (
    <SceneWrap dur={2.46} push={0.05}>
      <At y={620}><Enter at={0}><Tag size={40}>price</Tag><Big size={170} style={{marginTop: 18}}>₹30,000</Big></Enter></At>
      <At y={960}><div style={{opacity: eq, transform: `scale(${0.4 + 0.6 * eq}) rotate(${(1 - eq) * -90}deg)`}}><Big size={200} color={C.gold} glow>=</Big></div></At>
      <At y={1300}><Enter at={0.5}><Big size={170}>₹30,000</Big><Tag size={40} style={{marginTop: 18}}>no cost EMI total</Tag></Enter></At>
    </SceneWrap>
  );
};

/* 21.06 - 22.80  "But ఇక్కడ ఒక చిన్న point ఉంది." a lens finds the interest still there */
const Lens: React.FC = () => {
  const t = useT();
  const mv = useRamp(0.1, 1.0, 'inOut');
  const lx = interpolate(mv, [0, 1], [180, 540]), ly = interpolate(mv, [0, 1], [1500, 960]);
  const zoom = interpolate(t, [1.0, 1.74], [1, 1.35], {...clamp, easing: theme.ease.in});
  const R = 260;
  const content = (sharp: boolean) => (
    <At y={960}>
      <Big size={190} color={sharp ? C.cost : C.text} glow={sharp} style={{opacity: sharp ? 1 : 0.1, filter: sharp ? 'none' : 'blur(6px)'}}>₹1,500</Big>
      <Tag color={sharp ? C.cost : C.dim} style={{marginTop: 14, opacity: sharp ? 1 : 0.2}}>interest</Tag>
    </At>
  );
  return (
    <SceneWrap dur={1.74} push={0}>
      <AbsoluteFill style={{transform: `scale(${zoom})`}}>
        {content(false)}
        <AbsoluteFill style={{clipPath: `circle(${R}px at ${lx}px ${ly}px)`}}>{content(true)}</AbsoluteFill>
        <div style={{position: 'absolute', left: lx - R, top: ly - R, width: R * 2, height: R * 2, borderRadius: '50%',
          border: `8px solid ${C.gold}`, boxShadow: `0 0 60px ${C.gold}55, inset 0 0 80px rgba(0,0,0,0.4)`}} />
      </AbsoluteFill>
    </SceneWrap>
  );
};

/* 22.80 - 26.84  "ఆ interest మీద eighteen percent GST మీరే pay చేయాలి." 18 at 23.88, మీరే 25.14 */
const Gst: React.FC = () => {
  const L = (s: number) => s - 22.80;
  const p18 = useSpring(L(23.86), 'heavy');
  return (
    <SceneWrap dur={4.04} push={0.04}>
      <At y={470}><Enter at={0.05}><Big size={150} color={C.text} style={{opacity: 0.85}}>₹1,500</Big><Tag style={{marginTop: 14}}>interest</Tag></Enter></At>
      <At y={800}>
        <div style={{opacity: p18, transform: `scale(${2.6 - 1.6 * p18})`, filter: `blur(${(1 - p18) * 14}px)`}}>
          <Big size={220} color={C.gold} glow>× 18%</Big>
        </div>
        <Enter at={L(24.6)}><Tag size={40} color={C.gold} style={{marginTop: 14}}>GST</Tag></Enter>
      </At>
      <DrawLine x1={180} y1={1030} x2={900} y2={1030} a={L(24.9)} b={L(25.2)} />
      <At y={1220}>{/* ₹270 counts up */}
        <Enter at={L(25.0)}><Counter a={L(25.0)} b={L(25.6)} from={0} to={270} size={230} color={C.cost} prefix="+ " /></Enter>
      </At>
      <At y={1450}><Enter at={L(25.3)} cfg="snappy"><Tag size={44} color={C.text}>you pay</Tag></Enter></At>
    </SceneWrap>
  );
};

/* 26.84 - 28.50  "చాలా cards processing fee కూడా వేస్తాయి." */
const Card: React.FC = () => {
  const t = useT();
  const inn = useSpring(0, 'smooth');
  const stamp = useSpring(0.5, 'heavy');
  const rotY = interpolate(inn, [0, 1], [55, -14]) + Math.sin(t * 2) * 3;
  return (
    <SceneWrap dur={1.66} push={0.05}>
      <At y={760}>
        <Img src={staticFile('emi/cardface.png')} style={{width: 820, borderRadius: 44, opacity: inn,
          transform: `perspective(1600px) translateX(${(1 - inn) * -700}px) rotateY(${rotY}deg) rotateX(14deg) rotateZ(-8deg)`,
          boxShadow: '0 60px 90px -20px rgba(0,0,0,0.7)'}} />
      </At>
      <At y={1330}>
        <div style={{opacity: stamp, transform: `scale(${1.9 - 0.9 * stamp}) rotate(${-6 + 2 * stamp}deg)`}}>
          <Big size={200} color={C.cost} glow>+ ₹199</Big>
        </div>
        <Enter at={0.7}><Tag size={38} color={C.cost} style={{marginTop: 16}}>processing fee</Tag></Enter>
      </At>
    </SceneWrap>
  );
};

/* 28.50 - 33.76  full payment gets the cash discount (30.3), EMI often doesn't (31.44 / 32.02) */
const Compare: React.FC = () => {
  const t = useT();
  const L = (s: number) => s - 28.50;
  const res1 = useSpring(L(30.55), 'bouncy');
  const strike = useRamp(L(32.0), L(32.3), 'out');
  const res2 = useSpring(L(32.4), 'snappy');
  const gap = useSpring(L(32.9), 'smooth');
  return (
    <SceneWrap dur={5.26} push={0.02}>
      <At y={330}><Enter at={L(28.55)}><Tag size={40} color={C.text}>pay in full</Tag></Enter></At>
      <At y={500}><Enter at={L(28.7)}><Big size={110}>₹30,000 <span style={{color: C.save}}>− ₹1,500</span></Big></Enter></At>
      <At y={680}><div style={{opacity: res1, transform: `scale(${0.6 + 0.4 * res1})`}}><Big size={150} color={C.save}>= ₹28,500</Big></div></At>
      <DrawLine x1={120} y1={850} x2={960} y2={850} a={L(31.2)} b={L(31.5)} color="rgba(246,239,230,0.12)" />
      <At y={1010}><Enter at={L(31.4)}><Tag size={40} color={C.text}>no cost EMI</Tag></Enter></At>
      <At y={1180}>
        <Enter at={L(31.5)}>
          <Big size={110}>₹30,000 <span style={{position: 'relative', color: strike > 0.5 ? C.dim : C.save}}>− ₹1,500
            <span style={{position: 'absolute', left: -10, top: '52%', height: 14, width: `${strike * 108}%`, background: C.cost, borderRadius: 7}} /></span></Big>
        </Enter>
      </At>
      <At y={1360}><div style={{opacity: res2, transform: `scale(${0.6 + 0.4 * res2})`}}><Big size={150} color={C.text}>= ₹30,000</Big></div></At>
      <At y={1600}><div style={{opacity: gap, transform: `translateY(${(1 - gap) * 40}px)`}}><Big size={110} color={C.cost} glow>₹1,500 more</Big></div></At>
      {t < 0 ? null : null}
    </SceneWrap>
  );
};

/* 33.76 - 40.0  "bill లో interest (36.38), GST (36.98), processing fee (37.78) ఒకసారి check చేయండి" */
const Check: React.FC = () => {
  const t = useT();
  const L = (s: number) => s - 33.76;
  const items = [{n: 'Interest', at: 36.38, add: 0}, {n: 'GST', at: 36.98, add: 270}, {n: 'Processing fee', at: 37.78, add: 199}];
  const total = interpolate(t, [L(37.05), L(37.4), L(37.85), L(38.3)], [30000, 30270, 30270, 30469], {...clamp, easing: theme.ease.out});
  const done = t > L(38.3);
  const billIn = useSpring(0, 'smooth');
  return (
    <SceneWrap dur={6.24} push={0.03}>
      <At y={360}><div style={{opacity: billIn}}><Big size={110} color={C.text} style={{opacity: 0.9}}>₹30,000</Big><Tag style={{marginTop: 12}}>no cost EMI</Tag></div></At>
      {items.map((it, i) => {
        const p = useSpring(L(it.at), 'bouncy');
        const y = 620 + i * 170;
        return (
          <div key={it.n} style={{position: 'absolute', left: 110, top: y, display: 'flex', alignItems: 'center', gap: 30, opacity: 0.25 + 0.75 * Math.min(1, p)}}>
            <svg width={90} height={90} viewBox="0 0 90 90">
              <circle cx={45} cy={45} r={40} fill="none" stroke={p > 0.05 ? C.gold : C.line} strokeWidth={6} />
              <path d="M26 46 L40 60 L66 32" fill="none" stroke={C.gold} strokeWidth={9} strokeLinecap="round" strokeLinejoin="round"
                strokeDasharray={70} strokeDashoffset={70 * (1 - Math.min(1, p))} />
            </svg>
            <Big size={74} color={C.text}>{it.n}</Big>
            {it.add ? <Big size={64} color={C.cost} style={{opacity: Math.min(1, p)}}>+₹{it.add}</Big> : null}
          </div>
        );
      })}
      <DrawLine x1={150} y1={1200} x2={930} y2={1200} a={L(34.0)} b={L(34.5)} />
      <At y={1390}><Big size={200} color={done ? C.gold : C.text} glow={done}>{rupee(total)}</Big></At>
      <At y={1560}><Enter at={L(38.4)} cfg="snappy"><Big size={90} color={C.cost}>+ ₹469</Big></Enter></At>
    </SceneWrap>
  );
};

/* 40.0 - 43.92  comment question: calm close on the phone */
const Outro: React.FC = () => {
  const t = useT();
  const p = useSpring(0, 'smooth');
  const turn = Math.sin(t * 0.9) * 8;
  return (
    <SceneWrap dur={3.92} push={0.05}>
            <At y={940}>
        <Img src={staticFile('emi/phone_tilt.png')} style={{width: 1250, opacity: p,
          transform: `perspective(1800px) rotateY(${turn}deg) translateY(${(1 - p) * 80 + Math.sin(t * 1.6) * 8}px) scale(${0.9 + 0.1 * p})`,
          filter: `drop-shadow(0 0 70px ${C.gold}44)`}} />
      </At>
    </SceneWrap>
  );
};

const SCENES = [Hook, WhoPays, Rbi, Split6, Ledger, Same, Lens, Gst, Card, Compare, Check, Outro];

export const EmiReel: React.FC = () => {
  const frame = useCurrentFrame();
  return (
    <AbsoluteFill style={{background: C.bg}}>
      <Fonts />
      <BgMesh />
      {SCENES.map((S, i) => (
        <Sequence key={i} from={f(CUT[i])} durationInFrames={f(CUT[i + 1]) - f(CUT[i])}>
          <S />
        </Sequence>
      ))}
      <Finish />
      <Audio src={staticFile('emi/r12.wav')} />
      {frame < 0 ? null : null}
    </AbsoluteFill>
  );
};
