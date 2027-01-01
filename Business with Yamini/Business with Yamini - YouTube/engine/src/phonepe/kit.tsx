// PhonePe video: shared pieces. Real scene behind, math on top. `c` = cue frames local to the beat.
import React from "react";
import { AbsoluteFill, Img, interpolate, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { theme } from "../lib/theme";
import { Footage, Label, Move, clamp, numStyle, prog } from "../lib/fx";

export const C = theme.colors;
export const PURPLE = "#8B5CF6";
export const SH = "0 4px 26px rgba(0,0,0,0.75), 0 1px 4px rgba(0,0,0,0.6)";
export const L = (n: string) => staticFile(`phonepe/brand/lt-${n}.png`);

/** clip path: "x.mp4" = this video, "ipl:x.mp4" = reuse from the IPL folder */
export const clipPath = (n: string) => (n.startsWith("ipl:") ? `ipl/footage/${n.slice(4)}` : `phonepe/footage/${n}`);

/** Still image, slow move toward a focus point (fractions of the frame). */
export const Still: React.FC<{ src: string; z0?: number; z1?: number; fx?: number; fy?: number; dim?: number; blur?: number; pos?: string }> = ({ src, z0 = 1.02, z1 = 1.12, fx = 0.5, fy = 0.5, dim = 0, blur = 0, pos = "center" }) => {
  const f = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const z = interpolate(f, [0, durationInFrames], [z0, z1], { ...clamp, easing: theme.ease.soft });
  return (
    <AbsoluteFill style={{ overflow: "hidden", background: C.bg }}>
      <Img src={staticFile(`phonepe/${src}`)} style={{ width: "100%", height: "100%", objectFit: "cover", objectPosition: pos, transform: `scale(${z})`, transformOrigin: `${fx * 100}% ${fy * 100}%`, filter: blur ? `blur(${blur}px)` : undefined }} />
      {dim > 0 && <AbsoluteFill style={{ background: `rgba(6,8,12,${dim})` }} />}
    </AbsoluteFill>
  );
};

export const Bg: React.FC<{ src: string; dim?: number; blur?: number; move?: Move; from?: number }> = ({ src, dim = 0.5, blur = 3, move = "in", from }) =>
  src.endsWith(".mp4") ? <Footage src={clipPath(src)} dim={dim} blur={blur} move={move} from={from} /> : <Still src={src} dim={dim} blur={blur} />;

/** Pop-in logo image. */
export const LG: React.FC<{ n: string; at?: number; w: number; style?: React.CSSProperties }> = ({ n, at = 0, w, style }) => {
  const f = useCurrentFrame();
  const p = prog(f, at, at + 16);
  return <Img src={L(n)} style={{ width: w, opacity: p, transform: `translateY(${(1 - p) * 24}px) scale(${0.88 + 0.12 * p + Math.sin((f - at) / 28) * 0.006})`, filter: `blur(${(1 - p) * 8}px) drop-shadow(0 10px 30px rgba(0,0,0,0.7))`, ...style }} />;
};

export const Lab: React.FC<{ children: React.ReactNode; size?: number; color?: string; style?: React.CSSProperties }> = ({ children, size = 44, color = "#D9D6CE", style }) => (
  <Label style={{ fontSize: size, color, textShadow: SH, whiteSpace: "nowrap", ...style }}>{children}</Label>
);

/** Big type that enters in its own way. */
export const Big: React.FC<{ at: number; size: number; color?: string; mode?: "slam" | "slide" | "drop" | "flip" | "rise"; children: React.ReactNode; style?: React.CSSProperties; unit?: string }> = ({ at, size, color = C.text, mode = "rise", children, style, unit }) => {
  const f = useCurrentFrame();
  const p = prog(f, at, at + (mode === "slam" ? 9 : 18));
  const t = {
    slam: `scale(${1.7 - 0.7 * p})`, slide: `translateX(${(1 - p) * -160}px)`, drop: `translateY(${(1 - p) * -120}px)`,
    flip: `perspective(900px) rotateX(${(1 - p) * -85}deg)`, rise: `translateY(${(1 - p) * 46}px) scale(${0.95 + 0.05 * p})`,
  }[mode];
  return (
    <div style={{ ...numStyle(size, color), whiteSpace: "nowrap", textShadow: SH, opacity: interpolate(p, [0, 0.35], [0, 1], clamp), transform: t, ...style }}>
      {children}{unit && <span style={{ fontWeight: 600, fontSize: size * 0.46, marginLeft: size * 0.12, letterSpacing: "-0.01em" }}>{unit}</span>}
    </div>
  );
};

export const At: React.FC<{ x: number; y: number; w?: number; center?: boolean; children: React.ReactNode; style?: React.CSSProperties }> = ({ x, y, w, center, children, style }) => (
  <div style={{ position: "absolute", left: x, top: y, width: w, ...(center ? { transform: "translate(-50%,-50%)", textAlign: "center" } : {}), ...style }}>{children}</div>
);

/** Darkens one side so type reads, without boxing it. */
export const Side: React.FC<{ s?: "left" | "right" | "bottom" | "all"; a?: number }> = ({ s = "right", a = 0.85 }) => (
  <AbsoluteFill style={{ background: s === "all" ? `rgba(6,8,12,${a})` : `linear-gradient(${{ left: 270, right: 90, bottom: 180 }[s]}deg, transparent 25%, rgba(6,8,12,${a}) 78%)` }} />
);

/** Hand holding the phone in a kirana shop; children draw on its screen (352 x 726). */
export const Phone: React.FC<{ children: React.ReactNode; zoom?: number }> = ({ children, zoom = 1.2 }) => {
  const f = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const z = zoom + interpolate(f, [0, durationInFrames], [0, 0.05], { ...clamp, easing: theme.ease.soft });
  return (
    <AbsoluteFill style={{ overflow: "hidden", background: C.bg }}>
      <AbsoluteFill style={{ transform: `scale(${z})`, transformOrigin: "36% 47%" }}>
        <div style={{ position: "absolute", left: 474, top: 183, width: 348, height: 732, borderRadius: 34, overflow: "hidden", background: "#fff", color: "#1B1630", fontFamily: theme.fonts.display }}>{children}</div>
        <Img src={staticFile("phonepe/scenes/phone-cut.png")} style={{ position: "absolute", width: 1920, height: 1080 }} />
      </AbsoluteFill>
      <Side s="right" a={0.82} />
    </AbsoluteFill>
  );
};

export const PPHead: React.FC<{ title?: string; bg?: string }> = ({ title, bg = "#5F259F" }) => (
  <div style={{ height: 112, background: bg, display: "flex", alignItems: "flex-end", padding: "0 20px 16px", gap: 10 }}>
    <Img src={L("phonepe")} style={{ height: 30 }} />
    {title && <span style={{ marginLeft: "auto", color: "#E9DDFB", fontSize: 16, fontWeight: 500 }}>{title}</span>}
  </div>
);
export const Btn: React.FC<{ children: React.ReactNode; bg?: string; press?: number }> = ({ children, bg = "#5F259F", press = 0 }) => (
  <div style={{ position: "absolute", left: 20, right: 20, bottom: 36, height: 58, borderRadius: 29, background: bg, color: "#fff", fontWeight: 700, fontSize: 21, display: "flex", alignItems: "center", justifyContent: "center", transform: `scale(${1 - press * 0.05})`, filter: `brightness(${1 - press * 0.15})` }}>{children}</div>
);

/** Point moving along a polyline, 0..1 */
export const along = (pts: [number, number][], t: number): [number, number] => {
  const seg = pts.slice(1).map((p, i) => Math.hypot(p[0] - pts[i][0], p[1] - pts[i][1]));
  let d = Math.max(0, Math.min(1, t)) * seg.reduce((a, b) => a + b, 0);
  for (let i = 0; i < seg.length; i++) { if (d <= seg[i]) { const k = d / seg[i]; return [pts[i][0] + (pts[i + 1][0] - pts[i][0]) * k, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * k]; } d -= seg[i]; }
  return pts[pts.length - 1];
};
export const Coin: React.FC<{ x: number; y: number; r?: number; o?: number; color?: string }> = ({ x, y, r = 26, o = 1, color = C.hero }) => (
  <g opacity={o} transform={`translate(${x} ${y})`} style={{ filter: "drop-shadow(0 6px 12px rgba(0,0,0,0.55))" }}>
    <circle r={r} fill={color} /><circle r={r * 0.8} fill="none" stroke="rgba(0,0,0,0.25)" strokeWidth={r * 0.08} />
    <text y={r * 0.36} textAnchor="middle" fontSize={r * 1.05} fontWeight={800} fill="#3A2600" fontFamily={theme.fonts.display}>₹</text>
  </g>
);
export const Svg: React.FC<{ children: React.ReactNode }> = ({ children }) => <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>{children}</svg>;
export const T: React.FC<{ x: number; y: number; s?: number; fill?: string; w?: number; serif?: boolean; a?: "middle" | "start" | "end"; o?: number; children: React.ReactNode }> = ({ x, y, s = 44, fill = C.text, w = 800, serif, a = "middle", o = 1, children }) => (
  <text x={x} y={y} fontSize={s} fill={fill} opacity={o} textAnchor={a} fontWeight={serif ? 400 : w} fontStyle={serif ? "italic" : "normal"} fontFamily={serif ? theme.fonts.serif : theme.fonts.display} letterSpacing={serif ? 0 : "-0.02em"} style={{ filter: "drop-shadow(0 3px 10px rgba(0,0,0,0.8))" }}>{children}</text>
);
