// IPL "how teams earn" — the edit. Times are seconds in audio/voice-full.wav (from words.json / sentences.json).
// Clip beat: real footage. Graphic beat: a component + cue times (absolute seconds) for its hits.
import React from "react";
import { AbsoluteFill, Audio, Sequence, interpolate, staticFile, useCurrentFrame } from "remotion";
import { Footage, Grade, Grain, Vignette, Move, clamp } from "../lib/fx";
import { Rain } from "../lib/kit";
import { theme } from "../lib/theme";
import * as A from "./gA";
import * as B from "./gB";
import { LogoShow, PlaceShot } from "../lib/brand";

export const FPS = 30;
export const TOTAL_SEC = 817.2;

type ClipBeat = { s: number; e: number; clip: string; from?: number; move?: Move; rain?: boolean; dim?: number; rate?: number };
type GfxBeat = { s: number; e: number; g: React.FC<any>; cues: number[]; p?: Record<string, unknown> };
type Beat = ClipBeat | GfxBeat;

const F = {
  ballDark: "ball-dark-39959840.mp4", ballHand: "ball-hand-39959841.mp4", bowler: "bowler-walk-40579361.mp4",
  club: "club-cricket-40610842.mp4", countNotes: "hands-count-notes-15534764.mp4", machineA: "note-machine-a-31593748.mp4",
  machineB: "note-machine-b-31597204.mp4", notes: "indian-notes-4112699.mp4", coins: "coins-31750576.mp4",
  contract: "contract-sign-7841671.mp4", ctrlA: "control-room-a-2842988.mp4", ctrlB: "control-room-b-3433789.mp4",
  clouds: "clouds-dark-4377446.mp4", cloudsSun: "clouds-sun-11783695.mp4", dubai: "dubai-night-11284796.mp4",
  emptySeats: "empty-red-seats-19217902.mp4", lights: "stadium-lights-11918917.mp4", glowAerial: "stadium-glow-aerial-40962361.mp4",
  flags: "red-flag-crowd-11208468.mp4", crowdTop: "crowd-top-38641440.mp4", tvRoom: "night-tv-room-41115764.mp4",
  fatherSon: "father-son-tv-6557556.mp4", gavel: "gavel-sign-6101337.mp4", earthNight: "earth-night-4156415.mp4",
  earthDay: "earth-day-854518.mp4", chandelier: "hotel-chandelier-34555902.mp4", sagar: "hussain-sagar-32964644.mp4",
  hyd: "hyd-aerial-31627578.mp4", hydNight: "hyd-night-30739577.mp4", charminar: "charminar-night-20031164.mp4",
  orangeTeam: "orange-jersey-team-38963734.mp4", london: "london-river-3652702.mp4", phoneGame: "phone-game-5843675.mp4",
  mumbai: "mumbai-night-31067264.mp4", nyc: "nyc-night-19145696.mp4", govt: "india-govt-20794145.mp4",
  phoneLights: "phone-lights-stadium-36499729.mp4", stream: "phone-stream-32606402.mp4", rainLamp: "rain-streetlight-4323285.mp4",
  rainDark: "rain-dark-36344044.mp4", rainCourt: "rain-court-7681519.mp4", remote: "remote-at-tv-7184588.mp4",
  restaurant: "restaurant-night-30166585.mp4", facePhone: "face-phone-glow-6268673.mp4", fansWalk: "fans-walk-stadium-34686006.mp4",
  bus: "bus-inside-19104264.mp4", nets: "nets-batting-40799662.mp4", trophy: "trophy-6077274.mp4", tvWall: "tv-wall-7687807.mp4",
  villas: "villas-aerial-30216904.mp4", ctNight: "capetown-night-33646383.mp4", ctStadium: "capetown-stadium-9334383.mp4",
  stalls: "night-stalls-29951352.mp4", aerialA: "stadium-night-aerial-a-11755921.mp4", aerialB: "stadium-night-aerial-b-32136468.mp4",
  crowdDense: "crowd-night-dense-38641442.mp4", maidanB: "maidan-b-30172302.mp4", mumbaiMaidan: "maidan-mumbai-skyline-31088814.mp4",
  street: "street-cricket-taj-38281416.mp4",
};

export const BEATS: Beat[] = [
  // ── HOOK ─────────────────────────────────────────────
  { s: 0, e: 4.7, clip: F.ballHand, move: "in" },
  { s: 4.7, e: 14.0, g: A.BallOver, cues: [4.8, 9.6] },
  { s: 14.0, e: 17.0, clip: F.gavel, move: "in" },
  { s: 17.0, e: 27.6, g: A.GreenSplit, cues: [17.2, 23.5, 25.9] },
  { s: 27.6, e: 28.6, clip: F.street, move: "left" },
  { s: 28.6, e: 41.6, g: A.ValueJump, cues: [31.0, 39.0] },
  { s: 41.6, e: 44.2, clip: F.aerialA, move: "in" },
  { s: 44.2, e: 50.0, clip: F.countNotes, move: "in" },
  { s: 50.0, e: 52.8, clip: F.crowdDense, move: "right", from: 2 },
  { s: 52.8, e: 56.5, clip: F.clouds, move: "in" },
  { s: 56.5, e: 60.1, clip: F.aerialB, from: 8, move: "out", rain: true, dim: 0.35 },
  // ── PART 1: WHERE THE MONEY STARTS ───────────────────
  { s: 60.1, e: 63.3, clip: F.machineA, move: "in" },
  { s: 63.3, e: 67.1, clip: F.club, move: "right" },
  { s: 67.1, e: 76.0, g: A.OwnerTree, cues: [67.4, 70.4] },
  { s: 76.0, e: 80.2, clip: F.tvRoom, move: "in" },
  { s: 80.2, e: 84.6, clip: F.stream, move: "in" },
  { s: 84.6, e: 89.5, g: A.SeasonStrip, cues: [85.0] },
  { s: 89.5, e: 93.2, clip: F.ctrlB, move: "left" },
  { s: 93.2, e: 97.8, g: A.BigRights, cues: [93.4, 96.6] },
  { s: 97.8, e: 107.2, g: A.Cascade, cues: [97.9, 99.2, 101.2, 103.1] },
  { s: 107.2, e: 111.0, clip: F.ctrlA, move: "in" },
  { s: 111.0, e: 115.0, clip: F.tvWall, move: "out" },
  { s: 115.0, e: 119.8, clip: F.remote, move: "in" },
  { s: 119.8, e: 131.3, g: A.AdRing, cues: [120.2, 129.4] },
  { s: 131.3, e: 135.3, clip: F.fatherSon, move: "in" },
  { s: 135.3, e: 139.3, clip: F.countNotes, from: 6, move: "in" },
  { s: 139.3, e: 147.8, clip: F.aerialB, move: "in" },
  { s: 147.8, e: 152.2, g: A.FlowChain, cues: [148.3, 149.9, 150.7], p: { nodes: [
    { logo: "logo-tata.png", label: "Brands" }, { logo: "logo-jiostar.png", label: "Channel" }, { logo: "logo-bcci.png", label: "BCCI" }] } },
  // ── THE GAMING BAN ───────────────────────────────────
  { s: 152.2, e: 156.0, clip: F.facePhone, move: "in" },
  { s: 156.0, e: 160.5, clip: F.tvRoom, from: 5, move: "out" },
  { s: 160.5, e: 165.5, g: LogoShow, cues: [160.6, 161.6], p: { logos: ["logo-dream11.png", "logo-my11circle.png"], bg: F.phoneGame, size: 380 } },
  { s: 165.5, e: 170.6, clip: F.facePhone, from: 5, move: "out" },
  { s: 170.6, e: 176.2, g: A.AdShare, cues: [172.0], p: { phase: "show" } },
  { s: 176.2, e: 183.0, g: B.FiveSplit, cues: [178.6, 181.6], p: { total: 625, parts: 5, label: "fantasy-game rights · 5 years", each: "₹125 Cr / year", clip: F.phoneGame, logos: ["logo-my11circle.png"] } },
  { s: 183.0, e: 186.2, g: LogoShow, cues: [184.5], p: { logos: ["logo-dream11.png"], bg: F.orangeTeam, size: 420 } },
  { s: 186.2, e: 192.2, g: A.AdShare, cues: [188.6], p: { phase: "fall" } },
  { s: 192.2, e: 196.3, clip: F.emptySeats, move: "out" },
  { s: 196.3, e: 204.1, g: A.LossTicker, cues: [199.3] },
  { s: 204.1, e: 215.8, g: A.FlatRate, cues: [204.5, 210.6] },
  { s: 215.8, e: 221.6, g: A.AdShare, cues: [216.0], p: { phase: "refill" } },
  { s: 221.6, e: 226.0, clip: F.fansWalk, move: "right" },
  { s: 226.0, e: 232.5, clip: F.phoneLights, move: "in" },
  { s: 232.5, e: 240.0, clip: F.aerialB, from: 6, move: "out" },
  // ── CENTRAL MONEY ────────────────────────────────────
  { s: 240.0, e: 246.0, clip: F.machineB, move: "in" },
  { s: 246.0, e: 265.0, g: B.Ledger, cues: [247.4, 249.6, 251.8, 254.9, 259.4, 262.7] },
  { s: 265.0, e: 271.5, clip: F.club, from: 6, move: "left" },
  { s: 271.5, e: 274.0, clip: F.emptySeats, from: 4, move: "in" },
  { s: 274.0, e: 280.3, clip: F.bowler, move: "in" },
  { s: 280.3, e: 284.0, clip: F.countNotes, from: 2, move: "out" },
  { s: 284.0, e: 289.5, clip: F.contract, move: "in" },
  { s: 289.5, e: 294.4, g: LogoShow, cues: [291.7, 292.1], p: { logos: ["logo-tata.png", "logo-ipl.png"], bg: F.stream, size: 340 } },
  { s: 294.4, e: 301.4, g: B.FiveSplit, cues: [294.6, 299.0], p: { total: 2500, parts: 5, label: "title sponsor · 5 years", each: "₹500 Cr / season", clip: F.tvWall, logos: ["logo-tata.png"] } },
  { s: 301.4, e: 307.7, clip: F.coins, move: "in" },
  // ── OWN MONEY ────────────────────────────────────────
  { s: 307.7, e: 311.0, clip: F.mumbaiMaidan, move: "right" },
  { s: 311.0, e: 314.0, clip: F.aerialA, from: 5, move: "in" },
  { s: 314.0, e: 317.0, g: PlaceShot, cues: [314.6], p: { photo: "photo-uppal.jpg", logo: "logo-srh.png" } },
  { s: 317.0, e: 324.6, g: B.ShareRing, cues: [320.5], p: { pct: 80, label: "of ticket money → home team", photo: "photo-uppal-seats.jpg", logo: "logo-srh.png" } },
  { s: 324.6, e: 328.2, clip: F.crowdDense, from: 6, move: "in" },
  { s: 328.2, e: 334.8, g: LogoShow, cues: [328.7, 329.6], p: { logos: ["logo-csk.png", "logo-mi.png"], bg: "photo-chepauk.jpg", bgKind: "photo", vs: true, size: 320, dim: 0.35 } },
  { s: 334.8, e: 336.3, clip: F.phoneLights, from: 6, move: "out" },
  { s: 336.3, e: 340.0, clip: F.stalls, move: "right" },
  { s: 340.0, e: 343.2, clip: F.chandelier, move: "in" },
  { s: 343.2, e: 354.4, g: B.JerseyZones, cues: [346.6, 347.4, 348.9] },
  { s: 354.4, e: 359.6, clip: F.flags, move: "in" },
  { s: 359.6, e: 363.2, clip: F.trophy, move: "in" },
  { s: 363.2, e: 380.0, g: B.VsBars, cues: [367.4, 373.9], p: { a: { v: 20, lab: "RCB · prize for winning IPL 2026", col: theme.colors.rcb, logo: "logo-rcb.png" }, b: { v: 25, lab: "one player · Cameron Green", col: theme.colors.hero, photo: "photo-green.jpg" }, max: 30, plate: F.trophy } },
  { s: 380.0, e: 385.2, clip: F.crowdTop, move: "in" },
  { s: 385.2, e: 387.0, clip: F.flags, from: 6, move: "out" },
  { s: 387.0, e: 393.4, clip: F.aerialB, from: 3, move: "in" },
  // ── RAIN ─────────────────────────────────────────────
  { s: 393.4, e: 398.2, clip: F.clouds, from: 5, move: "in" },
  { s: 398.2, e: 401.0, clip: F.rainLamp, move: "in" },
  { s: 401.0, e: 409.6, g: B.RainLoss, cues: [403.5], p: { phase: "loss" } },
  { s: 409.6, e: 414.0, clip: F.ctrlB, from: 5, move: "in", rain: true, dim: 0.3 },
  { s: 414.0, e: 418.6, clip: F.tvWall, from: 4, move: "in" },
  { s: 418.6, e: 422.4, clip: F.emptySeats, from: 6, move: "in", rain: true, dim: 0.35 },
  { s: 422.4, e: 431.2, g: LogoShow, cues: [424.3, 425.1], p: { logos: ["logo-rcb.png", "logo-kkr.png"], bg: "photo-chinnaswamy.jpg", bgKind: "photo", vs: true, size: 300, rain: true, dim: 0.45 } },
  { s: 431.2, e: 436.0, clip: F.rainLamp, from: 3, move: "in" },
  { s: 436.0, e: 441.3, clip: F.contract, from: 5, move: "in" },
  { s: 441.3, e: 448.0, g: B.RainLoss, cues: [445.6], p: { phase: "net" } },
  { s: 448.0, e: 453.2, clip: F.clouds, from: 10, move: "in" },
  { s: 453.2, e: 458.0, clip: F.aerialA, from: 6, move: "in", rain: true, dim: 0.35 },
  // ── COSTS + GREEN ────────────────────────────────────
  { s: 458.0, e: 463.4, clip: F.machineA, from: 5, move: "in" },
  { s: 463.4, e: 470.0, clip: F.gavel, from: 4, move: "in" },
  { s: 470.0, e: 475.6, clip: F.contract, from: 8, move: "out" },
  { s: 475.6, e: 492.5, g: A.GreenSplit, cues: [476.3, 478.7, 487.3] },
  { s: 492.5, e: 501.0, clip: F.coins, from: 5, move: "in" },
  { s: 501.0, e: 506.0, clip: F.bus, move: "in" },
  { s: 506.0, e: 512.0, clip: F.nets, move: "in" },
  { s: 512.0, e: 517.0, clip: F.chandelier, from: 5, move: "out" },
  { s: 517.0, e: 521.6, clip: F.aerialA, from: 2, move: "in" },
  { s: 521.6, e: 525.2, clip: F.gavel, from: 1, move: "out" },
  { s: 525.2, e: 528.6, clip: F.bowler, from: 3, move: "in" },
  { s: 528.6, e: 542.8, g: B.VsBars, cues: [528.9, 536.0], p: { a: { v: 120, lab: "auction purse · whole squad", col: "rgba(244,239,230,0.55)" }, b: { v: 480, lab: "central money · every year", col: theme.colors.hero, logo: "logo-bcci.png" }, max: 500, plate: F.machineB } },
  { s: 542.8, e: 549.0, clip: F.crowdDense, from: 10, move: "in" },
  { s: 549.0, e: 552.7, clip: F.facePhone, from: 9, move: "in" },
  // ── SRH ──────────────────────────────────────────────
  { s: 552.7, e: 557.0, g: PlaceShot, cues: [2.0 + 552.7], p: { photo: "photo-uppal-2.jpg", logo: "logo-srh.png" } },
  { s: 557.0, e: 565.6, clip: F.maidanB, move: "right" },
  { s: 565.6, e: 582.0, g: B.GrowthLine, cues: [566.2, 579.7, 9999] },
  { s: 582.0, e: 588.6, g: LogoShow, cues: [584.5, 587.8], p: { logos: ["logo-sec.png", "logo-srh.png"], bg: F.ctStadium, size: 340 } },
  { s: 588.6, e: 597.0, g: B.GrowthLine, cues: [588.7, 589.0, 593.9] },
  { s: 597.0, e: 604.3, g: LogoShow, cues: [597.3], p: { logos: ["logo-suntv.png"], bg: F.ctrlA, size: 420 } },
  { s: 604.3, e: 608.6, clip: F.crowdTop, from: 5, move: "out" },
  { s: 608.6, e: 613.0, clip: F.charminar, from: 5, move: "out" },
  { s: 613.0, e: 615.8, clip: F.hyd, move: "in" },
  { s: 615.8, e: 619.4, g: PlaceShot, cues: [], p: { photo: "photo-uppal.jpg", move: "out" } },
  // ── GLOBAL ───────────────────────────────────────────
  { s: 619.4, e: 624.9, clip: F.ctNight, move: "in" },
  { s: 624.9, e: 649.1, g: B.WorldTeams, cues: [], p: { s0: 624.9,
    pins: [
      { lon: 25.6, lat: -33.9, at: 626.3, label: "SA20", col: theme.colors.srh, logo: "logo-sa20.png", dx: 80, dy: 175 },
      { lon: -96, lat: 37, at: 632.0, label: "MLC", col: theme.colors.mi, logo: "logo-mlc.png", dx: 50, dy: -5 },
      { lon: -74, lat: 40.7, at: 637.5, label: "New York", col: theme.colors.mi, logo: "logo-miny.png", dx: 60, dy: -10 },
      { lon: 55.3, lat: 25.2, at: 639.0, label: "Dubai", col: theme.colors.mi, logo: "logo-mie.png", dx: -70 },
      { lon: 18.4, lat: -33.9, at: 640.3, label: "Cape Town", col: theme.colors.mi, logo: "logo-mict.png", dx: -110, dy: 20 },
      { lon: -0.1, lat: 51.5, at: 642.6, label: "The Hundred", col: theme.colors.hero, logo: "logo-hundred.png" },
    ],
    tags: [{ at: 628.7, text: "6 of 6 teams" }, { at: 634.2, text: "4 of 6 teams" }, { at: 636.2, text: " " }],
  } },
  { s: 649.1, e: 652.0, clip: F.earthNight, move: "in" },
  { s: 652.0, e: 671.8, g: B.YearStrip, cues: [652.3, 655.0, 666.0] },
  { s: 671.8, e: 673.5, g: LogoShow, cues: [672.0], p: { logos: ["logo-srh.png"], bg: F.hydNight, size: 380 } },
  { s: 673.5, e: 675.3, g: LogoShow, cues: [673.55], p: { logos: ["logo-sec.png"], bg: F.ctNight, size: 380 } },
  { s: 675.3, e: 676.5, g: LogoShow, cues: [675.35], p: { logos: ["logo-mict.png"], bg: F.ctStadium, size: 380 } },
  { s: 676.5, e: 677.6, g: LogoShow, cues: [676.55], p: { logos: ["logo-miny.png"], bg: F.nyc, size: 380 } },
  { s: 677.6, e: 681.0, clip: F.london, move: "right" },
  { s: 681.0, e: 685.2, clip: F.restaurant, move: "in" },
  { s: 685.2, e: 690.0, clip: F.earthDay, move: "in" },
  // ── WHY ₹16,000 CR ───────────────────────────────────
  { s: 690.0, e: 694.6, clip: F.dubai, move: "in" },
  { s: 694.6, e: 698.4, clip: F.contract, from: 2, move: "in" },
  { s: 698.4, e: 718.4, g: B.TeamPrices, cues: [700.5, 705.5, 714.4] },
  { s: 718.4, e: 722.8, clip: F.crowdTop, from: 8, move: "in" },
  { s: 722.8, e: 727.0, clip: F.machineB, from: 5, move: "in" },
  { s: 727.0, e: 732.4, clip: F.ballDark, from: 4, move: "in" },
  { s: 732.4, e: 737.6, clip: F.ctrlB, from: 8, move: "out" },
  { s: 737.6, e: 742.4, clip: F.mumbai, move: "in" },
  { s: 742.4, e: 758.8, g: B.Supply, cues: [743.8, 747.0, 754.0] },
  { s: 758.8, e: 772.6, g: B.TotalValue, cues: [762.3, 765.2] },
  // ── THE LOOP + CLOSE ─────────────────────────────────
  { s: 772.6, e: 774.4, clip: F.aerialA, from: 8, move: "out" },
  { s: 774.4, e: 788.1, g: A.FlowChain, cues: [774.5, 775.6, 778.4, 780.4, 782.8, 784.8, 786.6], p: { ring: true, nodes: [
    { clip: F.tvRoom, label: "You" }, { logo: "logo-tata.png", label: "Brands" }, { logo: "logo-jiostar.png", label: "Channel" },
    { logo: "logo-bcci.png", label: "BCCI" }, { logo: "logo-ipl.png", label: "Teams" }, { photo: "photo-green.jpg", label: "Players" }] } },
  { s: 788.1, e: 790.6, clip: F.tvRoom, from: 8, move: "in" },
  { s: 790.6, e: 791.6, clip: F.ballDark, from: 8, move: "in" },
  { s: 791.6, e: 793.3, clip: F.facePhone, from: 2, move: "in" },
  { s: 793.3, e: 798.4, clip: F.phoneLights, from: 10, move: "in" },
  { s: 798.4, e: 805.3, g: A.BallOver, cues: [-1, 801.4] },
  { s: 805.3, e: 810.8, clip: F.orangeTeam, from: 4, move: "in" },
  { s: 810.8, e: TOTAL_SEC, g: LogoShow, cues: [810.8, 811.8, 812.9], p: { logos: ["logo-srh.png", "logo-csk.png", "logo-rcb.png"], bg: F.aerialB, size: 300 } },
];

const isGfx = (b: Beat): b is GfxBeat => "g" in b;

const ClipView: React.FC<{ b: ClipBeat }> = ({ b }) => (
  <AbsoluteFill>
    <Footage src={`ipl/footage/${b.clip}`} from={b.from ?? 0} move={b.move ?? "in"} dim={b.dim ?? 0} rate={b.rate ?? 1} />
    {b.rain && <Rain amount={200} opacity={0.5} />}
  </AbsoluteFill>
);

const FadeOutEnd: React.FC = () => {
  const frame = useCurrentFrame();
  const o = interpolate(frame, [(TOTAL_SEC - 1.2) * FPS, TOTAL_SEC * FPS], [0, 1], { ...clamp, easing: theme.ease.in });
  return <AbsoluteFill style={{ background: "#000", opacity: o }} />;
};

export const IplVideo: React.FC<{ range?: [number, number] }> = () => (
  <AbsoluteFill style={{ background: theme.colors.bg }}>
    {BEATS.map((b, i) => {
      const from = Math.round(b.s * FPS);
      const dur = Math.max(1, Math.round(b.e * FPS) - from);
      return (
        <Sequence key={i} from={from} durationInFrames={dur} name={isGfx(b) ? `${i} gfx` : `${i} ${b.clip.split("-").slice(0, 2).join("-")}`}>
          {isGfx(b)
            ? <b.g c={b.cues.map((t) => Math.round((t - b.s) * FPS))} {...(b.p ?? {})} />
            : <ClipView b={b} />}
        </Sequence>
      );
    })}
    <Grade />
    <Vignette />
    <Grain />
    <FadeOutEnd />
    <Audio src={staticFile("ipl/audio/voice-full.wav")} />
  </AbsoluteFill>
);
