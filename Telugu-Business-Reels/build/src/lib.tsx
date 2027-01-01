import React, {useMemo} from 'react';
import {AbsoluteFill, Easing, interpolate, useVideoConfig} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import {useThree} from '@react-three/fiber';
import * as THREE from 'three';

export const ease = Easing.bezier(0.33, 0, 0.2, 1);
export const easeOut = Easing.bezier(0.16, 1, 0.3, 1);
export const tw = (t: number, a: number, b: number, e = ease) =>
  interpolate(t, [a, b], [0, 1], {easing: e, extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
export const mix = (a: number, b: number, k: number) => a + (b - a) * k;
export const v3 = (a: number[], b: number[], k: number) => a.map((x, i) => mix(x, b[i], k)) as [number, number, number];

// Camera driven every frame
export const Cam: React.FC<{pos: number[]; look: number[]; fov?: number; roll?: number}> = ({pos, look, fov = 35, roll = 0}) => {
  const {camera} = useThree();
  const c = camera as THREE.PerspectiveCamera;
  c.position.set(pos[0], pos[1], pos[2]);
  c.up.set(Math.sin(roll), Math.cos(roll), 0);
  c.lookAt(look[0], look[1], look[2]);
  if (c.fov !== fov) { c.fov = fov; c.updateProjectionMatrix(); }
  return null;
};

export type SkyCols = {top: string; mid: string; bot: string; sun: string; sunDir: number[]; sunSize?: number};

const skyMat = (s: SkyCols) => new THREE.ShaderMaterial({
  side: THREE.BackSide, depthWrite: false, fog: false,
  uniforms: {
    top: {value: new THREE.Color(s.top)}, mid: {value: new THREE.Color(s.mid)}, bot: {value: new THREE.Color(s.bot)},
    sun: {value: new THREE.Color(s.sun)}, sunDir: {value: new THREE.Vector3(...s.sunDir).normalize()}, sunSize: {value: s.sunSize ?? 1},
  },
  vertexShader: `varying vec3 vD; void main(){ vD = normalize(position); gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.); }`,
  fragmentShader: `uniform vec3 top,mid,bot,sun,sunDir; uniform float sunSize; varying vec3 vD;
    void main(){ float h=vD.y; vec3 c = h>0. ? mix(mid,top,pow(clamp(h,0.,1.),0.55)) : mix(mid,bot,pow(clamp(-h,0.,1.),0.4));
      float sd=max(dot(vD,sunDir),0.); c += sun*(pow(sd,900./sunSize)*4.0 + pow(sd,24.)*0.55 + pow(sd,4.)*0.18);
      gl_FragColor=vec4(c,1.); }`,
});

export const Sky: React.FC<{s: SkyCols}> = ({s}) => {
  const mat = useMemo(() => skyMat(s), [s]);
  return <mesh material={mat} scale={400}><sphereGeometry args={[1, 64, 32]} /></mesh>;
};

// Image-based light built from the same sky, so metal reflects the world it is in
export const Env: React.FC<{s: SkyCols; ground?: string; i?: number}> = ({s, ground, i = 0.7}) => {
  const {gl, scene} = useThree();
  useMemo(() => {
    const sc = new THREE.Scene();
    sc.add(new THREE.Mesh(new THREE.SphereGeometry(10, 64, 32), skyMat(s)));
    if (ground) {
      const g = new THREE.Mesh(new THREE.CircleGeometry(9, 32), new THREE.MeshBasicMaterial({color: ground}));
      g.rotation.x = -Math.PI / 2; g.position.y = -3; sc.add(g);
    }
    const pm = new THREE.PMREMGenerator(gl);
    scene.environment = pm.fromScene(sc, 0.02).texture;
    scene.environmentIntensity = i;
  }, [gl, scene, s, ground, i]);
  return null;
};

let blob: THREE.Texture | null = null;
export const blobTex = () => {
  if (blob) return blob;
  const c = document.createElement('canvas'); c.width = c.height = 256;
  const g = c.getContext('2d')!;
  for (let i = 0; i < 9; i++) {
    const x = 128 + Math.cos(i * 2.4) * 46 * (i % 3) / 2, y = 128 + Math.sin(i * 2.4) * 30 * (i % 3) / 2, r = 70 + (i % 4) * 14;
    const gr = g.createRadialGradient(x, y, 0, x, y, r);
    gr.addColorStop(0, 'rgba(255,255,255,0.7)'); gr.addColorStop(0.45, 'rgba(255,255,255,0.35)'); gr.addColorStop(1, 'rgba(255,255,255,0)');
    g.fillStyle = gr; g.fillRect(0, 0, 256, 256);
  }
  blob = new THREE.CanvasTexture(c); blob.colorSpace = THREE.SRGBColorSpace;
  return blob;
};

// Cloud deck that scrolls past to sell speed
export const Clouds: React.FC<{t: number; y: number; color: string; speed: number; n?: number; spread?: number; op?: number; seed?: string}> =
  ({t, y, color, speed, n = 90, spread = 90, op = 0.8, seed = 'c'}) => {
  const tex = blobTex();
  const items = useMemo(() => Array.from({length: n}).map((_, i) => {
    const r = (k: string) => (Math.sin((i + 1) * 9301 + k.charCodeAt(0) * 49297 + seed.charCodeAt(0) * 233) * 43758.5453) % 1;
    const a = (x: number) => Math.abs(x);
    return {x: a(r('x')) * spread * 2 - spread, z: a(r('z')) * spread * 1.6 - spread * 1.1, dy: a(r('y')) * 4, s: 10 + a(r('s')) * 22};
  }), [n, spread, seed]);
  return (
    <>
      {items.map((c, i) => {
        const span = spread * 2;
        const x = ((((c.x - t * speed) + spread) % span) + span) % span - spread;
        return (
          <sprite key={i} position={[x, y - c.dy, c.z]} scale={[c.s * 1.9, c.s * 0.75, 1]}>
            <spriteMaterial map={tex} color={color} transparent opacity={op} depthWrite={false} fog />
          </sprite>
        );
      })}
    </>
  );
};

export const Stage: React.FC<{children: React.ReactNode; fog?: [string, number, number]; filter?: string; exp?: number}> = ({children, fog, filter, exp = 1}) => {
  // shadows + textures for the natural-look v2
  const {width, height} = useVideoConfig();
  return (
    <AbsoluteFill style={{filter}}>
      <ThreeCanvas width={width} height={height} camera={{fov: 35, position: [0, 0, 20], near: 0.05, far: 1200}}
        shadows={{type: THREE.PCFSoftShadowMap}}
        gl={{antialias: true, toneMapping: THREE.ACESFilmicToneMapping, toneMappingExposure: exp}}>
        {fog ? <fog attach="fog" args={fog} /> : null}
        <TexGate>{children}</TexGate>
      </ThreeCanvas>
    </AbsoluteFill>
  );
};

// Grade, vignette, grain on top of every shot
export const Finish: React.FC<{frame: number; warm?: number; vig?: number}> = ({frame, warm = 0, vig = 0.35}) => {
  const grain = `url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='300' height='300'%3E%3Cfilter id='n'%3E%3CfeTurbulence baseFrequency='0.85' numOctaves='2' seed='${frame % 9}'/%3E%3C/filter%3E%3Crect width='300' height='300' filter='url(%23n)'/%3E%3C/svg%3E")`;
  return (
    <>
      <AbsoluteFill style={{background: `rgba(255,150,70,${0.06 * warm})`, mixBlendMode: 'soft-light'}} />
      <AbsoluteFill style={{background: 'radial-gradient(ellipse at 50% 45%, transparent 50%, rgba(0,0,0,${vig}) 100%)'}} />
      <AbsoluteFill style={{backgroundImage: grain, opacity: 0.06, mixBlendMode: 'overlay'}} />
    </>
  );
};

// Real sky: CC0 Poly Haven HDRI as background + lighting
import {RGBELoader} from 'three/examples/jsm/loaders/RGBELoader.js';
import {continueRender, delayRender, staticFile} from 'remotion';
let hdrP: Promise<THREE.DataTexture> | null = null;
export const HDRSky: React.FC<{bg?: boolean; intensity?: number; bgIntensity?: number; rot?: number; blur?: number}> = ({bg = true, intensity = 1, bgIntensity = 1, rot = 0, blur = 0}) => {
  const {scene, gl, advance} = useThree();
  const [tex, setTex] = React.useState<THREE.Texture | null>(null);
  const [h] = React.useState(() => delayRender('hdr', {timeoutInMilliseconds: 120000}));
  React.useEffect(() => {
    hdrP ??= new Promise((res) => new RGBELoader().load(staticFile('tex/sky_partly_cloudy_2k.hdr'), (t) => res(t)));
    hdrP.then((t) => {
      t.mapping = THREE.EquirectangularReflectionMapping;
      const pm = new THREE.PMREMGenerator(gl);
      setTex(pm.fromEquirectangular(t).texture);
      (scene as THREE.Scene & {_raw?: THREE.Texture})._raw = t;
    });
  }, [gl, scene]);
  React.useEffect(() => { if (tex) { advance(performance.now()); requestAnimationFrame(() => { advance(performance.now()); continueRender(h); }); } }, [tex, h, advance]);
  if (tex) {
    scene.environment = tex; scene.environmentIntensity = intensity;
    scene.environmentRotation.set(0, rot, 0);
    if (bg) { scene.background = (scene as THREE.Scene & {_raw?: THREE.Texture})._raw ?? tex; scene.backgroundIntensity = bgIntensity; scene.backgroundRotation.set(0, rot, 0); scene.backgroundBlurriness = blur; }
  }
  return null;
};

// CC0 Poly Haven textures: loaded once, scene waits until they are ready
const TEX_FILES = ['aerial_grass_rock', 'aerial_rocks_02', 'castle_wall_varriation'];
const base: Record<string, THREE.Texture> = {};
let texReady: Promise<void> | null = null;
const loadAll = () => (texReady ??= Promise.all(TEX_FILES.flatMap((n) => ['diff', 'nor', 'rough'].map((k) => new Promise<void>((res) => {
  new THREE.TextureLoader().load(staticFile(`tex/${n}_${k}_2k.jpg`), (t) => { base[`${n}_${k}`] = t; res(); });
})))).then(() => undefined));
const texCache2: Record<string, THREE.Texture> = {};
export const tex = (name: string, kind: 'diff' | 'nor' | 'rough', rep: number | number[] = 1) => {
  const r = Array.isArray(rep) ? rep : [rep, rep];
  const key = `${name}_${kind}_${r.join('x')}`;
  if (!texCache2[key]) {
    const t = base[`${name}_${kind}`].clone();
    t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(r[0], r[1]); t.anisotropy = 8;
    t.colorSpace = kind === 'diff' ? THREE.SRGBColorSpace : THREE.NoColorSpace;
    t.needsUpdate = true;
    texCache2[key] = t;
  }
  return texCache2[key];
};
export const TexGate: React.FC<{children: React.ReactNode}> = ({children}) => {
  const {advance} = useThree();
  const [ok, setOk] = React.useState(!!texReady && Object.keys(base).length === TEX_FILES.length * 3);
  const [h] = React.useState(() => (ok ? null : delayRender('textures', {timeoutInMilliseconds: 120000})));
  React.useEffect(() => { loadAll().then(() => setOk(true)); }, []);
  React.useEffect(() => { if (ok && h !== null) { advance(performance.now()); requestAnimationFrame(() => { advance(performance.now()); continueRender(h); }); } }, [ok, h, advance]);
  return ok ? <>{children}</> : null;
};

// Sun: a directional light whose shadow box follows the area in view
export const Sun: React.FC<{dir?: number[]; at: number[]; size?: number; i?: number; col?: string}> = ({dir = [0.55, 0.75, 0.35], at, size = 30, i = 3, col = '#fff4e2'}) => {
  const ref = React.useRef<THREE.DirectionalLight>(null);
  const tgt = React.useMemo(() => new THREE.Object3D(), []);
  tgt.position.set(at[0], at[1], at[2]);
  const d = new THREE.Vector3(...(dir as [number, number, number])).normalize().multiplyScalar(120);
  return (
    <>
      <primitive object={tgt} />
      <directionalLight ref={ref} target={tgt} position={[at[0] + d.x, at[1] + d.y, at[2] + d.z]} color={col} intensity={i} castShadow
        shadow-mapSize={[4096, 4096]} shadow-bias={-0.0004} shadow-normalBias={0.04}
        shadow-camera-left={-size} shadow-camera-right={size} shadow-camera-top={size} shadow-camera-bottom={-size} shadow-camera-near={1} shadow-camera-far={300} />
    </>
  );
};

// Post-processing: ambient occlusion (N8AO), optional depth of field and bloom, ACES tone map, SMAA.
import {BloomEffect, DepthOfFieldEffect, EffectComposer, EffectPass, RenderPass, SMAAEffect, ToneMappingEffect, ToneMappingMode} from 'postprocessing';
import {N8AOPostPass} from 'n8ao';
import {useFrame} from '@react-three/fiber';
export type DOF = {focus: number; range?: number; bokeh?: number};
export const Post: React.FC<{ao?: number; aoRadius?: number; dof?: DOF | null; bloom?: number; exp?: number}> = ({ao = 2.5, aoRadius = 1.6, dof = null, bloom = 0, exp = 1}) => {
  const {gl, scene, camera, size} = useThree();
  const fx = React.useMemo(() => {
    gl.toneMapping = THREE.NoToneMapping;
    const c = new EffectComposer(gl, {frameBufferType: THREE.HalfFloatType, multisampling: 0});
    c.addPass(new RenderPass(scene, camera));
    const n8 = new N8AOPostPass(scene, camera, size.width, size.height);
    n8.configuration.aoRadius = aoRadius; n8.configuration.distanceFalloff = 1.0; n8.configuration.intensity = ao;
    n8.configuration.halfRes = false; n8.configuration.aoSamples = 16; n8.configuration.denoiseSamples = 8;
    n8.configuration.gammaCorrection = false;
    c.addPass(n8);
    const d = new DepthOfFieldEffect(camera, {worldFocusDistance: 10, worldFocusRange: 4, bokehScale: 0});
    const b = new BloomEffect({intensity: 0, luminanceThreshold: 0.85, luminanceSmoothing: 0.2, mipmapBlur: true});
    const tm = new ToneMappingEffect({mode: ToneMappingMode.ACES_FILMIC});
    c.addPass(new EffectPass(camera, d, b, tm));
    c.addPass(new EffectPass(camera, new SMAAEffect()));
    c.setSize(size.width, size.height);
    return {c, n8, d, b};
  }, [gl, scene, camera, size.width, size.height]); // eslint-disable-line
  fx.n8.configuration.intensity = ao; fx.n8.configuration.aoRadius = aoRadius;
  fx.d.cocMaterial.worldFocusDistance = dof ? dof.focus : 10;
  fx.d.cocMaterial.worldFocusRange = dof ? dof.range ?? 3 : 1000;
  fx.d.bokehScale = dof ? dof.bokeh ?? 2.5 : 0;
  fx.b.intensity = bloom;
  gl.toneMappingExposure = exp;
  useFrame(() => {
    // exposure before tone map: scale scene light through renderer's exposure uniform is unused here, so fold into scene
    fx.c.render();
  }, 1);
  return null;
};

// Zack-D-style camera: hold on an element with a slow push-in, then a quick eased move to the next element.
export type Key = {t: number; pos: number[]; look: number[]; fov?: number; move?: number; push?: number};
const inOut = (x: number) => (x < 0.5 ? 16 * x ** 5 : 1 - Math.pow(-2 * x + 2, 5) / 2);
const held = (k: Key, u: number) => {
  const p = (k.push ?? 0.08) * easeOut(Math.min(1, Math.max(0, u)));
  return {pos: k.pos.map((x, i) => x + (k.look[i] - x) * p), look: k.look, fov: k.fov ?? 36};
};
export const beatCam = (t: number, keys: Key[]) => {
  let i = 0;
  while (i + 1 < keys.length && t >= keys[i + 1].t) i++;
  const k = keys[i], n = keys[i + 1];
  const mv = n ? n.move ?? 0.45 : 0;
  const end = n ? n.t : k.t + 3;
  // hold on k (pushing in) until the next move starts
  if (!n || t < n.t - 0) {
    const holdEnd = n ? n.t : k.t + 3;
    return held(k, (t - k.t) / Math.max(0.5, holdEnd - k.t));
  }
  return held(k, 1); void end; void mv;
};
// moves happen in the window [key.t - move, key.t]
export const beatCamMove = (t: number, keys: Key[]) => {
  for (let i = 1; i < keys.length; i++) {
    const k = keys[i], mv = k.move ?? 0.45;
    if (t >= k.t - mv && t < k.t) {
      const a = held(keys[i - 1], 1), b = held(k, 0);
      const u = inOut((t - (k.t - mv)) / mv);
      return {pos: a.pos.map((x, j) => mix(x, b.pos[j], u)), look: a.look.map((x, j) => mix(x, b.look[j], u)), fov: mix(a.fov, b.fov, u)};
    }
  }
  let i = 0;
  while (i + 1 < keys.length && t >= keys[i + 1].t) i++;
  const nextStart = keys[i + 1] ? keys[i + 1].t - (keys[i + 1].move ?? 0.45) : keys[i].t + 3;
  return held(keys[i], (t - keys[i].t) / Math.max(0.5, nextStart - keys[i].t));
};
export const BeatCam: React.FC<{t: number; keys: Key[]; roll?: number}> = ({t, keys, roll = 0}) => {
  const c = beatCamMove(t, keys);
  return <Cam pos={c.pos} look={c.look} fov={c.fov} roll={roll} />;
};
