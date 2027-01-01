// Real-world pieces: logos and photos (Ali, 2026-12-16: "the audience must connect: logos, jerseys, stadiums, players").
import React from "react";
import { AbsoluteFill, Img, interpolate, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { theme } from "./theme";
import { Footage, clamp, prog, ExitWrap } from "./fx";
import { Rain } from "./kit";

export const B = (n: string) => staticFile(`ipl/brand/${n}`);
/** Logos that are dark (black/navy) and vanish on our night background: shown as white silhouettes. */
export const DARK_LOGOS = new Set(["logo-tata.png", "logo-ipl.png", "logo-hundred.png", "logo-my11circle.png"]);
const whiten = (src: string) => (DARK_LOGOS.has(src) ? " brightness(0) invert(1)" : "");

/** A logo that pops in (scale + blur + rise) and breathes. */
export const Logo: React.FC<{ src: string; at?: number; size: number; style?: React.CSSProperties; glow?: string }> = ({ src, at = 0, size, style, glow }) => {
  const frame = useCurrentFrame();
  const p = prog(frame, at, at + 18, theme.ease.out);
  const b = 1 + Math.sin((frame - at) / 26) * 0.012;
  return (
    <Img src={B(src)} style={{
      width: size, height: size, objectFit: "contain", opacity: p,
      transform: `translateY(${(1 - p) * 26}px) scale(${(0.86 + 0.14 * p) * b})`, filter: `blur(${(1 - p) * 10}px)${whiten(src)} drop-shadow(0 18px 40px rgba(0,0,0,0.55))${glow ? ` drop-shadow(0 0 30px ${glow})` : ""}`,
      ...style,
    }} />
  );
};

/** A still photo, full frame, with a slow Ken Burns move and the channel grade. */
export const Photo: React.FC<{ src: string; move?: "in" | "out" | "left" | "right"; dim?: number; blur?: number; pos?: string; rain?: boolean }> = ({ src, move = "in", dim = 0, blur = 0, pos = "center", rain }) => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const t = interpolate(frame, [0, durationInFrames], [0, 1], { ...clamp, easing: theme.ease.soft });
  const s = move === "in" ? 1.03 + 0.08 * t : move === "out" ? 1.11 - 0.08 * t : 1.08;
  const x = move === "left" ? 40 - 80 * t : move === "right" ? -40 + 80 * t : 0;
  return (
    <AbsoluteFill style={{ overflow: "hidden", background: theme.colors.bg }}>
      <Img src={B(src)} style={{ width: "100%", height: "100%", objectFit: "cover", objectPosition: pos, transform: `scale(${s}) translateX(${x}px)`, filter: `saturate(1.05) contrast(1.06) ${blur ? `blur(${blur}px)` : ""}` }} />
      {dim > 0 && <AbsoluteFill style={{ background: `rgba(6,8,12,${dim})` }} />}
      {rain && <Rain amount={200} opacity={0.5} />}
    </AbsoluteFill>
  );
};

/** Logos over a real backdrop (photo or footage). Each logo can land on its spoken word. Optional "vs" between two. */
export type LogoItem = { src: string; at: number; size?: number };
export const LogoShow: React.FC<{ c: number[]; logos: string[]; bg: string; bgKind?: "photo" | "video"; vs?: boolean; size?: number; rain?: boolean; dim?: number }> = ({ c, logos, bg, bgKind = "video", vs, size = 300, rain, dim = 0.55 }) => {
  const frame = useCurrentFrame();
  return (
    <AbsoluteFill>
      {bgKind === "photo" ? <Photo src={bg} dim={dim} blur={4} /> : <Footage src={`ipl/footage/${bg}`} move="in" dim={dim} blur={4} />}
      {rain && <Rain amount={220} opacity={0.5} />}
      <AbsoluteFill style={{ background: "radial-gradient(ellipse at center, rgba(6,8,12,0.55), transparent 70%)" }} />
      <ExitWrap>
        <AbsoluteFill style={{ alignItems: "center", justifyContent: "center", flexDirection: "row", gap: vs ? 60 : 90 }}>
          {logos.map((l, i) => (
            <React.Fragment key={l}>
              {vs && i === 1 && (
                <div style={{ fontFamily: theme.fonts.serif, fontStyle: "italic", fontSize: 90, color: theme.colors.textDim, opacity: prog(frame, c[1] - 4, c[1] + 8) }}>vs</div>
              )}
              <Logo src={l} at={c[Math.min(i, c.length - 1)]} size={size} />
            </React.Fragment>
          ))}
        </AbsoluteFill>
      </ExitWrap>
    </AbsoluteFill>
  );
};

/** A named-place photo beat: photo + optional single logo in a corner. */
export const PlaceShot: React.FC<{ c: number[]; photo: string; logo?: string; move?: "in" | "out" | "left" | "right"; rain?: boolean }> = ({ c, photo, logo, move = "in", rain }) => (
  <AbsoluteFill>
    <Photo src={photo} move={move} rain={rain} dim={rain ? 0.3 : 0} />
    {logo && <div style={{ position: "absolute", right: 90, bottom: 80 }}><Logo src={logo} at={c[0] ?? 6} size={170} /></div>}
  </AbsoluteFill>
);
