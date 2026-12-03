import { MutableRefObject, useEffect, useMemo, useRef } from 'react';
import { useFrame } from '@react-three/fiber';
import { useAnimations, useGLTF, useTexture } from '@react-three/drei';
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

const CORE_ASSETS = {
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

function configureSceneForProfile(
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
function InstancedBotanicalSpecies({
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
function InstancedMultiMeshSpecies({
  url,
  placements,
  profile,
  castShadow = true,
}: {
  url: string;
  placements: Array<{ pos: [number, number, number]; rot: number; scale: number }>;
  profile: GraphicsProfileConfig;
  castShadow?: boolean;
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
          side: std.side,
          transparent: std.transparent,
          opacity: std.opacity,
          alphaTest: std.alphaTest || (std.transparent ? 0.35 : 0),
        });
      } else {
        const cloned = rawMat.clone();
        if ((cloned as THREE.MeshStandardMaterial).isMeshStandardMaterial) {
          const std = cloned as THREE.MeshStandardMaterial;
          std.envMapIntensity = profile.id === 'cinematic' ? 1.15 : 0.96;
        }
        mat = cloned;
      }
      out.push({ geom: m.geometry, mat });
    });
    return out;
  }, [gltf.scene, profile.preservePbrMaterials, profile.id]);

  useEffect(() => {
    const dummy = new THREE.Object3D();
    parts.forEach((_, pIdx) => {
      const inst = meshRefs.current[pIdx];
      if (!inst) return;
      placements.forEach((p, idx) => {
        dummy.position.set(p.pos[0], p.pos[1], p.pos[2]);
        dummy.rotation.set(0, p.rot, 0);
        dummy.scale.setScalar(p.scale);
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
  const guardianUrl = GUARDIAN_URLS[activeManifest.guardian.archetype] || GUARDIAN_URLS.roots;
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
    const geom = new THREE.SphereGeometry(135, 32, 20);
    const pos = geom.attributes.position;
    const colors = new Float32Array(pos.count * 3);
    const cZenith = new THREE.Color('#4eb4df');
    const cMid = new THREE.Color('#9be0d4');
    const cHorizon = new THREE.Color('#ffecc0');
    const cSunGlow = new THREE.Color('#fff7d6');
    const tmp = new THREE.Color();
    const sunDir = new THREE.Vector3(0.18, 0.26, -0.94).normalize();
    const v = new THREE.Vector3();

    for (let i = 0; i < pos.count; i += 1) {
      v.fromBufferAttribute(pos, i).normalize();
      const elev = Math.max(0, v.y);
      if (elev < 0.34) {
        tmp.copy(cHorizon).lerp(cMid, elev / 0.34);
      } else {
        tmp.copy(cMid).lerp(cZenith, (elev - 0.34) / 0.66);
      }
      const sunDot = Math.max(0, v.dot(sunDir));
      if (sunDot > 0.72) {
        const halo = Math.pow((sunDot - 0.72) / 0.28, 2.2);
        tmp.lerp(cSunGlow, Math.min(0.88, halo));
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
  const waterfallMapRaw = useTexture(CORE_ASSETS.waterfallTex);
  const streamRef = useRef<THREE.Mesh>(null);

  const waterfallMap = useMemo(() => {
    const tex = waterfallMapRaw.clone();
    tex.wrapS = THREE.RepeatWrapping;
    tex.wrapT = THREE.RepeatWrapping;
    tex.repeat.set(1, 1.5);
    tex.colorSpace = THREE.SRGBColorSpace;
    tex.needsUpdate = true;
    return tex;
  }, [waterfallMapRaw]);

  useEffect(() => () => waterfallMap.dispose(), [waterfallMap]);

  const envScene = useMemo(() => {
    const cloned = env.scene.clone(true);
    configureSceneForProfile(cloned, profile, true, true);
    return cloned;
  }, [env.scene, profile]);

  const botanicalPlacements = useMemo(() => {
    // 10 Giant Atlantic-Forest Canopy Trees exactly on terrainMath.ts collider positions + 20 lush perimeter/cliff trees!
    const canopyTrees: Array<{ pos: [number, number, number]; rot: number; scale: number }> = [
      // Exact 10 collider trunks (preserved 1:1 with physicsSystem.ts!)
      { pos: [-6.8, sampleTerrainHeight(-6.8, 13.8) - 0.15, 13.8], rot: 0.4, scale: 1.08 },
      { pos: [-7.6, sampleTerrainHeight(-7.6, 12.2) - 0.15, 12.2], rot: 2.1, scale: 0.96 },
      { pos: [7.4, sampleTerrainHeight(7.4, 12.6) - 0.15, 12.6], rot: 1.3, scale: 1.05 },
      { pos: [-11.5, sampleTerrainHeight(-11.5, 4.5) - 0.15, 4.5], rot: 3.0, scale: 1.16 },
      { pos: [-14.2, sampleTerrainHeight(-14.2, -1.5) - 0.15, -1.5], rot: 0.8, scale: 1.10 },
      { pos: [16.2, sampleTerrainHeight(16.2, 10.2) - 0.15, 10.2], rot: 4.1, scale: 1.12 },
      { pos: [-12.8, sampleTerrainHeight(-12.8, -15.2) - 0.15, -15.2], rot: 2.5, scale: 1.24 },
      { pos: [13.4, sampleTerrainHeight(13.4, -14.8) - 0.15, -14.8], rot: 5.2, scale: 1.22 },
      { pos: [-9.8, sampleTerrainHeight(-9.8, -26.4) - 0.15, -26.4], rot: 1.7, scale: 1.20 },
      { pos: [9.8, sampleTerrainHeight(9.8, -26.4) - 0.15, -26.4], rot: 3.9, scale: 1.18 },
      // Lush framing canopy ring & cliff-top giant trees (Ref 04 & 05 depth!)
      { pos: [-16.5, sampleTerrainHeight(-16.5, 14.0) - 0.2, 14.0], rot: 1.1, scale: 1.28 },
      { pos: [17.8, sampleTerrainHeight(17.8, 16.0) - 0.2, 16.0], rot: 2.9, scale: 1.22 },
      { pos: [-19.5, sampleTerrainHeight(-19.5, 6.5) - 0.2, 6.5], rot: 4.4, scale: 1.32 },
      { pos: [-21.0, sampleTerrainHeight(-21.0, -7.5) - 0.2, -7.5], rot: 0.6, scale: 1.35 },
      { pos: [-19.5, sampleTerrainHeight(-19.5, -21.5) - 0.2, -21.5], rot: 3.5, scale: 1.30 },
      { pos: [20.0, sampleTerrainHeight(20.0, -22.0) - 0.2, -22.0], rot: 1.9, scale: 1.28 },
      { pos: [19.5, sampleTerrainHeight(19.5, -3.0) - 0.2, -3.0], rot: 5.0, scale: 1.25 },
      { pos: [-15.8, sampleTerrainHeight(-15.8, -32.0) - 0.2, -32.0], rot: 2.2, scale: 1.38 },
      { pos: [16.2, sampleTerrainHeight(16.2, -31.5) - 0.2, -31.5], rot: 0.3, scale: 1.35 },
      { pos: [-5.0, sampleTerrainHeight(-5.0, 22.5) - 0.2, 22.5], rot: 4.8, scale: 1.18 },
      { pos: [6.5, sampleTerrainHeight(6.5, 22.0) - 0.2, 22.0], rot: 1.6, scale: 1.15 },
      // Crown-top cliff-edge trees echoing Ref 05!
      { pos: [-15.5, 11.2, -36.0], rot: 0.9, scale: 1.45 },
      { pos: [16.5, 11.4, -35.5], rot: 3.4, scale: 1.42 },
      { pos: [-7.0, 14.2, -39.5], rot: 2.0, scale: 1.30 },
      { pos: [8.5, 13.8, -39.0], rot: 4.6, scale: 1.32 },
      { pos: [21.0, 9.2, -13.5], rot: 1.2, scale: 1.25 },
    ];

    // Graceful Sunlit Tropical Palms framing the turquoise lagoon, waterfalls & paths (Ref 05 signature!)
    const palms: Array<{ pos: [number, number, number]; rot: number; scale: number }> = [
      { pos: [7.8, sampleTerrainHeight(7.8, 8.8) - 0.1, 8.8], rot: 0.6, scale: 1.08 },
      { pos: [14.8, sampleTerrainHeight(14.8, 7.6) - 0.1, 7.6], rot: 2.4, scale: 1.14 },
      { pos: [15.4, sampleTerrainHeight(15.4, 0.5) - 0.1, 0.5], rot: 4.1, scale: 1.05 },
      { pos: [7.6, sampleTerrainHeight(7.6, -3.2) - 0.1, -3.2], rot: 1.2, scale: 1.12 },
      { pos: [14.2, sampleTerrainHeight(14.2, -8.2) - 0.1, -8.2], rot: 3.3, scale: 1.18 },
      { pos: [7.2, sampleTerrainHeight(7.2, -9.8) - 0.1, -9.8], rot: 5.0, scale: 1.02 },
      { pos: [-5.6, sampleTerrainHeight(-5.6, 10.2) - 0.1, 10.2], rot: 2.0, scale: 0.98 },
      { pos: [-8.8, sampleTerrainHeight(-8.8, 2.0) - 0.1, 2.0], rot: 0.3, scale: 1.06 },
      { pos: [-8.6, sampleTerrainHeight(-8.6, -10.2) - 0.1, -10.2], rot: 3.8, scale: 1.10 },
      { pos: [8.5, sampleTerrainHeight(8.5, -21.5) - 0.1, -21.5], rot: 1.7, scale: 1.12 },
      { pos: [-7.8, sampleTerrainHeight(-7.8, -22.2) - 0.1, -22.2], rot: 4.5, scale: 1.08 },
      { pos: [-5.4, sampleTerrainHeight(-5.4, -30.5) - 0.1, -30.5], rot: 2.8, scale: 1.16 },
      { pos: [5.6, sampleTerrainHeight(5.6, -30.5) - 0.1, -30.5], rot: 0.9, scale: 1.18 },
      { pos: [13.5, sampleTerrainHeight(13.5, 13.8) - 0.1, 13.8], rot: 5.4, scale: 1.04 },
    ];

    // CC0 Photogrammetric Mossy Boulders framing stream banks, waterfall plunge pool & clearing (Ref 05!)
    const boulders: Array<{ pos: [number, number, number]; rot: number; scale: number }> = [
      { pos: [8.4, sampleTerrainHeight(8.4, 9.5) - 0.25, 9.5], rot: 0.5, scale: 1.15 },
      { pos: [13.8, sampleTerrainHeight(13.8, 6.2) - 0.25, 6.2], rot: 2.2, scale: 1.35 },
      { pos: [8.8, sampleTerrainHeight(8.8, 1.2) - 0.25, 1.2], rot: 4.0, scale: 1.05 },
      { pos: [13.9, sampleTerrainHeight(13.9, -2.8) - 0.25, -2.8], rot: 1.1, scale: 1.45 },
      { pos: [9.2, sampleTerrainHeight(9.2, -7.8) - 0.25, -7.8], rot: 3.4, scale: 1.30 },
      { pos: [14.6, sampleTerrainHeight(14.6, -9.2) - 0.25, -9.2], rot: 5.1, scale: 1.60 },
      { pos: [-5.2, sampleTerrainHeight(-5.2, 13.0) - 0.25, 13.0], rot: 0.9, scale: 1.00 },
      { pos: [-8.2, sampleTerrainHeight(-8.2, 6.0) - 0.25, 6.0], rot: 2.7, scale: 1.25 },
      { pos: [-10.8, sampleTerrainHeight(-10.8, -11.2) - 0.25, -11.2], rot: 1.8, scale: 1.40 },
      { pos: [10.6, sampleTerrainHeight(10.6, -12.0) - 0.25, -12.0], rot: 4.4, scale: 1.35 },
      { pos: [-6.4, sampleTerrainHeight(-6.4, -27.2) - 0.25, -27.2], rot: 3.1, scale: 1.20 },
      { pos: [6.4, sampleTerrainHeight(6.4, -27.2) - 0.25, -27.2], rot: 0.4, scale: 1.20 },
    ];

    const ferns: Array<{ pos: [number, number, number]; rot: number; scale: number }> = [
      { pos: [-3.4, sampleTerrainHeight(-3.4, 12.2), 12.2], rot: 0.4, scale: 1.75 },
      { pos: [3.6, sampleTerrainHeight(3.6, 11.4), 11.4], rot: 1.9, scale: 1.85 },
      { pos: [-5.8, sampleTerrainHeight(-5.8, 7.6), 7.6], rot: 2.5, scale: 2.0 },
      { pos: [6.4, sampleTerrainHeight(6.4, 7.2), 7.2], rot: 0.8, scale: 1.8 },
      { pos: [13.2, sampleTerrainHeight(13.2, -3.5), -3.5], rot: 1.2, scale: 2.15 },
      { pos: [15.8, sampleTerrainHeight(15.8, -6.2), -6.2], rot: 2.8, scale: 2.25 },
      { pos: [-10.5, sampleTerrainHeight(-10.5, -1.8), -1.8], rot: 0.9, scale: 1.9 },
      { pos: [-8.4, sampleTerrainHeight(-8.4, -14.2), -14.2], rot: 2.1, scale: 1.95 },
      { pos: [8.8, sampleTerrainHeight(8.8, -13.5), -13.5], rot: 0.2, scale: 2.0 },
      { pos: [-4.6, sampleTerrainHeight(-4.6, -25.4), -25.4], rot: 1.4, scale: 2.05 },
      { pos: [4.8, sampleTerrainHeight(4.8, -25.2), -25.2], rot: 2.7, scale: 2.05 },
      { pos: [12.4, sampleTerrainHeight(12.4, 1.5), 1.5], rot: 0.5, scale: 1.85 },
      { pos: [-4.2, sampleTerrainHeight(-4.2, 2.5), 2.5], rot: 1.1, scale: 1.9 },
      { pos: [4.6, sampleTerrainHeight(4.6, 1.8), 1.8], rot: 2.3, scale: 1.85 },
      { pos: [-6.8, sampleTerrainHeight(-6.8, -7.2), -7.2], rot: 0.7, scale: 2.0 },
      { pos: [6.6, sampleTerrainHeight(6.6, -6.5), -6.5], rot: 3.1, scale: 1.95 },
    ];
    const anthuriums: Array<{ pos: [number, number, number]; rot: number; scale: number }> = [
      { pos: [7.8, sampleTerrainHeight(7.8, 5.2), 5.2], rot: 0.6, scale: 2.25 },
      { pos: [12.1, sampleTerrainHeight(12.1, 3.8), 3.8], rot: 2.1, scale: 2.05 },
      { pos: [-4.2, sampleTerrainHeight(-4.2, 8.8), 8.8], rot: 1.3, scale: 2.15 },
      { pos: [14.2, sampleTerrainHeight(14.2, -5.0), -5.0], rot: 2.6, scale: 2.3 },
      { pos: [-11.6, sampleTerrainHeight(-11.6, -4.6), -4.6], rot: 0.3, scale: 2.05 },
      { pos: [4.0, sampleTerrainHeight(4.0, -26.5), -26.5], rot: 1.8, scale: 2.25 },
      { pos: [-3.8, sampleTerrainHeight(-3.8, 16.0), 16.0], rot: 0.9, scale: 2.1 },
      { pos: [5.2, sampleTerrainHeight(5.2, 15.2), 15.2], rot: 2.4, scale: 2.0 },
    ];
    const calatheas: Array<{ pos: [number, number, number]; rot: number; scale: number }> = [
      { pos: [-2.8, sampleTerrainHeight(-2.8, 15.2), 15.2], rot: 1.1, scale: 1.85 },
      { pos: [4.4, sampleTerrainHeight(4.4, 13.8), 13.8], rot: 2.4, scale: 1.95 },
      { pos: [8.6, sampleTerrainHeight(8.6, 2.2), 2.2], rot: 0.2, scale: 1.85 },
      { pos: [-13.2, sampleTerrainHeight(-13.2, 4.6), 4.6], rot: 1.7, scale: 2.05 },
      { pos: [10.4, sampleTerrainHeight(10.4, -17.2), -17.2], rot: 2.9, scale: 2.15 },
      { pos: [-5.6, sampleTerrainHeight(-5.6, -3.5), -3.5], rot: 1.5, scale: 1.95 },
    ];
    const keepRatio = profile.vegetationDensity;
    return {
      canopyTrees: canopyTrees.slice(0, Math.max(12, Math.round(canopyTrees.length * Math.min(1, keepRatio + 0.15)))),
      palms: palms.slice(0, Math.max(6, Math.round(palms.length * keepRatio))),
      boulders: boulders.slice(0, Math.max(6, Math.round(boulders.length * keepRatio))),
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

  useFrame(({ clock }, delta) => {
    const dt = Math.min(0.05, delta);
    waterfallMap.offset.y = (waterfallMap.offset.y + dt * 0.65) % 1;
    if (streamRef.current && profile.waterShimmer) {
      const mat = streamRef.current.material as THREE.MeshStandardMaterial;
      mat.emissiveIntensity = (springRestored ? 0.56 : 0.24) + Math.sin(clock.elapsedTime * 2.4) * 0.06;
    }
  });

  return (
    <group name="ForestEnvironment_V4">
      <BrazilSkyDome />
      <primitive object={envScene} />

      {/* Ref 04 & 05: Lagoa e riacho turquesa cristalino + cachoeiras animadas em camadas */}
      <mesh
        ref={streamRef}
        position={[11.2, -0.26, 2.0]}
        rotation={[-Math.PI / 2, 0, -0.08]}
        receiveShadow={profile.shadows}
      >
        <planeGeometry args={[6.2, 26.5]} />
        <meshStandardMaterial
          color={springRestored ? '#24ece0' : '#28b8b8'}
          emissive={springRestored ? '#14b8a6' : '#0e7490'}
          emissiveIntensity={springRestored ? 0.52 : 0.24}
          roughness={0.07}
          metalness={0.18}
          transparent
          opacity={0.88}
        />
      </mesh>
      {/* Cachoeira principal sob a ponte de pedra leste (Ref 05!) */}
      <mesh position={[11.4, 2.6, -10.1]} rotation={[0.14, -0.18, 0]}>
        <planeGeometry args={[4.2, 6.8]} />
        <meshStandardMaterial
          map={waterfallMap}
          color={springRestored ? '#c2fffb' : '#b2f5f2'}
          emissive={springRestored ? '#2dd4bf' : '#22a3a8'}
          emissiveIntensity={springRestored ? 0.55 : 0.28}
          roughness={0.12}
          transparent
          opacity={0.86}
          side={THREE.DoubleSide}
          depthWrite={false}
        />
      </mesh>
      {/* Segunda queda d'agua lateral na falesia leste */}
      <mesh position={[15.2, 4.4, -12.4]} rotation={[0.12, -0.24, 0]}>
        <planeGeometry args={[3.2, 7.6]} />
        <meshStandardMaterial
          map={waterfallMap}
          color="#d4fffd"
          emissive="#2dd4bf"
          emissiveIntensity={springRestored ? 0.52 : 0.26}
          roughness={0.12}
          transparent
          opacity={0.80}
          side={THREE.DoubleSide}
          depthWrite={false}
        />
      </mesh>
      {/* Cachoeiras gemeas monumentais da falesia do santuario norte (profundidade Ref 04 & 05!) */}
      <mesh position={[-5.2, 6.2, -35.8]} rotation={[0.08, 0.14, 0]}>
        <planeGeometry args={[4.4, 13.5]} />
        <meshStandardMaterial
          map={waterfallMap}
          color="#d8fffe"
          emissive="#38e8da"
          emissiveIntensity={0.34}
          roughness={0.14}
          transparent
          opacity={0.78}
          side={THREE.DoubleSide}
          depthWrite={false}
        />
      </mesh>
      <mesh position={[5.6, 6.0, -35.5]} rotation={[0.08, -0.16, 0]}>
        <planeGeometry args={[4.0, 12.8]} />
        <meshStandardMaterial
          map={waterfallMap}
          color="#d8fffe"
          emissive="#38e8da"
          emissiveIntensity={0.34}
          roughness={0.14}
          transparent
          opacity={0.76}
          side={THREE.DoubleSide}
          depthWrite={false}
        />
      </mesh>
      {/* Espuma suave de neblina na base da cachoeira */}
      <mesh position={[11.4, -0.12, -9.2]} rotation={[-Math.PI / 2, 0, 0]}>
        <circleGeometry args={[2.8, 24]} />
        <meshBasicMaterial color="#d4fffb" transparent opacity={0.36} depthWrite={false} />
      </mesh>

      {/* Floresta exuberante via THREE.InstancedMesh: arvores monumentais, palmeiras, rochas e flora CC0! */}
      <InstancedMultiMeshSpecies url={CORE_ASSETS.canopyTree} placements={botanicalPlacements.canopyTrees} profile={profile} castShadow />
      <InstancedMultiMeshSpecies url={CORE_ASSETS.palm} placements={botanicalPlacements.palms} profile={profile} castShadow />
      <InstancedMultiMeshSpecies url={CORE_ASSETS.boulder} placements={botanicalPlacements.boulders} profile={profile} castShadow={false} />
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
