// Small reusable pieces for money graphics.
import React from "react";
import { AbsoluteFill, interpolate, random, useCurrentFrame, useVideoConfig } from "remotion";
import { theme, inr } from "./theme";
import { clamp, numStyle, prog } from "./fx";

export const useSec = () => {
  const { fps } = useVideoConfig();
  return (s: number) => Math.round(s * fps);
};

/** Counting number, Indian grouping. */
export const Count: React.FC<{
  to: number; from?: number; at: number; dur?: number; pre?: string; suf?: string; dec?: number;
  size: number; color?: string; style?: React.CSSProperties; glow?: boolean;
}> = ({ to, from = 0, at, dur = 36, pre = "₹", suf = "", dec = 0, size, color = theme.colors.text, style, glow }) => {
  const frame = useCurrentFrame();
  const p = prog(frame, at, at + dur, theme.ease.out);
  const v = from + (to - from) * p;
  return (
    <span style={{ ...numStyle(size, color), textShadow: glow ? `0 0 50px ${theme.colors.glow}` : undefined, ...style }}>
      {pre}{inr(v, dec)}{suf && <span style={{ fontWeight: 600, fontSize: size * 0.5, letterSpacing: "-0.01em", marginLeft: size * 0.12 }}>{suf}</span>}
    </span>
  );
};

/** Blur-to-sharp rise entrance. */
export const Rise: React.FC<{ at: number; children: React.ReactNode; dist?: number; style?: React.CSSProperties; blur?: number }> = ({
  at, children, dist = 34, style, blur = 14,
}) => {
  const frame = useCurrentFrame();
  const p = prog(frame, at, at + 22);
  return (
    <div style={{ opacity: p, transform: `translateY(${(1 - p) * dist}px) scale(${0.96 + 0.04 * p})`, filter: `blur(${(1 - p) * blur}px)`, ...style }}>
      {children}
    </div>
  );
};

/** Hide after a frame (fast fade) — for swaps inside one graphic. */
export const Until: React.FC<{ at: number; children: React.ReactNode }> = ({ at, children }) => {
  const frame = useCurrentFrame();
  const o = interpolate(frame, [at, at + 8], [1, 0], { ...clamp, easing: theme.ease.in });
  const y = interpolate(frame, [at, at + 8], [0, -24], { ...clamp, easing: theme.ease.in });
  return <div style={{ opacity: o, transform: `translateY(${y}px)` }}>{children}</div>;
};

/** Thin line that draws itself. */
export const Hair: React.FC<{ at: number; w: number; color?: string; dur?: number; style?: React.CSSProperties }> = ({
  at, w, color = theme.colors.line, dur = 24, style,
}) => {
  const frame = useCurrentFrame();
  const p = prog(frame, at, at + dur, theme.ease.inOut);
  return <div style={{ width: w * p, height: 2, background: color, ...style }} />;
};

/** Procedural rain streaks (deterministic). */
export const Rain: React.FC<{ amount?: number; opacity?: number }> = ({ amount = 220, opacity = 0.55 }) => {
  const frame = useCurrentFrame();
  return (
    <AbsoluteFill style={{ pointerEvents: "none", opacity }}>
      <svg width={1920} height={1080}>
        {Array.from({ length: amount }).map((_, i) => {
          const x0 = random(`rx${i}`) * 2100 - 90;
          const sp = 38 + random(`rs${i}`) * 30;
          const len = 40 + random(`rl${i}`) * 70;
          const y = ((random(`ry${i}`) * 1300 + frame * sp) % 1300) - 150;
          const x = x0 - y * 0.12;
          return <line key={i} x1={x} y1={y} x2={x - len * 0.12} y2={y + len} stroke="rgba(210,225,255,0.55)" strokeWidth={1 + random(`rw${i}`) * 1.4} />;
        })}
      </svg>
    </AbsoluteFill>
  );
};

/** A glowing dot that breathes. */
export const Pulse: React.FC<{ x: number; y: number; r?: number; color?: string; at?: number }> = ({ x, y, r = 10, color = theme.colors.hero, at = 0 }) => {
  const frame = useCurrentFrame();
  const p = prog(frame, at, at + 16);
  const ring = ((frame - at) % 45) / 45;
  return (
    <g opacity={p}>
      <circle cx={x} cy={y} r={r + ring * r * 3} fill="none" stroke={color} strokeOpacity={(1 - ring) * 0.7} strokeWidth={2} />
      <circle cx={x} cy={y} r={r} fill={color} style={{ filter: `drop-shadow(0 0 12px ${color})` }} />
    </g>
  );
};
