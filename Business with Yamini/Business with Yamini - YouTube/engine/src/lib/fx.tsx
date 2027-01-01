import React from "react";
import {
  AbsoluteFill, OffthreadVideo, interpolate, spring, staticFile,
  useCurrentFrame, useVideoConfig,
} from "remotion";
import { theme } from "./theme";
import DUR from "./durations.json";

const DURS = DUR as Record<string, number>;
/** Fit a clip into a slot: start earlier, then slow down, so it never runs past its end. */
export const fitClip = (src: string, from: number, seconds: number, rate = 1) => {
  const d = DURS[src.split("/").pop() ?? ""];
  if (!d) return { from, rate };
  const safe = d - 0.15;
  if (from + seconds * rate <= safe) return { from, rate };
  if (seconds * rate <= safe) return { from: safe - seconds * rate, rate };
  return { from: 0, rate: safe / seconds };
};

export const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;

/** 0..1 eased progress between two frames */
export const prog = (frame: number, a: number, b: number, ease = theme.ease.out) =>
  interpolate(frame, [a, b], [0, 1], { ...clamp, easing: ease });

export const useSpring = (delay = 0, cfg: keyof typeof theme.spring = "smooth") => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  return spring({ frame: frame - delay, fps, config: theme.spring[cfg] });
};

export type Move = "in" | "out" | "left" | "right" | "up" | "still";

/** Real footage, full frame, with a slow camera drift (never a shake). */
export const Footage: React.FC<{
  src: string; from?: number; move?: Move; rate?: number; dim?: number; blur?: number;
  saturate?: number; style?: React.CSSProperties;
}> = ({ src, from = 0, move = "in", rate = 1, dim = 0, blur = 0, saturate = 1.05, style }) => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();
  const t = interpolate(frame, [0, durationInFrames], [0, 1], { ...clamp, easing: theme.ease.soft });
  const fit = fitClip(src, from, durationInFrames / fps, rate);
  const s = move === "in" ? 1.04 + 0.07 * t : move === "out" ? 1.11 - 0.07 * t : 1.08;
  const x = move === "left" ? 30 - 60 * t : move === "right" ? -30 + 60 * t : 0;
  const y = move === "up" ? 20 - 40 * t : 0;
  return (
    <AbsoluteFill style={{ overflow: "hidden", background: theme.colors.bg, ...style }}>
      <OffthreadVideo
        src={staticFile(src)}
        startFrom={Math.round(fit.from * fps)}
        playbackRate={fit.rate}
        muted
        style={{
          width: "100%", height: "100%", objectFit: "cover",
          transform: `scale(${s}) translate(${x}px, ${y}px)`,
          filter: `saturate(${saturate}) contrast(1.06) ${blur ? `blur(${blur}px)` : ""}`,
        }}
      />
      {dim > 0 && <AbsoluteFill style={{ background: `rgba(6,8,12,${dim})` }} />}
    </AbsoluteFill>
  );
};

/** Footage turned into a dark, soft backdrop for graphics. */
export const Plate: React.FC<{ src: string; from?: number; dim?: number; blur?: number; move?: Move }> = ({
  src, from = 0, dim = 0.72, blur = 14, move = "still",
}) => <Footage src={src} from={from} dim={dim} blur={blur} move={move} saturate={0.8} />;

/** A pure dark stage with a slow light pool, when no footage fits. */
export const Stage: React.FC<{ tint?: string }> = ({ tint = theme.colors.hero }) => {
  const frame = useCurrentFrame();
  const d = Math.sin(frame / 70) * 60;
  return (
    <AbsoluteFill style={{ background: theme.colors.bg }}>
      <div style={{
        position: "absolute", width: 1500, height: 1500, borderRadius: "50%", left: 210 + d, top: -620,
        background: `radial-gradient(circle, ${tint}22, transparent 60%)`, filter: "blur(40px)",
      }} />
      <div style={{
        position: "absolute", width: 1200, height: 1200, borderRadius: "50%", right: -300 - d, bottom: -700,
        background: `radial-gradient(circle, #3B5B8F22, transparent 62%)`, filter: "blur(60px)",
      }} />
    </AbsoluteFill>
  );
};

export const Grade: React.FC = () => (
  <AbsoluteFill style={{ pointerEvents: "none" }}>
    <AbsoluteFill style={{ background: "#1B2A44", mixBlendMode: "soft-light", opacity: 0.22 }} />
    <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(0,0,0,0.18), transparent 22%, transparent 75%, rgba(0,0,0,0.3))" }} />
  </AbsoluteFill>
);

const NOISE = `url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='240' height='240'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.85' numOctaves='2' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='240' height='240' filter='url(%23n)' opacity='0.55'/%3E%3C/svg%3E")`;
export const Grain: React.FC = () => {
  const frame = useCurrentFrame();
  return (
    <AbsoluteFill style={{
      pointerEvents: "none", backgroundImage: NOISE, backgroundSize: "240px",
      backgroundPosition: `${(frame * 37) % 240}px ${(frame * 53) % 240}px`,
      opacity: 0.07, mixBlendMode: "overlay",
    }} />
  );
};

export const Vignette: React.FC = () => (
  <AbsoluteFill style={{ pointerEvents: "none", background: "radial-gradient(ellipse at center, transparent 55%, rgba(0,0,0,0.42) 100%)" }} />
);

/** Fade a whole graphic out over its last frames (exits faster than entrances). */
export const ExitWrap: React.FC<{ children: React.ReactNode; frames?: number }> = ({ children, frames = 9 }) => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const o = interpolate(frame, [durationInFrames - frames, durationInFrames], [1, 0], { ...clamp, easing: theme.ease.in });
  const y = interpolate(frame, [durationInFrames - frames, durationInFrames], [0, -18], { ...clamp, easing: theme.ease.in });
  return <AbsoluteFill style={{ opacity: o, transform: `translateY(${y}px)` }}>{children}</AbsoluteFill>;
};

/** Small italic context line (serif) — used sparingly, never for spoken sentences. */
export const Label: React.FC<{ children: React.ReactNode; style?: React.CSSProperties }> = ({ children, style }) => (
  <div style={{ fontFamily: theme.fonts.serif, fontStyle: "italic", fontSize: 40, color: theme.colors.textDim, letterSpacing: "0.01em", ...style }}>
    {children}
  </div>
);

export const numStyle = (size: number, color: string = theme.colors.text): React.CSSProperties => ({
  fontFamily: theme.fonts.display, fontWeight: 800, fontSize: size, color, letterSpacing: "-0.035em",
  lineHeight: 1, fontVariantNumeric: "tabular-nums",
});
