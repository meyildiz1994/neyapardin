// Three.js katmanı: derinlikli atmosfer parçacıkları (alan derinliği bulanıklığıyla),
// hacimsel ışık huzmeleri ve CEVAP anında 3B patlama + şok dalgası.
import React, {useMemo} from 'react';
import * as THREE from 'three';
import {useThree} from '@react-three/fiber';
import {useCurrentFrame, useVideoConfig} from 'remotion';
import {seeded} from './rand';
import type {Fx} from './types';

type FxCfg = {n: number; color: string; vel: [number, number, number]; sway: number; size: [number, number]; alpha: number; flicker?: boolean};
const FX: Record<Exclude<Fx, 'yok' | 'yagmur'>, FxCfg> = {
  toz: {n: 520, color: '#FFE6C4', vel: [0.12, -0.18, 0], sway: 0.35, size: [3, 10], alpha: 0.5},
  kar: {n: 750, color: '#FFFFFF', vel: [0.2, -1.4, 0], sway: 0.6, size: [5, 14], alpha: 0.85},
  kabarcik: {n: 320, color: '#D4F1FF', vel: [0, 1.6, 0], sway: 0.25, size: [5, 16], alpha: 0.55},
  kul: {n: 380, color: '#FF9A3C', vel: [0.3, 1.0, 0], sway: 0.8, size: [2.5, 7], alpha: 0.95, flicker: true},
};
const BOX = {x: 9, y: 15, zMin: -12, zMax: 8};

const bokehVert = /* glsl */ `
attribute float aSize; attribute float aAlpha;
uniform float uFocus; uniform float uScale;
varying float vAlpha; varying float vBlur;
void main(){
  vec4 mv = modelViewMatrix * vec4(position, 1.0);
  float d = max(-mv.z, 0.1);
  float coc = clamp(abs(d - uFocus) / uFocus, 0.0, 1.5);
  vBlur = clamp(coc, 0.0, 1.0);
  gl_PointSize = aSize * uScale / d * (1.0 + coc * 1.2);
  vAlpha = aAlpha / (1.0 + coc * 2.2);
  gl_Position = projectionMatrix * mv;
}`;
const bokehFrag = /* glsl */ `
uniform vec3 uColor; uniform float uRing;
varying float vAlpha; varying float vBlur;
void main(){
  float r = length(gl_PointCoord - 0.5) * 2.0;
  if (r > 1.0) discard;
  float soft = mix(0.25, 0.95, vBlur);
  float a = 1.0 - smoothstep(1.0 - soft, 1.0, r);
  float ring = mix(1.0, 0.35 + 0.65 * smoothstep(0.55, 0.95, r), uRing); // kabarcık: kenarı parlak
  gl_FragColor = vec4(uColor, a * vAlpha * ring);
}`;

const bokehMat = (color: string, ring: boolean) =>
  new THREE.ShaderMaterial({
    uniforms: {uColor: {value: new THREE.Color(color)}, uFocus: {value: 9}, uScale: {value: 30}, uRing: {value: ring ? 1 : 0}},
    vertexShader: bokehVert,
    fragmentShader: bokehFrag,
    transparent: true,
    depthWrite: false,
    blending: THREE.AdditiveBlending,
  });

const wrap = (v: number, lo: number, hi: number) => {
  const r = hi - lo;
  return ((((v - lo) % r) + r) % r) + lo;
};

const Particles: React.FC<{fx: Exclude<Fx, 'yok' | 'yagmur'>; t: number}> = ({fx, t}) => {
  const c = FX[fx];
  const base = useMemo(() => {
    const r = seeded(11 + fx.length * 97);
    return [...Array(c.n)].map(() => ({
      x: (r() * 2 - 1) * BOX.x, y: (r() * 2 - 1) * BOX.y, z: BOX.zMin + r() * (BOX.zMax - BOX.zMin),
      s: c.size[0] + r() * (c.size[1] - c.size[0]), sp: 0.6 + r() * 0.8, ph: r() * 6.283, a: 0.4 + r() * 0.6,
    }));
  }, [fx, c]);
  const mat = useMemo(() => bokehMat(c.color, fx === 'kabarcik'), [c.color, fx]);
  const geo = useMemo(() => {
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(c.n * 3), 3));
    g.setAttribute('aSize', new THREE.BufferAttribute(new Float32Array(base.map((p) => p.s)), 1));
    g.setAttribute('aAlpha', new THREE.BufferAttribute(new Float32Array(c.n), 1));
    return g;
  }, [base, c.n]);
  const pos = geo.getAttribute('position') as THREE.BufferAttribute;
  const al = geo.getAttribute('aAlpha') as THREE.BufferAttribute;
  base.forEach((p, i) => {
    const x = p.x + c.vel[0] * p.sp * t + Math.sin(t * 0.7 + p.ph) * c.sway;
    const y = p.y + c.vel[1] * p.sp * t + Math.cos(t * 0.5 + p.ph) * c.sway * 0.5;
    pos.setXYZ(i, wrap(x, -BOX.x, BOX.x), wrap(y, -BOX.y, BOX.y), p.z);
    const fl = c.flicker ? 0.55 + 0.45 * Math.sin(t * 9 + p.ph * 3) : 1;
    al.setX(i, c.alpha * p.a * fl);
  });
  pos.needsUpdate = true;
  al.needsUpdate = true;
  return <points geometry={geo} material={mat} frustumCulled={false} />;
};

const Rain: React.FC<{t: number}> = ({t}) => {
  const N = 1100;
  const base = useMemo(() => {
    const r = seeded(5);
    return [...Array(N)].map(() => ({x: (r() * 2 - 1) * BOX.x, y: (r() * 2 - 1) * BOX.y, z: BOX.zMin + r() * (BOX.zMax - BOX.zMin), sp: 0.8 + r() * 0.5}));
  }, []);
  const geo = useMemo(() => {
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(N * 6), 3));
    return g;
  }, []);
  const mat = useMemo(() => new THREE.LineBasicMaterial({color: '#D8E4EE', transparent: true, opacity: 0.28, depthWrite: false, blending: THREE.AdditiveBlending}), []);
  const pos = geo.getAttribute('position') as THREE.BufferAttribute;
  base.forEach((p, i) => {
    const vy = -24 * p.sp, vx = -3 * p.sp;
    const x = wrap(p.x + vx * t, -BOX.x, BOX.x), y = wrap(p.y + vy * t, -BOX.y, BOX.y);
    pos.setXYZ(i * 2, x, y, p.z);
    pos.setXYZ(i * 2 + 1, x - vx * 0.035, y - vy * 0.035, p.z);
  });
  pos.needsUpdate = true;
  return <lineSegments geometry={geo} material={mat} frustumCulled={false} />;
};

// Hacimsel ışık huzmeleri: yumuşak gradyanlı, eklemeli karışımlı eğik düzlemler.
const Shafts: React.FC<{t: number; color: string}> = ({t, color}) => {
  const tex = useMemo(() => {
    const cv = document.createElement('canvas');
    cv.width = 64; cv.height = 256;
    const g = cv.getContext('2d')!;
    const h = g.createLinearGradient(0, 0, 64, 0);
    h.addColorStop(0, 'rgba(255,255,255,0)'); h.addColorStop(0.5, 'rgba(255,255,255,1)'); h.addColorStop(1, 'rgba(255,255,255,0)');
    g.fillStyle = h; g.fillRect(0, 0, 64, 256);
    g.globalCompositeOperation = 'destination-in';
    const v = g.createLinearGradient(0, 0, 0, 256);
    v.addColorStop(0, 'rgba(0,0,0,1)'); v.addColorStop(1, 'rgba(0,0,0,0)');
    g.fillStyle = v; g.fillRect(0, 0, 64, 256);
    return new THREE.CanvasTexture(cv);
  }, []);
  const beams = [
    {x: -3.5, w: 2.2, rot: 0.32, ph: 0},
    {x: -0.8, w: 1.4, rot: 0.28, ph: 2},
    {x: 2.6, w: 2.8, rot: 0.35, ph: 4},
  ];
  return (
    <>
      {beams.map((b, i) => (
        <mesh key={i} position={[b.x, 6, -4]} rotation={[0, 0, b.rot]}>
          <planeGeometry args={[b.w, 26]} />
          <meshBasicMaterial map={tex} color={color} transparent depthWrite={false} blending={THREE.AdditiveBlending}
            opacity={0.07 + 0.04 * Math.sin(t * 0.6 + b.ph)} />
        </mesh>
      ))}
    </>
  );
};

// CEVAP anı: kameraya doğru savrulan kıvılcım/enkaz + genişleyen şok dalgası halkası.
const Burst: React.FC<{t: number}> = ({t}) => {
  const N = 300;
  const base = useMemo(() => {
    const r = seeded(77);
    return [...Array(N)].map(() => {
      const th = r() * 6.283, ph = Math.acos(r() * 2 - 1);
      const d = new THREE.Vector3(Math.sin(ph) * Math.cos(th), Math.sin(ph) * Math.sin(th), Math.abs(Math.cos(ph)) * 0.9 + 0.1);
      return {d, v: 5 + r() * 13, s: 1.5 + r() * 4.5, red: r() < 0.3};
    });
  }, []);
  const mk = (red: boolean) => {
    const sel = base.filter((p) => p.red === red);
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(sel.length * 3), 3));
    g.setAttribute('aSize', new THREE.BufferAttribute(new Float32Array(sel.map((p) => p.s)), 1));
    g.setAttribute('aAlpha', new THREE.BufferAttribute(new Float32Array(sel.length), 1));
    return {g, sel};
  };
  const red = useMemo(() => mk(true), [base]);
  const white = useMemo(() => mk(false), [base]);
  const mats = useMemo(() => [bokehMat('#FF6A4A', false), bokehMat('#FFE2B0', false)], []);
  if (t < 0 || t > 2.2) return null;
  const k = 1 - Math.exp(-t * 2.2); // sürtünmeyle yavaşlayan yol
  [red, white].forEach(({g, sel}) => {
    const p = g.getAttribute('position') as THREE.BufferAttribute;
    const a = g.getAttribute('aAlpha') as THREE.BufferAttribute;
    sel.forEach((q, i) => {
      const dist = (q.v * k) / 2.2;
      p.setXYZ(i, q.d.x * dist, q.d.y * dist - 2.5 * t * t + 0.8, q.d.z * dist);
      a.setX(i, Math.max(0, 1 - t / 1.6) * (0.75 + 0.25 * Math.sin(t * 30 + i)));
    });
    p.needsUpdate = true; a.needsUpdate = true;
  });
  const ring = Math.min(1, t / 0.7);
  return (
    <>
      <points geometry={red.g} material={mats[0]} frustumCulled={false} />
      <points geometry={white.g} material={mats[1]} frustumCulled={false} />
      <mesh position={[0, 0.8, 1]} scale={1 + ring * 16}>
        <ringGeometry args={[0.92, 1, 128]} />
        <meshBasicMaterial color="#FF5A4A" transparent opacity={Math.max(0, 0.75 * (1 - ring))} depthWrite={false} blending={THREE.AdditiveBlending} />
      </mesh>
    </>
  );
};

export const Scene3D: React.FC<{fx: Fx; revealFrame: number}> = ({fx, revealFrame}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;
  const cam = useThree((s) => s.camera);
  // yavaş el kamerası hissi: hafif sürüklenme ve nefes
  cam.position.set(Math.sin(t * 0.13) * 0.6, Math.cos(t * 0.11) * 0.4, 10 - Math.min(t, 60) * 0.02);
  cam.lookAt(0, 0, 0);
  return (
    <>
      {fx === 'yagmur' ? <Rain t={t} /> : fx !== 'yok' ? <Particles fx={fx} t={t} /> : null}
      {(fx === 'toz' || fx === 'kul') && <Shafts t={t} color={fx === 'kul' ? '#FFB070' : '#FFE9C8'} />}
      <Burst t={(frame - revealFrame) / fps} />
    </>
  );
};
