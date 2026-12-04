import { MutableRefObject, useEffect, useMemo, useRef } from 'react';
import { useFrame } from '@react-three/fiber';
import { useAnimations, useGLTF } from '@react-three/drei';
import * as THREE from 'three';
import { clone as cloneSkinned } from 'three/examples/jsm/utils/SkeletonUtils.js';
import type { GraphicsProfileConfig } from '../game/graphicsProfiles';
import type { CharacterControllerState } from '../game/characterController';
import type { GuardianState } from '../game/guardianAI';
import type { CompanionState } from '../game/companionAI';
import type { TerritoryManifest, GuardianArchetype, BiomeKitId } from '../game/territories/types';
import { CrossFadeState, playSmoothClip } from '../game/animationController';
import {
  getActiveEcologyClues,
  getActiveFocusSitePosition,
  getActiveKnowledgeShrines,
  getActivePortalPosition,
  getActiveTerritory,
  getActiveWorldRelics,
  sampleTerrainHeight,
} from '../game/worldData';
import { PHASE2_RECIPES } from '../game/territories/phase2Recipes';
import { EgyptNileEnvironment, JapanMomijiEnvironment, MexicoValleyEnvironment } from './Phase2Environments';
import { Phase2WorldEnvironment } from './Phase2WorldEnvironment';

export const CORE_ASSETS = {
  explorer: '/assets/forest-v2/explorer.glb',
  spirit: '/assets/forest-v2/spirit.glb',
  portal: '/assets/forest-v2/portal.glb',
  shrine: '/assets/forest-v2/shrine.glb',
  spring: '/assets/forest-v2/spring.glb',
  relic: '/assets/forest-v2/relic.glb',
  environment: '/assets/forest-v2/environment.glb',
  fern: '/assets/forest-v2/nature/fern_02.glb',
  roots: '/assets/forest-v2/nature/pine_roots.glb',
  boulder: '/assets/forest-v2/nature/boulder_01.glb',
  canopyTree: '/assets/forest-v2/nature/brazil_canopy_tree.glb',
  palm: '/assets/forest-v2/nature/brazil_palm.glb',
  cc0IslandTree: '/assets/forest-v2/nature/cc0_island_tree.glb',
  cc0Jacaranda: '/assets/forest-v2/nature/cc0_jacaranda_tree.glb',
  cc0Cliff1: '/assets/forest-v2/nature/cc0_cliff_01.glb',
  cc0Cliff2: '/assets/forest-v2/nature/cc0_cliff_02.glb',
  cc0MossRock: '/assets/forest-v2/nature/cc0_moss_rock.glb',
  cc0Shrub: '/assets/forest-v2/nature/cc0_shrub.glb',
  cc0GrassTuft: '/assets/forest-v2/nature/cc0_grass_tuft.glb',
  cc0Pachira: '/assets/forest-v2/nature/cc0_pachira.glb',
  mexicoTerrain: '/assets/v3/biomes/mexico_terrain.glb',
  mexicoPyramid: '/assets/v3/biomes/mexico_pyramid.glb',
  mexicoAgave: '/assets/v3/biomes/mexico_agave.glb',
  egyptTerrain: '/assets/v3/biomes/egypt_terrain.glb',
  egyptTemple: '/assets/v3/biomes/egypt_temple.glb',
  egyptPalm: '/assets/v3/biomes/egypt_palm.glb',
  cc0DesertRock: '/assets/v3/biomes/cc0_desert_rock.glb',
  japanTerrain: '/assets/v3/biomes/japan_terrain.glb',
  japanPagoda: '/assets/v3/biomes/japan_pagoda.glb',
  japanMapleCrimson: '/assets/v3/biomes/japan_maple_crimson.glb',
  japanMapleGold: '/assets/v3/biomes/japan_maple_gold.glb',
  japanCedar: '/assets/v3/biomes/japan_cedar.glb',
  waterfallTex: '/assets/forest-v2/brazil_waterfall_rgba.png',
  anthurium: '/assets/forest-v2/cc0/anthurium_botany_01.glb',
  calathea: '/assets/forest-v2/cc0/calathea_orbifolia_01.glb',
  deadTrunk: '/assets/forest-v2/cc0/dead_tree_trunk.glb',
} as const;

const GUARDIAN_URLS: Record<GuardianArchetype, string> = {
  roots: '/assets/forest-v2/guardian.glb',
  sunstone: '/assets/v3/guardians/guardian-sunstone.glb',
  wind: '/assets/v3/guardians/guardian-wind.glb',
  coral: '/assets/v3/guardians/guardian-coral.glb',
  frost: '/assets/v3/guardians/guardian-frost.glb',
  astral: '/assets/v3/guardians/guardian-astral.glb',
};

const BIOME_KIT_URLS: Record<Exclude<BiomeKitId, 'forest_brazil'>, string> = {
  mexico_pyramid: '/assets/v3/biomes/mexico_pyramid.glb',
  egypt_temple: '/assets/v3/biomes/egypt_temple.glb',
  japan_pagoda: '/assets/v3/biomes/japan_pagoda.glb',
  ocean_ruins: '/assets/v3/biomes/ocean_ruins.glb',
  lunar_outpost: '/assets/v3/biomes/lunar_outpost.glb',
  classical_monument: '/assets/v3/biomes/classical_monument.glb',
  alpine_peak: '/assets/v3/biomes/alpine_peak.glb',
};

// Preload somente assets permanentes compartilhados (Iara, Beija-luz, Portal, Shrine, Spring, Relic)
// Kits de bioma e Guardioes especificos sao carregados SOB DEMANDA por territorio (Secao 20)!
useGLTF.preload(CORE_ASSETS.explorer);
useGLTF.preload(CORE_ASSETS.spirit);
useGLTF.preload(CORE_ASSETS.portal);
useGLTF.preload(CORE_ASSETS.shrine);
useGLTF.preload(CORE_ASSETS.spring);
useGLTF.preload(CORE_ASSETS.relic);

export function configureSceneForProfile(
  root: THREE.Object3D,
  profile: GraphicsProfileConfig,
  castShadow: boolean,
  receiveShadow: boolean,
  tintHex?: string
): void {
  const tint = tintHex ? new THREE.Color(tintHex) : null;
  root.traverse((node) => {
    if (!(node as THREE.Mesh).isMesh) return;
    const mesh = node as THREE.Mesh;
    mesh.castShadow = profile.shadows && castShadow;
    mesh.receiveShadow = profile.shadows && receiveShadow;
    mesh.frustumCulled = true;

    const mats = Array.isArray(mesh.material) ? mesh.material : [mesh.material];
    const processed = mats.map((m) => {
      if (!m) return m;
      const clonedMat = m.clone();
      if (!profile.preservePbrMaterials && (clonedMat as THREE.MeshStandardMaterial).isMeshStandardMaterial) {
        const std = clonedMat as THREE.MeshStandardMaterial;
        const col = std.color.clone();
        if (tint && !std.name.includes('Heart') && !std.name.includes('Mask') && !std.name.includes('Gold')) {
          col.lerp(tint, 0.28);
        }
        return new THREE.MeshLambertMaterial({
          name: std.name,
          color: col,
          map: std.map,
          emissive: std.emissive.clone(),
          emissiveMap: std.emissiveMap,
          emissiveIntensity: std.emissiveIntensity,
          side: std.side,
          transparent: std.transparent,
          opacity: std.opacity,
          alphaTest: std.alphaTest,
        });
      }
      if ((clonedMat as THREE.MeshStandardMaterial).isMeshStandardMaterial) {
        const std = clonedMat as THREE.MeshStandardMaterial;
        std.envMapIntensity = profile.id === 'cinematic' ? 1.18 : 0.98;
        if (tint && !std.name.includes('Heart') && !std.name.includes('Mask') && !std.name.includes('Gold')) {
          std.color.lerp(tint, 0.28);
        }
        std.needsUpdate = true;
      }
      return clonedMat;
    });
    mesh.material = Array.isArray(mesh.material) ? processed : processed[0];
  });
}

/**
 * Renderiza multiplas instancias de um GLB de 1 mesh usando THREE.InstancedMesh
 * (1 draw call para todas as instancias da especie — reducao drastica de draw calls!).
 */
export function InstancedBotanicalSpecies({
  url,
  placements,
  profile,
}: {
  url: string;
  placements: Array<{ pos: [number, number, number]; rot: number; scale: number }>;
  profile: GraphicsProfileConfig;
}) {
  const gltf = useGLTF(url);
  const instRef = useRef<THREE.InstancedMesh>(null);

  const extracted = useMemo(() => {
    let geom: THREE.BufferGeometry | null = null;
    let mat: THREE.Material | null = null;
    gltf.scene.updateMatrixWorld(true);
    gltf.scene.traverse((n) => {
      if (geom) return;
      if ((n as THREE.Mesh).isMesh) {
        const m = n as THREE.Mesh;
        geom = m.geometry;
        const rawMat = Array.isArray(m.material) ? m.material[0] : m.material;
        if (rawMat) {
          if (!profile.preservePbrMaterials && (rawMat as THREE.MeshStandardMaterial).isMeshStandardMaterial) {
            const std = rawMat as THREE.MeshStandardMaterial;
            mat = new THREE.MeshLambertMaterial({
              color: std.color.clone(),
              map: std.map,
              side: std.side,
              transparent: std.transparent,
              opacity: std.opacity,
              alphaTest: std.alphaTest || 0.3,
            });
          } else {
            mat = rawMat.clone();
          }
        }
      }
    });
    return { geom, mat };
  }, [gltf.scene, profile.preservePbrMaterials]);

  useEffect(() => {
    const mesh = instRef.current;
    if (!mesh || !extracted.geom) return;
    const dummy = new THREE.Object3D();
    placements.forEach((p, idx) => {
      dummy.position.set(p.pos[0], p.pos[1], p.pos[2]);
      dummy.rotation.set(0, p.rot, 0);
      dummy.scale.setScalar(p.scale);
      dummy.updateMatrix();
      mesh.setMatrixAt(idx, dummy.matrix);
    });
    mesh.instanceMatrix.needsUpdate = true;
    mesh.computeBoundingSphere();
  }, [placements, extracted.geom]);

  useEffect(() => {
    return () => {
      if (extracted.mat) extracted.mat.dispose();
    };
  }, [extracted.mat]);

  if (!extracted.geom || !extracted.mat || placements.length === 0) return null;
  return (
    <instancedMesh
      ref={instRef}
      args={[extracted.geom, extracted.mat, placements.length]}
      castShadow={false}
      receiveShadow={profile.shadows}
      frustumCulled={false}
    />
  );
}

/**
 * Renderiza multiplas instancias de um GLB multi-mesh/multi-material (ex.: tronco + copa + cipos)
 * via THREE.InstancedMesh (1 draw call por sub-malha, dezenas de arvores e palmeiras com custo minimo!).
 */
export type MultiMeshPlacement = {
  pos: [number, number, number];
  rot: number;
  scale: number | [number, number, number];
  tilt?: [number, number];
};

export function InstancedMultiMeshSpecies({
  url,
  placements,
  profile,
  castShadow = true,
  doubleSideFoliage = false,
}: {
  url: string;
  placements: MultiMeshPlacement[];
  profile: GraphicsProfileConfig;
  castShadow?: boolean;
  doubleSideFoliage?: boolean;
}) {
  const gltf = useGLTF(url);
  const meshRefs = useRef<Array<THREE.InstancedMesh | null>>([]);

  const parts = useMemo(() => {
    const out: Array<{ geom: THREE.BufferGeometry; mat: THREE.Material }> = [];
    gltf.scene.updateMatrixWorld(true);
    gltf.scene.traverse((n) => {
      if (!(n as THREE.Mesh).isMesh) return;
      const m = n as THREE.Mesh;
      const rawMat = Array.isArray(m.material) ? m.material[0] : m.material;
      if (!rawMat) return;
      let mat: THREE.Material;
      if (!profile.preservePbrMaterials && (rawMat as THREE.MeshStandardMaterial).isMeshStandardMaterial) {
        const std = rawMat as THREE.MeshStandardMaterial;
        mat = new THREE.MeshLambertMaterial({
          color: std.color.clone(),
          map: std.map,
          side: doubleSideFoliage ? THREE.DoubleSide : std.side,
          transparent: std.transparent,
          opacity: std.opacity,
          alphaTest: std.alphaTest || (std.transparent ? 0.35 : 0),
        });
      } else {
        const cloned = rawMat.clone();
        if ((cloned as THREE.MeshStandardMaterial).isMeshStandardMaterial) {
          const std = cloned as THREE.MeshStandardMaterial;
          std.envMapIntensity = profile.id === 'cinematic' ? 1.15 : 0.96;
          if (doubleSideFoliage) {
            std.side = THREE.DoubleSide;
          }
        }
        mat = cloned;
      }
      out.push({ geom: m.geometry, mat });
    });
    return out;
  }, [gltf.scene, profile.preservePbrMaterials, profile.id, doubleSideFoliage]);

  useEffect(() => {
    const dummy = new THREE.Object3D();
    parts.forEach((_, pIdx) => {
      const inst = meshRefs.current[pIdx];
      if (!inst) return;
      placements.forEach((p, idx) => {
        dummy.position.set(p.pos[0], p.pos[1], p.pos[2]);
        dummy.rotation.set(p.tilt ? p.tilt[0] : 0, p.rot, p.tilt ? p.tilt[1] : 0);
        if (Array.isArray(p.scale)) {
          dummy.scale.set(p.scale[0], p.scale[1], p.scale[2]);
        } else {
          dummy.scale.setScalar(p.scale);
        }
        dummy.updateMatrix();
        inst.setMatrixAt(idx, dummy.matrix);
      });
      inst.instanceMatrix.needsUpdate = true;
      inst.computeBoundingSphere();
    });
  }, [placements, parts]);

  useEffect(() => {
    return () => {
      parts.forEach((p) => p.mat.dispose());
    };
  }, [parts]);

  if (parts.length === 0 || placements.length === 0) return null;
  return (
    <>
      {parts.map((part, pIdx) => (
        <instancedMesh
          key={`${url}-${pIdx}`}
          ref={(el) => {
            meshRefs.current[pIdx] = el;
          }}
          args={[part.geom, part.mat, placements.length]}
          castShadow={profile.shadows && castShadow}
          receiveShadow={profile.shadows}
          frustumCulled={false}
        />
      ))}
    </>
  );
}

export function IaraCharacterV2({
  playerRef,
  profile,
}: {
  playerRef: MutableRefObject<CharacterControllerState>;
  profile: GraphicsProfileConfig;
}) {
  const gltf = useGLTF(CORE_ASSETS.explorer);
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
    <group ref={groupRef} name="Iara_V3">
      <primitive object={model} />
    </group>
  );
}

export function GuardianBossV2({
  guardianRef,
  profile,
  manifest,
}: {
  guardianRef: MutableRefObject<GuardianState>;
  profile: GraphicsProfileConfig;
  manifest?: TerritoryManifest;
}) {
  const activeManifest = manifest || getActiveTerritory();
  const guardianUrl =
    activeManifest.guardian.modelUrl ||
    GUARDIAN_URLS[activeManifest.guardian.archetype] ||
    GUARDIAN_URLS.roots;
  const gltf = useGLTF(guardianUrl);
  const groupRef = useRef<THREE.Group>(null);
  const shieldRef = useRef<THREE.Mesh>(null);
  const heartMatRef = useRef<THREE.MeshStandardMaterial | THREE.MeshLambertMaterial | null>(null);
  const maskMatRef = useRef<THREE.MeshStandardMaterial | THREE.MeshLambertMaterial | null>(null);

  const model = useMemo(() => {
    heartMatRef.current = null;
    maskMatRef.current = null;
    const cloned = cloneSkinned(gltf.scene);
    configureSceneForProfile(cloned, profile, true, true, activeManifest.guardian.tintHex);
    cloned.traverse((n) => {
      if (!(n as THREE.Mesh).isMesh) return;
      const mesh = n as THREE.Mesh;
      const mats = Array.isArray(mesh.material) ? mesh.material : [mesh.material];
      mats.forEach((mat) => {
        if (!mat) return;
        if (mat.name.includes('Heart')) {
          heartMatRef.current = mat as THREE.MeshStandardMaterial;
        } else if (mat.name.includes('Mask')) {
          maskMatRef.current = mat as THREE.MeshStandardMaterial;
        }
      });
    });
    return cloned;
  }, [gltf.scene, profile, activeManifest.guardian.tintHex]);

  const { actions } = useAnimations(gltf.animations, model);
  const animState = useRef<CrossFadeState>({ currentName: '', currentAction: null });

  const colorP1 = useMemo(() => new THREE.Color(activeManifest.guardian.colorPrimary), [activeManifest.guardian.colorPrimary]);
  const colorP2 = useMemo(() => new THREE.Color(activeManifest.guardian.colorPhase2), [activeManifest.guardian.colorPhase2]);
  const colorPurified = useMemo(() => new THREE.Color('#34d399'), []);
  const colorHit = useMemo(() => new THREE.Color('#ffffff'), []);
  const colorVuln = useMemo(() => new THREE.Color('#38f6e8'), []);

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

    const targetEmissive = g.purified
      ? colorPurified
      : g.hitFlashTimer > 0
        ? colorHit
        : g.vulnerableTimer > 0
          ? colorVuln
          : g.phase === 2 || g.state === 'Windup'
            ? colorP2
            : colorP1;

    const pulse = g.state === 'Windup' ? 2.4 + Math.sin(t * 18) * 0.9 : 1.45 + Math.sin(t * 3.2) * 0.28;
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
        shieldRef.current.scale.setScalar(1.0 + Math.sin(t * 6) * 0.04);
      }
    }
  });

  return (
    <group ref={groupRef} name={`Guardian_V3_${activeManifest.guardian.archetype}`} scale={activeManifest.guardian.scale}>
      <primitive object={model} />
      <mesh ref={shieldRef} position={[0, 2.25, 0]} visible={false}>
        <icosahedronGeometry args={[2.15, 2]} />
        <meshStandardMaterial
          color={activeManifest.guardian.colorPhase2}
          emissive={activeManifest.guardian.colorPhase2}
          emissiveIntensity={1.15}
          transparent
          opacity={0.30}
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
  const gltf = useGLTF(CORE_ASSETS.spirit);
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
    <group ref={groupRef} name="BeijaLuz_V3" scale={0.66}>
      <primitive object={model} />
    </group>
  );
}

export function PortalOfWatersV2({
  awakened,
  profile,
  manifest,
}: {
  awakened: boolean;
  profile: GraphicsProfileConfig;
  manifest?: TerritoryManifest;
}) {
  const activeManifest = manifest || getActiveTerritory();
  const portalPos = getActivePortalPosition();
  const gltf = useGLTF(CORE_ASSETS.portal);
  const vortexRef = useRef<THREE.Mesh>(null);
  const waterfallRef = useRef<THREE.Mesh>(null);

  const model = useMemo(() => {
    const cloned = gltf.scene.clone(true);
    configureSceneForProfile(cloned, profile, true, true, activeManifest.biomeKit === 'forest_brazil' ? undefined : activeManifest.groundColor);
    return cloned;
  }, [gltf.scene, profile, activeManifest.biomeKit, activeManifest.groundColor]);

  useFrame(({ clock }) => {
    const t = clock.elapsedTime;
    if (vortexRef.current) {
      vortexRef.current.rotation.z = t * (awakened ? 0.95 : 0.25);
      const mat = vortexRef.current.material as THREE.MeshStandardMaterial;
      mat.opacity = awakened ? 0.72 + Math.sin(t * 3.5) * 0.12 : 0.24 + Math.sin(t * 1.5) * 0.05;
      mat.emissiveIntensity = awakened ? 1.9 + Math.sin(t * 4) * 0.35 : 0.45;
    }
    if (waterfallRef.current) {
      const mat = waterfallRef.current.material as THREE.MeshStandardMaterial;
      mat.opacity = awakened ? 0.56 : 0.30;
    }
  });

  return (
    <group position={[portalPos.x, portalPos.y, portalPos.z]} name="Portal_V3">
      <primitive object={model} />
      <mesh ref={waterfallRef} position={[0, 2.55, -0.35]}>
        <planeGeometry args={[3.2, 4.7]} />
        <meshStandardMaterial
          color={awakened ? activeManifest.accentColor : '#58a8a8'}
          emissive={awakened ? activeManifest.accentColor : '#164e63'}
          emissiveIntensity={awakened ? 0.85 : 0.2}
          roughness={0.12}
          transparent
          opacity={0.35}
          side={THREE.DoubleSide}
          depthWrite={false}
        />
      </mesh>
      <mesh ref={vortexRef} position={[0, 2.55, 0.08]}>
        <ringGeometry args={[0.35, 1.65, 32]} />
        <meshStandardMaterial
          color={awakened ? '#ffffff' : activeManifest.accentColor}
          emissive={activeManifest.accentColor}
          emissiveIntensity={0.65}
          transparent
          opacity={0.28}
          side={THREE.DoubleSide}
          depthWrite={false}
        />
      </mesh>
      {awakened && <pointLight position={[0, 2.8, 1.4]} color={activeManifest.accentColor} intensity={6} distance={16} />}
    </group>
  );
}

export function CompromisedSpringV2({
  restored,
  profile,
  manifest,
}: {
  restored: boolean;
  profile: GraphicsProfileConfig;
  manifest?: TerritoryManifest;
}) {
  const activeManifest = manifest || getActiveTerritory();
  const focusPos = getActiveFocusSitePosition();
  const gltf = useGLTF(CORE_ASSETS.spring);
  const waterRef = useRef<THREE.Mesh>(null);
  const model = useMemo(() => {
    const cloned = gltf.scene.clone(true);
    configureSceneForProfile(cloned, profile, true, true);
    return cloned;
  }, [gltf.scene, profile]);

  useFrame(({ clock }) => {
    if (!waterRef.current) return;
    waterRef.current.position.y = 0.24 + Math.sin(clock.elapsedTime * 2.2) * 0.025;
  });

  return (
    <group position={[focusPos.x, focusPos.y, focusPos.z]} name="FocusSite_V3">
      <primitive object={model} />
      <mesh ref={waterRef} position={[0, 0.24, 0]} rotation={[-Math.PI / 2, 0, 0]}>
        <circleGeometry args={[1.62, 28]} />
        <meshStandardMaterial
          color={restored ? activeManifest.abilityColor : '#6b5b3e'}
          emissive={restored ? activeManifest.abilityColor : '#1c1917'}
          emissiveIntensity={restored ? 0.72 : 0.05}
          roughness={restored ? 0.08 : 0.72}
          metalness={restored ? 0.18 : 0.0}
          transparent
          opacity={restored ? 0.88 : 0.92}
        />
      </mesh>
      {restored && <pointLight position={[0, 1.1, 0]} color={activeManifest.abilityColor} intensity={3.8} distance={9} />}
    </group>
  );
}

/**
 * Terreno 3D PBR continuo sincronizado 1:1 com sampleTerrainHeight para os 39 territorios
 * que usam os 7 Kits Arquitetonicos V3 (1 draw call com vertex colors de solo/trilha/picos!).
 */
function ParametricTerritoryTerrain({
  manifest,
  profile,
}: {
  manifest: TerritoryManifest;
  profile: GraphicsProfileConfig;
}) {
  const geometry = useMemo(() => {
    const segs = profile.id === 'economic' ? 42 : 68;
    const width = 76;
    const depth = 76;
    const geom = new THREE.PlaneGeometry(width, depth, segs, segs);
    geom.rotateX(-Math.PI / 2);

    const pos = geom.attributes.position;
    const colors = new Float32Array(pos.count * 3);
    const cGround = new THREE.Color(manifest.groundColor);
    const cTrail = new THREE.Color(manifest.trailColor);
    const cAccent = new THREE.Color(manifest.hemiGround);
    const tmp = new THREE.Color();

    for (let i = 0; i < pos.count; i += 1) {
      const x = pos.getX(i);
      const z = pos.getZ(i) - 5.0; // centered around z=-5 covering -43..+33
      pos.setZ(i, z);
      const h = sampleTerrainHeight(x, z);
      pos.setY(i, h);

      const trailDist = Math.abs(x - 1.4 * Math.sin(z * 0.16));
      const arenaDist = Math.hypot(x, z + 16.5);
      const isTrail = (trailDist < 2.6 && z > -28 && z < 18) || arenaDist < 9.5;
      tmp.copy(isTrail ? cTrail : cGround);
      if (h > 2.6) {
        tmp.lerp(cAccent, Math.min(0.6, (h - 2.6) / 6.0));
      }
      // Subtle organic variation
      const shade = 0.92 + 0.14 * Math.sin(x * 0.35 + z * 0.27);
      colors[i * 3] = Math.min(1, tmp.r * shade);
      colors[i * 3 + 1] = Math.min(1, tmp.g * shade);
      colors[i * 3 + 2] = Math.min(1, tmp.b * shade);
    }

    geom.setAttribute('color', new THREE.BufferAttribute(colors, 3));
    geom.computeVertexNormals();
    return geom;
  }, [manifest, profile.id]);

  useEffect(() => {
    return () => {
      geometry.dispose();
    };
  }, [geometry]);

  return (
    <mesh geometry={geometry} receiveShadow={profile.shadows} castShadow={false}>
      {profile.preservePbrMaterials ? (
        <meshStandardMaterial vertexColors roughness={0.86} metalness={0.04} />
      ) : (
        <meshLambertMaterial vertexColors />
      )}
    </mesh>
  );
}

/**
 * Kit arquitetonico 3D dedicado do bioma carregado sob demanda (apenas 3-6 draw calls!).
 */
function BiomeArchitectureKit({
  kitId,
  manifest,
  profile,
}: {
  kitId: Exclude<BiomeKitId, 'forest_brazil'>;
  manifest: TerritoryManifest;
  profile: GraphicsProfileConfig;
}) {
  const gltf = useGLTF(BIOME_KIT_URLS[kitId]);
  const model = useMemo(() => {
    const cloned = gltf.scene.clone(true);
    const shouldTint = kitId === 'classical_monument' || kitId === 'alpine_peak';
    configureSceneForProfile(cloned, profile, true, true, shouldTint ? manifest.trailColor : undefined);
    if (kitId === 'mexico_pyramid' || kitId === 'egypt_temple') {
      const warmTint = new THREE.Color(kitId === 'mexico_pyramid' ? '#e5b884' : '#f2c886');
      cloned.traverse((node) => {
        if (!(node as THREE.Mesh).isMesh) return;
        const mesh = node as THREE.Mesh;
        const mats = Array.isArray(mesh.material) ? mesh.material : [mesh.material];
        mats.forEach((m) => {
          const std = m as THREE.MeshStandardMaterial;
          if (std && std.color && (!std.emissiveIntensity || std.emissiveIntensity < 0.3)) {
            std.color.lerp(warmTint, 0.55);
            std.color.multiplyScalar(1.45);
            if (std.emissive) {
              std.emissive.set(kitId === 'mexico_pyramid' ? '#5c3c1e' : '#6e471c');
              std.emissiveIntensity = 0.24;
            }
          }
        });
      });
    }
    return cloned;
  }, [gltf.scene, profile, kitId, manifest.trailColor]);

  return <primitive object={model} />;
}

/**
 * Elementos celestes/ambientais proprios por territorio (Planeta Terra na Base Lunar Ref 10,
 * Aurora Boreal no Canada/Noruega/Alasca/Templo Final, Lagoa/Lava/Oceano).
 */
function TerritorySignatureLandmarks({
  manifest,
  springRestored,
  profile,
}: {
  manifest: TerritoryManifest;
  springRestored: boolean;
  profile: GraphicsProfileConfig;
}) {
  const auroraRef = useRef<THREE.Mesh>(null);
  const planetRef = useRef<THREE.Mesh>(null);

  useFrame(({ clock }) => {
    const t = clock.elapsedTime;
    if (auroraRef.current) {
      const mat = auroraRef.current.material as THREE.MeshBasicMaterial;
      mat.opacity = 0.28 + Math.sin(t * 0.9) * 0.08;
      auroraRef.current.position.x = Math.sin(t * 0.35) * 3.5;
    }
    if (planetRef.current) {
      planetRef.current.rotation.y = t * 0.04;
    }
  });

  const isSpaceOrLunar = manifest.biome === 'lunar' || manifest.biome === 'orbital' || manifest.id === 'chile';
  const hasAurora = manifest.skyEffect === 'aurora';
  const isLava = manifest.waterStyle === 'lava';
  const isUnderwater = manifest.biome === 'underwater';

  return (
    <group name="TerritoryLandmarks_V3">
      {/* Ref 10: Planeta Terra / Lua gigante brilhando no horizonte estrelado! */}
      {isSpaceOrLunar && (
        <mesh ref={planetRef} position={[0, 24, -68]}>
          <sphereGeometry args={[14, 28, 20]} />
          <meshStandardMaterial
            color="#38bdf8"
            emissive="#1d4ed8"
            emissiveIntensity={0.65}
            roughness={0.55}
          />
        </mesh>
      )}

      {/* Aurora Boreal / Austral / Convergencia Prismatica no ceu */}
      {hasAurora && (
        <mesh ref={auroraRef} position={[0, 22, -48]} rotation={[0.25, 0, 0.08]}>
          <planeGeometry args={[68, 12]} />
          <meshBasicMaterial
            color={manifest.accentColor}
            transparent
            opacity={0.30}
            side={THREE.DoubleSide}
            depthWrite={false}
          />
        </mesh>
      )}

      {/* Espelho de agua / lava / gelo ao lado da zona de investigacao */}
      {manifest.waterStyle !== 'none' && manifest.waterStyle !== 'starfield' && (
        <mesh
          position={[11.2, -0.34, 2.0]}
          rotation={[-Math.PI / 2, 0, -0.08]}
          receiveShadow={profile.shadows}
        >
          <planeGeometry args={[4.8, 24.0]} />
          <meshStandardMaterial
            color={
              isLava
                ? '#f97316'
                : manifest.waterStyle === 'ice'
                  ? '#a5f3fc'
                  : springRestored || isUnderwater
                    ? '#26d6cc'
                    : '#5f6858'
            }
            emissive={isLava ? '#ea580c' : springRestored ? '#0d9488' : '#164e63'}
            emissiveIntensity={isLava ? 1.25 : springRestored ? 0.42 : 0.12}
            roughness={manifest.waterStyle === 'ice' ? 0.14 : 0.10}
            metalness={0.14}
            transparent
            opacity={isLava ? 0.94 : 0.84}
          />
        </mesh>
      )}
    </group>
  );
}

function BrazilSkyDome() {
  const skyGeom = useMemo(() => {
    const geom = new THREE.SphereGeometry(148, 32, 20);
    const pos = geom.attributes.position;
    const colors = new Float32Array(pos.count * 3);
    const cZenith = new THREE.Color('#3ca4d8');
    const cMid = new THREE.Color('#8cd9d2');
    const cHorizon = new THREE.Color('#ffe7b5');
    const cSunGlow = new THREE.Color('#fff9de');
    const tmp = new THREE.Color();
    const sunDir = new THREE.Vector3(0.22, 0.24, -0.94).normalize();
    const v = new THREE.Vector3();

    for (let i = 0; i < pos.count; i += 1) {
      v.fromBufferAttribute(pos, i).normalize();
      const elev = Math.max(0, v.y);
      if (elev < 0.32) {
        tmp.copy(cHorizon).lerp(cMid, elev / 0.32);
      } else {
        tmp.copy(cMid).lerp(cZenith, (elev - 0.32) / 0.68);
      }
      const sunDot = Math.max(0, v.dot(sunDir));
      if (sunDot > 0.66) {
        const halo = Math.pow((sunDot - 0.66) / 0.34, 2.0);
        tmp.lerp(cSunGlow, Math.min(0.92, halo));
      }
      colors[i * 3] = tmp.r;
      colors[i * 3 + 1] = tmp.g;
      colors[i * 3 + 2] = tmp.b;
    }
    geom.setAttribute('color', new THREE.BufferAttribute(colors, 3));
    return geom;
  }, []);

  useEffect(() => () => skyGeom.dispose(), [skyGeom]);

  return (
    <mesh geometry={skyGeom} renderOrder={-10} frustumCulled={false}>
      <meshBasicMaterial vertexColors side={THREE.BackSide} fog={false} depthWrite={false} />
    </mesh>
  );
}

/**
 * Cordilheiras distantes em camadas atmosfericas (Refs 04 & 05):
 * abre o horizonte da Floresta do Brasil para um vale monumental em vez de uma arena fechada!
 */
function DistantMountainRidges() {
  const { nearRidge, farRidge } = useMemo(() => {
    const buildRidge = (
      radius: number,
      baseY: number,
      minH: number,
      maxH: number,
      cBaseHex: string,
      cPeakHex: string,
      seed: number
    ) => {
      const segs = 96;
      const positions: number[] = [];
      const colors: number[] = [];
      const indices: number[] = [];
      const cBase = new THREE.Color(cBaseHex);
      const cPeak = new THREE.Color(cPeakHex);
      const cSun = new THREE.Color('#d8efe2');
      const tmp = new THREE.Color();

      for (let i = 0; i <= segs; i += 1) {
        const a = (i / segs) * Math.PI * 2;
        const x = Math.cos(a) * radius;
        const z = Math.sin(a) * radius - 8.0;
        const n1 = Math.sin(a * 3.0 + seed) * 0.45 + 0.5;
        const n2 = Math.sin(a * 7.0 - seed * 1.4) * 0.30;
        const n3 = Math.cos(a * 13.0 + seed * 2.1) * 0.16;
        const northBoost = Math.max(0, -Math.sin(a)) * 0.42;
        const peakNorm = Math.max(0.08, Math.min(1.0, n1 + n2 + n3 + northBoost));
        const h = minH + (maxH - minH) * peakNorm;

        // Bottom ring vertex
        positions.push(x, baseY, z);
        colors.push(cBase.r, cBase.g, cBase.b);

        // Crest vertex (sunlit atmospheric perspective)
        positions.push(x, baseY + h, z);
        tmp.copy(cBase).lerp(cPeak, 0.55 + 0.45 * peakNorm);
        if (Math.sin(a) < -0.2) {
          tmp.lerp(cSun, 0.28 * peakNorm);
        }
        colors.push(tmp.r, tmp.g, tmp.b);

        if (i < segs) {
          const b0 = i * 2;
          const t0 = b0 + 1;
          const b1 = b0 + 2;
          const t1 = b0 + 3;
          indices.push(b0, b1, t0, t0, b1, t1);
        }
      }
      const geom = new THREE.BufferGeometry();
      geom.setAttribute('position', new THREE.Float32BufferAttribute(positions, 3));
      geom.setAttribute('color', new THREE.Float32BufferAttribute(colors, 3));
      geom.setIndex(indices);
      geom.computeVertexNormals();
      return geom;
    };

    return {
      nearRidge: buildRidge(70, -4.5, 11.0, 26.0, '#2e5d4c', '#5b957c', 1.1),
      farRidge: buildRidge(108, -6.0, 18.0, 44.0, '#629ca2', '#b9e2d8', 2.7),
    };
  }, []);

  useEffect(() => {
    return () => {
      nearRidge.dispose();
      farRidge.dispose();
    };
  }, [nearRidge, farRidge]);

  return (
    <group name="BrazilDistantMountains">
      <mesh geometry={farRidge} renderOrder={-6} frustumCulled={false}>
        <meshBasicMaterial vertexColors side={THREE.DoubleSide} fog={false} />
      </mesh>
      <mesh geometry={nearRidge} renderOrder={-5} frustumCulled={false}>
        <meshBasicMaterial vertexColors side={THREE.DoubleSide} fog={false} />
      </mesh>
    </group>
  );
}

/**
 * Lagoa e riacho cristalinos com shader GLSL animado:
 * ondas multi-oitava, causticas solares, reflexo Fresnel de ceu dourado e espuma organica nas margens!
 */
function BrazilCrystalWater({
  springRestored,
  profile,
}: {
  springRestored: boolean;
  profile: GraphicsProfileConfig;
}) {
  const matRef = useRef<THREE.ShaderMaterial>(null);

  const shaderMat = useMemo(() => {
    return new THREE.ShaderMaterial({
      transparent: true,
      depthWrite: false,
      uniforms: {
        uTime: { value: 0 },
        uDeepColor: { value: new THREE.Color('#0c5c64') },
        uShallowColor: { value: new THREE.Color('#27cfc8') },
        uSkyColor: { value: new THREE.Color('#f7f1cf') },
        uFoamColor: { value: new THREE.Color('#e8fffd') },
        uRestored: { value: 0.0 },
      },
      vertexShader: /* glsl */ `
        uniform float uTime;
        varying vec2 vUv;
        varying vec3 vWorldPos;
        void main() {
          vUv = uv;
          vec3 p = position;
          float w1 = sin(p.x * 1.45 + uTime * 2.1) * cos(p.y * 0.95 - uTime * 1.6);
          float w2 = sin((p.x - p.y) * 2.6 + uTime * 3.1) * 0.45;
          p.z += (w1 + w2) * 0.032;
          vec4 wp = modelMatrix * vec4(p, 1.0);
          vWorldPos = wp.xyz;
          gl_Position = projectionMatrix * viewMatrix * wp;
        }
      `,
      fragmentShader: /* glsl */ `
        uniform float uTime;
        uniform vec3 uDeepColor;
        uniform vec3 uShallowColor;
        uniform vec3 uSkyColor;
        uniform vec3 uFoamColor;
        uniform float uRestored;
        varying vec2 vUv;
        varying vec3 vWorldPos;

        float caustic(vec2 p, float t) {
          float a = sin(p.x * 3.8 + t * 1.6) * cos(p.y * 4.4 - t * 1.3);
          float b = sin((p.x + p.y) * 5.2 - t * 2.1) * cos((p.x - p.y) * 4.1 + t * 1.5);
          return pow(clamp(0.5 + 0.5 * (a * 0.55 + b * 0.45), 0.0, 1.0), 3.2);
        }

        void main() {
          // Organic elliptical lagoon + stream mask (no hard rectangle edges!)
          vec2 c = (vUv - 0.5) * 2.0;
          float bankMask = 1.0 - smoothstep(0.68, 1.0, abs(c.x));
          float endMask = 1.0 - smoothstep(0.80, 1.0, abs(c.y));
          float alphaMask = bankMask * endMask;
          if (alphaMask < 0.02) discard;

          vec2 flowUv = vUv * vec2(2.4, 7.5) + vec2(0.0, -uTime * 0.24);
          float c1 = caustic(flowUv, uTime);
          float c2 = caustic(flowUv * 1.65 + vec2(1.7, 3.1), -uTime * 0.85);
          float caustics = (c1 + c2) * 0.55;

          // Subtle ripple normal perturbation for Fresnel sky glint
          vec3 N = normalize(vec3(
            sin(flowUv.x * 6.5 + uTime * 2.6) * 0.09,
            1.0,
            cos(flowUv.y * 5.5 - uTime * 2.2) * 0.09
          ));
          vec3 V = normalize(cameraPosition - vWorldPos);
          float fresnel = pow(1.0 - max(dot(N, V), 0.0), 2.8);

          // Sun specular sparkle
          vec3 L = normalize(vec3(0.45, 0.72, 0.35));
          vec3 H = normalize(L + V);
          float spec = pow(max(dot(N, H), 0.0), 64.0) * 0.85;

          float depthFactor = smoothstep(0.18, 0.92, 1.0 - abs(c.x));
          vec3 waterCol = mix(uShallowColor, uDeepColor, depthFactor * 0.75);
          waterCol = mix(waterCol, waterCol * 1.18 + vec3(0.02, 0.12, 0.10), uRestored);
          waterCol += vec3(0.18, 0.45, 0.42) * caustics * (0.55 + 0.35 * uRestored);
          waterCol = mix(waterCol, uSkyColor, clamp(fresnel * 0.62, 0.0, 0.62));
          waterCol += vec3(1.0, 0.96, 0.82) * spec;

          // Soft foamy edge along banks & waterfall plunge zone (top of lagoon vUv.y > 0.82)
          float shoreFoam = smoothstep(0.56, 0.82, abs(c.x)) * (0.45 + 0.55 * sin(vUv.y * 46.0 - uTime * 3.4));
          float plungeFoam = smoothstep(0.76, 0.94, vUv.y) * (0.55 + 0.45 * sin(vUv.x * 22.0 + uTime * 4.5));
          float foam = clamp(shoreFoam * 0.42 + plungeFoam * 0.78, 0.0, 0.88);
          waterCol = mix(waterCol, uFoamColor, foam);

          gl_FragColor = vec4(waterCol, clamp(alphaMask * (0.86 + foam * 0.12), 0.0, 0.95));
        }
      `,
    });
  }, []);

  useEffect(() => () => shaderMat.dispose(), [shaderMat]);

  useFrame(({ clock }) => {
    if (!matRef.current) return;
    if (profile.waterShimmer) {
      matRef.current.uniforms.uTime.value = clock.elapsedTime;
    }
    matRef.current.uniforms.uRestored.value = THREE.MathUtils.lerp(
      matRef.current.uniforms.uRestored.value,
      springRestored ? 1.0 : 0.35,
      0.06
    );
  });

  return (
    <mesh position={[11.2, -0.24, 1.4]} rotation={[-Math.PI / 2, 0, -0.07]} renderOrder={1}>
      <planeGeometry args={[7.4, 27.5, 22, 46]} />
      <primitive ref={matRef} object={shaderMat} attach="material" />
    </mesh>
  );
}

/**
 * Cachoeiras 3D curvas com shader espumante animado + nuvens de neblina translúcida nos poços (Refs 04 & 05)!
 */
function BrazilWaterfallCascades({ springRestored }: { springRestored: boolean }) {
  const matRef = useRef<THREE.ShaderMaterial>(null);
  const mistRefs = useRef<Array<THREE.Mesh | null>>([]);

  const cascadeMat = useMemo(() => {
    return new THREE.ShaderMaterial({
      transparent: true,
      depthWrite: false,
      side: THREE.DoubleSide,
      uniforms: {
        uTime: { value: 0 },
        uBoost: { value: 0.4 },
      },
      vertexShader: /* glsl */ `
        varying vec2 vUv;
        void main() {
          vUv = uv;
          gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
        }
      `,
      fragmentShader: /* glsl */ `
        uniform float uTime;
        uniform float uBoost;
        varying vec2 vUv;

        void main() {
          // Soft organic side feathering + smooth top/bottom fade (ZERO hard rectangular borders!)
          float sideFade = smoothstep(0.0, 0.24, vUv.x) * (1.0 - smoothstep(0.76, 1.0, vUv.x));
          float vertFade = smoothstep(0.0, 0.14, vUv.y) * (1.0 - smoothstep(0.88, 1.0, vUv.y));

          // Multi-layer vertical tumbling water streaks
          float s1 = 0.5 + 0.5 * sin(vUv.x * 26.0 + sin(vUv.y * 8.0 + uTime * 3.8) * 1.4);
          float s2 = 0.5 + 0.5 * sin(vUv.x * 48.0 - uTime * 1.2 + vUv.y * 18.0 + uTime * 7.2);
          float s3 = 0.5 + 0.5 * sin(vUv.y * 24.0 + uTime * 8.6 + vUv.x * 9.0);
          float streaks = clamp(s1 * 0.48 + s2 * 0.34 + s3 * 0.28, 0.0, 1.0);

          // Intense white aerated foam at top crest & bottom plunge
          float crestFoam = smoothstep(0.74, 0.96, vUv.y) * 0.55;
          float plungeFoam = (1.0 - smoothstep(0.0, 0.26, vUv.y)) * 0.72;
          float whiteAmt = clamp(pow(streaks, 1.55) * 0.85 + crestFoam + plungeFoam, 0.0, 1.0);

          vec3 aqua = mix(vec3(0.24, 0.82, 0.84), vec3(0.32, 0.94, 0.90), uBoost);
          vec3 col = mix(aqua, vec3(0.95, 1.0, 1.0), whiteAmt);
          float alpha = sideFade * vertFade * (0.48 + 0.46 * whiteAmt);
          if (alpha < 0.03) discard;
          gl_FragColor = vec4(col, alpha);
        }
      `,
    });
  }, []);

  const mistMat = useMemo(() => {
    return new THREE.ShaderMaterial({
      transparent: true,
      depthWrite: false,
      side: THREE.DoubleSide,
      uniforms: { uTime: { value: 0 } },
      vertexShader: /* glsl */ `
        varying vec2 vUv;
        void main() {
          vUv = uv;
          gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
        }
      `,
      fragmentShader: /* glsl */ `
        uniform float uTime;
        varying vec2 vUv;
        void main() {
          float d = length(vUv - 0.5) * 2.0;
          float puff = pow(max(0.0, 1.0 - d), 2.1);
          float swirl = 0.78 + 0.22 * sin(vUv.x * 10.0 + uTime * 1.4) * cos(vUv.y * 9.0 - uTime * 1.1);
          float a = puff * swirl * 0.42;
          if (a < 0.01) discard;
          gl_FragColor = vec4(0.88, 0.99, 0.98, a);
        }
      `,
    });
  }, []);

  // Curved open-arc cylinder waterfall geometry (feels 3D from every camera angle!)
  const curvedArcGeom = useMemo(() => {
    return new THREE.CylinderGeometry(1.0, 1.38, 1.0, 16, 12, true, -0.58, 1.16);
  }, []);

  useEffect(() => {
    return () => {
      cascadeMat.dispose();
      mistMat.dispose();
      curvedArcGeom.dispose();
    };
  }, [cascadeMat, mistMat, curvedArcGeom]);

  useFrame(({ clock }) => {
    const t = clock.elapsedTime;
    if (matRef.current) {
      matRef.current.uniforms.uTime.value = t;
      matRef.current.uniforms.uBoost.value = springRestored ? 1.0 : 0.45;
    }
    mistMat.uniforms.uTime.value = t;
    mistRefs.current.forEach((m, idx) => {
      if (!m) return;
      const pulse = 1.0 + Math.sin(t * 1.3 + idx * 1.7) * 0.09;
      m.scale.setScalar(pulse);
    });
  });

  return (
    <group name="BrazilWaterfalls_V5">
      {/* Cachoeira principal emergindo entre rochedos fotogrametricos sob o arco leste (Ref 05!) */}
      <mesh
        geometry={curvedArcGeom}
        position={[11.2, 3.1, -11.2]}
        rotation={[0.08, -0.22, 0]}
        scale={[2.6, 7.6, 1.8]}
      >
        <primitive ref={matRef} object={cascadeMat} attach="material" />
      </mesh>
      {/* Queda secundaria escalonada na falesia rochosa leste */}
      <mesh
        geometry={curvedArcGeom}
        position={[15.4, 4.9, -13.4]}
        rotation={[0.08, -0.35, 0]}
        scale={[2.1, 9.2, 1.6]}
        material={cascadeMat}
      />
      {/* Cachoeiras gemeas monumentais no desfiladeiro norte (abertura para o vale distante!) */}
      <mesh
        geometry={curvedArcGeom}
        position={[-7.2, 6.4, -34.2]}
        rotation={[0.06, 0.16, 0]}
        scale={[2.8, 13.8, 2.0]}
        material={cascadeMat}
      />
      <mesh
        geometry={curvedArcGeom}
        position={[7.8, 6.2, -34.0]}
        rotation={[0.06, -0.18, 0]}
        scale={[2.6, 13.2, 2.0]}
        material={cascadeMat}
      />

      {/* Nuvens suaves de neblina nas bases das cachoeiras */}
      {[
        { pos: [11.4, 0.25, -9.8] as [number, number, number], size: 6.4 },
        { pos: [14.8, 0.45, -11.8] as [number, number, number], size: 5.2 },
        { pos: [-7.0, 1.1, -32.4] as [number, number, number], size: 7.5 },
        { pos: [7.6, 1.1, -32.2] as [number, number, number], size: 7.2 },
      ].map((m, idx) => (
        <mesh
          key={`mist-${idx}`}
          ref={(el) => {
            mistRefs.current[idx] = el;
          }}
          position={m.pos}
          rotation={[-Math.PI / 2, 0, idx * 0.9]}
          material={mistMat}
        >
          <planeGeometry args={[m.size, m.size]} />
        </mesh>
      ))}
    </group>
  );
}

function BrazilForestEnvironment({
  springRestored,
  profile,
}: {
  springRestored: boolean;
  profile: GraphicsProfileConfig;
}) {
  const env = useGLTF(CORE_ASSETS.environment);
  const deadTrunk = useGLTF(CORE_ASSETS.deadTrunk);
  const roots = useGLTF(CORE_ASSETS.roots);

  const envScene = useMemo(() => {
    const cloned = env.scene.clone(true);
    configureSceneForProfile(cloned, profile, true, true);
    return cloned;
  }, [env.scene, profile]);

  const botanicalPlacements = useMemo(() => {
    // 1. REAL Photogrammetric Natural Rock Cliffs (ZERO brick walls! WIDE OPEN center-north sunlit mountain vista!)
    const cliffs1: MultiMeshPlacement[] = [
      // Flanking Northern Canyon Shoulders — pushed wide to x = ±24..±28 so center-north opens to golden sky & distant mountains!
      { pos: [-26.0, -2.2, -37.5], rot: 0.45, scale: [1.15, 1.08, 1.05], tilt: [0.03, -0.04] },
      { pos: [26.5, -2.2, -37.2], rot: 2.65, scale: [1.15, 1.06, 1.05], tilt: [0.04, 0.03] },
      // Eastern Waterfall Gorge Cliffs (natural sculpted rock ledges framing lagoon & curved waterfalls!)
      { pos: [22.8, -1.6, -15.8], rot: 4.55, scale: [1.12, 1.02, 1.05], tilt: [0.03, 0.05] },
      { pos: [26.5, -2.0, 2.5], rot: 4.95, scale: [1.08, 0.88, 1.02], tilt: [-0.03, 0.04] },
      // Western Sculpted Forest Outcrops (low & scenic, preserving open valley breadth!)
      { pos: [-27.5, -2.2, -21.5], rot: 1.75, scale: [1.10, 0.92, 1.04], tilt: [0.03, -0.04] },
      { pos: [-28.0, -2.4, -2.0], rot: 1.45, scale: [1.04, 0.80, 0.98], tilt: [-0.04, -0.04] },
    ];
    const cliffs2: MultiMeshPlacement[] = [
      // Interlocking photogrammetric rock shelves flanking waterfalls (leaving wide sky window above!)
      { pos: [-14.2, -3.2, -41.5], rot: 1.05, scale: [0.92, 0.88, 0.88], tilt: [-0.02, 0.03] },
      { pos: [14.8, -3.2, -41.2], rot: 3.45, scale: [0.92, 0.86, 0.88], tilt: [0.02, -0.03] },
      { pos: [19.4, -1.8, -25.8], rot: 4.15, scale: [1.04, 0.96, 1.00], tilt: [-0.03, 0.04] },
      { pos: [20.2, -1.4, -9.8], rot: 4.72, scale: [0.94, 0.84, 0.92], tilt: [0.02, 0.04] },
      { pos: [-26.2, -2.4, 13.5], rot: 1.18, scale: [1.02, 0.78, 0.96], tilt: [0.03, -0.03] },
    ];

    // 2. REAL Photogrammetric Tropical & Brazilian Trees (cc0_island_tree + cc0_jacaranda_tree!)
    // Exact 10 collider trunk positions preserved 1:1 with physicsSystem.ts + lush valley depth!
    const islandTrees: MultiMeshPlacement[] = [
      { pos: [-6.8, sampleTerrainHeight(-6.8, 13.8) - 0.18, 13.8], rot: 0.4, scale: 1.02 },
      { pos: [7.4, sampleTerrainHeight(7.4, 12.6) - 0.18, 12.6], rot: 1.3, scale: 1.04 },
      { pos: [-14.2, sampleTerrainHeight(-14.2, -1.5) - 0.18, -1.5], rot: 0.8, scale: 1.12 },
      { pos: [-12.8, sampleTerrainHeight(-12.8, -15.2) - 0.18, -15.2], rot: 2.5, scale: 1.20 },
      { pos: [9.8, sampleTerrainHeight(9.8, -26.4) - 0.18, -26.4], rot: 3.9, scale: 1.16 },
      // Framing valley forest canopy & cliff-top crests (Ref 04 & 05!)
      { pos: [-17.5, sampleTerrainHeight(-17.5, 13.5) - 0.2, 13.5], rot: 1.1, scale: 1.24 },
      { pos: [-20.2, sampleTerrainHeight(-20.2, 3.0) - 0.2, 3.0], rot: 4.4, scale: 1.28 },
      { pos: [-19.8, sampleTerrainHeight(-19.8, -18.5) - 0.2, -18.5], rot: 3.5, scale: 1.25 },
      { pos: [19.8, sampleTerrainHeight(19.8, -21.0) - 0.2, -21.0], rot: 1.9, scale: 1.22 },
      { pos: [19.5, sampleTerrainHeight(19.5, 4.0) - 0.2, 4.0], rot: 5.0, scale: 1.18 },
      { pos: [-17.2, 9.2, -36.5], rot: 0.9, scale: 1.28 },
      { pos: [18.0, 9.0, -36.2], rot: 3.4, scale: 1.26 },
    ];

    const jacarandaTrees: MultiMeshPlacement[] = [
      { pos: [-7.6, sampleTerrainHeight(-7.6, 12.2) - 0.18, 12.2], rot: 2.1, scale: 0.94 },
      { pos: [-11.5, sampleTerrainHeight(-11.5, 4.5) - 0.18, 4.5], rot: 3.0, scale: 1.10 },
      { pos: [16.2, sampleTerrainHeight(16.2, 10.2) - 0.18, 10.2], rot: 4.1, scale: 1.08 },
      { pos: [13.4, sampleTerrainHeight(13.4, -14.8) - 0.18, -14.8], rot: 5.2, scale: 1.16 },
      { pos: [-9.8, sampleTerrainHeight(-9.8, -26.4) - 0.18, -26.4], rot: 1.7, scale: 1.14 },
      // Lush Brazilian canopy diversity around clearings & cliff crowns
      { pos: [17.8, sampleTerrainHeight(17.8, 16.5) - 0.2, 16.5], rot: 2.9, scale: 1.18 },
      { pos: [-21.0, sampleTerrainHeight(-21.0, -9.5) - 0.2, -9.5], rot: 0.6, scale: 1.24 },
      { pos: [-15.8, sampleTerrainHeight(-15.8, -31.5) - 0.2, -31.5], rot: 2.2, scale: 1.20 },
      { pos: [16.2, sampleTerrainHeight(16.2, -31.0) - 0.2, -31.0], rot: 0.3, scale: 1.20 },
      { pos: [20.5, 8.2, -13.0], rot: 1.2, scale: 1.18 },
    ];

    // 3. Mid-story Brazilian Munguba tropical trees (cc0_pachira.glb) framing outer borders
    const pachiras: MultiMeshPlacement[] = [
      { pos: [-6.8, sampleTerrainHeight(-6.8, 16.4) - 0.08, 16.4], rot: 0.7, scale: 1.12 },
      { pos: [7.2, sampleTerrainHeight(7.2, 15.8) - 0.08, 15.8], rot: 2.4, scale: 1.06 },
      { pos: [-10.8, sampleTerrainHeight(-10.8, -5.8) - 0.08, -5.8], rot: 4.1, scale: 1.20 },
      { pos: [15.6, sampleTerrainHeight(15.6, -5.4) - 0.08, -5.4], rot: 1.5, scale: 1.16 },
      { pos: [-12.2, sampleTerrainHeight(-12.2, -21.2) - 0.08, -21.2], rot: 3.3, scale: 1.22 },
      { pos: [12.4, sampleTerrainHeight(12.4, -21.5) - 0.08, -21.5], rot: 5.0, scale: 1.18 },
      { pos: [-8.8, sampleTerrainHeight(-8.8, 1.5) - 0.08, 1.5], rot: 0.3, scale: 1.02 },
    ];

    // 4. Graceful Sunlit Tropical Palms framing the turquoise lagoon & waterfalls (Ref 05!)
    const palms: MultiMeshPlacement[] = [
      { pos: [7.8, sampleTerrainHeight(7.8, 8.8) - 0.1, 8.8], rot: 0.6, scale: 1.06 },
      { pos: [14.8, sampleTerrainHeight(14.8, 7.6) - 0.1, 7.6], rot: 2.4, scale: 1.12 },
      { pos: [15.4, sampleTerrainHeight(15.4, 0.5) - 0.1, 0.5], rot: 4.1, scale: 1.04 },
      { pos: [7.6, sampleTerrainHeight(7.6, -3.2) - 0.1, -3.2], rot: 1.2, scale: 1.10 },
      { pos: [14.2, sampleTerrainHeight(14.2, -8.2) - 0.1, -8.2], rot: 3.3, scale: 1.16 },
      { pos: [7.2, sampleTerrainHeight(7.2, -9.8) - 0.1, -9.8], rot: 5.0, scale: 1.02 },
      { pos: [-6.4, sampleTerrainHeight(-6.4, 10.2) - 0.1, 10.2], rot: 2.0, scale: 0.98 },
      { pos: [-8.6, sampleTerrainHeight(-8.6, -10.2) - 0.1, -10.2], rot: 3.8, scale: 1.08 },
      { pos: [8.5, sampleTerrainHeight(8.5, -21.5) - 0.1, -21.5], rot: 1.7, scale: 1.10 },
      { pos: [-7.8, sampleTerrainHeight(-7.8, -22.2) - 0.1, -22.2], rot: 4.5, scale: 1.06 },
      { pos: [-6.4, sampleTerrainHeight(-6.4, -30.5) - 0.1, -30.5], rot: 2.8, scale: 1.14 },
      { pos: [6.6, sampleTerrainHeight(6.6, -30.5) - 0.1, -30.5], rot: 0.9, scale: 1.16 },
    ];

    // 5. REAL Photogrammetric Mossy Boulders (cc0_moss_rock.glb) framing stream banks, waterfalls & clearings!
    const mossRocks: MultiMeshPlacement[] = [
      { pos: [8.2, sampleTerrainHeight(8.2, 9.6) - 0.22, 9.6], rot: 0.5, scale: [1.15, 0.95, 1.10] },
      { pos: [14.1, sampleTerrainHeight(14.1, 6.2) - 0.22, 6.2], rot: 2.2, scale: [1.35, 1.15, 1.25] },
      { pos: [8.4, sampleTerrainHeight(8.4, 1.4) - 0.22, 1.4], rot: 4.0, scale: [1.05, 0.85, 1.12] },
      { pos: [14.2, sampleTerrainHeight(14.2, -2.6) - 0.22, -2.6], rot: 1.1, scale: [1.45, 1.20, 1.38] },
      { pos: [8.8, sampleTerrainHeight(8.8, -8.2) - 0.22, -8.2], rot: 3.4, scale: [1.35, 1.12, 1.28] },
      { pos: [14.6, sampleTerrainHeight(14.6, -9.4) - 0.22, -9.4], rot: 5.1, scale: [1.62, 1.32, 1.50] },
      { pos: [-5.6, sampleTerrainHeight(-5.6, 13.4) - 0.20, 13.4], rot: 0.9, scale: [0.95, 0.78, 1.02] },
      { pos: [5.6, sampleTerrainHeight(5.6, 13.0) - 0.20, 13.0], rot: 2.1, scale: [0.88, 0.72, 0.95] },
      { pos: [-8.2, sampleTerrainHeight(-8.2, 6.0) - 0.22, 6.0], rot: 2.7, scale: [1.22, 0.98, 1.15] },
      { pos: [-10.8, sampleTerrainHeight(-10.8, -11.2) - 0.22, -11.2], rot: 1.8, scale: [1.38, 1.14, 1.32] },
      { pos: [10.6, sampleTerrainHeight(10.6, -12.0) - 0.22, -12.0], rot: 4.4, scale: [1.32, 1.10, 1.25] },
      { pos: [-6.8, sampleTerrainHeight(-6.8, -27.2) - 0.22, -27.2], rot: 3.1, scale: [1.25, 1.02, 1.18] },
      { pos: [6.8, sampleTerrainHeight(6.8, -27.2) - 0.22, -27.2], rot: 0.4, scale: [1.25, 1.05, 1.20] },
    ];

    // 6. REAL Photogrammetric Forest Shrubs (cc0_shrub.glb) kept cleanly off the central sunlit trail (|x| >= 5.2)!
    const shrubs: MultiMeshPlacement[] = [
      { pos: [-6.2, sampleTerrainHeight(-6.2, 14.8) - 0.08, 14.8], rot: 0.4, scale: 1.02 },
      { pos: [6.4, sampleTerrainHeight(6.4, 14.2) - 0.08, 14.2], rot: 1.8, scale: 0.98 },
      { pos: [-7.0, sampleTerrainHeight(-7.0, 9.2) - 0.08, 9.2], rot: 2.9, scale: 1.12 },
      { pos: [7.2, sampleTerrainHeight(7.2, 6.4) - 0.08, 6.4], rot: 4.2, scale: 1.02 },
      { pos: [-9.6, sampleTerrainHeight(-9.6, 2.2) - 0.08, 2.2], rot: 0.9, scale: 1.18 },
      { pos: [14.8, sampleTerrainHeight(14.8, 3.4) - 0.08, 3.4], rot: 3.6, scale: 1.14 },
      { pos: [-7.8, sampleTerrainHeight(-7.8, -5.6) - 0.08, -5.6], rot: 5.1, scale: 1.10 },
      { pos: [7.8, sampleTerrainHeight(7.8, -5.8) - 0.08, -5.8], rot: 1.3, scale: 1.10 },
      { pos: [-10.4, sampleTerrainHeight(-10.4, -13.4) - 0.08, -13.4], rot: 2.5, scale: 1.24 },
      { pos: [11.2, sampleTerrainHeight(11.2, -14.2) - 0.08, -14.2], rot: 4.7, scale: 1.20 },
      { pos: [-9.8, sampleTerrainHeight(-9.8, -22.8) - 0.08, -22.8], rot: 0.6, scale: 1.22 },
      { pos: [10.0, sampleTerrainHeight(10.0, -23.0) - 0.08, -23.0], rot: 3.1, scale: 1.18 },
      { pos: [-12.6, sampleTerrainHeight(-12.6, 8.8) - 0.08, 8.8], rot: 2.2, scale: 1.26 },
      { pos: [15.4, sampleTerrainHeight(15.4, -7.8) - 0.08, -7.8], rot: 5.5, scale: 1.24 },
    ];

    // 7. REAL Photogrammetric Wild Grass Tufts (cc0_grass_tuft.glb) bordering trails & clearings with open sunlit center!
    const grassCoords: Array<[number, number, number]> = [
      [-4.4, 16.2, 1.05], [4.6, 15.8, 1.10], [-4.8, 13.4, 1.14], [4.8, 12.8, 1.08],
      [-4.4, 10.6, 1.00], [4.8, 10.0, 1.08], [-5.8, 8.6, 1.18], [6.0, 8.2, 1.14],
      [-4.6, 6.4, 1.02], [5.2, 6.0, 1.06], [-6.8, 4.4, 1.20], [6.6, 3.8, 1.12],
      [-4.4, 2.6, 0.98], [5.0, 2.0, 1.05], [-5.8, -0.4, 1.16], [5.8, -0.8, 1.12],
      [-4.8, -3.2, 1.04], [5.0, -3.6, 1.08], [-6.8, -6.2, 1.18], [6.6, -6.4, 1.15],
      [-8.4, -9.2, 1.22], [8.6, -9.4, 1.20], [-9.4, -12.4, 1.18], [9.6, -12.8, 1.16],
      [-10.6, -16.4, 1.22], [10.4, -16.8, 1.18], [-9.6, -20.2, 1.18], [9.8, -20.6, 1.15],
      [-7.2, -24.4, 1.20], [7.4, -24.2, 1.18], [13.2, 8.4, 1.18], [13.8, 4.2, 1.15],
      [13.6, -0.8, 1.18], [13.4, -5.2, 1.20], [-10.8, 6.2, 1.18], [-12.2, 1.8, 1.22],
    ];
    const grassTufts: MultiMeshPlacement[] = grassCoords.map(([gx, gz, sc], idx) => ({
      pos: [gx, sampleTerrainHeight(gx, gz) - 0.04, gz],
      rot: (idx * 1.37) % (Math.PI * 2),
      scale: sc,
    }));

    const ferns: Array<{ pos: [number, number, number]; rot: number; scale: number }> = [
      { pos: [-4.2, sampleTerrainHeight(-4.2, 12.2), 12.2], rot: 0.4, scale: 1.65 },
      { pos: [4.4, sampleTerrainHeight(4.4, 11.4), 11.4], rot: 1.9, scale: 1.75 },
      { pos: [-5.8, sampleTerrainHeight(-5.8, 7.6), 7.6], rot: 2.5, scale: 1.95 },
      { pos: [6.4, sampleTerrainHeight(6.4, 7.2), 7.2], rot: 0.8, scale: 1.8 },
      { pos: [13.2, sampleTerrainHeight(13.2, -3.5), -3.5], rot: 1.2, scale: 2.1 },
      { pos: [15.8, sampleTerrainHeight(15.8, -6.2), -6.2], rot: 2.8, scale: 2.2 },
      { pos: [-10.5, sampleTerrainHeight(-10.5, -1.8), -1.8], rot: 0.9, scale: 1.9 },
      { pos: [-8.4, sampleTerrainHeight(-8.4, -14.2), -14.2], rot: 2.1, scale: 1.95 },
      { pos: [8.8, sampleTerrainHeight(8.8, -13.5), -13.5], rot: 0.2, scale: 2.0 },
      { pos: [-5.2, sampleTerrainHeight(-5.2, -25.4), -25.4], rot: 1.4, scale: 2.0 },
      { pos: [5.4, sampleTerrainHeight(5.4, -25.2), -25.2], rot: 2.7, scale: 2.0 },
      { pos: [12.4, sampleTerrainHeight(12.4, 1.5), 1.5], rot: 0.5, scale: 1.85 },
    ];
    const anthuriums: Array<{ pos: [number, number, number]; rot: number; scale: number }> = [
      { pos: [7.8, sampleTerrainHeight(7.8, 5.2), 5.2], rot: 0.6, scale: 2.15 },
      { pos: [12.1, sampleTerrainHeight(12.1, 3.8), 3.8], rot: 2.1, scale: 2.0 },
      { pos: [-4.8, sampleTerrainHeight(-4.8, 8.8), 8.8], rot: 1.3, scale: 2.05 },
      { pos: [14.2, sampleTerrainHeight(14.2, -5.0), -5.0], rot: 2.6, scale: 2.2 },
      { pos: [-11.6, sampleTerrainHeight(-11.6, -4.6), -4.6], rot: 0.3, scale: 2.05 },
      { pos: [4.8, sampleTerrainHeight(4.8, -26.5), -26.5], rot: 1.8, scale: 2.15 },
    ];
    const calatheas: Array<{ pos: [number, number, number]; rot: number; scale: number }> = [
      { pos: [-4.2, sampleTerrainHeight(-4.2, 15.2), 15.2], rot: 1.1, scale: 1.75 },
      { pos: [4.8, sampleTerrainHeight(4.8, 13.8), 13.8], rot: 2.4, scale: 1.85 },
      { pos: [8.6, sampleTerrainHeight(8.6, 2.2), 2.2], rot: 0.2, scale: 1.85 },
      { pos: [-13.2, sampleTerrainHeight(-13.2, 4.6), 4.6], rot: 1.7, scale: 2.0 },
      { pos: [10.4, sampleTerrainHeight(10.4, -17.2), -17.2], rot: 2.9, scale: 2.1 },
    ];
    const keepRatio = profile.vegetationDensity;
    return {
      cliffs1,
      cliffs2,
      islandTrees: islandTrees.slice(0, Math.max(7, Math.round(islandTrees.length * Math.min(1, keepRatio + 0.15)))),
      jacarandaTrees: jacarandaTrees.slice(0, Math.max(6, Math.round(jacarandaTrees.length * Math.min(1, keepRatio + 0.15)))),
      pachiras: pachiras.slice(0, Math.max(4, Math.round(pachiras.length * keepRatio))),
      palms: palms.slice(0, Math.max(6, Math.round(palms.length * keepRatio))),
      mossRocks: mossRocks.slice(0, Math.max(7, Math.round(mossRocks.length * keepRatio))),
      shrubs: shrubs.slice(0, Math.max(8, Math.round(shrubs.length * keepRatio))),
      grassTufts: grassTufts.slice(0, Math.max(16, Math.round(grassTufts.length * keepRatio))),
      ferns: ferns.slice(0, Math.max(6, Math.round(ferns.length * keepRatio))),
      anthuriums: anthuriums.slice(0, Math.max(3, Math.round(anthuriums.length * keepRatio))),
      calatheas: calatheas.slice(0, Math.max(3, Math.round(calatheas.length * keepRatio))),
    };
  }, [profile.vegetationDensity]);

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

  return (
    <group name="ForestEnvironment_V5_Photogrammetric">
      <BrazilSkyDome />
      <DistantMountainRidges />
      <primitive object={envScene} />

      {/* Agua cristalina GLSL animada + cachoeiras 3D curvas com neblina (Refs 04 & 05!) */}
      <BrazilCrystalWater springRestored={springRestored} profile={profile} />
      <BrazilWaterfallCascades springRestored={springRestored} />

      {/* Falesias rochosas naturais fotogrametricas CC0 (ZERO paredes de tijolos!) */}
      <InstancedMultiMeshSpecies url={CORE_ASSETS.cc0Cliff1} placements={botanicalPlacements.cliffs1} profile={profile} castShadow={false} />
      <InstancedMultiMeshSpecies url={CORE_ASSETS.cc0Cliff2} placements={botanicalPlacements.cliffs2} profile={profile} castShadow={false} />

      {/* Mata Atlantica fotogrametrica real CC0 via THREE.InstancedMesh */}
      <InstancedMultiMeshSpecies url={CORE_ASSETS.cc0IslandTree} placements={botanicalPlacements.islandTrees} profile={profile} castShadow doubleSideFoliage />
      <InstancedMultiMeshSpecies url={CORE_ASSETS.cc0Jacaranda} placements={botanicalPlacements.jacarandaTrees} profile={profile} castShadow doubleSideFoliage />
      <InstancedMultiMeshSpecies url={CORE_ASSETS.cc0Pachira} placements={botanicalPlacements.pachiras} profile={profile} castShadow={false} doubleSideFoliage />
      <InstancedMultiMeshSpecies url={CORE_ASSETS.palm} placements={botanicalPlacements.palms} profile={profile} castShadow />
      <InstancedMultiMeshSpecies url={CORE_ASSETS.cc0MossRock} placements={botanicalPlacements.mossRocks} profile={profile} castShadow={false} />
      <InstancedMultiMeshSpecies url={CORE_ASSETS.cc0Shrub} placements={botanicalPlacements.shrubs} profile={profile} castShadow={false} doubleSideFoliage />
      <InstancedMultiMeshSpecies url={CORE_ASSETS.cc0GrassTuft} placements={botanicalPlacements.grassTufts} profile={profile} castShadow={false} doubleSideFoliage />
      <InstancedBotanicalSpecies url={CORE_ASSETS.fern} placements={botanicalPlacements.ferns} profile={profile} />
      <InstancedBotanicalSpecies url={CORE_ASSETS.anthurium} placements={botanicalPlacements.anthuriums} profile={profile} />
      <InstancedBotanicalSpecies url={CORE_ASSETS.calathea} placements={botanicalPlacements.calatheas} profile={profile} />

      <primitive object={trunkModel} position={[-10.4, sampleTerrainHeight(-10.4, 7.6), 7.6]} rotation={[0, 0.85, 0]} scale={1.35} />
      <primitive object={rootsModel} position={[7.4, sampleTerrainHeight(7.4, 6.4) + 0.05, 6.4]} rotation={[0, -0.6, 0]} scale={0.85} />
    </group>
  );
}

export function ForestEnvironmentV2({
  springRestored,
  profile,
  manifest,
}: {
  springRestored: boolean;
  profile: GraphicsProfileConfig;
  manifest?: TerritoryManifest;
}) {
  const activeManifest = manifest || getActiveTerritory();

  if (activeManifest.biomeKit === 'forest_brazil') {
    return <BrazilForestEnvironment springRestored={springRestored} profile={profile} />;
  }
  if (activeManifest.id === 'mexico') {
    return <MexicoValleyEnvironment springRestored={springRestored} profile={profile} />;
  }
  if (activeManifest.id === 'egito') {
    return <EgyptNileEnvironment springRestored={springRestored} profile={profile} />;
  }
  if (activeManifest.id === 'japao') {
    return <JapanMomijiEnvironment springRestored={springRestored} profile={profile} />;
  }
  if (PHASE2_RECIPES[activeManifest.id]) {
    return (
      <Phase2WorldEnvironment
        manifest={activeManifest}
        springRestored={springRestored}
        profile={profile}
      />
    );
  }

  return (
    <group name={`TerritoryEnvironment_V3_${activeManifest.id}`}>
      <ParametricTerritoryTerrain manifest={activeManifest} profile={profile} />
      <BiomeArchitectureKit kitId={activeManifest.biomeKit} manifest={activeManifest} profile={profile} />
      <TerritorySignatureLandmarks manifest={activeManifest} springRestored={springRestored} profile={profile} />
    </group>
  );
}

export function EcologyCluesLayerV2({
  discoveredClues,
  manifest,
}: {
  discoveredClues: string[];
  manifest?: TerritoryManifest;
}) {
  const activeManifest = manifest || getActiveTerritory();
  const clues = useMemo(() => getActiveEcologyClues(), [activeManifest.id]);
  const refs = useRef<Array<THREE.Group | null>>([]);
  useFrame(({ clock }) => {
    const t = clock.elapsedTime;
    refs.current.forEach((g, idx) => {
      if (!g || !clues[idx]) return;
      g.rotation.y = t * 1.1 + idx;
      g.position.y = clues[idx].position.y + 0.72 + Math.sin(t * 2.4 + idx) * 0.12;
    });
  });

  return (
    <group name="EcologyClues_V3">
      {clues.map((clue, idx) => {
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
              <octahedronGeometry args={[0.20, 0]} />
              <meshStandardMaterial
                color={activeManifest.abilityColor}
                emissive={activeManifest.abilityColor}
                emissiveIntensity={1.65}
                roughness={0.2}
                transparent
                opacity={0.92}
              />
            </mesh>
            <mesh rotation={[Math.PI / 2, 0, 0]}>
              <ringGeometry args={[0.30, 0.39, 24]} />
              <meshBasicMaterial color={activeManifest.abilityColor} transparent opacity={0.58} side={THREE.DoubleSide} />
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
  manifest,
}: {
  completedShrines: string[];
  profile: GraphicsProfileConfig;
  manifest?: TerritoryManifest;
}) {
  const activeManifest = manifest || getActiveTerritory();
  const shrines = useMemo(() => getActiveKnowledgeShrines(), [activeManifest.id]);
  const gltf = useGLTF(CORE_ASSETS.shrine);
  const instances = useMemo(
    () =>
      shrines.map(() => {
        const c = gltf.scene.clone(true);
        configureSceneForProfile(c, profile, true, true);
        return c;
      }),
    [gltf.scene, profile, shrines]
  );

  return (
    <group name="KnowledgeShrines_V3">
      {shrines.map((shrine, idx) => {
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
  manifest,
}: {
  discoveredRelics: string[];
  profile: GraphicsProfileConfig;
  manifest?: TerritoryManifest;
}) {
  const activeManifest = manifest || getActiveTerritory();
  const relics = useMemo(() => getActiveWorldRelics(), [activeManifest.id]);
  const gltf = useGLTF(CORE_ASSETS.relic);
  const groupRefs = useRef<Array<THREE.Group | null>>([]);
  const instances = useMemo(
    () =>
      relics.map(() => {
        const c = gltf.scene.clone(true);
        configureSceneForProfile(c, profile, false, false);
        return c;
      }),
    [gltf.scene, profile, relics]
  );

  useFrame(({ clock }) => {
    const t = clock.elapsedTime;
    groupRefs.current.forEach((g, i) => {
      if (!g || !relics[i]) return;
      g.rotation.y = t * 1.15 + i * 1.2;
      g.position.y = relics[i].position.y + 0.32 + Math.sin(t * 2.2 + i) * 0.14;
    });
  });

  return (
    <group name="WorldRelics_V3">
      {relics.map((r, i) => (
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
