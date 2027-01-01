import React from 'react';
import {AbsoluteFill, Audio, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {BeatCam, Cam, Finish, Key, easeOut, mix, tw} from './lib';
import {Human, Look} from './Human';
import {Auto, Cab, Coin, Ring, Street, Tower, Trail, World, arc} from './World';

// Voice timings (Yamini-2.0, rapido.wav, 40.72 s), from chunked Whisper word times
export const RAPIDO_TOTAL = 40.72;
const H = Math.PI / 2;

// people
const DRIVER: Look = {kind: 'peasant', top: '#b39a68', legs: '#8a7650', feet: '#2b211a', hair: 'SimpleParted', hairCol: '#16110d'};
const DRIVER2: Look = {kind: 'peasant', top: '#a8916a', legs: '#6e5f45', feet: '#222', hair: 'Buzzed', beard: true};
const RIDER: Look = {kind: 'peasant', top: '#1565c0', legs: '#2b2f3a', feet: '#222', hair: 'Buzzed'};
const RIDER2: Look = {kind: 'peasant', body: 'f', top: '#c2185b', legs: '#f3e5c8', feet: '#3a2a1e', hair: 'Long'};
const RIDER3: Look = {kind: 'peasant', top: '#f5f5f0', legs: '#37474f', feet: '#222', hair: 'SimpleParted'};
const RIDER4: Look = {kind: 'peasant', body: 'f', top: '#00897b', legs: '#263238', feet: '#2b211a', hair: 'Buns'};

// layout
const LANE = -2.2;          // hero lane (z)
const KERB = -3.7;          // parked autos (z)
const TOWER: number[] = [-178, 0, 0];
const TOWER_TOP = [TOWER[0] + 8, 66, 0];
const B_X = -34, CAB_X = -42; // the "old model" auto and the cab, parked

// seat offsets inside the auto (local), tuned on stills
const SEAT_D = [0.1, 0.42, 0];
const SEAT_P = [-0.6, 0.47, 0];

// hero auto A: drives in, stops at x=0 by 3.0 s
const aX = (t: number) => (t < 3 ? mix(-16, 0, easeOut(Math.min(1, t / 3))) : 0);
// arriving auto C (customer pick-up)
const cX = (t: number) => mix(-18, 9.2, easeOut(tw(t, 26.0, 27.7)));

// coin stack over an auto: n coins, top coin index
const Stack: React.FC<{base: number[]; n: number; drop?: number}> = ({base, n, drop = 0}) => (
  <group>
    {Array.from({length: Math.floor(n)}).map((_, i) => (
      <Coin key={i} pos={[base[0] + Math.sin(i * 2.3) * 0.012, base[1] + i * 0.05, base[2] + Math.cos(i * 1.7) * 0.012]} />
    ))}
    {drop > 0 && drop < 1 ? <Coin pos={[base[0], base[1] + Math.floor(n) * 0.05 + (1 - easeOut(drop)) * 1.4, base[2]]} rot={[(1 - drop) * 6, 0, (1 - drop) * 3]} /> : null}
  </group>
);

// coins arriving one by one: returns count and the falling coin's progress
const arrivals = (t: number, times: number[], dur = 0.35) => {
  let n = 0, drop = 0;
  for (const s of times) { if (t >= s + dur) n++; else if (t >= s) drop = (t - s) / dur; }
  return {n, drop};
};

const Scene: React.FC<{t: number}> = ({t}) => {
  // ---- hero auto A ----
  const ax = aX(t);
  const spinA = t < 3 ? ((ax + 16) / 0.28) : 16 / 0.28;
  const stackA = [ax - 0.2, 2.09, LANE];
  // fare coins (3.3-4.4) then the timelapse rides (19.5-22.8)
  const fare = [3.35, 3.6, 3.85, 4.1, 4.35];
  const later = Array.from({length: 22}).map((_, i) => 19.7 + i * 0.14);
  const A = arrivals(t, [...fare, ...later], 0.3);

  // ---- old model auto B (6.5-11.3): stack grows but a cut flies to the tower each ride ----
  const stackB = [B_X - 0.2, 2.09, KERB];
  const rideB = [7.1, 8.3, 9.5];
  const B = arrivals(t, rideB.flatMap((s) => [s, s + 0.15, s + 0.3]), 0.3);
  const cuts = rideB.map((s) => tw(t, s + 0.55, s + 2.0, (x) => x));
  const cutTaken = cuts.filter((k) => k >= 1).length;
  const bTop = [stackB[0], stackB[1] + (B.n - cutTaken) * 0.05, stackB[2]];

  // ---- "Rapido removed the cut" (11.3-13.0): A's ghost line to the tower snaps away ----
  const ghostIn = tw(t, 11.35, 11.9), ghostOut = tw(t, 12.3, 12.9);
  // ---- daily fee (13-19.5): one coin from the driver drops into a green ring under A ----
  const feeK = tw(t, 15.9, 16.9, (x) => x);
  const ringA = tw(t, 16.85, 17.6, easeOut);
  const ringOn = t > 16.85 ? 0.55 + 0.35 * (1 - ringA) : 0;
  // ---- timelapse riders (19.5-22.9) ----
  const tl = t >= 19.5 && t < 22.9;
  const riderIdx = tl ? Math.floor((t - 19.5) / 0.55) : -1;
  const riders = [RIDER2, RIDER3, RIDER4, RIDER, RIDER2, RIDER3, RIDER4];
  const showRiderA = (t < 3.2) || (tl && riderIdx % 2 === 0);
  // ---- many autos joining (22.9-25.8) ----
  const joinK = (i: number) => tw(t, 22.9 + i * 0.16, 24.6 + i * 0.16);
  // ---- copycats (29.6-34.6): B and the cab lose their tower lines, get rings ----
  const copyIn = tw(t, 29.7, 30.3), copyOut = tw(t, 32.3, 32.9);
  const copyRing = tw(t, 33.3, 34.1, easeOut);
  const sunDir = tl ? [Math.cos(0.4 + (t - 19.5) * 0.7) * 0.8, 0.75, 0.38] : [0.55, 0.78, 0.38];

  const keys: Key[] = [
    // hook: low roadside, auto rolls toward camera then we swing beside the rider
    {t: 0, pos: [4.2, 1.15, 0.6], look: [-0.4, 1.15, LANE], fov: 36, push: 0.0},
    {t: 2.9, move: 0.3, pos: [4.2, 1.15, 0.6], look: [-0.4, 1.15, LANE], fov: 36, push: 0.0},
    // "not even one rupee commission": push to the fare stack
    {t: 3.35, move: 0.5, pos: [7.0, 5.0, 3.0], look: [-0.25, 2.3, LANE], fov: 28, push: 0.15},
    // "so how does it earn?": crane up over the city
    {t: 5.0, move: 0.7, pos: [16, 28, 2.5], look: [-8, 0, -1.5], fov: 42, push: 0.08},
    // Ola/Uber: old-model auto, tower behind
    {t: 6.55, move: 0.6, pos: [B_X + 15, 1.5, -1.4], look: [B_X - 25, 6.5, -2.8], fov: 40, push: 0.1},
    {t: 9.3, move: 0.5, pos: [B_X + 5.5, 1.9, 0.6], look: [-110, 22, -1.2], fov: 44, push: 0.05},
    // "Rapido removed that cut": back to A with the tower in frame
    {t: 11.3, move: 0.55, pos: [15, 1.5, -0.2], look: [-25, 6.5, -2.2], fov: 40, push: 0.1},
    // daily fee: driver, coin, ring
    {t: 13.0, move: 0.5, pos: [0.9, 1.75, 1.5], look: [0.1, 1.4, LANE], fov: 34, push: 0.12},
    {t: 16.6, move: 0.45, pos: [4.2, 3.2, 3.6], look: [-0.2, 0.2, LANE], fov: 38, push: 0.1},
    // Netflix line: slow drift
    {t: 17.5, move: 0.6, pos: [-3.8, 2.4, 4.2], look: [0, 0.9, LANE], fov: 36, push: 0.1},
    // timelapse: wide static, stack grows
    {t: 19.5, move: 0.5, pos: [5.5, 3.4, 6.5], look: [-0.3, 1.6, LANE], fov: 38, push: 0.15},
    // drivers all come over: aerial
    {t: 22.9, move: 0.7, pos: [24, 22, 1.5], look: [-6, 0, -0.5], fov: 44, push: 0.12},
    // pick-up: customer waves, auto C arrives
    {t: 25.8, move: 0.6, pos: [15.0, 1.6, -0.6], look: [10.0, 1.2, -5.0], fov: 38, push: 0.1},
    {t: 27.6, move: 0.45, pos: [14.5, 1.8, 0.4], look: [9.4, 1.1, -4.4], fov: 42, push: 0.08},
    // Uber, Ola copied: wide on B and the cab with the tower
    {t: 29.6, move: 0.6, pos: [B_X + 20, 1.7, -1.2], look: [B_X - 25, 6.5, -2.8], fov: 40, push: 0.1},
    {t: 33.2, move: 0.45, pos: [B_X + 5, 3.6, 4.2], look: [B_X - 3, 0.4, KERB], fov: 42, push: 0.08},
    // CTA: Rapido? Uber? Ola?
    {t: 35.0, move: 0.5, pos: [6.5, 2.4, 6.0], look: [0, 1.2, LANE], fov: 40, push: 0.08},
    {t: 37.16, move: 0.4, pos: [3.0, 1.6, 1.4], look: [0, 1.3, LANE], fov: 34, push: 0.06},
    {t: 38.06, move: 0.45, pos: [CAB_X + 3.6, 1.4, 0.8], look: [CAB_X, 0.9, KERB], fov: 36, push: 0.06},
    {t: 38.86, move: 0.45, pos: [B_X + 3.0, 1.6, 0.6], look: [B_X, 1.3, KERB], fov: 34, push: 0.06},
    // back to the opening frame for the loop
    {t: 39.8, move: 0.85, pos: [4.2, 1.15, 0.6], look: [-0.4, 1.15, LANE], fov: 36, push: 0.0},
  ];

  const many = Array.from({length: 12}).map((_, i) => {
    const side = i % 2 ? 1 : -1;
    const k = joinK(i);
    const x0 = side * (70 + i * 6), x1 = side * (8 + i * 3.2);
    const lane = side === 1 ? 2.2 : LANE;
    return {x: mix(x0, x1, easeOut(k)), z: lane + (i % 3 === 0 ? -1.4 * Math.sign(lane) : 0), rot: side === 1 ? Math.PI : 0, k, i};
  });

  return (
    <World at={[t > 22.9 && t < 25.8 ? 0 : t > 29.6 && t < 35 ? B_X : 0, 0, 0]} size={t > 22.9 && t < 25.8 ? 40 : 16} sunDir={sunDir}>
      <Street x0={-160} x1={70} seed={3} noTree={[[2, 20, -1]]} />
      <Tower pos={TOWER} h={72} />

      {/* hero auto A with driver and rider */}
      <Auto pos={[ax, 0, LANE]} spin={spinA}>
        <Human look={DRIVER} clip="Sitting_Idle_Loop" t={t} pos={SEAT_D} rotY={H} />
        {showRiderA ? <Human look={tl ? riders[riderIdx % riders.length] : RIDER} clip="Sitting_Talking_Loop" t={t + 0.7} pos={SEAT_P} rotY={H} /> : null}
      </Auto>
      <Stack base={stackA} n={A.n} drop={A.drop} />
      {/* the old commission line from A to the tower, then it breaks */}
      {ghostIn > 0 && ghostOut < 1 ? <Trail a={[stackA[0], stackA[1] + 0.3, stackA[2]]} b={TOWER_TOP} h={14} from={ghostOut} to={ghostIn} col="#ff5a4e" op={0.9 * (1 - ghostOut)} r={0.06} /> : null}
      {/* daily fee coin from the driver into the ground ring */}
      {feeK > 0 && feeK < 1 ? <Coin pos={arc([0.45, 1.3, LANE + 0.3], [1.9, 0.1, LANE - 0.2], feeK, 0.7)} rot={[feeK * 9, 0, 0]} s={1.1} /> : null}
      <Ring pos={[ax - 0.2, 0.03, LANE]} r={mix(0.4, 1.9, ringA)} a={ringOn} col="#5df08a" w={0.09} />
      <Ring pos={[ax - 0.2, 0.03, LANE]} r={1.9} a={t > 17.6 ? 0.35 : 0} col="#5df08a" w={0.05} />

      {/* old-model auto B (black canopy) with driver, stack and cuts to the tower */}
      <Auto pos={[B_X, 0, KERB]} body="#f2c200" roof="#1d1d1d">
        <Human look={DRIVER2} clip="Sitting_Idle_Loop" t={t + 2} pos={SEAT_D} rotY={H} />
      </Auto>
      <Stack base={stackB} n={B.n - cutTaken} drop={B.drop} />
      {rideB.map((s, i) => {
        const k = cuts[i];
        if (k <= 0 || k >= 1) return null;
        const p = arc(bTop, TOWER_TOP, k, 16);
        return (
          <group key={i}>
            <Coin pos={p} rot={[k * 12, k * 4, 0]} s={1 + k * 2} />
            <Trail a={bTop} b={TOWER_TOP} h={16} from={Math.max(0, k - 0.25)} to={k} col="#ff5a4e" op={0.8} r={0.04 + k * 0.08} />
          </group>
        );
      })}
      {/* copycats: lines from B and cab to the tower, then gone, then rings */}
      {copyIn > 0 && copyOut < 1 ? (
        <>
          <Trail a={[B_X - 0.2, 2.4, KERB]} b={TOWER_TOP} h={14} from={copyOut} to={copyIn} col="#ff5a4e" op={0.9 * (1 - copyOut)} r={0.06} />
          <Trail a={[CAB_X, 1.6, KERB]} b={TOWER_TOP} h={14} from={copyOut} to={copyIn} col="#ff5a4e" op={0.9 * (1 - copyOut)} r={0.06} />
        </>
      ) : null}
      <Ring pos={[B_X - 0.2, 0.03, KERB]} r={mix(0.4, 1.9, copyRing)} a={t > 33.3 ? 0.4 + 0.4 * (1 - copyRing) : 0} col="#5df08a" w={0.08} />
      <Ring pos={[CAB_X, 0.03, KERB]} r={mix(0.4, 2.6, copyRing)} a={t > 33.3 ? 0.4 + 0.4 * (1 - copyRing) : 0} col="#5df08a" w={0.08} />
      <Cab pos={[CAB_X, 0, KERB]} col="#f4f4f2" />

      {/* many drivers joining (aerial) */}
      {t > 22.5 && t < 26 ? many.map((m) => (
        <group key={m.i}>
          <Auto pos={[m.x, 0, m.z]} rotY={m.rot} spin={m.x / 0.28} body={m.i % 3 ? '#2e7d32' : '#1f6b3a'} roof="#f2c200" />
          <Ring pos={[m.x, 0.03, m.z]} r={mix(0.5, 1.9, tw(m.k, 0.85, 1))} a={m.k > 0.85 ? 0.6 : 0} col="#5df08a" w={0.09} />
        </group>
      )) : null}

      {/* pick-up: customer waves, auto C pulls up */}
      {t > 25 && t < 30 ? (
        <>
          <Human look={RIDER4} clip={t < 27.7 ? 'Interact' : 'Idle_Loop'} t={t} pos={[11.0, 0.15, -5.4]} rotY={0} />
          <Human look={RIDER3} clip="Walk_Loop" t={t} pos={[mix(19, 13, tw(t, 25.8, 29.6, (x) => x)), 0.15, -6.2]} rotY={-H} />
          <Auto pos={[cX(t), 0, KERB]} spin={cX(t) / 0.28}>
            <Human look={DRIVER} clip="Sitting_Idle_Loop" t={t + 1} pos={SEAT_D} rotY={H} />
          </Auto>
          <Ring pos={[cX(t) - 0.2, 0.03, KERB]} r={1.9} a={0.35} col="#5df08a" w={0.05} />
        </>
      ) : null}

      {t < 2.9 ? (() => { const k = tw(t, 0, 2.9); return <Cam pos={[ax + mix(5.2, 4.2 - 0, k), mix(0.9, 1.15, k), mix(-0.2, 0.6, k)]} look={[ax - 0.3, 1.15, LANE]} fov={36} />; })() : <BeatCam t={t} keys={keys} />}
    </World>
  );
};

export const RapidoReel: React.FC = () => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  return (
    <AbsoluteFill style={{background: '#000'}}>
      <Scene t={f / fps} />
      <Finish frame={f} vig={0.3} />
      <Audio src={staticFile('rapido.wav')} />
    </AbsoluteFill>
  );
};
