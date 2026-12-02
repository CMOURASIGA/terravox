import { MutableRefObject, useEffect, useMemo, useRef } from 'react';
import { useFrame } from '@react-three/fiber';
import { useAnimations, useGLTF } from '@react-three/drei';
import * as THREE from 'three';
import { clone as cloneSkinned } from 'three/examples/jsm/utils/SkeletonUtils.js';
import type { GraphicsProfileConfig } from '../game/graphicsProfiles';
import type { CharacterControllerState } from '../game/characterController';
import type { GuardianState } from '../game/guardianAI';
import type { CompanionState } from '../game/companionAI';
import { CrossFadeState, playSmoothClip } from '../game/animationController';
import {
  ECOLOGY_CLUES,
  KNOWLEDGE_SHRINES,
  PORTAL_POSITION,
  SPRING_BASIN_POSITION,
  WORLD_RELICS,
  sampleTerrainHeight,
} from '../game/worldData';

const ASSETS = {
  explorer: '/assets/forest-v2/explorer.glb',
  guardian: '/assets/forest-v2/guardian.glb',
  spirit: '/assets/forest-v2/spirit.glb',
  portal: '/assets/forest-v2/portal.glb',
  shrine: '/assets/forest-v2/shrine.glb',
  spring: '/assets/forest-v2/spring.glb',
  relic: '/assets/forest-v2/relic.glb',
  environment: '/assets/forest-v2/environment.glb',
  fern: '/assets/forest-v2/nature/fern_02.glb',
  moss: '/assets/forest-v2/nature/moss_01.glb',
  roots: '/assets/forest-v2/nature/pine_roots.glb',
  anthurium: '/assets/forest-v2/cc0/anthurium_botany_01.glb',
  calathea: '/assets/forest-v2/cc0/calathea_orbifolia_01.glb',
  deadTrunk: '/assets/forest-v2/cc0/dead_tree_trunk.glb',
} as const;

Object.values(ASSETS).forEach((url) => useGLTF.preload(url));

/**
 * Configura sombras e materiais respeitando o perfil grafico ativo (NC-006).
 * Nos perfis Equilibrado e Cinematografico, preserva integralmente os materiais PBR
 * (`MeshStandardMaterial` com NormalMap e RoughnessMap) e ativa sombras reais.
 */
function configureSceneForProfile(
  root: THREE.Object3D,
  profile: GraphicsProfileConfig,
  castShadow: boolean,
  receiveShadow: boolean
): void {
  root.traverse((node) => {
    if (!(node as THREE.Mesh).isMesh) return;
    const mesh = node as THREE.Mesh;
    mesh.castShadow = profile.shadows && castShadow;
    mesh.receiveShadow = profile.shadows && receiveShadow;
    mesh.frustumCulled = true;

    const mats = Array.isArray(mesh.material) ? mesh.material : [mesh.material];
    const processed = mats.map((m) => {
      if (!m) return m;
      if (!profile.preservePbrMaterials && (m as THREE.MeshStandardMaterial).isMeshStandardMaterial) {
        const std = m as THREE.MeshStandardMaterial;
        const lam = new THREE.MeshLambertMaterial({
          color: std.color.clone(),
          map: std.map,
          emissive: std.emissive.clone(),
          emissiveMap: std.emissiveMap,
          emissiveIntensity: std.emissiveIntensity,
          side: std.side,
          transparent: std.transparent,
          opacity: std.opacity,
          alphaTest: std.alphaTest,
        });
        return lam;
      }
      if ((m as THREE.MeshStandardMaterial).isMeshStandardMaterial) {
        const std = m as THREE.MeshStandardMaterial;
        std.envMapIntensity = profile.id === 'cinematic' ? 1.15 : 0.95;
        std.needsUpdate = true;
      }
      return m;
    });
    mesh.material = Array.isArray(mesh.material) ? processed : processed[0];
  });
}

export function IaraCharacterV2({
  playerRef,
  profile,
}: {
  playerRef: MutableRefObject<CharacterControllerState>;
  profile: GraphicsProfileConfig;
}) {
  const gltf = useGLTF(ASSETS.explorer);
  const groupRef = useRef<THREE.Group>(null);
  const model = useMemo(() => {
    const cloned = cloneSkinned(gltf.scene);
    configureSceneForProfile(cloned, profile, true, true);
    return cloned;
  }, [gltf.scene, profile]);

  const { actions } = useAnimations(gltf.animations, model);
  const animState = useRef<CrossFadeState>({ currentName: '', currentAction: null });

  useEffect(() => {
    playSmoothClip(actions, animState.current, 'Idle', 0.1, 1.0);
  }, [actions]);

  useFrame(() => {
    const p = playerRef.current;
    if (groupRef.current) {
      groupRef.current.position.set(p.position.x, p.position.y, p.position.z);
      // Modelo de Iara em Blender enfrenta -Y -> em glTF Y-up enfrenta +Z; facingYaw=atan2(vx,vz) alinha diretamente!
      groupRef.current.rotation.y = p.facingYaw;
    }
    const desired = p.actionState;
    const speedScale =
      desired === 'Run'
        ? Math.max(0.85, Math.min(1.45, p.horizontalSpeed / 6.8))
        : desired === 'Walk'
          ? Math.max(0.65, Math.min(1.3, p.horizontalSpeed / 4.0))
          : 1.0;
    playSmoothClip(actions, animState.current, desired, 0.14, speedScale);
  });

  return (
    <group ref={groupRef} name="Iara_V2">
      <primitive object={model} />
    </group>
  );
}

export function GuardianBossV2({
  guardianRef,
  profile,
}: {
  guardianRef: MutableRefObject<GuardianState>;
  profile: GraphicsProfileConfig;
}) {
  const gltf = useGLTF(ASSETS.guardian);
  const groupRef = useRef<THREE.Group>(null);
  const shieldRef = useRef<THREE.Mesh>(null);
  const heartMatRef = useRef<THREE.MeshStandardMaterial | THREE.MeshLambertMaterial | null>(null);
  const maskMatRef = useRef<THREE.MeshStandardMaterial | THREE.MeshLambertMaterial | null>(null);

  const model = useMemo(() => {
    const cloned = cloneSkinned(gltf.scene);
    configureSceneForProfile(cloned, profile, true, true);
    cloned.traverse((n) => {
      if (!(n as THREE.Mesh).isMesh) return;
      const mesh = n as THREE.Mesh;
      const mat = Array.isArray(mesh.material) ? mesh.material[0] : mesh.material;
      if (mat && mat.name.includes('Heart')) {
        const clonedMat = mat.clone();
        mesh.material = clonedMat;
        heartMatRef.current = clonedMat as THREE.MeshStandardMaterial;
      } else if (mat && mat.name.includes('Mask')) {
        const clonedMat = mat.clone();
        mesh.material = clonedMat;
        maskMatRef.current = clonedMat as THREE.MeshStandardMaterial;
      }
    });
    return cloned;
  }, [gltf.scene, profile]);

  const { actions } = useAnimations(gltf.animations, model);
  const animState = useRef<CrossFadeState>({ currentName: '', currentAction: null });

  useEffect(() => {
    playSmoothClip(actions, animState.current, 'Rest', 0.1, 1.0);
  }, [actions]);

  useFrame((clockState) => {
    const g = guardianRef.current;
    const t = clockState.clock.elapsedTime;
    if (groupRef.current) {
      groupRef.current.position.set(g.position.x, g.position.y, g.position.z);
      groupRef.current.rotation.y = g.facingYaw;
    }

    playSmoothClip(actions, animState.current, g.state, 0.16, g.phase === 2 && g.state === 'Move' ? 1.32 : 1.0);

    // Feedback visual de Fase 1 (Turquesa) / Fase 2 (Ambar-Brasa) / Vulneravel / Hit / Purificado (Esmeralda)
    const targetEmissive = g.purified
      ? new THREE.Color('#34d399')
      : g.hitFlashTimer > 0
        ? new THREE.Color('#ffffff')
        : g.vulnerableTimer > 0
          ? new THREE.Color('#38f6e8')
          : g.phase === 2 || g.state === 'Windup'
            ? new THREE.Color('#f97316')
            : new THREE.Color('#2dd4bf');

    const pulse = g.state === 'Windup' ? 2.4 + Math.sin(t * 18) * 0.9 : 1.35 + Math.sin(t * 3.2) * 0.28;
    if (heartMatRef.current) {
      heartMatRef.current.emissive.lerp(targetEmissive, 0.18);
      heartMatRef.current.emissiveIntensity = pulse;
    }
    if (maskMatRef.current) {
      maskMatRef.current.emissive.lerp(targetEmissive, 0.16);
      maskMatRef.current.emissiveIntensity = g.purified ? 0.9 : pulse * 0.85;
    }

    if (shieldRef.current) {
      shieldRef.current.visible = g.shieldActive && !g.purified;
      if (shieldRef.current.visible) {
        shieldRef.current.rotation.y = t * 1.1;
        shieldRef.current.rotation.z = Math.sin(t * 1.7) * 0.12;
        const sc = 1.0 + Math.sin(t * 6) * 0.04;
        shieldRef.current.scale.setScalar(sc);
      }
    }
  });

  return (
    <group ref={groupRef} name="Guardian_V2">
      <primitive object={model} />
      {/* Escudo de Corrupcao da Fase 2 (estilhacado pelo Pulso das Aguas!) */}
      <mesh ref={shieldRef} position={[0, 2.2, 0]} visible={false}>
        <icosahedronGeometry args={[2.15, 2]} />
        <meshStandardMaterial
          color="#f97316"
          emissive="#ea580c"
          emissiveIntensity={1.1}
          transparent
          opacity={0.28}
          wireframe
          depthWrite={false}
        />
      </mesh>
    </group>
  );
}

export function BeijaLuzCompanionV2({
  companionRef,
  profile,
}: {
  companionRef: MutableRefObject<CompanionState>;
  profile: GraphicsProfileConfig;
}) {
  const gltf = useGLTF(ASSETS.spirit);
  const groupRef = useRef<THREE.Group>(null);
  const model = useMemo(() => {
    const cloned = cloneSkinned(gltf.scene);
    configureSceneForProfile(cloned, profile, false, false);
    return cloned;
  }, [gltf.scene, profile]);

  const { actions } = useAnimations(gltf.animations, model);
  const animState = useRef<CrossFadeState>({ currentName: '', currentAction: null });

  useEffect(() => {
    playSmoothClip(actions, animState.current, 'Hover', 0.1, 1.0);
  }, [actions]);

  useFrame(() => {
    const c = companionRef.current;
    if (groupRef.current) {
      groupRef.current.position.set(c.position.x, c.position.y, c.position.z);
      groupRef.current.rotation.y = c.facingYaw;
    }
    playSmoothClip(actions, animState.current, c.mood, 0.14, c.mood === 'MagicAssist' ? 1.4 : 1.0);
  });

  return (
    <group ref={groupRef} name="BeijaLuz_V2" scale={0.72}>
      <primitive object={model} />
    </group>
  );
}

export function PortalOfWatersV2({
  awakened,
  profile,
}: {
  awakened: boolean;
  profile: GraphicsProfileConfig;
}) {
  const gltf = useGLTF(ASSETS.portal);
  const vortexRef = useRef<THREE.Mesh>(null);
  const waterfallRef = useRef<THREE.Mesh>(null);

  const model = useMemo(() => {
    const cloned = gltf.scene.clone(true);
    configureSceneForProfile(cloned, profile, true, true);
    return cloned;
  }, [gltf.scene, profile]);

  useFrame(({ clock }) => {
    const t = clock.elapsedTime;
    if (vortexRef.current) {
      vortexRef.current.rotation.z = t * (awakened ? 0.95 : 0.25);
      const mat = vortexRef.current.material as THREE.MeshStandardMaterial;
      mat.opacity = awakened ? 0.68 + Math.sin(t * 3.5) * 0.12 : 0.22 + Math.sin(t * 1.5) * 0.05;
      mat.emissiveIntensity = awakened ? 1.85 + Math.sin(t * 4) * 0.35 : 0.45;
    }
    if (waterfallRef.current) {
      const mat = waterfallRef.current.material as THREE.MeshStandardMaterial;
      mat.opacity = awakened ? 0.56 : 0.32;
    }
  });

  return (
    <group position={[PORTAL_POSITION.x, PORTAL_POSITION.y, PORTAL_POSITION.z]} name="PortalOfWaters_V2">
      <primitive object={model} />
      {/* Cortina d'agua integrada sob o arco */}
      <mesh ref={waterfallRef} position={[0, 2.55, -0.35]}>
        <planeGeometry args={[3.2, 4.7]} />
        <meshStandardMaterial
          color={awakened ? '#5ef6ea' : '#58a8a8'}
          emissive={awakened ? '#2dd4bf' : '#164e63'}
          emissiveIntensity={awakened ? 0.8 : 0.2}
          roughness={0.12}
          transparent
          opacity={0.35}
          side={THREE.DoubleSide}
          depthWrite={false}
        />
      </mesh>
      {/* Vortice de energia do portal */}
      <mesh ref={vortexRef} position={[0, 2.55, 0.08]}>
        <ringGeometry args={[0.35, 1.65, 32]} />
        <meshStandardMaterial
          color={awakened ? '#a7fff6' : '#38bdf8'}
          emissive={awakened ? '#2dd4bf' : '#0ea5e9'}
          emissiveIntensity={0.6}
          transparent
          opacity={0.25}
          side={THREE.DoubleSide}
          depthWrite={false}
        />
      </mesh>
      {awakened && <pointLight position={[0, 2.8, 1.4]} color="#5eead4" intensity={6} distance={16} />}
    </group>
  );
}

export function CompromisedSpringV2({
  restored,
  profile,
}: {
  restored: boolean;
  profile: GraphicsProfileConfig;
}) {
  const gltf = useGLTF(ASSETS.spring);
  const waterRef = useRef<THREE.Mesh>(null);
  const model = useMemo(() => {
    const cloned = gltf.scene.clone(true);
    configureSceneForProfile(cloned, profile, true, true);
    return cloned;
  }, [gltf.scene, profile]);

  useFrame(({ clock }) => {
    if (!waterRef.current) return;
    const t = clock.elapsedTime;
    waterRef.current.position.y = 0.24 + Math.sin(t * 2.2) * 0.025;
  });

  return (
    <group
      position={[SPRING_BASIN_POSITION.x, SPRING_BASIN_POSITION.y, SPRING_BASIN_POSITION.z]}
      name="SpringBasin_V2"
    >
      <primitive object={model} />
      {/* Espelho d'agua reativo: turvo/marrom antes -> cristalino turquesa apos restauracao! */}
      <mesh ref={waterRef} position={[0, 0.24, 0]} rotation={[-Math.PI / 2, 0, 0]}>
        <circleGeometry args={[1.62, 28]} />
        <meshStandardMaterial
          color={restored ? '#2dd4bf' : '#6b5b3e'}
          emissive={restored ? '#14b8a6' : '#1c1917'}
          emissiveIntensity={restored ? 0.65 : 0.05}
          roughness={restored ? 0.08 : 0.72}
          metalness={restored ? 0.15 : 0.0}
          transparent
          opacity={restored ? 0.86 : 0.92}
        />
      </mesh>
      {restored && <pointLight position={[0, 1.1, 0]} color="#5eead4" intensity={3.5} distance={9} />}
    </group>
  );
}

export function ForestEnvironmentV2({
  springRestored,
  profile,
}: {
  springRestored: boolean;
  profile: GraphicsProfileConfig;
}) {
  const env = useGLTF(ASSETS.environment);
  const fern = useGLTF(ASSETS.fern);
  const anthurium = useGLTF(ASSETS.anthurium);
  const calathea = useGLTF(ASSETS.calathea);
  const deadTrunk = useGLTF(ASSETS.deadTrunk);
  const roots = useGLTF(ASSETS.roots);
  const streamRef = useRef<THREE.Mesh>(null);

  const envScene = useMemo(() => {
    const cloned = env.scene.clone(true);
    configureSceneForProfile(cloned, profile, true, true);
    return cloned;
  }, [env.scene, profile]);

  // Distribui flora fotogrametrica CC0 (samambaias, anturios, calateias, tronco caido, raizes)
  const botanicalPlacements = useMemo(() => {
    const ferns: Array<{ pos: [number, number, number]; rot: number; scale: number }> = [
      { pos: [-3.4, sampleTerrainHeight(-3.4, 12.2), 12.2], rot: 0.4, scale: 1.65 },
      { pos: [3.6, sampleTerrainHeight(3.6, 11.4), 11.4], rot: 1.9, scale: 1.8 },
      { pos: [-5.8, sampleTerrainHeight(-5.8, 7.6), 7.6], rot: 2.5, scale: 1.95 },
      { pos: [6.4, sampleTerrainHeight(6.4, 7.2), 7.2], rot: 0.8, scale: 1.7 },
      { pos: [13.2, sampleTerrainHeight(13.2, -3.5), -3.5], rot: 1.2, scale: 2.1 },
      { pos: [15.8, sampleTerrainHeight(15.8, -6.2), -6.2], rot: 2.8, scale: 2.2 },
      { pos: [-10.5, sampleTerrainHeight(-10.5, -1.8), -1.8], rot: 0.9, scale: 1.85 },
      { pos: [-8.4, sampleTerrainHeight(-8.4, -14.2), -14.2], rot: 2.1, scale: 1.9 },
      { pos: [8.8, sampleTerrainHeight(8.8, -13.5), -13.5], rot: 0.2, scale: 1.95 },
      { pos: [-4.6, sampleTerrainHeight(-4.6, -25.4), -25.4], rot: 1.4, scale: 2.0 },
      { pos: [4.8, sampleTerrainHeight(4.8, -25.2), -25.2], rot: 2.7, scale: 2.0 },
      { pos: [12.4, sampleTerrainHeight(12.4, 1.5), 1.5], rot: 0.5, scale: 1.75 },
    ];
    const anthuriums: Array<{ pos: [number, number, number]; rot: number; scale: number }> = [
      { pos: [7.8, sampleTerrainHeight(7.8, 5.2), 5.2], rot: 0.6, scale: 2.2 },
      { pos: [12.1, sampleTerrainHeight(12.1, 3.8), 3.8], rot: 2.1, scale: 2.0 },
      { pos: [-4.2, sampleTerrainHeight(-4.2, 8.8), 8.8], rot: 1.3, scale: 2.1 },
      { pos: [14.2, sampleTerrainHeight(14.2, -5.0), -5.0], rot: 2.6, scale: 2.3 },
      { pos: [-11.6, sampleTerrainHeight(-11.6, -4.6), -4.6], rot: 0.3, scale: 2.0 },
      { pos: [4.0, sampleTerrainHeight(4.0, -26.5), -26.5], rot: 1.8, scale: 2.2 },
    ];
    const calatheas: Array<{ pos: [number, number, number]; rot: number; scale: number }> = [
      { pos: [-2.8, sampleTerrainHeight(-2.8, 15.2), 15.2], rot: 1.1, scale: 1.8 },
      { pos: [4.4, sampleTerrainHeight(4.4, 13.8), 13.8], rot: 2.4, scale: 1.9 },
      { pos: [8.6, sampleTerrainHeight(8.6, 2.2), 2.2], rot: 0.2, scale: 1.8 },
      { pos: [-13.2, sampleTerrainHeight(-13.2, 4.6), 4.6], rot: 1.7, scale: 2.0 },
      { pos: [10.4, sampleTerrainHeight(10.4, -17.2), -17.2], rot: 2.9, scale: 2.1 },
    ];
    const keepRatio = profile.vegetationDensity;
    return {
      ferns: ferns.slice(0, Math.max(4, Math.round(ferns.length * keepRatio))),
      anthuriums: anthuriums.slice(0, Math.max(2, Math.round(anthuriums.length * keepRatio))),
      calatheas: calatheas.slice(0, Math.max(2, Math.round(calatheas.length * keepRatio))),
    };
  }, [profile.vegetationDensity]);

  const fernModels = useMemo(
    () =>
      botanicalPlacements.ferns.map(() => {
        const c = fern.scene.clone(true);
        configureSceneForProfile(c, profile, false, true);
        return c;
      }),
    [fern.scene, botanicalPlacements.ferns, profile]
  );

  const anthuriumModels = useMemo(
    () =>
      botanicalPlacements.anthuriums.map(() => {
        const c = anthurium.scene.clone(true);
        configureSceneForProfile(c, profile, false, true);
        return c;
      }),
    [anthurium.scene, botanicalPlacements.anthuriums, profile]
  );

  const calatheaModels = useMemo(
    () =>
      botanicalPlacements.calatheas.map(() => {
        const c = calathea.scene.clone(true);
        configureSceneForProfile(c, profile, false, true);
        return c;
      }),
    [calathea.scene, botanicalPlacements.calatheas, profile]
  );

  const trunkModel = useMemo(() => {
    const c = deadTrunk.scene.clone(true);
    configureSceneForProfile(c, profile, true, true);
    return c;
  }, [deadTrunk.scene, profile]);

  const rootsModel = useMemo(() => {
    const c = roots.scene.clone(true);
    configureSceneForProfile(c, profile, false, true);
    return c;
  }, [roots.scene, profile]);

  useFrame(({ clock }) => {
    if (streamRef.current && profile.waterShimmer) {
      const mat = streamRef.current.material as THREE.MeshStandardMaterial;
      mat.emissiveIntensity = (springRestored ? 0.38 : 0.08) + Math.sin(clock.elapsedTime * 2.4) * 0.06;
    }
  });

  return (
    <group name="ForestEnvironment_V2">
      <primitive object={envScene} />

      {/* Riacho vivo da Mata Atlantica atravessando a Nascente */}
      <mesh
        ref={streamRef}
        position={[11.2, -0.34, 2.0]}
        rotation={[-Math.PI / 2, 0, -0.08]}
        receiveShadow={profile.shadows}
      >
        <planeGeometry args={[4.4, 24.0]} />
        <meshStandardMaterial
          color={springRestored ? '#25b8ae' : '#5f5542'}
          emissive={springRestored ? '#0d9488' : '#1f1d18'}
          emissiveIntensity={springRestored ? 0.35 : 0.06}
          roughness={springRestored ? 0.10 : 0.65}
          metalness={springRestored ? 0.14 : 0.0}
          transparent
          opacity={0.82}
        />
      </mesh>

      {/* Cachoeira na encosta nordeste alimentando o riacho */}
      <mesh position={[11.4, 1.9, -10.2]} rotation={[0.14, -0.18, 0]}>
        <planeGeometry args={[3.4, 5.2]} />
        <meshStandardMaterial
          color={springRestored ? '#7cf7ec' : '#9aa8a4'}
          emissive={springRestored ? '#2dd4bf' : '#334155'}
          emissiveIntensity={springRestored ? 0.45 : 0.12}
          roughness={0.14}
          transparent
          opacity={0.62}
          side={THREE.DoubleSide}
          depthWrite={false}
        />
      </mesh>

      {/* Flora CC0 fotogrametrica de primeiro e medio plano */}
      {botanicalPlacements.ferns.map((f, i) => (
        <primitive key={`fern-${i}`} object={fernModels[i]} position={f.pos} rotation={[0, f.rot, 0]} scale={f.scale} />
      ))}
      {botanicalPlacements.anthuriums.map((a, i) => (
        <primitive key={`anth-${i}`} object={anthuriumModels[i]} position={a.pos} rotation={[0, a.rot, 0]} scale={a.scale} />
      ))}
      {botanicalPlacements.calatheas.map((c, i) => (
        <primitive key={`cala-${i}`} object={calatheaModels[i]} position={c.pos} rotation={[0, c.rot, 0]} scale={c.scale} />
      ))}

      {/* Tronco antigo CC0 no Bosque dos Jacarandas + Raizes expostas na Nascente */}
      <primitive
        object={trunkModel}
        position={[-10.4, sampleTerrainHeight(-10.4, 7.6), 7.6]}
        rotation={[0, 0.85, 0]}
        scale={1.35}
      />
      <primitive
        object={rootsModel}
        position={[7.4, sampleTerrainHeight(7.4, 6.4) + 0.05, 6.4]}
        rotation={[0, -0.6, 0]}
        scale={0.85}
      />
    </group>
  );
}

export function EcologyCluesLayerV2({ discoveredClues }: { discoveredClues: string[] }) {
  const refs = useRef<Array<THREE.Group | null>>([]);
  useFrame(({ clock }) => {
    const t = clock.elapsedTime;
    refs.current.forEach((g, idx) => {
      if (!g) return;
      g.rotation.y = t * 1.1 + idx;
      g.position.y = ECOLOGY_CLUES[idx].position.y + 0.72 + Math.sin(t * 2.4 + idx) * 0.12;
    });
  });

  return (
    <group name="EcologyClues_V2">
      {ECOLOGY_CLUES.map((clue, idx) => {
        const done = discoveredClues.includes(clue.id);
        return (
          <group
            key={clue.id}
            ref={(el) => {
              refs.current[idx] = el;
            }}
            position={[clue.position.x, clue.position.y + 0.72, clue.position.z]}
            visible={!done}
          >
            <mesh>
              <octahedronGeometry args={[0.18, 0]} />
              <meshStandardMaterial
                color="#7efcf0"
                emissive="#2dd4bf"
                emissiveIntensity={1.6}
                roughness={0.2}
                transparent
                opacity={0.9}
              />
            </mesh>
            <mesh rotation={[Math.PI / 2, 0, 0]}>
              <ringGeometry args={[0.28, 0.36, 24]} />
              <meshBasicMaterial color="#5eead4" transparent opacity={0.55} side={THREE.DoubleSide} />
            </mesh>
          </group>
        );
      })}
    </group>
  );
}

export function KnowledgeShrinesLayerV2({
  completedShrines,
  profile,
}: {
  completedShrines: string[];
  profile: GraphicsProfileConfig;
}) {
  const gltf = useGLTF(ASSETS.shrine);
  const instances = useMemo(
    () =>
      KNOWLEDGE_SHRINES.map(() => {
        const c = gltf.scene.clone(true);
        configureSceneForProfile(c, profile, true, true);
        return c;
      }),
    [gltf.scene, profile]
  );

  return (
    <group name="KnowledgeShrines_V2">
      {KNOWLEDGE_SHRINES.map((shrine, idx) => {
        const completed = completedShrines.includes(shrine.id);
        return (
          <group
            key={shrine.id}
            position={[shrine.position.x, shrine.position.y, shrine.position.z]}
            rotation={[0, idx * 0.7 + 0.5, 0]}
          >
            <primitive object={instances[idx]} />
            <mesh position={[0, 0.08, 0]} rotation={[-Math.PI / 2, 0, 0]}>
              <ringGeometry args={[1.05, 1.32, 28]} />
              <meshBasicMaterial
                color={completed ? '#34d399' : '#fbbf24'}
                transparent
                opacity={completed ? 0.55 : 0.45}
                side={THREE.DoubleSide}
              />
            </mesh>
          </group>
        );
      })}
    </group>
  );
}

export function WorldRelicsLayerV2({
  discoveredRelics,
  profile,
}: {
  discoveredRelics: string[];
  profile: GraphicsProfileConfig;
}) {
  const gltf = useGLTF(ASSETS.relic);
  const groupRefs = useRef<Array<THREE.Group | null>>([]);
  const instances = useMemo(
    () =>
      WORLD_RELICS.map(() => {
        const c = gltf.scene.clone(true);
        configureSceneForProfile(c, profile, false, false);
        return c;
      }),
    [gltf.scene, profile]
  );

  useFrame(({ clock }) => {
    const t = clock.elapsedTime;
    groupRefs.current.forEach((g, i) => {
      if (!g) return;
      g.rotation.y = t * 1.15 + i * 1.2;
      g.position.y = WORLD_RELICS[i].position.y + 0.32 + Math.sin(t * 2.2 + i) * 0.14;
    });
  });

  return (
    <group name="WorldRelics_V2">
      {WORLD_RELICS.map((r, i) => (
        <group
          key={r.id}
          ref={(el) => {
            groupRefs.current[i] = el;
          }}
          position={[r.position.x, r.position.y + 0.32, r.position.z]}
          visible={!discoveredRelics.includes(r.id)}
        >
          <primitive object={instances[i]} scale={1.15} />
        </group>
      ))}
    </group>
  );
}
