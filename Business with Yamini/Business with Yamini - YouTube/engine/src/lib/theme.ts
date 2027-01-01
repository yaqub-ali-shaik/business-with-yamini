// Business with Yamini — one theme for every long video. Never inline colours or easings elsewhere.
import { Easing } from "remotion";
import { loadFont as loadInter } from "@remotion/google-fonts/InterTight";
import { loadFont as loadSerif } from "@remotion/google-fonts/InstrumentSerif";

const inter = loadInter("normal", { weights: ["400", "500", "600", "700", "800", "900"], subsets: ["latin"] });
const serif = loadSerif("italic", { weights: ["400"], subsets: ["latin"] });

export const theme = {
  colors: {
    bg: "#06080C", // night-stadium black
    bgAlt: "#0E131B",
    hero: "#F2BE4A", // money gold: max one hero element per frame
    heroSoft: "#F7D98E",
    loss: "#FF5B4F", // money lost
    gain: "#5FD39A", // money kept / growing
    text: "#F4EFE6", // ivory
    textDim: "#8D96A6",
    line: "rgba(244,239,230,0.16)",
    glow: "rgba(242,190,74,0.45)",
    // team colours (no logos, colours only)
    srh: "#F26522",
    csk: "#FDB913",
    rcb: "#D7192B",
    mi: "#0B5BD3",
    kkr: "#5A2D91",
    dc: "#1F57C3",
    pbks: "#E0262F",
    rr: "#E8288C",
    gt: "#2A3D66",
    lsg: "#3FB6E8",
  },
  fonts: {
    display: inter.fontFamily,
    serif: serif.fontFamily,
  },
  ease: {
    out: Easing.bezier(0.16, 1, 0.3, 1),
    inOut: Easing.bezier(0.83, 0, 0.17, 1),
    in: Easing.bezier(0.7, 0, 0.84, 0),
    soft: Easing.bezier(0.33, 1, 0.68, 1),
  },
  spring: {
    snappy: { damping: 14, stiffness: 160, mass: 0.6 },
    smooth: { damping: 20, stiffness: 90, mass: 1 },
    heavy: { damping: 26, stiffness: 70, mass: 1.2 },
    bouncy: { damping: 11, stiffness: 170, mass: 0.7 },
  },
} as const;

export const TEAM_COLOURS = [
  theme.colors.srh, theme.colors.csk, theme.colors.rcb, theme.colors.mi, theme.colors.kkr,
  theme.colors.dc, theme.colors.pbks, theme.colors.rr, theme.colors.gt, theme.colors.lsg,
];

/** Indian digit grouping: 1234567 -> 12,34,567 */
export const inr = (n: number, decimals = 0): string => {
  const neg = n < 0;
  const fixed = Math.abs(n).toFixed(decimals);
  const [int, dec] = fixed.split(".");
  let out = int;
  if (int.length > 3) {
    const last3 = int.slice(-3);
    const rest = int.slice(0, -3).replace(/\B(?=(\d{2})+(?!\d))/g, ",");
    out = `${rest},${last3}`;
  }
  return (neg ? "−" : "") + out + (dec ? `.${dec}` : "");
};
