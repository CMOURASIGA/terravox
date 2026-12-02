import { useAnimations, useGLTF, useTexture } from '@react-three/drei';
import { useFrame } from '@react-three/fiber';
import { useEffect, useMemo, useRef } from 'react';
import {
  Box3,
  Color,
  Group,
  LoopOnce,
  MathUtils,
  Mesh,
  MeshLambertMaterial,
  MeshStandardMaterial,
  SRGBColorSpace,
  Vector3,
} from 'three';
import { clone as cloneSkeleton } from 'three/addons/utils/SkeletonUtils.js';
import { PortalLight } from './PortalLight';
import { paintForest } from '../lib/forestMaterials';
import { forestHeight } from '../lib/forestNavigation';
import { BRAZIL_FOREST_RELICS } from '../lib/brazilRelics';
import type { ForestPosition } from './Forest3D';
import type { CombatFxEvent } from './ForestMagicFX';

/** Asset-driven scene. Requires licensed GLB files at the paths below. */
export const FOREST_V2_ASSETS = {
  explorer: '/assets/forest-v2/explorer.glb',
  environment: '/assets/forest-v2/environment.glb',
  portal: '/assets/forest-v2/portal.glb',
  spirit: '/assets/forest-v2/spirit.glb',
  guardian: '/assets/forest-v2/guardian.glb',
  shrine: '/assets/forest-v2/shrine.glb',
  relic: '/assets/forest-v2/relic.glb',
} as const;

/** Reviewed CC0 nature assets from Poly Haven. Reuse loaded geometry through cloned scene graphs. */
const NATURE = {
  fern: '/assets/forest-v2/nature/fern_02.glb',
  boulder: '/assets/forest-v2/nature/boulder_01.glb',
  moss: '/assets/forest-v2/nature/moss_01.glb',
  roots: '/assets/forest-v2/nature/pine_roots.glb',
} as const;

export type GuardianAnimState = 'vigil' | 'battle' | 'telegraph' | 'hit' | 'purify';

/** Normalize source GLBs into world units. Poly Haven exports have different axes,
 * scales and origin offsets; copying raw scene scale made vegetation enormous.
 * This component is shared by both the playable and cinematic forests.
 */
export function ForestNature() {
  const fern = useGLTF(NATURE.fern);
  const boulder = useGLTF(NATURE.boulder);
  const moss = useGLTF(NATURE.moss);
  const roots = useGLTF(NATURE.roots);
  const items = useMemo(() => {
    const source = [fern.scene, boulder.scene, moss.scene, roots.scene];
    const targetHeights = [0.85, 0.9, 0.18, 1.2];
    const prepared = source.map((scene, type) => {
      const model = scene.clone(true);
      model.updateMatrixWorld(true);
      const bounds = new Box3().setFromObject(model);
      const size = bounds.getSize(new Vector3());
      const center = bounds.getCenter(new Vector3());
      const maxDimension = Math.max(size.x, size.y, size.z);
      if (!Number.isFinite(maxDimension) || maxDimension < 0.0001) return null;
      const normalization = targetHeights[type] / maxDimension;
      const anchor = new Group();
      model.position.set(-center.x, -bounds.min.y, -center.z);
      model.scale.setScalar(normalization);
      model.position.multiplyScalar(normalization);
      model.traverse((child) => {
        if ('isMesh' in child && child.isMesh) {
          const mesh = child as Mesh;
          mesh.castShadow = type === 1 || type === 3;
          mesh.receiveShadow = true;
        }
      });
      anchor.add(model);
      return anchor;
    });
    return Array.from({ length: 64 }, (_, i) => {
      const type = i % 4;
      const z = -30 + ((i * 7.31) % 43);
      const side = i % 2 ? 1 : -1;
      const distance = 6.4 + ((i * 1.93) % 15);
      const x = side * distance;
      const sourceModel = prepared[type];
      if (!sourceModel) return null;
      const object = sourceModel.clone(true);
      const variation = 0.85 + (i % 5) * 0.075;
      return {
        id: i,
        object,
        position: [x, 0.02, z] as [number, number, number],
        rotation: (i * 2.399963) % (Math.PI * 2),
        scale: variation,
      };
    }).filter((item): item is NonNullable<typeof item> => item !== null);
  }, [fern.scene, boulder.scene, moss.scene, roots.scene]);
  return (
    <group>
      {items.map((item) => (
        <primitive
          key={item.id}
          object={item.object}
          position={item.position}
          rotation={[0, item.rotation, 0]}
          scale={item.scale}
        />
      ))}
    </group>
  );
}

/** Licensed stylized tree models replace procedural trees once the staging workflow
 * has committed all four GLBs. Geometry is centered and scaled to world units.
 */
export function StylizedForestTrees() {
  const trees = [
    useGLTF('/assets/forest-v2/stylized/tree1.glb'),
    useGLTF('/assets/forest-v2/stylized/tree2.glb'),
    useGLTF('/assets/forest-v2/stylized/tree3.glb'),
    useGLTF('/assets/forest-v2/stylized/bush.glb'),
  ];
  const instances = useMemo(() => {
    const prepared = trees.map((asset, index) => {
      const object = asset.scene.clone(true);
      object.updateMatrixWorld(true);
      const box = new Box3().setFromObject(object);
      const dimensions = box.getSize(new Vector3());
      const height = Math.max(dimensions.y, 0.001);
      const scale = (index === 3 ? 1.5 : 9.5) / height;
      const center = box.getCenter(new Vector3());
      const anchor = new Group();
      object.position.set(-center.x * scale, -box.min.y * scale, -center.z * scale);
      object.scale.setScalar(scale);
      anchor.add(object);
      object.traverse((child) => {
        if ('isMesh' in child && child.isMesh) {
          const mesh = child as Mesh;
          mesh.castShadow = true;
          mesh.receiveShadow = true;
        }
      });
      return anchor;
    });
    return Array.from({ length: 74 }, (_, i) => {
      const isBush = i % 5 === 0;
      const index = isBush ? 3 : i % 3;
      const side = i % 2 === 0 ? -1 : 1;
      const z = -32 + ((i * 7.113) % 47);
      const x = side * (isBush ? 6.6 + ((i * 2.3) % 12) : 9.2 + ((i * 1.71) % 18));
      return {
        object: prepared[index].clone(true),
        position: [x, 0, z] as [number, number, number],
        rotation: (i * 2.399963) % (Math.PI * 2),
        scale: 0.78 + (i % 6) * 0.09,
      };
    });
  }, [trees[0].scene, trees[1].scene, trees[2].scene, trees[3].scene]);
  return (
    <group>
      {instances.map((item, i) => (
        <primitive
          key={i}
          object={item.object}
          position={item.position}
          rotation={[0, item.rotation, 0]}
          scale={item.scale}
        />
      ))}
    </group>
  );
}

export function AnimatedExplorer({ position, moving, sprinting, interacting }: ActorProps) {
  const root = useRef<Group>(null);
  const last = useRef(new Vector3(position.x, 0, position.z));
  const { scene, animations } = useGLTF(FOREST_V2_ASSETS.explorer);
  const model = useMemo(() => {
    const rig = cloneSkeleton(scene);
    rig.updateMatrixWorld(true);
    const bounds = new Box3().setFromObject(rig);
    const size = bounds.getSize(new Vector3());
    const center = bounds.getCenter(new Vector3());
    const height = Math.max(size.y, 0.001);
    const scale = 2.2 / height;
    const normalized = new Group();
    rig.position.set(-center.x, -bounds.min.y, -center.z);
    normalized.scale.setScalar(scale);
    normalized.add(rig);
    rig.traverse((child) => {
      if ('isMesh' in child && child.isMesh) {
        const mesh = child as Mesh;
        mesh.castShadow = true;
        mesh.receiveShadow = true;
        const materials = Array.isArray(mesh.material) ? mesh.material : [mesh.material];
        materials.forEach((mat) => {
          if (mat instanceof MeshStandardMaterial) {
            // Subtle warm lift so Iara's face and woven mantle stay readable in dappled forest shade
            if (mat.name === 'Face') {
              mat.roughness = 0.68;
              mat.emissive = new Color('#24150d');
              mat.emissiveIntensity = 0.22;
            } else if (mat.name === 'Manto') {
              mat.roughness = 0.78;
              mat.emissive = new Color('#0e201b');
              mat.emissiveIntensity = 0.14;
            }
          }
        });
      }
    });
    return normalized;
  }, [scene]);
  const { actions } = useAnimations(animations, model);
  useEffect(() => {
    const selected = interacting
      ? actions.Interact
      : sprinting
        ? actions.Run
        : moving
          ? actions.Walking
          : actions.Idle;
    if (!selected) return;
    selected.enabled = true;
    if (interacting) {
      selected.setLoop(LoopOnce, 1);
      selected.clampWhenFinished = true;
    }
    selected.reset().fadeIn(0.22).play();
    return () => {
      selected.fadeOut(0.22);
    };
  }, [actions, moving, sprinting, interacting]);
  useFrame((_, delta) => {
    if (!root.current) return;
    const next = new Vector3(position.x, forestHeight(position.x, position.z), position.z);
    const direction = next.clone().sub(last.current);
    direction.y = 0;
    if (direction.lengthSq() > 0.00001) {
      const heading = Math.atan2(direction.x, direction.z);
      const diff = Math.atan2(
        Math.sin(heading - root.current.rotation.y),
        Math.cos(heading - root.current.rotation.y),
      );
      root.current.rotation.y += diff * Math.min(1, delta * 9);
    }
    root.current.position.lerp(next, Math.min(1, delta * 12));
    last.current.copy(next);
  });
  return (
    <group ref={root} position={[position.x, forestHeight(position.x, position.z), position.z]} rotation={[0, 0.48, 0]}>
      <primitive object={model} />
    </group>
  );
}

function Companion({
  position,
  active,
  guideTarget,
  pulseBoost,
  combatEvent,
}: {
  position: ForestPosition;
  active: boolean;
  guideTarget?: ForestPosition;
  pulseBoost: number;
  combatEvent?: CombatFxEvent | null;
}) {
  const { scene, animations } = useGLTF(FOREST_V2_ASSETS.spirit);
  const root = useRef<Group>(null);
  const model = useMemo(() => scene.clone(true), [scene]);
  const { actions } = useAnimations(animations, model);
  const diveTimer = useRef(0);
  const lastEventId = useRef(0);

  useEffect(() => {
    const idle = actions.idle;
    if (!idle) return;
    idle.reset().play();
    return () => {
      idle.stop();
    };
  }, [actions]);

  useFrame(({ clock }, delta) => {
    if (!root.current) return;
    if (combatEvent && combatEvent.id !== lastEventId.current) {
      lastEventId.current = combatEvent.id;
      if (combatEvent.kind === 'attack' || combatEvent.kind === 'purify') {
        diveTimer.current = 1.1;
      }
    }
    if (diveTimer.current > 0) diveTimer.current = Math.max(0, diveTimer.current - delta);

    const t = clock.elapsedTime;
    const baseY = forestHeight(position.x, position.z);
    let destX = position.x + 1.05 + Math.sin(t * 1.15) * 0.28;
    let destY = baseY + 1.62 + Math.sin(t * 2.3) * 0.18;
    let destZ = active ? -23.2 : position.z - 0.72 + Math.cos(t * 0.9) * 0.16;

    // When Spirit Pulse is triggered, Beija-luz darts forward toward the next Shrine/Guardian to guide Iara!
    if (pulseBoost > 0.25 && guideTarget) {
      const toTargetX = guideTarget.x - position.x;
      const toTargetZ = guideTarget.z - position.z;
      const dist = Math.hypot(toTargetX, toTargetZ);
      if (dist > 0.5) {
        const lead = Math.min(3.4, dist * 0.45);
        destX = position.x + (toTargetX / dist) * lead + Math.sin(t * 6) * 0.35;
        destZ = position.z + (toTargetZ / dist) * lead;
        destY = forestHeight(destX, destZ) + 2.0 + Math.sin(t * 5) * 0.25;
      }
    }

    // Swoop forward during Knowledge Attack
    if (diveTimer.current > 0 && combatEvent) {
      const p = 1 - diveTimer.current / 1.1;
      const arc = Math.sin(p * Math.PI);
      destX = MathUtils.lerp(position.x + 0.9, combatEvent.to.x, arc * 0.72);
      destZ = MathUtils.lerp(position.z - 0.6, combatEvent.to.z, arc * 0.72);
      destY = forestHeight(destX, destZ) + 1.7 + arc * 1.0;
    }

    root.current.position.lerp(new Vector3(destX, destY, destZ), Math.min(1, delta * 3.8));
    root.current.rotation.y = MathUtils.damp(
      root.current.rotation.y,
      (active ? 0 : -1.05) + Math.sin(t * 0.9) * 0.32,
      3.5,
      delta,
    );
  });

  return (
    <group ref={root} position={[position.x + 1.05, forestHeight(position.x, position.z) + 1.62, position.z - 0.7]}>
      <primitive object={model} />
      <mesh scale={0.42 + pulseBoost * 0.25}>
        <sphereGeometry args={[0.5, 10, 8]} />
        <meshBasicMaterial color="#8cffea" transparent opacity={0.18 + pulseBoost * 0.16} depthWrite={false} />
      </mesh>
    </group>
  );
}

/**
 * Original 3D Guardião das Raízes (guardian.glb) standing vigil before the Portal das Águas.
 * Plays Idle, Telegraph, Hit, and Purify animations and shifts emissive rune color by boss phase.
 */
function ForestGuardian({
  visible,
  bossActive,
  bossHp,
  animState,
  awake,
}: {
  visible: boolean;
  bossActive: boolean;
  bossHp: number;
  animState: GuardianAnimState;
  awake: boolean;
}) {
  const { scene, animations } = useGLTF(FOREST_V2_ASSETS.guardian);
  const root = useRef<Group>(null);
  const runeMatRef = useRef<MeshLambertMaterial | null>(null);

  const model = useMemo(() => {
    const rig = cloneSkeleton(scene);
    rig.traverse((child) => {
      if ('isMesh' in child && child.isMesh) {
        const mesh = child as Mesh;
        mesh.castShadow = true;
        mesh.receiveShadow = true;
        if (mesh.material instanceof MeshStandardMaterial) {
          const orig = mesh.material;
          const lambert = new MeshLambertMaterial({
            color: orig.color,
            vertexColors: orig.vertexColors,
            emissive: orig.emissive,
            emissiveIntensity: orig.name === 'Guardian_Runes' ? 2.2 : 0,
          });
          lambert.name = orig.name;
          mesh.material = lambert;
          if (orig.name === 'Guardian_Runes') {
            runeMatRef.current = lambert;
          }
        }
      }
    });
    return rig;
  }, [scene]);

  const { actions } = useAnimations(animations, model);

  useEffect(() => {
    if (!awake) return;
    const clipName =
      animState === 'telegraph'
        ? 'Telegraph'
        : animState === 'hit'
          ? 'Hit'
          : animState === 'purify'
            ? 'Purify'
            : 'Idle';
    const action = actions[clipName] ?? actions.Idle;
    if (!action) return;
    action.enabled = true;
    if (clipName === 'Hit' || clipName === 'Telegraph' || clipName === 'Purify') {
      action.setLoop(LoopOnce, 1);
      action.clampWhenFinished = clipName === 'Purify';
    }
    action.reset().fadeIn(0.2).play();
    return () => {
      action.fadeOut(0.2);
    };
  }, [actions, animState, awake]);

  useFrame(({ clock }, delta) => {
    if (!root.current) return;
    const t = clock.elapsedTime;
    const baseY = forestHeight(0, -22.4);
    const scaleGoal = animState === 'purify' ? 0.01 : bossActive ? 1.04 : 0.86;
    const nextScale = MathUtils.damp(root.current.scale.x, scaleGoal, 2.2, delta);
    root.current.scale.setScalar(nextScale);
    root.current.position.y = baseY + (bossActive ? 0.12 + Math.sin(t * 1.4) * 0.08 : 0.04);

    if (runeMatRef.current) {
      const phase2 = bossActive && bossHp <= 50 && bossHp > 0;
      const targetColor =
        animState === 'hit'
          ? '#fff6cc'
          : animState === 'telegraph'
            ? '#ff4d38'
            : animState === 'purify'
              ? '#ffe47a'
              : phase2
                ? '#ff9338'
                : '#46f5d4';
      runeMatRef.current.emissive.lerp(new Color(targetColor), Math.min(1, delta * 5));
      runeMatRef.current.color.lerp(new Color(targetColor), Math.min(1, delta * 5));
      runeMatRef.current.emissiveIntensity =
        animState === 'hit' ? 3.8 : animState === 'telegraph' ? 3.5 : phase2 ? 2.8 : 2.1;
    }
  });

  if (!visible) return null;

  return (
    <group ref={root} position={[0, forestHeight(0, -22.4), -22.4]}>
      <primitive object={model} />
    </group>
  );
}

/**
 * Original 3D Marco do Saber (shrine.glb) replacing the raw primitive checkpoint marker.
 * Renders the active checkpoint shrine (golden beacon) and purified past shrines (serene emerald).
 */
function KnowledgeShrineInstance({
  position,
  status,
  pulseBoost,
}: {
  position: ForestPosition;
  status: 'active' | 'purified';
  pulseBoost: number;
}) {
  const { scene } = useGLTF(FOREST_V2_ASSETS.shrine);
  const crystalMat = useRef<MeshLambertMaterial | null>(null);
  const crystalObj = useRef<import('three').Object3D | null>(null);
  const model = useMemo(() => {
    const cloned = scene.clone(true);
    cloned.traverse((child) => {
      if (child.name === 'Cristal_do_Saber') {
        crystalObj.current = child;
      }
      if ('isMesh' in child && child.isMesh) {
        const mesh = child as Mesh;
        mesh.castShadow = true;
        mesh.receiveShadow = true;
        if (mesh.material instanceof MeshStandardMaterial) {
          const orig = mesh.material;
          const lambert = new MeshLambertMaterial({
            color: orig.color,
            vertexColors: orig.vertexColors,
            emissive: orig.emissive,
            emissiveIntensity: orig.name === 'Shrine_Crystal' ? 2.4 : orig.name === 'Shrine_Gold' ? 0.9 : 0,
          });
          lambert.name = orig.name;
          mesh.material = lambert;
          if (orig.name === 'Shrine_Crystal') {
            crystalMat.current = lambert;
          }
        }
      }
    });
    return cloned;
  }, [scene]);

  useFrame(({ clock }) => {
    const t = clock.elapsedTime;
    if (crystalObj.current && status === 'active') {
      crystalObj.current.position.y = 1.68 + Math.sin(t * 2.4) * 0.08;
      crystalObj.current.rotation.y = t * 1.1;
    }
    if (!crystalMat.current) return;
    if (status === 'active') {
      crystalMat.current.color.set('#ffe284');
      crystalMat.current.emissive.set('#ffba38');
      crystalMat.current.emissiveIntensity = 2.2 + Math.sin(t * 3.2) * 0.55 + pulseBoost * 1.6;
    } else {
      crystalMat.current.color.set('#80ffe4');
      crystalMat.current.emissive.set('#2ee0b8');
      crystalMat.current.emissiveIntensity = 1.55;
    }
  });

  const y = forestHeight(position.x, position.z);
  return (
    <group position={[position.x, y, position.z]} scale={status === 'active' ? 1.0 : 0.78}>
      <primitive object={model} />
    </group>
  );
}

/**
 * Collectible Sementes de Luz (relic.glb) nestled off the Atlantic Forest trail.
 * Uses a single shared useFrame bob/spin loop and lightweight Lambert materials.
 */
function ForestRelicsLayer({
  discoveredRelics,
  pulseBoost,
}: {
  discoveredRelics: string[];
  pulseBoost: number;
}) {
  const { scene } = useGLTF(FOREST_V2_ASSETS.relic);
  const groupRef = useRef<Group>(null);

  const preparedTemplate = useMemo(() => {
    const tpl = scene.clone(true);
    tpl.traverse((child) => {
      if ('isMesh' in child && child.isMesh) {
        const mesh = child as Mesh;
        if (mesh.material instanceof MeshStandardMaterial) {
          const orig = mesh.material;
          mesh.material = new MeshLambertMaterial({
            color: orig.color,
            vertexColors: orig.vertexColors,
            emissive: orig.name === 'Relic_Seed' ? new Color('#4ef5d6') : new Color('#000000'),
            emissiveIntensity: orig.name === 'Relic_Seed' ? 2.4 : 0,
          });
        }
      }
    });
    return tpl;
  }, [scene]);

  const items = useMemo(
    () =>
      BRAZIL_FOREST_RELICS.filter((relic) => !discoveredRelics.includes(relic.id)).map((relic, idx) => ({
        relic,
        object: preparedTemplate.clone(true),
        baseY: forestHeight(relic.x, relic.z) + 0.35,
        phase: idx * 1.37,
      })),
    [discoveredRelics, preparedTemplate],
  );

  useFrame(({ clock }) => {
    if (!groupRef.current) return;
    const t = clock.elapsedTime;
    groupRef.current.children.forEach((child, idx) => {
      const item = items[idx];
      if (!item) return;
      child.position.y = item.baseY + Math.sin(t * 2.1 + item.phase) * 0.09;
      child.rotation.y = t * 1.2 + item.phase;
    });
  });

  return (
    <group ref={groupRef}>
      {items.map((item) => (
        <group
          key={item.relic.id}
          position={[item.relic.x, item.baseY, item.relic.z]}
          scale={1.1 + pulseBoost * 0.22}
        >
          <primitive object={item.object} />
        </group>
      ))}
    </group>
  );
}

type ActorProps = { position: ForestPosition; moving: boolean; sprinting?: boolean; interacting?: boolean };
type RegionProps = ActorProps & {
  active: boolean;
  onNavigate: (p: ForestPosition) => void;
  checkpoint?: ForestPosition;
  completedCheckpoints?: ForestPosition[];
  showGuardian?: boolean;
  bossActive?: boolean;
  bossHp?: number;
  guardianAnim?: GuardianAnimState;
  pulseBoost?: number;
  combatEvent?: CombatFxEvent | null;
  discoveredRelics?: string[];
};

export function ForestCinematicAssets({
  active,
  onNavigate,
  checkpoint,
  completedCheckpoints = [],
  showGuardian = false,
  bossActive = false,
  bossHp = 100,
  guardianAnim = 'vigil',
  pulseBoost = 0,
  combatEvent = null,
  discoveredRelics = [],
  ...actor
}: RegionProps) {
  const environment = useGLTF(FOREST_V2_ASSETS.environment);
  const soil = useTexture('/assets/forest-v2/solo.webp');
  const atlas = useTexture('/assets/forest-v2/materiais.webp');
  const distance = useTexture('/assets/forest-v2/mata-distante.webp');
  distance.colorSpace = SRGBColorSpace;
  const terrain = useMemo(() => paintForest(environment.scene.clone(true), soil, atlas), [environment.scene, soil, atlas]);
  useEffect(
    () => () =>
      terrain.traverse((node) => {
        if (node instanceof Mesh) node.material.dispose();
      }),
    [terrain],
  );
  const portal = useGLTF(FOREST_V2_ASSETS.portal);
  const guideTarget = checkpoint ?? { x: 0, z: -24 };

  return (
    <>
      <mesh position={[0, 12, -61]}>
        <planeGeometry args={[164, 53]} />
        <meshBasicMaterial map={distance} fog={false} toneMapped={false} />
      </mesh>
      <primitive
        object={terrain}
        onPointerDown={(event: import('@react-three/fiber').ThreeEvent<PointerEvent>) => {
          if (event.object.name === 'Terra_e_trilha') {
            event.stopPropagation();
            onNavigate({ x: event.point.x, z: event.point.z });
          }
        }}
      />
      <group position={[0, 0, -24]}>
        <primitive object={portal.scene} />
        <PortalLight active={active} />
      </group>
      {completedCheckpoints.slice(-3).map((pt, index) => (
        <KnowledgeShrineInstance
          key={`done-${pt.z}`}
          position={{ x: pt.x + (index % 2 === 0 ? -2.35 : 2.35), z: pt.z }}
          status="purified"
          pulseBoost={pulseBoost}
        />
      ))}
      {checkpoint && !bossActive && (
        <KnowledgeShrineInstance
          position={{ x: checkpoint.x + 1.25, z: checkpoint.z }}
          status="active"
          pulseBoost={pulseBoost}
        />
      )}
      {showGuardian && (
        <ForestGuardian
          visible
          bossActive={bossActive}
          bossHp={bossHp}
          animState={guardianAnim}
          awake={bossActive || actor.position.z <= -10}
        />
      )}
      <ForestRelicsLayer discoveredRelics={discoveredRelics} pulseBoost={pulseBoost} />
      <AnimatedExplorer {...actor} />
      <Companion
        position={actor.position}
        active={active}
        guideTarget={guideTarget}
        pulseBoost={pulseBoost}
        combatEvent={combatEvent}
      />
    </>
  );
}
