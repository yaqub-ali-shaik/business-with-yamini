// Shared look for the EMI reel: theme, layers, and small motion helpers. No inline colours or easings elsewhere.
import React from 'react';
import {AbsoluteFill, Easing, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';

export const theme = {
  colors: {
    bg: '#0D0A07', bgAlt: '#1A130C',
    gold: '#F2B544',          // hero: the number that matters in the frame
    cost: '#FF5A4E',          // money you pay extra
    save: '#3DDC8F',          // money taken off
    text: '#F6EFE6', dim: '#9C8F80', line: 'rgba(246,239,230,0.22)',
  },
  ease: {
    out: Easing.bezier(0.16, 1, 0.3, 1),
    inOut: Easing.bezier(0.83, 0, 0.17, 1),
    in: Easing.bezier(0.7, 0, 0.84, 0),
  },
  spring: {
    snappy: {damping: 14, stiffness: 160, mass: 0.6},
    smooth: {damping: 20, stiffness: 90, mass: 1},
    bouncy: {damping: 11, stiffness: 170, mass: 0.7},
    heavy: {damping: 16, stiffness: 220, mass: 1.1},
  },
  font: {heavy: 'SFHeavy', medium: 'SFMedium'},
} as const;

export const FPS = 30;
export const f = (s: number) => Math.round(s * FPS);

export const Fonts: React.FC = () => (
  <style>{`
    @font-face { font-family: 'SFHeavy'; src: url('${staticFile('fonts/NumHeavy.ttf')}'); }
    @font-face { font-family: 'SFMedium'; src: url('${staticFile('fonts/NumMedium.ttf')}'); }
  `}</style>
);

/** seconds since a scene-local moment */
export const useT = () => {
  const frame = useCurrentFrame();
  return frame / FPS;
};

export const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;

/** spring progress that starts at scene-local second `at` */
export const useSpring = (at: number, cfg: keyof typeof theme.spring = 'smooth') => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  return spring({frame: frame - at * fps, fps, config: theme.spring[cfg]});
};

/** eased 0..1 between two scene-local seconds */
export const useRamp = (a: number, b: number, e: keyof typeof theme.ease = 'out') => {
  const t = useT();
  return interpolate(t, [a, b], [0, 1], {...clamp, easing: theme.ease[e]});
};

export const rupee = (n: number) => '₹' + Math.round(n).toLocaleString('en-IN');

export const BgMesh: React.FC<{tint?: string}> = ({tint = theme.colors.gold}) => {
  const frame = useCurrentFrame();
  const d1 = Math.sin(frame / 55) * 60, d2 = Math.cos(frame / 70) * 50;
  return (
    <AbsoluteFill style={{background: `linear-gradient(180deg, ${theme.colors.bg}, ${theme.colors.bgAlt} 60%, ${theme.colors.bg})`}}>
      <div style={{position: 'absolute', width: 1300, height: 1300, borderRadius: '50%', top: -420, left: -380 + d1, filter: 'blur(60px)',
        background: `radial-gradient(circle, ${tint}2a, transparent 62%)`}} />
      <div style={{position: 'absolute', width: 1000, height: 1000, borderRadius: '50%', bottom: -380, right: -300 - d2, filter: 'blur(80px)',
        background: `radial-gradient(circle, #8a4b1d33, transparent 65%)`}} />
    </AbsoluteFill>
  );
};

export const Finish: React.FC = () => {
  const frame = useCurrentFrame();
  const noise = `url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='220' height='220'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.9' numOctaves='2'/%3E%3C/filter%3E%3Crect width='220' height='220' filter='url(%23n)' opacity='0.5'/%3E%3C/svg%3E")`;
  return (
    <>
      <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(0,0,0,0.18), transparent 25%, transparent 75%, rgba(0,0,0,0.28))'}} />
      <AbsoluteFill style={{backgroundImage: noise, backgroundSize: '220px', backgroundPosition: `${(frame * 7) % 220}px ${(frame * 13) % 220}px`,
        opacity: 0.07, mixBlendMode: 'overlay'}} />
      <AbsoluteFill style={{background: 'radial-gradient(ellipse at center, transparent 55%, rgba(0,0,0,0.45) 100%)'}} />
    </>
  );
};

/** Big number text. */
export const Big: React.FC<{children: React.ReactNode; size?: number; color?: string; glow?: boolean; style?: React.CSSProperties}> =
  ({children, size = 150, color = theme.colors.text, glow = false, style}) => (
    <div style={{fontFamily: theme.font.heavy, fontSize: size, color, letterSpacing: '-0.035em', lineHeight: 1, fontVariantNumeric: 'tabular-nums',
      whiteSpace: 'nowrap', textShadow: glow ? `0 0 50px ${color}66, 0 0 110px ${color}33` : '0 8px 30px rgba(0,0,0,0.5)', ...style}}>
      {children}
    </div>
  );

/** Tiny tracking-wide label (names, not sentences). */
export const Tag: React.FC<{children: React.ReactNode; color?: string; size?: number; style?: React.CSSProperties}> =
  ({children, color = theme.colors.dim, size = 34, style}) => (
    <div style={{fontFamily: theme.font.medium, fontSize: size, color, letterSpacing: '0.22em', textTransform: 'uppercase', whiteSpace: 'nowrap', ...style}}>
      {children}
    </div>
  );

/** Centered absolutely-positioned block at (x, y) = its centre. */
export const At: React.FC<{x?: number; y: number; children: React.ReactNode; style?: React.CSSProperties}> = ({x = 540, y, children, style}) => (
  <div style={{position: 'absolute', left: x, top: y, transform: 'translate(-50%, -50%)', display: 'flex', flexDirection: 'column', alignItems: 'center', ...style}}>
    {children}
  </div>
);

/** entrance (opacity + rise + scale) and a quick exit at scene-local `out` seconds */
export const Enter: React.FC<{at: number; out?: number; children: React.ReactNode; dy?: number; from?: number; cfg?: keyof typeof theme.spring}> =
  ({at, out, children, dy = 50, from = 0.9, cfg = 'smooth'}) => {
    const p = useSpring(at, cfg);
    const t = useT();
    const o = out !== undefined ? interpolate(t, [out - 0.25, out], [1, 0], {...clamp, easing: theme.ease.in}) : 1;
    return (
      <div style={{opacity: p * o, transform: `translateY(${(1 - p) * dy - (1 - o) * 30}px) scale(${from + (1 - from) * p})`}}>{children}</div>
    );
  };

export const Counter: React.FC<{a: number; b: number; from: number; to: number; size?: number; color?: string; glow?: boolean; prefix?: string}> =
  ({a, b, from, to, size = 150, color, glow, prefix = ''}) => {
    const t = useT();
    const v = interpolate(t, [a, b], [from, to], {...clamp, easing: theme.ease.out});
    return <Big size={size} color={color} glow={glow}>{prefix}{rupee(v)}</Big>;
  };

/** a line that draws itself from 0 to full length */
export const DrawLine: React.FC<{x1: number; y1: number; x2: number; y2: number; a: number; b: number; color?: string; w?: number}> =
  ({x1, y1, x2, y2, a, b, color = theme.colors.line, w = 4}) => {
    const p = useRamp(a, b, 'out');
    const len = Math.hypot(x2 - x1, y2 - y1);
    return (
      <svg style={{position: 'absolute', inset: 0}} width={1080} height={1920}>
        <line x1={x1} y1={y1} x2={x2} y2={y2} stroke={color} strokeWidth={w} strokeLinecap="round" strokeDasharray={len} strokeDashoffset={len * (1 - p)} />
      </svg>
    );
  };

/** whole-scene in/out: scale-through entrance, quick fade exit */
export const SceneWrap: React.FC<{dur: number; children: React.ReactNode; push?: number}> = ({dur, children, push = 0.04}) => {
  const t = useT();
  const pin = interpolate(t, [0, 0.3], [0, 1], {...clamp, easing: theme.ease.out});
  const pout = interpolate(t, [dur - 0.2, dur], [1, 0], {...clamp, easing: theme.ease.in});
  const drift = interpolate(t, [0, dur], [1, 1 + push], {...clamp, easing: theme.ease.inOut});
  return (
    <AbsoluteFill style={{opacity: Math.min(pin, pout), transform: `scale(${(0.94 + 0.06 * pin) * drift})`}}>{children}</AbsoluteFill>
  );
};
