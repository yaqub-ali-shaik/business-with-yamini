import React, {useMemo} from 'react';
import * as THREE from 'three';
import {AbsoluteFill, Audio, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {BeatCam, Finish, Key, easeOut, mix, tw} from './lib';
import {Human, Look} from './Human';
import {Notes, Ring, Street, Trail, Tree, World, arc} from './World';

// Voice timings (Yamini-2.0, phonepe.wav, 44.0 s), from chunked Whisper word times
export const PHONEPE_TOTAL = 44.0;
const PI = Math.PI;

const OWNER: Look = {kind: 'peasant', top: '#f3efe4', legs: '#5d4b3a', feet: '#2b211a', hair: 'Buzzed', beard: true, hairCol: '#1d1712'};
const CUSTOMER: Look = {kind: 'peasant', body: 'f', top: '#1e88e5', legs: '#263238', feet: '#2b211a', hair: 'Long'};

// hero shop on the -z pavement at x = 0
const CZ = -6.3;          // counter front line
const CTOP = 1.05;        // counter top height (world)
const SPK = [0.32, CTOP, CZ - 0.05];
const QR = [-0.18, CTOP, CZ - 0.02];
const CASH = [0.62, CTOP, CZ - 0.25];
const BANK = [-9, 0, 6.4];
const INS = [10, 0, 7.2];

// ---- canvas: QR-like pattern (random, not a real code) ----
let qrT: THREE.Texture | null = null;
const qrTex = () => {
  if (qrT) return qrT;
  const c = document.createElement('canvas'); c.width = c.height = 256; const g = c.getContext('2d')!;
  g.fillStyle = '#fff'; g.fillRect(0, 0, 256, 256);
  const n = 25, s = 200 / n;
  for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) { const r = Math.sin(x * 12.9 + y * 78.2) * 43758.5; if (r - Math.floor(r) > 0.5) { g.fillStyle = '#111'; g.fillRect(28 + x * s, 28 + y * s, s, s); } }
  for (const [x, y] of [[28, 28], [172, 28], [28, 172]]) { g.fillStyle = '#111'; g.fillRect(x, y, 56, 56); g.fillStyle = '#fff'; g.fillRect(x + 8, y + 8, 40, 40); g.fillStyle = '#111'; g.fillRect(x + 16, y + 16, 24, 24); }
  qrT = new THREE.CanvasTexture(c); qrT.colorSpace = THREE.SRGBColorSpace; return qrT;
};
// shelves of packets
const PACK = ['#e53935', '#fdd835', '#43a047', '#1e88e5', '#fb8c00', '#8e24aa', '#f4511e', '#00acc1', '#c0ca33', '#6d4c41'];

const Shop: React.FC = () => {
  const wood = useMemo(() => new THREE.MeshStandardMaterial({color: '#8a5a3b', roughness: 0.7}), []);
  const packs = useMemo(() => {
    const out: {p: number[]; s: number[]; c: string}[] = [];
    for (let row = 0; row < 4; row++) for (let i = 0; i < 16; i++) {
      const r = Math.abs(Math.sin(i * 7.1 + row * 3.3));
      out.push({p: [-1.9 + i * 0.25, 1.0 + row * 0.5 + 0.12 + r * 0.04, -7.3], s: [0.2, 0.22 + r * 0.12, 0.14], c: PACK[(i * 3 + row) % PACK.length]});
    }
    return out;
  }, []);
  return (
    <group>
      {/* back wall + shelves */}
      <mesh position={[0, 1.8, -7.46]} receiveShadow><boxGeometry args={[4.4, 3.6, 0.05]} /><meshStandardMaterial color="#efe6d2" roughness={0.9} /></mesh>
      {[0, 1, 2, 3].map((r) => <mesh key={r} position={[0, 1.0 + r * 0.5, -7.3]} material={wood} castShadow receiveShadow><boxGeometry args={[4.2, 0.04, 0.32]} /></mesh>)}
      {packs.map((k, i) => <mesh key={i} position={[k.p[0], k.p[1] + k.s[1] / 2 - 0.12, k.p[2]]} castShadow><boxGeometry args={k.s as [number, number, number]} /><meshStandardMaterial color={k.c} roughness={0.5} /></mesh>)}
      {/* counter: wooden body, glass top */}
      <mesh position={[0, CTOP / 2 + 0.15, CZ - 0.3]} material={wood} castShadow receiveShadow><boxGeometry args={[2.6, CTOP - 0.15, 0.6]} /></mesh>
      <mesh position={[0, CTOP + 0.01 - 0.0, CZ - 0.3]} castShadow receiveShadow><boxGeometry args={[2.7, 0.03, 0.66]} /><meshStandardMaterial color="#6e4a33" roughness={0.45} /></mesh>
      {/* jars on counter */}
      {[-1.0, -0.8, -0.6].map((x, i) => (
        <group key={x} position={[x, CTOP + 0.15, CZ - 0.35]}>
          <mesh castShadow><cylinderGeometry args={[0.08, 0.08, 0.26, 20]} /><meshPhysicalMaterial color="#e8f4f8" transparent opacity={0.35} roughness={0.05} /></mesh>
          <mesh position={[0, -0.04, 0]}><cylinderGeometry args={[0.07, 0.07, 0.16, 16]} /><meshStandardMaterial color={['#f9a825', '#d84315', '#7cb342'][i]} roughness={0.6} /></mesh>
          <mesh position={[0, 0.15, 0]}><cylinderGeometry args={[0.085, 0.085, 0.04, 20]} /><meshStandardMaterial color="#c62828" /></mesh>
        </group>
      ))}
      {/* QR stand (generic) */}
      <group position={QR as [number, number, number]} rotation={[-0.25, 0.25, 0]}>
        <mesh position={[0, 0.13, 0]} castShadow><boxGeometry args={[0.17, 0.24, 0.008]} /><meshStandardMaterial color="#f5f5f5" roughness={0.3} /></mesh>
        <mesh position={[0, 0.14, 0.0045]}><planeGeometry args={[0.13, 0.13]} /><meshBasicMaterial map={qrTex()} /></mesh>
        <mesh position={[0, 0.005, -0.04]}><boxGeometry args={[0.17, 0.01, 0.1]} /><meshStandardMaterial color="#ddd" /></mesh>
      </group>
      {/* cash box */}
      <mesh position={[CASH[0], CASH[1] + 0.06, CASH[2]]} castShadow><boxGeometry args={[0.36, 0.12, 0.26]} /><meshStandardMaterial color="#455a64" metalness={0.5} roughness={0.4} /></mesh>
    </group>
  );
};

// payment speaker: small dark box with grill and a light ring
const Speaker: React.FC<{glow: number}> = ({glow}) => (
  <group position={SPK as [number, number, number]} rotation={[0, -0.35, 0]}>
    <mesh position={[0, 0.09, 0]} castShadow><boxGeometry args={[0.13, 0.18, 0.11]} /><meshStandardMaterial color="#26282c" roughness={0.45} /></mesh>
    <mesh position={[0, 0.185, 0]} castShadow><cylinderGeometry args={[0.055, 0.065, 0.02, 28]} /><meshStandardMaterial color="#1a1b1e" roughness={0.4} /></mesh>
    {Array.from({length: 20}).map((_, i) => <mesh key={i} position={[-0.04 + (i % 5) * 0.02, 0.05 + Math.floor(i / 5) * 0.02, 0.0555]}><circleGeometry args={[0.005, 8]} /><meshBasicMaterial color="#0b0b0c" /></mesh>)}
    <mesh position={[0, 0.155, 0.0556]}><planeGeometry args={[0.09, 0.012]} /><meshBasicMaterial color={new THREE.Color('#2ee38a').multiplyScalar(0.4 + glow * 2.2)} toneMapped={false} /></mesh>
  </group>
);

// city grid for the aerials: shops light up as speakers spread
const CityGrid: React.FC<{lit: number; rise: number; t: number}> = ({lit, rise, t}) => {
  const data = useMemo(() => {
    const out: {x: number; z: number; w: number; d: number; h: number; c: string; dist: number}[] = [];
    const cols = ['#e9dcc3', '#d7e3ea', '#efd3c8', '#f1e4a8', '#cfe0cf', '#e6cfe0', '#f3efe6', '#d9cbb2'];
    for (let gx = -7; gx <= 7; gx++) for (let gz = -7; gz <= 4; gz++) {
      if (gz === 0 || gz === -1) continue; // the hero street corridor
      for (let k = 0; k < 4; k++) {
        const r = (n: number) => { const v = Math.sin((gx * 31 + gz * 17 + k * 7) * 12.9898 + n * 78.233) * 43758.5453; return v - Math.floor(v); };
        const x = gx * 24 + (k % 2) * 11 - 5, z = gz * 24 + Math.floor(k / 2) * 11 - 5;
        out.push({x, z, w: 8 + r(1) * 2, d: 8 + r(2) * 2, h: 4 + r(3) * 10, c: cols[Math.floor(r(4) * cols.length)], dist: Math.hypot(x, z) / 190 + r(5) * 0.12});
      }
    }
    return out;
  }, []);
  return (
    <group>
      {data.map((b, i) => (
        <group key={i}>
          <mesh position={[b.x, b.h / 2, b.z]} castShadow receiveShadow><boxGeometry args={[b.w, b.h, b.d]} />{[0, 1, 2, 3, 4, 5].map((m) => <meshStandardMaterial key={m} attach={`material-${m}`} color={m === 2 ? '#77736c' : b.c} roughness={0.95} />)}</mesh>
          {lit > b.dist ? (
            <mesh position={[b.x, b.h + 0.6, b.z]}><sphereGeometry args={[1.3, 14, 10]} /><meshBasicMaterial color="#38f095" toneMapped={false} /></mesh>
          ) : null}
          {rise > 0 && i % 3 === 0 ? (() => {
            const ph = ((t * 0.9 + (i % 11) * 0.09) % 1);
            const top = [0, 95, -10];
            const p = [mix(b.x, top[0], ph * ph), mix(b.h + 1, top[1], ph), mix(b.z, top[2], ph * ph)];
            return <mesh position={p as [number, number, number]}><sphereGeometry args={[1.1, 10, 8]} /><meshBasicMaterial color="#ffd36b" transparent opacity={rise * (1 - ph * 0.6)} toneMapped={false} /></mesh>;
          })() : null}
        </group>
      ))}
      <mesh rotation={[-PI / 2, 0, 0]} position={[0, -0.03, 0]} receiveShadow><planeGeometry args={[420, 420]} /><meshStandardMaterial color="#8f8a80" roughness={1} /></mesh>
    </group>
  );
};

// bank: white columns + pediment, in front of a building across the street
const Bank: React.FC = () => (
  <group position={BANK as [number, number, number]}>
    <mesh position={[0, 0.25, 0.2]} receiveShadow castShadow><boxGeometry args={[6, 0.5, 1.4]} /><meshStandardMaterial color="#e8e4dc" roughness={0.8} /></mesh>
    {[-2.4, -1.2, 0, 1.2, 2.4].map((x) => <mesh key={x} position={[x, 2.1, 0.5]} castShadow><cylinderGeometry args={[0.18, 0.2, 3.2, 20]} /><meshStandardMaterial color="#f4f1ea" roughness={0.6} /></mesh>)}
    <mesh position={[0, 3.95, 0.5]} castShadow><boxGeometry args={[6.2, 0.5, 1.0]} /><meshStandardMaterial color="#f4f1ea" roughness={0.6} /></mesh>
    <mesh position={[0, 4.62, 0.5]} rotation={[-PI / 2, 0, 0]} scale={[3.6, 1, 0.9]} castShadow><cylinderGeometry args={[1, 1, 0.9, 3]} /><meshStandardMaterial color="#efebe2" roughness={0.6} /></mesh>
  </group>
);
const Office: React.FC = () => (
  <group position={INS as [number, number, number]}>
    <mesh position={[0, 2.0, 0.1]} castShadow><boxGeometry args={[5, 3.8, 0.3]} /><meshStandardMaterial color="#3c6e91" metalness={0.7} roughness={0.15} /></mesh>
    {[-1.5, 0, 1.5].map((x) => <mesh key={x} position={[x, 2.0, 0.27]}><boxGeometry args={[0.06, 3.8, 0.04]} /><meshStandardMaterial color="#cfd8dc" metalness={0.8} roughness={0.3} /></mesh>)}
  </group>
);

const Scene: React.FC<{t: number}> = ({t}) => {
  // payment pings (customer pays): hook + "the sound" moment + data stretch
  const pays = [1.5, 11.95, 24.7, 25.5, 26.3, 27.1, 27.9];
  const ping = (at: number) => (t >= at && t < at + 1.2 ? tw(t, at, at + 1.2, easeOut) : -1);
  const speakerGlow = pays.reduce((m, a) => Math.max(m, t >= a && t < a + 0.8 ? 1 - (t - a) / 0.8 : 0), 0);
  // rent: three monthly coins from the cash box into the speaker
  const rentHops = [16.9, 17.5, 18.1];
  // aerial states
  const aerial1 = t > 5.2 && t < 9.6, aerial2 = t > 18.6 && t < 23.4;
  const lit = aerial2 ? tw(t, 19.2, 22.4, (x) => x) * 1.15 : aerial1 ? 1.2 : 0;
  const rise = aerial1 ? tw(t, 6.0, 6.8) * (1 - tw(t, 8.8, 9.4)) : 0;
  // data bars
  const bars = tw(t, 24.6, 28.8, (x) => x);
  const barsOut = tw(t, 34.8, 35.6);
  // bank loan arc, commission peel, insurance arc
  const loan = tw(t, 29.3, 31.7);
  const peel = tw(t, 32.3, 34.0, easeOut);
  const ins = tw(t, 34.3, 35.5);
  const counterPt = [0.9, CTOP + 0.05, CZ - 0.3];
  const bankPt = [BANK[0], 2.2, BANK[2] + 0.8];
  const insPt = [INS[0], 2.2, INS[2] + 0.4];
  const mid = arc(bankPt, counterPt, 0.5, 4);

  const keys: Key[] = [
    {t: 0, pos: [1.9, 1.55, -4.3], look: [-0.05, 1.2, -6.1], fov: 30, push: 0.14},
    {t: 2.4, move: 0.6, pos: [2.7, 1.65, -3.0], look: [0, 1.25, -6.4], fov: 36, push: 0.1},
    {t: 5.55, move: 0.8, pos: [40, 75, 60], look: [0, 0, -20], fov: 44, push: 0.1},
    {t: 8.96, move: 0.8, pos: [3.2, 3.4, -1.6], look: [0, 1.2, -6.4], fov: 36, push: 0.12},
    {t: 10.9, move: 0.5, pos: [0.85, 1.28, -5.35], look: [0.3, 1.12, CZ - 0.05], fov: 30, push: 0.12},
    {t: 14.08, move: 0.5, pos: [1.9, 1.55, -4.3], look: [0.2, 1.2, -6.5], fov: 34, push: 0.1},
    {t: 16.7, move: 0.4, pos: [1.15, 1.45, -5.1], look: [0.45, 1.15, CZ - 0.15], fov: 32, push: 0.1},
    {t: 18.86, move: 0.8, pos: [-30, 110, 95], look: [0, 0, -20], fov: 44, push: 0.15},
    {t: 22.88, move: 0.7, pos: [3.4, 2.2, -2.2], look: [0, 1.45, -6.5], fov: 38, push: 0.1},
    {t: 24.6, move: 0.5, pos: [3.6, 2.9, -1.4], look: [0, 2.3, -6.4], fov: 38, push: 0.1},
    {t: 29.1, move: 0.6, pos: [1.6, 2.35, -6.05], look: [-6.5, 2.4, 6], fov: 50, push: 0.08},
    {t: 32.3, move: 0.45, pos: [1.6, 2.35, -6.05], look: [-4, 7.5, 1.5], fov: 52, push: 0.06},
    {t: 34.3, move: 0.45, pos: [-0.8, 2.35, -6.05], look: [7.5, 2.4, 6], fov: 50, push: 0.08},
    {t: 35.58, move: 0.45, pos: [1.5, 1.75, -6.55], look: [-0.15, 1.55, -5.5], fov: 36, push: 0.1},
    {t: 37.36, move: 0.4, pos: [1.7, 1.7, -4.9], look: [0.35, 1.6, -6.95], fov: 34, push: 0.1},
    {t: 39.0, move: 0.55, pos: [2.7, 1.65, -3.0], look: [0, 1.25, -6.4], fov: 36, push: 0.08},
    {t: 41.38, move: 0.35, pos: [1.6, 1.5, -4.3], look: [-0.1, 1.2, -6.2], fov: 34, push: 0.06},
    {t: 42.2, move: 0.35, pos: [-1.2, 1.5, -4.4], look: [0.2, 1.2, -6.3], fov: 34, push: 0.06},
    {t: 43.0, move: 0.8, pos: [1.9, 1.55, -4.3], look: [-0.05, 1.2, -6.1], fov: 30, push: 0.0},
  ];

  const aer = aerial1 || aerial2;
  return (
    <World at={aer ? [0, 0, -20] : [0, 0, -4]} size={aer ? 180 : 14} fog={aer ? ['#c9d9e8', 150, 700] : ['#c9d9e8', 90, 420]}>
      <Street x0={-60} x1={60} seed={7} far={false} noTree={[[-16, 16, 1]]} />
      <CityGrid lit={lit} rise={rise} t={t} />
      <Shop />
      <Speaker glow={speakerGlow} />
      <Bank />
      <Office />
      <Human look={OWNER} clip={t > 37.2 && t < 39 ? 'Idle_Talking_Loop' : 'Idle_Loop'} t={t} pos={[0.35, 0.15, -6.95]} rotY={0} />
      <Human look={CUSTOMER} clip="Idle_Loop" t={t + 0.6} pos={[-0.15, 0.15, -5.55]} rotY={PI} prop="phone" />

      {/* payment pings from the QR stand / speaker */}
      {pays.map((a) => { const k = ping(a); return k < 0 ? null : <Ring key={a} pos={[SPK[0], SPK[1] + 0.12, SPK[2]]} r={mix(0.04, a === 11.95 ? 0.55 : 0.35, k)} a={(1 - k) * 0.9} col="#2ee38a" flat={false} w={0.015} />; })}
      {t > 11.95 && t < 14 ? [0.25, 0.5].map((d) => { const k = tw(t, 11.95 + d, 13.4 + d, easeOut); return k <= 0 ? null : <Ring key={d} pos={[SPK[0], SPK[1] + 0.12, SPK[2]]} r={mix(0.04, 0.55, k)} a={(1 - k) * 0.7} col="#2ee38a" flat={false} w={0.012} />; }) : null}

      {/* monthly rent: coins hop from the cash box into the speaker */}
      {rentHops.map((h) => { const k = tw(t, h, h + 0.5, (x) => x); if (k <= 0 || k >= 1) return null; const p = arc([CASH[0], CASH[1] + 0.15, CASH[2]], [SPK[0], SPK[1] + 0.2, SPK[2]], k, 0.35);
        return <mesh key={h} position={p as [number, number, number]} rotation={[k * 8, 0, 0]} castShadow><cylinderGeometry args={[0.035, 0.035, 0.008, 24]} /><meshStandardMaterial color="#d9b45a" metalness={1} roughness={0.28} /></mesh>; })}

      {/* the shop's daily sales, stacked from each payment (7 days) */}
      {bars > 0 && barsOut < 1 ? Array.from({length: 7}).map((_, d) => {
        const target = [5, 7, 4, 8, 6, 9, 7][d];
        const n = Math.floor(Math.min(1, Math.max(0, bars * 1.4 - d * 0.06)) * target);
        return Array.from({length: n}).map((__, j) => (
          <mesh key={d * 20 + j} position={[-0.9 + d * 0.3, 2.0 + j * 0.13, -6.6]}>
            <boxGeometry args={[0.22, 0.11, 0.22]} />
            <meshStandardMaterial color="#38f095" emissive="#1fbf6e" emissiveIntensity={0.35} transparent opacity={0.8 * (1 - barsOut)} roughness={0.2} />
          </mesh>
        ));
      }) : null}

      {/* loan from the bank to the shop, commission peels off upward */}
      {loan > 0 && t < 35.6 ? <Notes pos={arc(bankPt, counterPt, loan, 4)} rot={[0, loan * 3, 0]} s={1.6} n={10} /> : null}
      {loan > 0 && t < 35.6 ? <Trail a={bankPt} b={counterPt} h={4} from={0} to={loan} col="#ffd36b" op={0.7 * (1 - tw(t, 34.8, 35.6))} r={0.03} /> : null}
      {t > 32.3 && t < 35.6 ? <Notes pos={[mid[0] + peel * 1.5, mid[1] + 0.3 + peel * 9, mid[2] - peel * 1.5]} rot={[peel * 2, peel * 5, 0]} s={1.6} n={2} col="#d9e8c8" /> : null}
      {t > 32.3 && t < 35.6 ? <Trail a={[mid[0], mid[1] + 0.3, mid[2]]} b={[mid[0] + 1.5, mid[1] + 9.3, mid[2] - 1.5]} h={0.3} from={0} to={peel} col="#c48bff" op={0.8} r={0.035} /> : null}
      {ins > 0 && t < 37 ? <Notes pos={arc(insPt, counterPt, ins, 3.5)} rot={[0, ins * 3, 0]} s={1.4} n={6} col="#c8d8e8" /> : null}
      {ins > 0.5 && t < 37 ? <Notes pos={[mix(5.2, 6, tw(t, 34.95, 35.6)), mix(3.6, 9, tw(t, 34.95, 35.6)), 3]} s={1.4} n={1} col="#c8d8e8" /> : null}

      <BeatCam t={t} keys={keys} />
    </World>
  );
};

export const PhonePeReel: React.FC = () => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  return (
    <AbsoluteFill style={{background: '#000'}}>
      <Scene t={f / fps} />
      <Finish frame={f} vig={0.3} />
      <Audio src={staticFile('phonepe.wav')} />
    </AbsoluteFill>
  );
};
