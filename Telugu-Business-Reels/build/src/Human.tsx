import React, {useEffect, useMemo, useState} from 'react';
import {continueRender, delayRender, staticFile} from 'remotion';
import * as THREE from 'three';
import {useThree} from '@react-three/fiber';
import {GLTFLoader} from 'three/examples/jsm/loaders/GLTFLoader.js';
import {clone as skClone} from 'three/examples/jsm/utils/SkeletonUtils.js';

// CC0 Quaternius: outfit bodies (Modular Outfits) + heads/hair from Universal Base Characters,
// animated with the Universal Animation Library. Clothes are re-coloured in code.
type GL = {scene: THREE.Group; animations: THREE.AnimationClip[]};
const cache: Record<string, Promise<GL>> = {};
const load = (f: string) => (cache[f] ??= new Promise<GL>((res, rej) => new GLTFLoader().load(staticFile(f), (g) => res(g as unknown as GL), undefined, rej)));

const useGL = (f: string) => {
  const [g, setG] = useState<GL | null>(null);
  const {advance} = useThree();
  const [h] = useState(() => delayRender('load ' + f, {timeoutInMilliseconds: 120000}));
  useEffect(() => { load(f).then((x) => setG(x)); }, [f]);
  useEffect(() => { if (g) { advance(performance.now()); requestAnimationFrame(() => { advance(performance.now()); continueRender(h); }); } }, [g, h, advance]);
  return g;
};

const useGLs = (fs: string[]) => {
  const key = fs.join('|');
  const [g, setG] = useState<GL[] | null>(null);
  const {advance} = useThree();
  const [h] = useState(() => delayRender('load ' + key, {timeoutInMilliseconds: 120000}));
  useEffect(() => { Promise.all(key.split('|').filter(Boolean).map(load)).then((x) => setG(x)); }, [key]);
  useEffect(() => { if (g) { advance(performance.now()); requestAnimationFrame(() => { advance(performance.now()); continueRender(h); }); } }, [g, h, advance]);
  return g;
};

export type Look = {
  kind: 'peasant' | 'ranger'; body?: 'm' | 'f';
  top?: string; legs?: string; feet?: string; hood?: string; // clothing tints
  turban?: string; skin?: string; hair?: string; beard?: boolean; hairCol?: string;
};

// Recolour cloth: keep the texture's shading, replace its hue with the tint
const tint = (mat: THREE.MeshStandardMaterial, col?: string) => {
  if (!col) return mat;
  const m = mat.clone();
  m.onBeforeCompile = (sh) => {
    sh.uniforms.uTint = {value: new THREE.Color(col)};
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nuniform vec3 uTint;')
      .replace('#include <map_fragment>', `#include <map_fragment>
        { float l = dot(diffuseColor.rgb, vec3(0.299,0.587,0.114)); diffuseColor.rgb = uTint * mix(0.55, 1.12, smoothstep(0.04, 0.5, l)); }`);
  };
  m.customProgramCacheKey = () => 'tint' + col;
  return m;
};

// Head from the base character: hide everything below the neck
const headOnly = (mat: THREE.MeshStandardMaterial, skin: string) => {
  const m = mat.clone(); m.color = new THREE.Color(skin);
  m.onBeforeCompile = (sh) => {
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nvarying float vY;')
      .replace('#include <begin_vertex>', '#include <begin_vertex>\nvY = position.y;');
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nvarying float vY;')
      .replace('void main() {', 'void main() {\n if (vY < 1.555) discard;');
  };
  m.customProgramCacheKey = () => 'headonly';
  return m;
};

export type HumanProps = {
  look: Look; clip: string; t: number; pos?: number[]; rotY?: number; scale?: number;
  clap?: number; clapAt?: number; clapRate?: number; ear?: number; head?: number[]; prop?: 'spear' | 'torch' | 'phone'; speed?: number;
};

export const Human: React.FC<HumanProps> = ({look, clip, t, pos = [0, 0, 0], rotY = 0, scale = 1, clap = 0, clapAt = 0, clapRate = 1.3, ear, head, prop, speed = 1}) => {
  const fb = look.body === 'f';
  const out = useGL(`hum/${fb ? 'Female' : 'Male'}_${look.kind === 'ranger' ? 'Ranger' : 'Peasant'}.gltf`);
  const base = useGL(fb ? 'hum/Superhero_Female_FullBody.gltf' : 'hum/Superhero_Male_FullBody.gltf');
  const an = useGL('hum/anims.glb');
  const partFiles = [look.hair ? `hum/Hair_${look.hair}.gltf` : '', look.beard ? 'hum/Hair_Beard.gltf' : '', fb ? 'hum/Eyebrows_Female.gltf' : 'hum/Eyebrows_Regular.gltf'].filter(Boolean);
  const parts = useGLs(partFiles);
  const inst = useMemo(() => {
    if (!out || !base || !an || !parts) return null;
    const root = skClone(out.scene) as THREE.Group;
    const bones: Record<string, THREE.Bone> = {};
    root.traverse((n) => { if ((n as THREE.Bone).isBone) bones[n.name] = n as THREE.Bone; });
    root.traverse((n) => {
      const mesh = n as THREE.SkinnedMesh;
      if (!mesh.isMesh) return;
      mesh.frustumCulled = false;
      const nm = mesh.name.toLowerCase();
      const mat = mesh.material as THREE.MeshStandardMaterial;
      if (mat.name.startsWith('MI_Regular')) { const sm = mat.clone(); sm.color = new THREE.Color(look.skin ?? SKIN); mesh.material = sm; return; }
      const col = nm.includes('hood') ? look.hood : nm.includes('legs') ? look.legs : nm.includes('feet') || nm.includes('boots') ? look.feet : look.top;
      mesh.material = tint(mat, col);
      if (nm.includes('hood') && !look.hood) mesh.visible = false;
    });
    // head + hair from the base character, re-bound to the outfit skeleton
    const b = skClone(base.scene) as THREE.Group;
    const heads: THREE.SkinnedMesh[] = [];
    b.traverse((n) => { const m = n as THREE.SkinnedMesh; if (m.isSkinnedMesh && (m.material as THREE.Material).name.startsWith('MI_Superhero') || (m.isSkinnedMesh && (m.material as THREE.Material).name === 'MI_Eyes')) heads.push(m); });
    parts.forEach((p) => { const pc = skClone(p.scene); pc.traverse((n) => { const m = n as THREE.SkinnedMesh; if (m.isSkinnedMesh) { const hm = (m.material as THREE.MeshStandardMaterial).clone(); hm.color = new THREE.Color(look.hairCol ?? '#1a1410'); m.material = hm; heads.push(m); } }); });
    heads.forEach((m) => {
      const sk = m.skeleton;
      const nb = sk.bones.map((x) => bones[x.name] ?? x);
      const mat = m.material as THREE.MeshStandardMaterial;
      if (mat.name.startsWith('MI_Superhero')) m.material = headOnly(mat, look.skin ?? SKIN);
      m.frustumCulled = false;
      root.add(m);
      m.bind(new THREE.Skeleton(nb, sk.boneInverses), m.bindMatrix);
    });
    if (look.turban && bones.Head) {
      // build the turban in body space, then parent it to the head bone with the exact offset
      const g = new THREE.Group(); g.name = 'turban';
      const mat = new THREE.MeshStandardMaterial({color: look.turban, roughness: 0.92});
      const T = TURBAN;
      for (let i = 0; i < 3; i++) { // three wraps, slightly tilted, like folded cloth
        const w = new THREE.Mesh(new THREE.TorusGeometry(T.r - i * 0.012, T.tube, 18, 48), mat);
        w.rotation.set(Math.PI / 2 + (i - 1) * 0.12, 0, (i - 1) * 0.08);
        w.position.y = i * T.tube * 0.9; w.scale.set(1, 1.18, 1); w.castShadow = true; g.add(w);
      }
      const top = new THREE.Mesh(new THREE.SphereGeometry(T.r + 0.012, 32, 16, 0, Math.PI * 2, 0, Math.PI / 2), mat);
      top.scale.set(1, 0.72, 1.18); top.position.y = T.tube * 1.6; top.castShadow = true; g.add(top);
      root.updateMatrixWorld(true);
      const hw = bones.Head.matrixWorld.clone();
      const hp = new THREE.Vector3().setFromMatrixPosition(hw);
      const want = new THREE.Matrix4().makeTranslation(hp.x, hp.y + T.y, hp.z + T.z).multiply(new THREE.Matrix4().makeRotationX(T.tilt));
      const local = hw.clone().invert().multiply(want);
      local.decompose(g.position, g.quaternion, g.scale);
      bones.Head.add(g);
    }
    if (prop && bones.hand_l) {
      const g = new THREE.Group(); g.name = 'prop';
      if (prop === 'spear') {
        const shaft = new THREE.Mesh(new THREE.CylinderGeometry(0.014, 0.014, 2.3, 10), new THREE.MeshStandardMaterial({color: '#6b4a2b', roughness: 0.7}));
        const tip = new THREE.Mesh(new THREE.ConeGeometry(0.035, 0.22, 12), new THREE.MeshStandardMaterial({color: '#c9ccd0', metalness: 0.9, roughness: 0.3}));
        tip.position.y = 1.25; g.add(shaft); g.add(tip);
      } else if (prop === 'phone') {
        const body = new THREE.Mesh(new THREE.BoxGeometry(0.075, 0.155, 0.009), new THREE.MeshStandardMaterial({color: '#1b1d22', metalness: 0.6, roughness: 0.3}));
        const scr = new THREE.Mesh(new THREE.PlaneGeometry(0.066, 0.142), new THREE.MeshBasicMaterial({color: '#d9f2ff'}));
        scr.position.z = 0.0051; body.add(scr); g.add(body);
      } else {
        const stick = new THREE.Mesh(new THREE.CylinderGeometry(0.022, 0.016, 0.55, 10), new THREE.MeshStandardMaterial({color: '#4a3220'}));
        const flame = new THREE.Mesh(new THREE.SphereGeometry(0.07, 16, 12), new THREE.MeshBasicMaterial({color: '#ffb347'}));
        flame.position.y = 0.32; flame.scale.set(1, 1.6, 1); flame.name = 'flame';
        g.add(stick); g.add(flame);
      }
      root.add(g);
    }
    root.traverse((n) => { if ((n as THREE.Mesh).isMesh) { n.castShadow = true; } });
    const mixer = new THREE.AnimationMixer(root);
    return {root, mixer, bones};
  }, [out, base, an, parts, look, prop]);

  if (!inst || !an) return null;
  const {root, mixer, bones} = inst;
  const c = an.animations.find((a) => a.name === clip) ?? an.animations[0];
  mixer.stopAllAction();
  mixer.clipAction(c).reset().play();
  mixer.setTime((t * speed) % c.duration);

  root.position.set(pos[0], pos[1], pos[2]); root.rotation.set(0, rotY, 0); root.scale.setScalar(scale);
  root.updateMatrixWorld(true);
  
  if (clap > 0) {
    // hands meet in front of the chest, then part; one contact per beat
    const ph = Math.max(0, Math.cos((t - clapAt) * Math.PI * 2 * clapRate)) ** 10;
    const open = 1 - ph;
    for (const sd of ['l', 'r'] as const) {
      const sx = sideX(root, bones, sd);
      poseArm(root, bones, sd, [sx * 0.24, 1.12, 0.16], [sx * (0.035 + 0.16 * open), 1.33 + 0.02 * open, 0.36 - 0.03 * open], clap);
      palm(root, bones, sd, [-sx * 0.25, 0.45, 1], [PALM_SIGN * -sx, 0, 0], clap);
    }
  }
  if (ear && ear > 0) {
    const sx = sideX(root, bones, 'r');
    poseArm(root, bones, 'r', [sx * 0.3, 1.32, 0.02], [sx * 0.16, 1.66, 0.0], ear);
  }
  if (head && bones.Head) { bones.Head.quaternion.multiply(new THREE.Quaternion().setFromEuler(new THREE.Euler(head[1], head[0], 0))); root.updateMatrixWorld(true); }
  const pr = root.getObjectByName('prop');
  if (prop === 'phone' && pr && bones.hand_l) {
    const sx = sideX(root, bones, 'l');
    poseArm(root, bones, 'l', [sx * 0.2, 1.08, 0.14], [sx * 0.1, 1.28, 0.42], 1);
    const a = bones.hand_l.getWorldPosition(new THREE.Vector3());
    const m = (bones.middle_01_l ?? bones.hand_l).getWorldPosition(new THREE.Vector3());
    const grip = root.worldToLocal(a.lerp(m, 0.8));
    pr.position.set(grip.x - sx * 0.02, grip.y + 0.03, grip.z + 0.03); pr.rotation.set(-0.5, 0, 0);
  } else if (pr && bones.hand_l) {
    const a = bones.hand_l.getWorldPosition(new THREE.Vector3());
    const m = (bones.middle_01_l ?? bones.hand_l).getWorldPosition(new THREE.Vector3());
    const grip = root.worldToLocal(a.lerp(m, 0.75));
    pr.position.set(grip.x, grip.y + 0.55, grip.z); pr.rotation.set(0.04, 0, 0.03);
  }
  return <primitive object={root} />;
};

const SKIN = '#b98260';
const _v = new THREE.Vector3(), _w = new THREE.Vector3(), _q = new THREE.Quaternion(), _p = new THREE.Quaternion();
const sideX = (root: THREE.Object3D, bones: Record<string, THREE.Bone>, sd: 'l' | 'r') => {
  const sp = root.worldToLocal(bones['upperarm_' + sd].getWorldPosition(new THREE.Vector3()));
  return Math.sign(sp.x) || (sd === 'l' ? 1 : -1);
};
// rotate bone so the direction bone->child points at a target (root-local coords)
const aim = (root: THREE.Object3D, bone: THREE.Bone, child: THREE.Object3D, target: number[], k: number) => {
  const bp = bone.getWorldPosition(new THREE.Vector3());
  const cp = child.getWorldPosition(new THREE.Vector3());
  const tw = root.localToWorld(new THREE.Vector3(target[0], target[1], target[2]));
  _v.subVectors(cp, bp).normalize(); _w.subVectors(tw, bp).normalize();
  const dq = new THREE.Quaternion().setFromUnitVectors(_v, _w);
  const bw = bone.getWorldQuaternion(_q.clone());
  const nw = dq.multiply(bw);
  const pw = (bone.parent as THREE.Object3D).getWorldQuaternion(_p.clone());
  const local = pw.invert().multiply(nw);
  bone.quaternion.slerp(local, k);
  bone.updateMatrixWorld(true);
};
const poseArm = (root: THREE.Object3D, bones: Record<string, THREE.Bone>, sd: 'l' | 'r', elbow: number[], hand: number[], k: number) => {
  const up = bones['upperarm_' + sd], lo = bones['lowerarm_' + sd], h = bones['hand_' + sd];
  if (!up || !lo || !h) return;
  aim(root, up, lo, elbow, k);
  aim(root, lo, h, hand, k);
};
// open flat palm: fingers point along fdir, palm faces pdir (root-local directions)
const palm = (root: THREE.Object3D, bones: Record<string, THREE.Bone>, sd: 'l' | 'r', fdir: number[], pdir: number[], k: number) => {
  const h = bones['hand_' + sd], mid = bones['middle_01_' + sd], idx = bones['index_01_' + sd], pk = bones['pinky_01_' + sd];
  if (!h || !mid || !idx || !pk) return;
  const rq = root.getWorldQuaternion(new THREE.Quaternion());
  const fw = new THREE.Vector3(...(fdir as [number, number, number])).applyQuaternion(rq).normalize();
  const tgt = h.getWorldPosition(new THREE.Vector3()).add(fw);
  aim(root, h, mid, root.worldToLocal(tgt.clone()).toArray(), k);
  // twist about finger axis so palm normal matches pdir
  const hp = h.getWorldPosition(new THREE.Vector3());
  const f = mid.getWorldPosition(new THREE.Vector3()).sub(hp).normalize();
  const across = idx.getWorldPosition(new THREE.Vector3()).sub(pk.getWorldPosition(new THREE.Vector3()));
  let n = new THREE.Vector3().crossVectors(f, across).normalize();
  if (sd === 'r') n.negate();
  const want = new THREE.Vector3(...(pdir as [number, number, number])).applyQuaternion(rq);
  want.sub(f.clone().multiplyScalar(want.dot(f))).normalize();
  n.sub(f.clone().multiplyScalar(n.dot(f))).normalize();
  const ang = Math.atan2(new THREE.Vector3().crossVectors(n, want).dot(f), n.dot(want));
  const dq = new THREE.Quaternion().setFromAxisAngle(f, ang * k);
  const bw = h.getWorldQuaternion(new THREE.Quaternion());
  const pw = (h.parent as THREE.Object3D).getWorldQuaternion(new THREE.Quaternion());
  h.quaternion.copy(pw.invert().multiply(dq.multiply(bw)));
  h.updateMatrixWorld(true);
  // straighten fingers
  for (const fn of ['index', 'middle', 'ring', 'pinky']) for (const j of ['01', '02', '03']) {
    const b = bones[`${fn}_${j}_${sd}`]; if (b) b.quaternion.slerp(new THREE.Quaternion(), 0.85 * k);
  }
  h.updateMatrixWorld(true);
};

export const PALM_SIGN = 1;
export const TURBAN = {y: 0.158, z: -0.025, r: 0.094, tube: 0.036, tilt: 0.16};
export const PROP = {pos: [0, 0.05, 0.03], rot: [0, 0, Math.PI / 2]};
