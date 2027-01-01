import React, {useMemo} from 'react';
import * as THREE from 'three';
import {HDRSky, Post, Stage, Sun} from './lib';

// ---------- canvas textures (drawn once, no downloads) ----------
const texCache: Record<string, THREE.Texture> = {};
const canvasTex = (key: string, w: number, h: number, draw: (g: CanvasRenderingContext2D) => void, rep: [number, number] = [1, 1]) => {
  if (texCache[key]) return texCache[key];
  const c = document.createElement('canvas'); c.width = w; c.height = h;
  draw(c.getContext('2d')!);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
  t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rep[0], rep[1]);
  texCache[key] = t; return t;
};
const rnd = (i: number, k = 1) => { const x = Math.sin(i * 127.1 + k * 311.7) * 43758.5453; return x - Math.floor(x); };

// Asphalt with lane marks and grit
export const asphalt = () => canvasTex('asph', 1024, 1024, (g) => {
  g.fillStyle = '#4a4a4c'; g.fillRect(0, 0, 1024, 1024);
  for (let i = 0; i < 26000; i++) { const v = 55 + rnd(i) * 40; g.fillStyle = `rgba(${v},${v},${v + 3},0.5)`; g.fillRect(rnd(i, 2) * 1024, rnd(i, 3) * 1024, 2, 2); }
  for (let i = 0; i < 30; i++) { g.fillStyle = 'rgba(30,30,32,0.18)'; g.beginPath(); g.ellipse(rnd(i, 5) * 1024, rnd(i, 6) * 1024, 40 + rnd(i, 7) * 90, 20 + rnd(i, 8) * 40, rnd(i, 9) * 3, 0, 7); g.fill(); }
  g.fillStyle = 'rgba(235,232,220,0.85)';
  for (let x = 0; x < 1024; x += 256) g.fillRect(x + 40, 506, 140, 12);
}, [6, 1]);

export const pavement = () => canvasTex('pave', 512, 512, (g) => {
  g.fillStyle = '#b9b2a6'; g.fillRect(0, 0, 512, 512);
  for (let y = 0; y < 512; y += 64) for (let x = 0; x < 512; x += 64) {
    const v = 168 + rnd(x * 7 + y, 1) * 26; g.fillStyle = `rgb(${v},${v - 6},${v - 14})`; g.fillRect(x + 2, y + 2, 60, 60);
  }
  for (let i = 0; i < 6000; i++) { g.fillStyle = 'rgba(90,80,70,0.12)'; g.fillRect(rnd(i, 4) * 512, rnd(i, 5) * 512, 2, 2); }
}, [12, 1]);

// Building facade: plaster colour, window grid, a little weathering
export const facade = (col: string, floors: number, cols: number, seed: number) => canvasTex(`fac${col}${floors}${cols}${seed}`, 512, 512 * floors / cols, (g) => {
  const W = 512, H = 512 * floors / cols;
  g.fillStyle = col; g.fillRect(0, 0, W, H);
  for (let i = 0; i < 3000; i++) { g.fillStyle = `rgba(60,50,40,${0.03 + rnd(i + seed, 3) * 0.05})`; g.fillRect(rnd(i + seed, 1) * W, rnd(i + seed, 2) * H, 3, 3 + rnd(i, 9) * 8); }
  const cw = W / cols, fh = H / floors;
  for (let f = 0; f < floors; f++) for (let c = 0; c < cols; c++) {
    const x = c * cw + cw * 0.2, y = f * fh + fh * 0.22, w = cw * 0.6, h = fh * 0.5;
    g.fillStyle = 'rgba(245,242,235,0.9)'; g.fillRect(x - 5, y - 5, w + 10, h + 10);
    const lit = rnd(f * 13 + c + seed, 7);
    g.fillStyle = lit > 0.75 ? '#5e6f7d' : '#2f3a44'; g.fillRect(x, y, w, h);
    g.fillStyle = 'rgba(255,255,255,0.18)'; g.fillRect(x, y, w * 0.45, h);
    g.fillStyle = 'rgba(30,30,30,0.5)'; g.fillRect(x + w / 2 - 1.5, y, 3, h);
    g.fillStyle = 'rgba(0,0,0,0.12)'; g.fillRect(x - 5, y + h + 5, w + 10, 6);
  }
});

const glassTex = () => canvasTex('glass', 256, 1024, (g) => {
  g.fillStyle = '#6f8fa8'; g.fillRect(0, 0, 256, 1024);
  for (let y = 0; y < 1024; y += 32) { g.fillStyle = 'rgba(20,30,40,0.55)'; g.fillRect(0, y, 256, 3); }
  for (let x = 0; x < 256; x += 32) { g.fillStyle = 'rgba(20,30,40,0.45)'; g.fillRect(x, 0, 2, 1024); }
  for (let i = 0; i < 60; i++) { g.fillStyle = `rgba(255,255,255,${0.05 + rnd(i, 3) * 0.1})`; g.fillRect(Math.floor(rnd(i) * 8) * 32, Math.floor(rnd(i, 2) * 32) * 32, 30, 29); }
});

// Shutter (rolling steel) and signboard stripes, no readable text
const shutterTex = () => canvasTex('shut', 256, 256, (g) => {
  g.fillStyle = '#9aa0a3'; g.fillRect(0, 0, 256, 256);
  for (let y = 0; y < 256; y += 8) { g.fillStyle = 'rgba(40,45,50,0.35)'; g.fillRect(0, y, 256, 2); g.fillStyle = 'rgba(255,255,255,0.2)'; g.fillRect(0, y + 3, 256, 1); }
});

// ---------- the world wrapper: real HDRI daylight, sun, AO ----------
export const World: React.FC<{children?: React.ReactNode; at: number[]; size?: number; exp?: number; sunDir?: number[]; sunI?: number; fog?: [string, number, number]}> =
  ({children, at, size = 20, exp = 1.0, sunDir = [0.55, 0.78, 0.38], sunI = 3.0, fog = ['#c9d9e8', 90, 420]}) => (
  <Stage fog={fog} exp={exp}>
    <HDRSky intensity={0.9} rot={0.4} />
    <Sun at={at} size={size} dir={sunDir} i={sunI} />
    <hemisphereLight args={['#dfeaf5', '#8a7a66', 0.25]} />
    {children}
    <Post ao={1.8} aoRadius={1.0} />
  </Stage>
);

// ---------- street: road along X at z=0, shops both sides ----------
const ROOF = new THREE.MeshStandardMaterial({color: '#7d7a74', roughness: 1});
const BCOLS = ['#e9dcc3', '#d7e3ea', '#efd3c8', '#f1e4a8', '#cfe0cf', '#e6cfe0', '#f3efe6', '#d9cbb2'];
const SIGN = ['#c62828', '#1565c0', '#2e7d32', '#ef6c00', '#6a1b9a', '#00838f', '#f9a825'];

export const Building: React.FC<{x: number; z: number; w: number; d: number; floors: number; seed: number; face: 1 | -1; shop?: boolean}> = ({x, z, w, d, floors, seed, face, shop = true}) => {
  const fh = 3.1, h = floors * fh + 0.6;
  const col = BCOLS[seed % BCOLS.length];
  const cols = Math.max(2, Math.round(w / 2.6));
  const ft = facade(col, floors, cols, seed);
  const plain = useMemo(() => new THREE.MeshStandardMaterial({color: col, roughness: 0.95}), [col]);
  const front = useMemo(() => new THREE.MeshStandardMaterial({map: ft, roughness: 0.9}), [ft]);
  const sign = SIGN[(seed * 3) % SIGN.length];
  // face=+1 means the front looks toward +z
  const fz = z + (face * d) / 2;
  return (
    <group>
      <mesh position={[x, h / 2 + fh * 0.0, z]} castShadow receiveShadow>
        <boxGeometry args={[w, h, d]} />
        {[0, 1, 2, 3, 4, 5].map((i) => <primitive key={i} attach={`material-${i}`} object={i === 2 ? ROOF : (face === 1 ? i === 4 : i === 5) ? front : plain} />)}
      </mesh>
      {/* parapet */}
      <mesh position={[x, h + 0.25, z]} castShadow>{[0, 1, 2, 3, 4, 5].map((i) => <primitive key={i} attach={`material-${i}`} object={i === 2 ? ROOF : plain} />)}<boxGeometry args={[w + 0.1, 0.5, d + 0.1]} /></mesh>
      {shop ? (
        <group position={[x, 0, fz + face * 0.02]}>
          {/* shop opening: dark interior, shutter half up */}
          <mesh position={[0, 1.45, face * 0.01]}><planeGeometry args={[w * 0.82, 2.9]} /><meshStandardMaterial color="#2a2522" roughness={1} side={THREE.DoubleSide} /></mesh>
          <mesh position={[0, 2.55, face * 0.03]} rotation={[0, face === 1 ? 0 : Math.PI, 0]}><planeGeometry args={[w * 0.82, 0.7]} /><meshStandardMaterial map={shutterTex()} metalness={0.4} roughness={0.5} /></mesh>
          {/* signboard */}
          <mesh position={[0, 3.35, face * 0.08]} castShadow><boxGeometry args={[w * 0.9, 0.7, 0.1]} /><meshStandardMaterial color={sign} roughness={0.55} /></mesh>
          <mesh position={[0, 3.35, face * 0.135]}><boxGeometry args={[w * 0.7, 0.12, 0.01]} /><meshStandardMaterial color="#fff8e8" roughness={0.6} /></mesh>
          {/* awning */}
          <mesh position={[0, 2.95, face * 0.65]} rotation={[face * 0.32, 0, 0]} castShadow><boxGeometry args={[w * 0.86, 0.05, 1.3]} /><meshStandardMaterial color={seed % 2 ? '#e8e2d4' : '#3d6b8f'} roughness={0.8} /></mesh>
        </group>
      ) : null}
    </group>
  );
};

export const Street: React.FC<{x0?: number; x1?: number; seed?: number; far?: boolean; noTree?: number[][]}> = ({x0 = -60, x1 = 60, seed = 1, far = true, noTree = []}) => {
  const L = x1 - x0, cx = (x0 + x1) / 2;
  const blds = useMemo(() => {
    const out: {x: number; z: number; w: number; d: number; floors: number; seed: number; face: 1 | -1}[] = [];
    for (const side of [-1, 1] as const) {
      let x = x0, i = 0;
      while (x < x1) {
        const w = 5 + rnd(i + seed * 17, side + 3) * 4;
        out.push({x: x + w / 2, z: side * 11.5, w: w - 0.15, d: 8, floors: 2 + Math.floor(rnd(i + seed, side + 7) * 3), seed: i * 5 + seed + (side + 1) * 31, face: side === 1 ? -1 : 1});
        x += w; i++;
      }
    }
    return out;
  }, [x0, x1, seed]);
  const at = asphalt(); at.repeat.set(L / 16, 1);
  const pv = pavement(); pv.repeat.set(L / 4, 1);
  return (
    <group>
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[cx, 0, 0]} receiveShadow><planeGeometry args={[L, 10]} /><meshStandardMaterial map={at} roughness={0.92} /></mesh>
      {[-1, 1].map((s) => (
        <group key={s}>
          <mesh rotation={[-Math.PI / 2, 0, 0]} position={[cx, 0.15, s * 6.25]} receiveShadow><planeGeometry args={[L, 2.5]} /><meshStandardMaterial map={pv} roughness={0.95} /></mesh>
          <mesh position={[cx, 0.075, s * 5.02]} receiveShadow castShadow><boxGeometry args={[L, 0.15, 0.06]} /><meshStandardMaterial color="#d8d2c6" roughness={0.9} /></mesh>
          <mesh position={[cx, 0.07, s * 6.25]} receiveShadow><boxGeometry args={[L, 0.14, 2.5]} /><meshStandardMaterial color="#a8a196" roughness={1} /></mesh>
        </group>
      ))}
      {blds.map((b, i) => <Building key={i} {...b} />)}
      {/* street trees for depth */}
      {Array.from({length: Math.floor(L / 14)}).map((_, i) => {
        const tx = x0 + 6 + i * 14 + rnd(i, 4) * 4, tz = (i % 2 ? 1 : -1) * 6.9;
        if (noTree.some(([a, b, sd]) => tx > a && tx < b && Math.sign(tz) === sd)) return null;
        return <Tree key={i} pos={[tx, 0.15, tz]} s={0.9 + rnd(i, 6) * 0.4} />;
      })}
      {far ? <mesh rotation={[-Math.PI / 2, 0, 0]} position={[cx, -0.02, 0]} receiveShadow><planeGeometry args={[L + 400, 400]} /><meshStandardMaterial color="#9c9586" roughness={1} /></mesh> : null}
    </group>
  );
};

export const Tree: React.FC<{pos: number[]; s?: number}> = ({pos, s = 1}) => (
  <group position={pos as [number, number, number]} scale={s}>
    <mesh position={[0, 1.4, 0]} castShadow><cylinderGeometry args={[0.12, 0.18, 2.8, 10]} /><meshStandardMaterial color="#5b4636" roughness={1} /></mesh>
    {[[0, 3.4, 0, 1.5], [0.7, 3.0, 0.3, 1.0], [-0.6, 3.1, -0.3, 1.1], [0.1, 4.2, 0.1, 1.0]].map(([x, y, z, r], i) => (
      <mesh key={i} position={[x, y, z]} castShadow><icosahedronGeometry args={[r, 2]} /><meshStandardMaterial color={i % 2 ? '#3f7a3a' : '#4d8a43'} roughness={0.9} flatShading /></mesh>
    ))}
  </group>
);

// Glass office tower in the distance: "the company"
export const Tower: React.FC<{pos: number[]; h?: number}> = ({pos, h = 70}) => (
  <group position={pos as [number, number, number]}>
    <mesh position={[0, h / 2, 0]} castShadow><boxGeometry args={[16, h, 16]} /><meshStandardMaterial map={glassTex()} metalness={0.85} roughness={0.12} envMapIntensity={1.2} /></mesh>
    <mesh position={[0, h + 1.5, 0]}><boxGeometry args={[12, 3, 12]} /><meshStandardMaterial color="#d9dde0" roughness={0.6} /></mesh>
  </group>
);

// ---------- vehicles ----------
const wheel = (r: number, w: number) => (
  <group>
    <mesh rotation={[Math.PI / 2, 0, 0]} castShadow><cylinderGeometry args={[r, r, w, 28]} /><meshStandardMaterial color="#1b1b1b" roughness={0.85} /></mesh>
    <mesh rotation={[Math.PI / 2, 0, 0]}><cylinderGeometry args={[r * 0.55, r * 0.55, w + 0.01, 20]} /><meshStandardMaterial color="#b8bcc0" metalness={0.8} roughness={0.35} /></mesh>
    <mesh rotation={[Math.PI / 2, 0, 0]}><cylinderGeometry args={[r * 0.18, r * 0.18, w + 0.02, 12]} /><meshStandardMaterial color="#333" metalness={0.6} roughness={0.4} /></mesh>
  </group>
);

// Indian auto-rickshaw, front points to +x. Body and canopy are extruded side profiles with bevels.
const shape = (pts: number[][]) => { const sh = new THREE.Shape(); sh.moveTo(pts[0][0], pts[0][1]); pts.slice(1).forEach((p) => sh.lineTo(p[0], p[1])); sh.closePath(); return sh; };
const curveShape = (pts: number[][]) => { const sh = new THREE.Shape(); const v = pts.map((p) => new THREE.Vector2(p[0], p[1])); sh.moveTo(v[0].x, v[0].y); sh.splineThru(v.slice(1)); sh.closePath(); return sh; };
const ext = (sh: THREE.Shape, depth: number, bevel = 0.04) => { const g = new THREE.ExtrudeGeometry(sh, {depth, bevelEnabled: true, bevelThickness: bevel, bevelSize: bevel, bevelSegments: 4, curveSegments: 24}); g.translate(0, 0, -depth / 2); g.computeVertexNormals(); return g; };
let AUTO_GEO: Record<string, THREE.BufferGeometry> | null = null;
const autoGeo = () => AUTO_GEO ??= {
  // rear tub: floor, rounded back, waist line
  tub: ext(curveShape([[-0.35, 0.36], [-1.2, 0.36], [-1.42, 0.55], [-1.42, 0.82], [-1.3, 0.98], [-0.5, 0.98], [-0.4, 0.78]]), 1.24, 0.05),
  floor: ext(shape([[-0.4, 0.36], [0.85, 0.36], [0.85, 0.48], [-0.4, 0.48]]), 1.0, 0.03),
  // front cowl: the classic sloped nose
  cowl: ext(curveShape([[0.7, 0.36], [1.02, 0.36], [1.2, 0.62], [1.22, 1.0], [1.08, 1.16], [0.86, 1.18], [0.72, 1.0], [0.66, 0.6]]), 0.64, 0.05),
  // canopy: curved roof shell from windscreen top to the back
  roof: ext(curveShape([[0.9, 1.86], [0.4, 2.0], [-0.5, 2.0], [-1.25, 1.82], [-1.5, 1.45], [-1.46, 1.4], [-1.18, 1.74], [-0.5, 1.94], [0.4, 1.94], [0.88, 1.8]]), 1.3, 0.04),
  skirt: ext(curveShape([[-0.32, 1.86], [-1.25, 1.8], [-1.46, 1.42], [-1.4, 1.2], [-0.32, 1.25]]), 0.02, 0.015),
};
export const Auto: React.FC<{pos: number[]; rotY?: number; spin?: number; body?: string; roof?: string; children?: React.ReactNode}> =
  ({pos, rotY = 0, spin = 0, body = '#2e7d32', roof = '#f2c200', children}) => {
  const G = autoGeo();
  const bodyM = useMemo(() => new THREE.MeshPhysicalMaterial({color: body, roughness: 0.32, metalness: 0.15, clearcoat: 0.9, clearcoatRoughness: 0.18}), [body]);
  const roofM = useMemo(() => new THREE.MeshPhysicalMaterial({color: roof, roughness: 0.4, clearcoat: 0.5, clearcoatRoughness: 0.3, side: THREE.DoubleSide}), [roof]);
  const dark = useMemo(() => new THREE.MeshStandardMaterial({color: '#1e1e1e', roughness: 0.6, metalness: 0.3}), []);
  const chrome = useMemo(() => new THREE.MeshStandardMaterial({color: '#e2e5e8', metalness: 1, roughness: 0.18}), []);
  const seat = useMemo(() => new THREE.MeshStandardMaterial({color: '#2b2420', roughness: 0.75}), []);
  return (
    <group position={pos as [number, number, number]} rotation={[0, rotY, 0]}>
      <mesh geometry={G.tub} material={bodyM} castShadow receiveShadow />
      <mesh geometry={G.floor} material={bodyM} castShadow receiveShadow />
      <mesh geometry={G.cowl} material={bodyM} castShadow />
      {/* black trim line along the waist */}
      <mesh position={[-0.88, 0.99, 0]} material={dark}><boxGeometry args={[1.0, 0.04, 1.36]} /></mesh>
      {/* headlamp on the nose */}
      <mesh position={[1.2, 0.98, 0]} rotation={[0, 0, Math.PI / 2]} material={chrome}><cylinderGeometry args={[0.09, 0.1, 0.07, 24]} /></mesh>
      <mesh position={[1.235, 0.98, 0]} scale={[0.4, 1, 1]}><sphereGeometry args={[0.08, 20, 14]} /><meshStandardMaterial color="#fffbe8" emissive="#fff3c4" emissiveIntensity={0.5} /></mesh>
      {/* indicators */}
      {[-0.25, 0.25].map((z) => <mesh key={z} position={[1.18, 0.74, z]}><sphereGeometry args={[0.035, 12, 8]} /><meshStandardMaterial color="#ffb300" emissive="#ff8f00" emissiveIntensity={0.3} /></mesh>)}
      {/* handlebar */}
      <mesh position={[0.66, 1.22, 0]} rotation={[Math.PI / 2, 0, 0]} material={dark}><cylinderGeometry args={[0.016, 0.016, 0.72, 8]} /></mesh>
      <mesh position={[0.74, 1.1, 0]} rotation={[0, 0, 0.5]} material={dark}><cylinderGeometry args={[0.025, 0.025, 0.3, 8]} /></mesh>
      {/* windscreen and frame */}
      <mesh position={[0.92, 1.5, 0]} rotation={[0, 0, -0.14]}><boxGeometry args={[0.012, 0.62, 1.06]} /><meshPhysicalMaterial color="#dbe9f1" roughness={0.04} metalness={0.1} transparent opacity={0.28} /></mesh>
      {[-0.56, 0.56].map((z) => <mesh key={z} position={[0.9, 1.5, z]} rotation={[0, 0, -0.14]} material={dark}><boxGeometry args={[0.04, 0.72, 0.04]} /></mesh>)}
      {[-0.63, 0.63].map((z) => <mesh key={'m' + z} position={[-0.32, 1.42, z]} material={dark}><boxGeometry args={[0.035, 1.0, 0.035]} /></mesh>)}
      {/* canopy */}
      <mesh geometry={G.roof} material={roofM} castShadow />
      {[-0.66, 0.66].map((z) => <mesh key={'s' + z} geometry={G.skirt} position={[0, 0, z]} material={roofM} castShadow />)}
      {/* rear bench and backrest */}
      <mesh position={[-0.86, 0.9, 0]} castShadow material={seat}><boxGeometry args={[0.58, 0.12, 1.14]} /></mesh>
      <mesh position={[-1.18, 1.22, 0]} rotation={[0, 0, -0.12]} castShadow material={seat}><boxGeometry args={[0.1, 0.52, 1.14]} /></mesh>
      {/* driver seat */}
      <mesh position={[0.12, 0.86, 0]} castShadow material={seat}><boxGeometry args={[0.42, 0.12, 0.48]} /></mesh>
      {/* wheels: 1 front, 2 rear, with mudguards */}
      <group position={[1.0, 0.27, 0]} rotation={[0, 0, -spin]}>{wheel(0.27, 0.13)}</group>
      <mesh position={[1.0, 0.36, 0]} rotation={[Math.PI / 2, 0, 0]} material={bodyM}><cylinderGeometry args={[0.33, 0.33, 0.16, 24, 1, true, -Math.PI * 0.95, Math.PI * 0.9]} /></mesh>
      {[-0.62, 0.62].map((z) => <group key={z} position={[-0.78, 0.27, z]} rotation={[0, 0, -spin]}>{wheel(0.27, 0.15)}</group>)}
      {/* rear bumper */}
      <mesh position={[-1.5, 0.5, 0]} material={chrome}><boxGeometry args={[0.04, 0.05, 1.18]} /></mesh>
      {children}
    </group>
  );
};

// Simple hatchback cab, front to +x
export const Cab: React.FC<{pos: number[]; rotY?: number; spin?: number; col?: string}> = ({pos, rotY = 0, spin = 0, col = '#f4f4f2'}) => {
  const paint = useMemo(() => new THREE.MeshPhysicalMaterial({color: col, roughness: 0.3, metalness: 0.2, clearcoat: 1, clearcoatRoughness: 0.15}), [col]);
  const glass = useMemo(() => new THREE.MeshPhysicalMaterial({color: '#1d2830', roughness: 0.05, metalness: 0.6}), []);
  return (
    <group position={pos as [number, number, number]} rotation={[0, rotY, 0]}>
      <mesh position={[0, 0.62, 0]} material={paint} castShadow receiveShadow><boxGeometry args={[3.9, 0.62, 1.7]} /></mesh>
      <mesh position={[1.75, 0.55, 0]} rotation={[0, 0, 0.35]} material={paint} castShadow><boxGeometry args={[0.6, 0.45, 1.66]} /></mesh>
      <mesh position={[-0.25, 1.17, 0]} material={glass} castShadow><boxGeometry args={[2.1, 0.55, 1.5]} /></mesh>
      <mesh position={[-0.25, 1.46, 0]} material={paint} castShadow><boxGeometry args={[1.9, 0.05, 1.52]} /></mesh>
      {[[1.25, -0.78], [1.25, 0.78], [-1.25, -0.78], [-1.25, 0.78]].map(([x, z], i) => <group key={i} position={[x, 0.33, z]} rotation={[0, 0, -spin]}>{wheel(0.33, 0.22)}</group>)}
      {[-0.55, 0.55].map((z) => <mesh key={z} position={[1.96, 0.72, z]}><boxGeometry args={[0.04, 0.12, 0.32]} /><meshStandardMaterial color="#fff8e0" emissive="#fff1c0" emissiveIntensity={0.3} /></mesh>)}
    </group>
  );
};

// ---------- money ----------
let _coin: THREE.MeshStandardMaterial | null = null;
export const coinMat = () => (_coin ??= new THREE.MeshStandardMaterial({color: '#d9b45a', metalness: 1, roughness: 0.28}));
export const Coin: React.FC<{pos: number[]; rot?: number[]; s?: number}> = ({pos, rot = [0, 0, 0], s = 1}) => (
  <mesh position={pos as [number, number, number]} rotation={rot as [number, number, number]} scale={s} material={coinMat()} castShadow>
    <cylinderGeometry args={[0.16, 0.16, 0.045, 32]} />
  </mesh>
);

// Plain banknote-style bundle (no real currency design)
export const Notes: React.FC<{pos: number[]; rot?: number[]; s?: number; n?: number; col?: string}> = ({pos, rot = [0, 0, 0], s = 1, n = 8, col = '#b7c9a8'}) => (
  <group position={pos as [number, number, number]} rotation={rot as [number, number, number]} scale={s}>
    {Array.from({length: n}).map((_, i) => (
      <mesh key={i} position={[(rnd(i, 2) - 0.5) * 0.02, i * 0.012, (rnd(i, 3) - 0.5) * 0.02]} castShadow>
        <boxGeometry args={[0.36, 0.01, 0.17]} /><meshStandardMaterial color={col} roughness={0.85} />
      </mesh>
    ))}
    <mesh position={[0, n * 0.006, 0]}><boxGeometry args={[0.07, n * 0.012 + 0.006, 0.175]} /><meshStandardMaterial color="#f1ead8" roughness={0.9} /></mesh>
  </group>
);

// expanding ring (payment ping / sound / activation)
export const Ring: React.FC<{pos: number[]; r: number; a: number; col?: string; flat?: boolean; w?: number}> = ({pos, r, a, col = '#7cf0a0', flat = true, w = 0.06}) =>
  a <= 0.001 ? null : (
    <mesh position={pos as [number, number, number]} rotation={flat ? [-Math.PI / 2, 0, 0] : [0, 0, 0]}>
      <ringGeometry args={[Math.max(0.001, r - w), r, 64]} />
      <meshBasicMaterial color={col} transparent opacity={a} depthWrite={false} side={THREE.DoubleSide} toneMapped={false} />
    </mesh>
  );

// arc point between a and b with height h
export const arc = (a: number[], b: number[], k: number, h: number) => [
  a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k + Math.sin(Math.PI * k) * h, a[2] + (b[2] - a[2]) * k,
];

// thin glowing trail along an arc
export const Trail: React.FC<{a: number[]; b: number[]; h: number; from: number; to: number; col?: string; op?: number; r?: number}> = ({a, b, h, from, to, col = '#ffd36b', op = 0.85, r = 0.03}) => {
  const geo = useMemo(() => {
    if (to - from < 0.01) return null;
    const pts = Array.from({length: 40}).map((_, i) => new THREE.Vector3(...(arc(a, b, from + (to - from) * (i / 39), h) as [number, number, number])));
    return new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 60, r, 8, false);
  }, [a, b, h, from, to, r]);
  if (!geo || op <= 0) return null;
  return <mesh geometry={geo}><meshBasicMaterial color={col} transparent opacity={op} toneMapped={false} depthWrite={false} /></mesh>;
};
