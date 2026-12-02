import { useFrame } from '@react-three/fiber';
import { useEffect, useMemo, useRef } from 'react';
import {
  AdditiveBlending,
  BufferAttribute,
  BufferGeometry,
  Color,
  DoubleSide,
  Group,
  MathUtils,
  Mesh,
  ShaderMaterial,
  Vector3,
} from 'three';
import { forestHeight } from '../lib/forestNavigation';
import type { ForestPosition } from './Forest3D';

export type CombatFxEvent = {
  id: number;
  kind: 'attack' | 'counter' | 'purify';
  from: ForestPosition;
  to: ForestPosition;
};

/**
 * Angled translucent sunbeams filtering through the Atlantic Forest canopy.
 * Low draw-call count with soft vertical and radial shader falloff.
 */
export function CanopySunbeams({ low }: { low?: boolean }) {
  const matRef = useRef<ShaderMaterial>(null);
  const shafts = useMemo(
    () => [
      { pos: [-1.6, 5.8, -1.5] as [number, number, number], rot: [0.14, 0.2, -0.24] as [number, number, number], scale: [2.4, 10.5, 1] as [number, number, number] },
      { pos: [1.0, 6.4, -18.5] as [number, number, number], rot: [0.1, -0.1, -0.22] as [number, number, number], scale: [3.2, 12.0, 1] as [number, number, number] },
    ],
    [],
  );

  const uniforms = useMemo(() => ({ uTime: { value: 0 } }), []);
  useFrame((_, delta) => {
    uniforms.uTime.value += Math.min(delta, 0.1);
  });

  if (low) return null;

  return (
    <group>
      {shafts.map((shaft, index) => (
        <mesh key={index} position={shaft.pos} rotation={shaft.rot} scale={shaft.scale} renderOrder={4}>
          <planeGeometry args={[1, 1]} />
          <shaderMaterial
            ref={index === 0 ? matRef : undefined}
            transparent
            depthWrite={false}
            blending={AdditiveBlending}
            side={DoubleSide}
            uniforms={uniforms}
            vertexShader={`
              varying vec2 vUv;
              void main() {
                vUv = uv;
                gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
              }
            `}
            fragmentShader={`
              uniform float uTime;
              varying vec2 vUv;
              void main() {
                float edge = 1.0 - abs(vUv.x - 0.5) * 2.0;
                float core = pow(clamp(edge, 0.0, 1.0), 2.1);
                float vertical = smoothstep(0.0, 0.35, vUv.y) * smoothstep(1.0, 0.45, vUv.y);
                float shimmer = 0.86 + 0.14 * sin(uTime * 0.55 + vUv.x * 5.0);
                vec3 warmSun = mix(vec3(0.88, 0.96, 0.72), vec3(1.0, 0.91, 0.64), vUv.y);
                float alpha = core * vertical * shimmer * 0.115;
                gl_FragColor = vec4(warmSun, alpha);
              }
            `}
          />
        </mesh>
      ))}
    </group>
  );
}

/**
 * Single draw-call bioluminescent fireflies and golden canopy pollen particles.
 */
export function AtlanticFireflies({
  low,
  reducedMotion,
  pulseBoost,
}: {
  low?: boolean;
  reducedMotion?: boolean;
  pulseBoost: number;
}) {
  const count = low ? 28 : 56;
  const uniforms = useMemo(
    () => ({
      uTime: { value: 0 },
      uBoost: { value: 0 },
      uMotion: { value: 1 },
    }),
    [],
  );

  const geometry = useMemo(() => {
    const geo = new BufferGeometry();
    const positions = new Float32Array(count * 3);
    const colors = new Float32Array(count * 3);
    const phases = new Float32Array(count);
    const sizes = new Float32Array(count);
    const gold = new Color('#ffe79a');
    const spirit = new Color('#70ffe5');
    const blossom = new Color('#ffb9d4');

    for (let i = 0; i < count; i++) {
      const fx = ((i * 0.754877666) % 1) * 2 - 1;
      const fz = (i * 0.56984029) % 1;
      const x = fx * 9.5;
      const z = -26.5 + fz * 36.0;
      const y = forestHeight(x, z) + 0.55 + ((i * 0.381966) % 1) * 3.4;
      positions[i * 3] = x;
      positions[i * 3 + 1] = y;
      positions[i * 3 + 2] = z;

      const c = i % 5 === 0 ? blossom : i % 2 === 0 ? gold : spirit;
      colors[i * 3] = c.r;
      colors[i * 3 + 1] = c.g;
      colors[i * 3 + 2] = c.b;
      phases[i] = i * 2.399963;
      sizes[i] = 18 + (i % 5) * 6;
    }

    geo.setAttribute('position', new BufferAttribute(positions, 3));
    geo.setAttribute('aColor', new BufferAttribute(colors, 3));
    geo.setAttribute('aPhase', new BufferAttribute(phases, 1));
    geo.setAttribute('aSize', new BufferAttribute(sizes, 1));
    return geo;
  }, [count]);

  useEffect(() => () => geometry.dispose(), [geometry]);

  useFrame((_, delta) => {
    const step = Math.min(delta, 0.1);
    uniforms.uTime.value += reducedMotion ? step * 0.2 : step;
    uniforms.uMotion.value = reducedMotion ? 0.25 : 1.0;
    uniforms.uBoost.value = MathUtils.damp(uniforms.uBoost.value, pulseBoost, 3.2, step);
  });

  return (
    <points geometry={geometry} frustumCulled={false} renderOrder={5}>
      <shaderMaterial
        transparent
        depthWrite={false}
        blending={AdditiveBlending}
        uniforms={uniforms}
        vertexShader={`
          attribute vec3 aColor;
          attribute float aPhase;
          attribute float aSize;
          uniform float uTime;
          uniform float uBoost;
          uniform float uMotion;
          varying vec3 vColor;
          varying float vAlpha;
          void main() {
            vColor = aColor;
            vec3 p = position;
            p.x += sin(uTime * 0.55 + aPhase) * 0.42 * uMotion;
            p.y += sin(uTime * 0.95 + aPhase * 1.3) * 0.28 * uMotion;
            p.z += cos(uTime * 0.45 + aPhase * 0.7) * 0.35 * uMotion;
            vec4 mvPosition = modelViewMatrix * vec4(p, 1.0);
            gl_Position = projectionMatrix * mvPosition;
            float twinkle = 0.55 + 0.45 * sin(uTime * 2.1 + aPhase);
            vAlpha = clamp((0.52 + 0.45 * uBoost) * twinkle, 0.0, 1.0);
            gl_PointSize = clamp((aSize * (1.0 + uBoost * 0.5)) / max(1.5, -mvPosition.z), 2.5, 22.0);
          }
        `}
        fragmentShader={`
          varying vec3 vColor;
          varying float vAlpha;
          void main() {
            float d = length(gl_PointCoord - 0.5) * 2.0;
            float glow = pow(max(0.0, 1.0 - d), 2.2);
            gl_FragColor = vec4(vColor, glow * vAlpha);
          }
        `}
      />
    </points>
  );
}

/**
 * Kena-inspired Spirit Pulse (Pulso Espiritual, key Q):
 * Expanding turquoise-gold harmonic ring across the forest floor + beacon over the current target.
 */
export function SpiritPulseWave({
  pulseId,
  origin,
  target,
}: {
  pulseId: number;
  origin: ForestPosition;
  target?: ForestPosition;
}) {
  const progress = useRef(2);
  const lastId = useRef(0);
  const centerRef = useRef<ForestPosition>(origin);
  const ringRef = useRef<Mesh>(null);
  const beaconRef = useRef<Mesh>(null);
  const uniforms = useMemo(
    () => ({
      uProgress: { value: 1 },
    }),
    [],
  );

  useFrame((_, delta) => {
    if (pulseId !== lastId.current) {
      lastId.current = pulseId;
      progress.current = 0;
      centerRef.current = { ...origin };
    }
    if (progress.current >= 1.1) {
      if (ringRef.current) ringRef.current.visible = false;
      if (beaconRef.current) beaconRef.current.visible = false;
      return;
    }
    progress.current += Math.min(delta, 0.1) * 0.62;
    const p = Math.min(1, progress.current);
    uniforms.uProgress.value = p;
    if (ringRef.current) {
      ringRef.current.visible = true;
      const y = forestHeight(centerRef.current.x, centerRef.current.z) + 0.14;
      ringRef.current.position.set(centerRef.current.x, y, centerRef.current.z);
      const radius = 1.4 + p * 23.0;
      ringRef.current.scale.set(radius, radius, 1);
    }
    if (beaconRef.current && target) {
      beaconRef.current.visible = true;
      const ty = forestHeight(target.x, target.z);
      beaconRef.current.position.set(target.x, ty + 4.2, target.z);
      const mat = beaconRef.current.material as ShaderMaterial;
      mat.uniforms.uFade.value = Math.sin(Math.min(1, p) * Math.PI);
    }
  });

  const beaconUniforms = useMemo(() => ({ uFade: { value: 0 } }), []);

  if (pulseId === 0) return null;

  return (
    <group>
      <mesh ref={ringRef} visible={false} rotation={[-Math.PI / 2, 0, 0]} renderOrder={6}>
        <planeGeometry args={[2, 2]} />
        <shaderMaterial
          transparent
          depthWrite={false}
          blending={AdditiveBlending}
          side={DoubleSide}
          uniforms={uniforms}
          vertexShader={`
            varying vec2 vPos;
            void main() {
              vPos = uv * 2.0 - 1.0;
              gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
            }
          `}
          fragmentShader={`
            uniform float uProgress;
            varying vec2 vPos;
            void main() {
              float r = length(vPos);
              float outer = exp(-28.0 * abs(r - 0.92));
              float inner = exp(-18.0 * abs(r - 0.78)) * 0.55;
              float fade = pow(1.0 - uProgress, 1.25) * smoothstep(1.0, 0.94, r);
              vec3 col = mix(vec3(0.24, 0.95, 0.84), vec3(1.0, 0.86, 0.45), outer);
              gl_FragColor = vec4(col, clamp((outer + inner) * fade * 1.15, 0.0, 0.95));
            }
          `}
        />
      </mesh>
      <mesh ref={beaconRef} visible={false} renderOrder={6}>
        <cylinderGeometry args={[0.16, 0.55, 8.4, 16, 1, true]} />
        <shaderMaterial
          transparent
          depthWrite={false}
          blending={AdditiveBlending}
          side={DoubleSide}
          uniforms={beaconUniforms}
          vertexShader={`
            varying vec2 vUv;
            void main() {
              vUv = uv;
              gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
            }
          `}
          fragmentShader={`
            uniform float uFade;
            varying vec2 vUv;
            void main() {
              float vert = smoothstep(0.0, 0.15, vUv.y) * smoothstep(1.0, 0.2, vUv.y);
              vec3 col = mix(vec3(0.32, 0.98, 0.84), vec3(1.0, 0.88, 0.48), vUv.y);
              gl_FragColor = vec4(col, vert * uFade * 0.55);
            }
          `}
        />
      </mesh>
    </group>
  );
}

/**
 * Live 3D combat magic resolution VFX:
 * - Knowledge Attack orb + spirit arc + shockwave burst
 * - Guardian Counter-attack crimson-amber shockwave
 * - Victory purification burst
 */
export function CombatMagicEffects({ event }: { event: CombatFxEvent | null }) {
  const lastId = useRef(0);
  const progress = useRef(2);
  const activeEvent = useRef<CombatFxEvent | null>(null);
  const orbRef = useRef<Group>(null);
  const waveRef = useRef<Mesh>(null);
  const burstRef = useRef<Group>(null);

  const burstOffsets = useMemo(
    () =>
      Array.from({ length: 14 }, (_, i) => {
        const a = (i / 14) * Math.PI * 2;
        return new Vector3(Math.cos(a), 0.35 + (i % 3) * 0.32, Math.sin(a));
      }),
    [],
  );

  useFrame((_, delta) => {
    if (event && event.id !== lastId.current) {
      lastId.current = event.id;
      activeEvent.current = event;
      progress.current = 0;
    }
    const ev = activeEvent.current;
    if (!ev || progress.current >= 1.15) {
      if (orbRef.current) orbRef.current.visible = false;
      if (waveRef.current) waveRef.current.visible = false;
      if (burstRef.current) burstRef.current.visible = false;
      return;
    }

    progress.current += Math.min(delta, 0.1) * (ev.kind === 'purify' ? 0.55 : 1.05);
    const t = Math.min(1, progress.current);

    const startY = forestHeight(ev.from.x, ev.from.z) + 1.45;
    const endY = forestHeight(ev.to.x, ev.to.z) + (ev.kind === 'counter' ? 1.15 : 1.75);
    const start = new Vector3(ev.from.x, startY, ev.from.z);
    const end = new Vector3(ev.to.x, endY, ev.to.z);

    if (orbRef.current) {
      if (ev.kind !== 'purify' && t < 0.55) {
        orbRef.current.visible = true;
        const flight = t / 0.55;
        orbRef.current.position.lerpVectors(start, end, flight);
        orbRef.current.position.y += Math.sin(flight * Math.PI) * 1.15;
        const s = 0.7 + Math.sin(flight * Math.PI) * 0.65;
        orbRef.current.scale.setScalar(s);
      } else {
        orbRef.current.visible = false;
      }
    }

    if (waveRef.current) {
      const waveT = ev.kind === 'purify' ? t : Math.max(0, (t - 0.42) / 0.58);
      if (waveT > 0 && waveT < 1) {
        waveRef.current.visible = true;
        const anchor = ev.kind === 'purify' ? end : end;
        waveRef.current.position.set(anchor.x, forestHeight(anchor.x, anchor.z) + 0.18, anchor.z);
        const radius = 0.6 + waveT * (ev.kind === 'purify' ? 9.5 : 4.8);
        waveRef.current.scale.set(radius, radius, 1);
        const mat = waveRef.current.material as import('three').MeshBasicMaterial;
        mat.opacity = (1 - waveT) * 0.85;
        mat.color.set(ev.kind === 'counter' ? '#ff5d47' : ev.kind === 'purify' ? '#ffe078' : '#5cffdf');
      } else {
        waveRef.current.visible = false;
      }
    }

    if (burstRef.current) {
      const burstT = ev.kind === 'purify' ? t : Math.max(0, (t - 0.45) / 0.55);
      if (burstT > 0 && burstT < 1) {
        burstRef.current.visible = true;
        burstRef.current.position.copy(end);
        burstRef.current.children.forEach((child, idx) => {
          const dir = burstOffsets[idx];
          const spread = burstT * (ev.kind === 'purify' ? 5.2 : 2.6);
          child.position.set(dir.x * spread, dir.y * spread, dir.z * spread);
          child.scale.setScalar((1 - burstT) * 0.22);
        });
      } else {
        burstRef.current.visible = false;
      }
    }
  });

  const isCounter = event?.kind === 'counter';
  const mainColor = isCounter ? '#ff6247' : '#73ffe4';
  const coreColor = isCounter ? '#ffbe70' : '#fff0a6';

  if (!event) return null;

  return (
    <group>
      <group ref={orbRef} visible={false}>
        <mesh>
          <icosahedronGeometry args={[0.15, 2]} />
          <meshBasicMaterial color={coreColor} transparent opacity={0.82} blending={AdditiveBlending} depthWrite={false} />
        </mesh>
        <mesh scale={1.65}>
          <sphereGeometry args={[0.16, 12, 10]} />
          <meshBasicMaterial color={mainColor} transparent opacity={0.28} blending={AdditiveBlending} depthWrite={false} />
        </mesh>
      </group>
      <mesh ref={waveRef} visible={false} rotation={[-Math.PI / 2, 0, 0]} renderOrder={7}>
        <ringGeometry args={[0.72, 1.0, 40]} />
        <meshBasicMaterial color={mainColor} transparent opacity={0.8} side={DoubleSide} blending={AdditiveBlending} depthWrite={false} />
      </mesh>
      <group ref={burstRef} visible={false}>
        {burstOffsets.map((_, idx) => (
          <mesh key={idx}>
            <octahedronGeometry args={[1, 0]} />
            <meshBasicMaterial color={idx % 2 === 0 ? coreColor : mainColor} transparent opacity={0.9} blending={AdditiveBlending} depthWrite={false} />
          </mesh>
        ))}
      </group>
    </group>
  );
}
