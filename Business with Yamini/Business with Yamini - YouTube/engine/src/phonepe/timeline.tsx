// PhonePe "how it earns" — the edit. Times are seconds in audio/vo.wav (words.json / sentences.json).
// Each beat runs until the next one starts. V = real footage, G = scene with math/logo on top.
import React from "react";
import { AbsoluteFill, Audio, Sequence, interpolate, staticFile, useCurrentFrame } from "remotion";
import { Footage, Grade, Grain, Vignette, Move, clamp } from "../lib/fx";
import { theme } from "../lib/theme";
import * as A from "./gA";
import * as B from "./gB";
import { Still, clipPath } from "./kit";
import names from "./clips.json";

export const FPS = 30;
export const TOTAL_SEC = 715.4;
type Beat = { s: number; clip?: string; from?: number; move?: Move; g?: React.FC<any>; cues?: number[]; p?: Record<string, unknown> };
const V = (s: number, clip: string, from = 1, move: Move = "in"): Beat => ({ s, clip: clip.startsWith("ipl:") ? clip : (names as Record<string, string>)[clip], from, move });
const G = (s: number, g: React.FC<any>, cues: number[], p: Record<string, unknown> = {}): Beat => ({ s, g, cues, p });
const N = (n: string) => (names as Record<string, string>)[n];
const Pic: React.FC<any> = ({ c, ...p }) => <Still {...p} />;

export const BEATS: Beat[] = [
  // --- Hook
  V(0, "qr-stall", 1, "in"), V(2.7, "tap-phone", 1),
  G(5.4, A.PaySend, [6.0, 7.6, 9.2]),
  V(10.5, "ipl:mumbai-night-31067264.mp4", 2, "left"),
  G(11.9, A.SixMonths, [12.1, 17.9], { total: 4900, bg: N("bazaar-lights") }),
  G(20.3, A.NumOver, [21.7], { bg: "ipl:note-machine-a-31593748.mp4", txt: "₹26", unit: "crore / day", size: 230, mode: "slam", pos: "bottom" }),
  V(23.3, "crowd-cross", 2, "in"), V(25.4, "tea-night", 1, "out"),
  G(27.4, A.Speaker, [28.4]), V(30.4, "kirana-c", 2),
  V(32.9, "old-tv", 1), G(34.2, A.LogoOver, [34.4], { logo: "upi", bg: "ipl:tv-wall-7687807.mp4", w: 640 }), V(36.7, "worried", 1),
  V(39.7, "studio", 1),
  V(42.2, "couple-phone", 3, "in"), V(44.8, "kirana-d", 1), V(47.2, "shop-cloth", 1, "left"), V(49.2, "notes-flat", 1),
  // --- What happens behind one payment
  V(51.3, "blr", 1), V(53.4, "server-a", 1),
  V(55.4, "tea-man", 1), G(57.7, A.NumOver, [58.3], { bg: "scenes/teastall-clean.jpg", txt: "₹20", pos: "left", size: 260, mode: "drop" }),
  G(60.2, A.MoneyRoute, [61.6, 65.5, 67.2]),
  G(70.9, A.LogoOver, [73.4], { logo: "upi", bg: N("trails"), w: 700, dim: 0.2 }),
  G(74.3, A.LogoOver, [75.8], { logo: "npci", bg: "ipl:mumbai-night-31067264.mp4", w: 760, from: 8 }),
  G(77.7, A.RoadApps, [77.9, 78.9, 79.8]),
  V(83.4, "traffic-day", 1), V(85.9, "chai-pour", 1), G(87.8, A.NumOver, [88.9], { bg: N("blr-auto"), to: 82, pre: "", suf: "crore", lab: "payments / day", size: 230, pos: "right", color: "#F4EFE6" }),
  G(90.7, A.Share45, [92.9, 96.9, 99.0]),
  // --- Why it is free
  V(100.3, "card-a", 1), V(102.6, "card-b", 1), V(105.0, "card-c", 1),
  G(107.3, A.FeeZero, [108.5, 110.8]),
  V(111.9, "shop-woman", 1), V(113.9, "kirana-b", 1), V(115.6, "veg-man", 1), V(117.3, "veg-cart", 1, "left"),
  V(119.7, "wallet", 1), V(122.0, "server-c", 1), V(123.7, "security-a", 1), V(125.6, "code-night", 1),
  G(127.6, A.CostSlice, [129.6, 132.9]),
  V(134.4, "atm", 1), V(136.1, "ipl:control-room-a-2842988.mp4", 2), V(137.7, "ipl:india-govt-20794145.mp4", 6),
  G(139.6, A.NumOver, [141.8], { bg: "ipl:indian-notes-4112699.mp4", to: 2000, suf: "crore", lab: "government support", size: 200, pos: "bottom" }),
  V(143.3, "meeting", 1), V(146.6, "night-man", 1),
  V(149.2, "crowd-dense", 1), V(151.6, "calc-a", 1),
  G(153.8, A.LossYears, [154.6, 159.2]),
  V(161.6, "night-team", 1), V(164.1, "bed-phone", 0), V(166.6, "family-phone", 1),
  V(169.0, "tea-cups", 1), V(170.6, "auto-in", 1),
  // --- Milk at the back
  G(172.1, A.MilkAisle, [0]), V(176.8, "cart", 1), V(179.0, "aisle", 1), V(181.1, "aisle-low", 1),
  G(183.0, A.MilkAisle, [183.9], { upi: true }), V(185.7, "bikes", 4), V(188.0, "blr-auto", 2, "left"),
  // --- One: us
  V(189.9, "crowd-cross", 7, "out"), V(191.5, "couple-phone", 1), V(194.2, "type-phone", 1), V(197.1, "papers", 1), V(198.7, "ipl:remote-at-tv-7184588.mp4", 2), V(199.6, "gas", 1), V(200.4, "form", 1), V(201.3, "gold", 1), V(202.4, "blr-auto", 4),
  G(203.4, A.TwoStreams, [204.9, 206.1, 207.9, 208.9]),
  G(210.5, A.RechargeBill, [212.5]),
  V(215.4, "notes-flat", 6), V(217.5, "elder-phone", 1),
  G(219.2, A.NumOver, [222.0], { bg: N("crowd-dense"), to: 26, pre: "", suf: "crore", lab: "people, every month", size: 240, pos: "bottom", color: "#F4EFE6", from: 6 }),
  V(223.6, "lane", 2), G(225.8, A.PerHead, [227.0, 229.6, 232.0]),
  V(233.4, "cash-shop", 1), V(235.3, "auto-in", 4), V(237.0, "tea-cups", 7), V(239.1, "wallet", 7),
  G(240.7, A.Multiply, [241.1, 243.6]),
  // --- Two: the speaker
  G(245.8, A.Speaker, [246.9], { z0: 1.12, z1: 1.2 }), V(248.4, "kirana-c", 1), V(251.0, "shops-night", 1), V(253.4, "veg-old", 5), V(255.6, "kirana-d", 6),
  G(258.5, A.FakeShot, [259.8]), G(261.5, A.Speaker, [262.6, 265.3], { z0: 1.3, z1: 1.15 }), G(265.0, A.Speaker, [265.9], { amount: "₹500", lab: "received" }),
  V(267.0, "shop-cloth", 5), V(269.4, "shop-woman", 8, "out"),
  G(272.3, A.RentTag, [273.5, 274.3, 275.5]),
  G(277.6, A.Machines, [279.5, 284.1]),
  V(286.7, "calc-a", 5), G(288.7, A.RentMath, [289.0, 290.9, 293.6]),
  V(295.2, "veg-old", 1), V(297.0, "shop-woman", 5), G(299.0, A.Speaker, [301.6], { z0: 1.02, z1: 1.25 }),
  V(303.0, "lane", 5), V(305.0, "ipl:hands-count-notes-15534764.mp4", 2),
  // --- Three: loans
  V(307.8, "kirana-c", 5, "out"), V(310.2, "kirana-b", 4), G(312.1, A.NumOver, [314.1], { bg: N("festival"), txt: "₹2 lakh", size: 230, pos: "bottom", mode: "rise" }),
  V(315.4, "desk-docs", 1), V(317.0, "papers", 4), V(318.5, "paper-sort", 1), V(320.3, "worried", 5), V(322.0, "qr-stall", 5),
  V(324.2, "veg-pack", 1), G(325.9, B.History, [326.3, 333.8, 335.4]),
  G(337.6, B.LoanOffer, [339.9]),
  G(341.6, B.LoanChain, [344.2, 345.5, 348.3, 351.3]),
  V(352.4, "tea-cups", 5), V(354.0, "clock", 1), G(355.8, B.DailyCut, [356.6, 358.2, 360.3]),
  V(362.0, "kirana-b", 7), V(364.2, "ipl:contract-sign-7841671.mp4", 1),
  G(366.4, B.Jump, [371.6, 374.8, 375.3], { a: 11, b: 4500, la: "one year", lb: "2 years later", bg: "ipl:note-machine-b-31597204.mp4" }),
  G(377.0, B.Jump, [384.2, 380.8, 381.0], { a: 370, b: 900, la: "same time last year", lb: "this 6 months", bg: "ipl:hands-count-notes-15534764.mp4" }),
  G(386.4, B.Of100, [387.6, 390.2], { n: 18, big: "₹18", lab: "of every ₹100, from loans", bg: N("notes-flat") }),
  V(393.2, "qr-stall", 8), V(395.8, "tea-man", 5), G(398.0, B.QrRecord, [401.2]),
  // --- The scary day
  V(404.2, "night-man", 3), V(406.3, "road-night", 3), G(408.1, B.DateHit, [408.3, 409.3], { a: "2020", b: "5 March", bg: "ipl:rain-streetlight-4323285.mp4" }),
  G(410.9, B.RbiShot, [412.4]), V(414.5, "lane", 7), V(416.3, "ipl:indian-notes-4112699.mp4", 5),
  G(418.3, B.Pillar, [418.7, 420.2, 422.8, 424.1]),
  V(425.5, "crowd-dense", 12), G(427.6, B.Clock24, [427.9, 429.9]),
  V(432.0, "tap-close", 1), V(434.6, "server-b", 1), V(436.6, "shutter", 0),
  V(438.0, "night-team", 1), V(440.4, "sunrise", 1), V(442.7, "market-fall", 1), V(445.3, "shop-cloth", 4, "left"), V(446.7, "boxes", 3), V(448.4, "veg-man", 8), G(450.0, B.LightsOut, [451.5], { bg: N("shops-night"), from: 2 }),
  // --- Who owns it
  V(454.2, "delhi", 1), V(456.0, "startup", 8), G(457.8, B.Names, [458.0, 459.1, 460.2]),
  G(461.9, Pic, [], { src: "brand/photo-flipkart.jpg", z0: 1.02, z1: 1.12 }),
  G(465.5, B.Nest, [465.8, 468.5, 473.1]),
  G(479.3, B.WalShare, [480.6]),
  V(483.0, "veg-pack", 5), V(485.0, "walmart", 1), V(487.0, "cart", 6),
  V(489.2, "market-red", 1), V(491.2, "trails", 6), V(493.0, "studio", 5),
  G(495.3, B.ProfitFlip, [495.8, 501.0]),
  G(503.7, B.Levers, [504.4, 506.0, 508.6, 511.0]),
  V(512.0, "ipl:note-machine-a-31593748.mp4", 6), V(514.3, "boxes", 6),
  // --- UPI charges?
  V(517.4, "crowd-cross", 10), G(519.6, A.LogoOver, [519.8], { logo: "upi", bg: N("traffic-day"), w: 640, from: 6 }), V(521.6, "ipl:india-govt-20794145.mp4", 10), V(523.2, "paper-stack", 1),
  G(524.8, B.FeeRule, [526.7, 528.6, 532.3, 534.6]),
  V(535.7, "shop-cloth", 8), V(538.6, "cash-shop", 5),
  V(541.7, "family-phone", 9), V(543.2, "couple-phone", 5), G(545.6, B.FreeZone, [547.6]),
  V(550.5, "delhi", 5), G(552.4, B.Of100, [552.8, 554.5], { n: 96, big: "96%", lab: "no change", hotColor: "#4CC38A", bg: N("veg-cart") }),
  G(558.0, B.Postpone, [558.9, 562.1]),
  G(563.3, B.FakeMsg, [565.0, 569.3]),
  V(570.0, "road-night", 5), V(572.4, "notes-flat", 5), V(574.8, "road-night", 1), V(576.9, "toll-a", 1), V(579.1, "toll-b", 1),
  V(581.5, "paper-sort", 5), G(583.2, B.Cap30, [586.6, 999, 999]),
  V(590.3, "crowd-dense", 9), V(592.6, "bikes", 1), V(594.8, "jam-night", 1),
  G(597.3, B.RbiShot, [597.5]), G(599.9, B.Cap30, [600.0, 600.2, 601.2]),
  V(602.8, "paper-stack", 5), V(605.9, "blr", 6), V(608.2, "flyover-night", 5),
  // --- Three checks
  V(610.2, "veg-man", 5), G(613.6, A.RechargeBill, [618.1, 619.6], { tip: true }), G(622.3, B.TwoTotals, [624.0, 626.9]),
  V(628.5, "kirana-d", 9), G(630.8, B.LoanOffer, [631.6], { day: true }), V(636.0, "wallet", 5), V(637.6, "calc-a", 8),
  G(639.0, B.GetRepay, [639.3, 640.9, 645.4]), V(647.8, "form", 5), V(649.4, "ipl:contract-sign-7841671.mp4", 4),
  V(650.9, "crowd-cross", 13), G(652.9, B.PinPad, [653.1, 655.4], { mode: "receive" }), G(656.7, B.PinPad, [657.0, 659.1], { mode: "pay" }),
  V(661.1, "scammer", 1), V(662.9, "woman-call", 0), G(664.6, B.CallCut, [666.5]),
  // --- Close
  V(667.8, "chai-pan", 1), V(669.9, "qr-stall", 11), V(672.2, "type-phone", 8), V(674.4, "shops-night", 5),
  V(676.2, "bazaar-lights", 2), V(677.4, "type-phone", 3), G(678.5, A.Speaker, [678.8], { z0: 1.2, z1: 1.25 }), G(679.6, B.LoanOffer, [679.7]),
  V(682.0, "boxes", 5), V(684.3, "diya", 1), V(686.4, "ipl:note-machine-b-31597204.mp4", 3), V(688.9, "type-phone", 5),
  V(691.4, "elder-phone", 5), V(694.0, "kirana-c", 8), V(696.4, "couple-phone", 8), V(698.8, "bazaar-lights", 6),
  V(701.7, "blr-auto", 6), V(704.2, "trails", 9), G(706.9, B.EndName, [707.5], { bg: N("sunrise") }),
  V(709.8, "tea-night", 5), V(712.2, "chai-pour", 5),
];

const ClipView: React.FC<{ b: Beat }> = ({ b }) => <Footage src={clipPath(b.clip!)} from={b.from ?? 0} move={b.move ?? "in"} />;
const FadeOutEnd: React.FC = () => {
  const o = interpolate(useCurrentFrame(), [(TOTAL_SEC - 1) * FPS, TOTAL_SEC * FPS], [0, 1], { ...clamp, easing: theme.ease.in });
  return <AbsoluteFill style={{ background: "#000", opacity: o }} />;
};

export const PhonePeVideo: React.FC = () => (
  <AbsoluteFill style={{ background: theme.colors.bg }}>
    {BEATS.map((b, i) => {
      const from = Math.round(b.s * FPS);
      const dur = Math.max(1, Math.round((BEATS[i + 1]?.s ?? TOTAL_SEC) * FPS) - from);
      return (
        <Sequence key={i} from={from} durationInFrames={dur} name={b.clip ?? `${i} gfx`}>
          {b.g ? <b.g c={(b.cues ?? []).map((t) => Math.round((t - b.s) * FPS))} {...(b.p ?? {})} /> : <ClipView b={b} />}
        </Sequence>
      );
    })}
    <Grade /><Vignette /><Grain /><FadeOutEnd />
    <Audio src={staticFile("phonepe/audio/vo.wav")} />
  </AbsoluteFill>
);
