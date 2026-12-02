import { MutableRefObject, useMemo, useRef } from 'react';
import { useFrame } from '@react-three/fiber';
import * as THREE from 'three';
import type { GraphicsProfileConfig } from '../game/graphicsProfiles';
import type { GuardianState } from '../game/guardianAI';
import type { Vec3 } from '../game/types';

export interface ActiveMagicVisual {
  kind: 'melee_arc' | 'water_pulse' | 'shield_break' | 'purify_burst';
  position: Vec3;
  yaw: number;
  maxRadius: number;
  age: number;
  duration: number;
}

export function CanopySunbeamsV2({ profile }: { profile: GraphicsProfileConfig }) {
  if (!profile.sunbeamsEnabled) return null;

  const beams: Array<{ pos: [number, number, number]; rot: [number, number, number]; r: number; h: number }> = [
    { pos: [-1.8, 8.5, 9.5], rot: [0.22, 0, -0.18], r: 2.4, h: 17 },
    { pos: [10.4, 8.2, 4.2], rot: [0.18, 0, -0.22], r: 2.8, h: 17 },
    { pos: [0.6, 9.2, -16.2], rot: [0.20, 0, -0.16], r: 3.6, h: 19 },
    { pos: [-0.2, 9.0, -27.2], rot: [0.16, 0, -0.14], r: 3.1, h: 18 },
  ];

  return (
    <group name="CanopySunbeams_V2">
      {beams.map((b, i) => (
        <mesh key={i} position={b.pos} rotation={b.rot}>
          <cylinderGeometry args={[b.r * 0.45, b.r, b.h, 12, 1, true]} />
          <meshBasicMaterial
            color="#ffe9b5"
            transparent
            opacity={profile.id === 'cinematic' ? 0.024 : 0.016}
            depthWrite={false}
            side={THREE.DoubleSide}
            blending={THREE.AdditiveBlending}
          />
        </mesh>
      ))}
    </group>
  );
}

export function AtlanticFirefliesV2({
  profile,
  restored,
}: {
  profile: GraphicsProfileConfig;
  restored: boolean;
}) {
  const count = Math.max(18, Math.round(72 * profile.particleDensity));
  const pointsRef = useRef<THREE.Points>(null);

  const { positions, seeds } = useMemo(() => {
    const pos = new Float32Array(count * 3);
    const s = new Float32Array(count);
    for (let i = 0; i < count; i += 1) {
      pos[i * 3] = (Math.sin(i * 12.9898) * 43758.5453 % 1) * 42 - 21;
      pos[i * 3 + 1] = 1.0 + Math.abs(Math.sin(i * 7.13)) * 5.2;
      pos[i * 3 + 2] = (Math.cos(i * 4.1414) * 29311.31 % 1) * 48 - 28;
      s[i] = i * 0.61;
    }
    return { positions: pos, seeds: s };
  }, [count]);

  useFrame(({ clock }) => {
    const pts = pointsRef.current;
    if (!pts) return;
    const t = clock.elapsedTime;
    const attr = pts.geometry.getAttribute('position') as THREE.BufferAttribute;
    for (let i = 0; i < count; i += 1) {
      const baseY = 1.1 + Math.abs(Math.sin(i * 7.13)) * 4.8;
      attr.setY(i, baseY + Math.sin(t * 1.2 + seeds[i]) * 0.42);
    }
    attr.needsUpdate = true;
  });

  return (
    <points key={`fireflies-${count}`} ref={pointsRef} name="AtlanticFireflies_V2">
      <bufferGeometry>
        <bufferAttribute attach="attributes-position" count={count} array={positions} itemSize={3} />
      </bufferGeometry>
      <pointsMaterial
        color={restored ? '#67fff0' : '#fef08a'}
        size={0.14}
        transparent
        opacity={0.78}
        depthWrite={false}
        blending={THREE.AdditiveBlending}
      />
    </points>
  );
}

/**
 * Renderiza efeitos visuais de combate em tempo real:
 * - Arco luminoso do cajado (combo 1/2/3)
 * - Onda expansiva do Pulso das Aguas
 * - Projeteis magicos do Guardiao
 * - Ondas sismicas expansivas (pulaveis!) do Guardiao
 */
export function RealTimeCombatFXV2({
  guardianRef,
  fxListRef,
}: {
  guardianRef: MutableRefObject<GuardianState>;
  fxListRef: MutableRefObject<ActiveMagicVisual[]>;
}) {
  const projGroupRef = useRef<THREE.Group>(null);
  const waveGroupRef = useRef<THREE.Group>(null);
  const pulseRingRef = useRef<THREE.Mesh>(null);
  const meleeArcRef = useRef<THREE.Mesh>(null);

  useFrame((_, delta) => {
    const dt = Math.min(0.05, delta);
    const fxList = fxListRef.current;
    let activePulse: ActiveMagicVisual | null = null;
    let activeMelee: ActiveMagicVisual | null = null;

    for (let i = fxList.length - 1; i >= 0; i -= 1) {
      fxList[i].age += dt;
      if (fxList[i].age >= fxList[i].duration) {
        fxList.splice(i, 1);
      } else if (fxList[i].kind === 'water_pulse' || fxList[i].kind === 'shield_break' || fxList[i].kind === 'purify_burst') {
        activePulse = fxList[i];
      } else if (fxList[i].kind === 'melee_arc') {
        activeMelee = fxList[i];
      }
    }

    if (pulseRingRef.current) {
      if (activePulse) {
        const k = activePulse.age / activePulse.duration;
        const r = 0.6 + activePulse.maxRadius * (1 - (1 - k) * (1 - k));
        pulseRingRef.current.visible = true;
        pulseRingRef.current.position.set(activePulse.position.x, activePulse.position.y + 0.3, activePulse.position.z);
        pulseRingRef.current.scale.set(r, r, 1);
        const mat = pulseRingRef.current.material as THREE.MeshBasicMaterial;
        mat.color.set(activePulse.kind === 'purify_burst' ? '#34d399' : '#38f6e8');
        mat.opacity = Math.max(0, (1 - k) * 0.78);
      } else {
        pulseRingRef.current.visible = false;
      }
    }

    if (meleeArcRef.current) {
      if (activeMelee) {
        const k = activeMelee.age / activeMelee.duration;
        meleeArcRef.current.visible = true;
        meleeArcRef.current.position.set(activeMelee.position.x, activeMelee.position.y, activeMelee.position.z);
        meleeArcRef.current.rotation.set(Math.PI / 2, 0, -activeMelee.yaw + (k - 0.5) * 1.4);
        meleeArcRef.current.scale.setScalar(0.95 + k * 0.55);
        const mat = meleeArcRef.current.material as THREE.MeshBasicMaterial;
        mat.opacity = Math.max(0, (1 - k) * 0.72);
      } else {
        meleeArcRef.current.visible = false;
      }
    }

    // Atualiza projeteis do Guardiao (ate 6 slots reutilizaveis, zero alocacao por frame!)
    const g = guardianRef.current;
    if (projGroupRef.current) {
      const children = projGroupRef.current.children;
      for (let i = 0; i < children.length; i += 1) {
        const mesh = children[i];
        const proj = g.projectiles[i];
        if (proj && proj.active) {
          mesh.visible = true;
          mesh.position.set(proj.position.x, proj.position.y, proj.position.z);
        } else {
          mesh.visible = false;
        }
      }
    }

    // Atualiza ondas sismicas pulaveis do Guardiao (ate 3 slots)
    if (waveGroupRef.current) {
      const children = waveGroupRef.current.children;
      for (let i = 0; i < children.length; i += 1) {
        const mesh = children[i] as THREE.Mesh;
        const w = g.shockwaves[i];
        if (w && w.active) {
          mesh.visible = true;
          mesh.position.set(w.origin.x, w.origin.y + 0.12, w.origin.z);
          mesh.scale.set(w.radius, w.radius, 1);
          const mat = mesh.material as THREE.MeshBasicMaterial;
          mat.opacity = Math.max(0.15, (1 - w.radius / w.maxRadius) * 0.85);
        } else {
          mesh.visible = false;
        }
      }
    }
  });

  return (
    <group name="RealTimeCombatFX_V2">
      {/* Onda expansiva do Pulso das Aguas / Purificacao */}
      <mesh ref={pulseRingRef} rotation={[-Math.PI / 2, 0, 0]} visible={false}>
        <ringGeometry args={[0.78, 1.0, 36]} />
        <meshBasicMaterial color="#38f6e8" transparent opacity={0.7} side={THREE.DoubleSide} depthWrite={false} />
      </mesh>

      {/* Arco luminoso do Cajado de Iara */}
      <mesh ref={meleeArcRef} visible={false}>
        <ringGeometry args={[0.75, 1.45, 18, 1, -0.9, 1.8]} />
        <meshBasicMaterial color="#99fff4" transparent opacity={0.65} side={THREE.DoubleSide} depthWrite={false} />
      </mesh>

      {/* Pool de Projeteis Magicos do Guardiao */}
      <group ref={projGroupRef}>
        {[0, 1, 2, 3, 4, 5].map((i) => (
          <mesh key={i} visible={false}>
            <dodecahedronGeometry args={[0.42, 0]} />
            <meshStandardMaterial
              color="#fb923c"
              emissive="#ea580c"
              emissiveIntensity={1.9}
              roughness={0.25}
            />
          </mesh>
        ))}
      </group>

      {/* Pool de Ondas Sismicas Pulaveis (AoE) do Guardiao */}
      <group ref={waveGroupRef}>
        {[0, 1, 2].map((i) => (
          <mesh key={i} rotation={[-Math.PI / 2, 0, 0]} visible={false}>
            <ringGeometry args={[0.84, 1.0, 40]} />
            <meshBasicMaterial color="#f97316" transparent opacity={0.8} side={THREE.DoubleSide} depthWrite={false} />
          </mesh>
        ))}
      </group>
    </group>
  );
}
