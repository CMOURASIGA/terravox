/// <reference types="vite/client" />
import { MutableRefObject, Suspense, useEffect, useMemo, useRef, useState } from 'react';
import { Canvas, useFrame, useThree } from '@react-three/fiber';
import * as THREE from 'three';
import { AdventureSnapshot, GraphicsProfileId, Vec3 } from '../game/types';
import { GRAPHICS_PROFILES, GraphicsProfileConfig } from '../game/graphicsProfiles';
import {
  GUARDIAN_HOME,
  PORTAL_POSITION,
  getActiveEcologyClues,
  getActiveFocusSitePosition,
  getActiveKnowledgeShrines,
  getActivePlayerSpawn,
  getActiveTerritory,
  getActiveWorldRelics,
  getZoneNameAt,
  sampleTerrainHeight,
  setActiveTerritory,
} from '../game/worldData';
import type { TerritoryManifest } from '../game/territories/types';
import { getTerritoryGameplayCopy } from '../game/territories/territoryMessages';
import {
  CharacterControllerState,
  createCharacterState,
  stepCharacterController,
  triggerCharacterAction,
} from '../game/characterController';
import {
  CameraState,
  createCameraState,
  stepCameraController,
  triggerCameraShake,
} from '../game/cameraController';
import {
  CombatPlayerStats,
  createCombatStats,
  healPlayer,
  stepCombatEngine,
} from '../game/combatEngine';
import { GuardianState, createGuardianState } from '../game/guardianAI';
import {
  CompanionState,
  createCompanionState,
  stepCompanionAI,
  triggerCompanionAssist,
  triggerCompanionCelebrate,
} from '../game/companionAI';
import {
  LearningProgressState,
  createLearningProgress,
  findNearestInteractivePrompt,
  resolveCurrentObjective,
} from '../game/learningSystem';
import {
  BeijaLuzCompanionV2,
  CompromisedSpringV2,
  EcologyCluesLayerV2,
  ForestEnvironmentV2,
  GuardianBossV2,
  IaraCharacterV2,
  KnowledgeShrinesLayerV2,
  PortalOfWatersV2,
  WorldRelicsLayerV2,
} from './ForestCinematicAssets';
import {
  ActiveMagicVisual,
  AtlanticFirefliesV2,
  CanopySunbeamsV2,
  RealTimeCombatFXV2,
} from './ForestMagicFX';
import { forestAudio } from '../lib/forestAudio';
import type { TerritoryAdventureState } from '../lib/progressRepository';

export interface ForestWorldBridge {
  triggerAction: (action: 'melee' | 'magic' | 'dodge' | 'jump' | 'interact' | 'lockon') => void;
  setTouchMove: (x: number, z: number) => void;
  completeShrine: (shrineId: string) => void;
}

export interface Forest3DProps {
  territoryId?: string;
  profileId: GraphicsProfileId;
  cameraSensitivity: number;
  reducedMotion: boolean;
  paused: boolean;
  initialAdventure?: Partial<TerritoryAdventureState>;
  bridgeRef: MutableRefObject<ForestWorldBridge | null>;
  onSnapshot: (snapshot: AdventureSnapshot) => void;
  onDiscovery: (title: string, body: string, accent: 'emerald' | 'cyan' | 'amber') => void;
  onOpenShrineChallenge: (shrineId: string, questionIndex: number, name: string, topic: string) => void;
  onPersistAdventure: (state: TerritoryAdventureState) => void;
  onAdventureComplete: () => void;
}

interface SimulationRefs {
  player: CharacterControllerState;
  camera: CameraState;
  combat: CombatPlayerStats;
  guardian: GuardianState;
  companion: CompanionState;
  learning: LearningProgressState;
  fxList: ActiveMagicVisual[];
}

function ForestLightingAndAtmosphere({
  profile,
  portalAwakened,
  manifest,
}: {
  profile: GraphicsProfileConfig;
  portalAwakened: boolean;
  manifest: TerritoryManifest;
}) {
  const skyColor = manifest.skyColor;
  const fogColor = manifest.fogColor;
  const sunIntensity = portalAwakened ? manifest.sunIntensity * 1.08 : manifest.sunIntensity;

  return (
    <>
      <color attach="background" args={[skyColor]} />
      <fogExp2 attach="fog" args={[fogColor, manifest.fogDensity * profile.fogDensityScale]} />
      <ambientLight intensity={0.48} color={manifest.hemiSky} />
      <hemisphereLight
        args={[manifest.hemiSky, manifest.hemiGround, profile.id === 'cinematic' ? 1.35 : 1.22]}
      />
      <directionalLight
        position={manifest.sunPosition}
        intensity={sunIntensity}
        color={manifest.sunColor}
        castShadow={profile.shadows}
        shadow-mapSize={[profile.shadowMapSize, profile.shadowMapSize]}
        shadow-camera-left={-36}
        shadow-camera-right={36}
        shadow-camera-top={36}
        shadow-camera-bottom={-36}
        shadow-camera-near={4}
        shadow-camera-far={95}
        shadow-bias={-0.0005}
      />
      <directionalLight position={[-18, 14, -22]} intensity={0.85} color={manifest.accentColor} />
    </>
  );
}

function ForestSimulationScene({
  manifest,
  profile,
  cameraSensitivity,
  reducedMotion,
  paused,
  initialAdventure,
  bridgeRef,
  onSnapshot,
  onDiscovery,
  onOpenShrineChallenge,
  onPersistAdventure,
  onAdventureComplete,
}: {
  manifest: TerritoryManifest;
  profile: GraphicsProfileConfig;
  cameraSensitivity: number;
  reducedMotion: boolean;
  paused: boolean;
  initialAdventure?: Partial<TerritoryAdventureState>;
  bridgeRef: MutableRefObject<ForestWorldBridge | null>;
  onSnapshot: (snapshot: AdventureSnapshot) => void;
  onDiscovery: (title: string, body: string, accent: 'emerald' | 'cyan' | 'amber') => void;
  onOpenShrineChallenge: (shrineId: string, questionIndex: number, name: string, topic: string) => void;
  onPersistAdventure: (state: TerritoryAdventureState) => void;
  onAdventureComplete: () => void;
}) {
  const { camera, gl } = useThree();
  const [worldVisuals, setWorldVisuals] = useState({
    discoveredClues: initialAdventure?.discoveredClues || [],
    springRestored: Boolean(initialAdventure?.springRestored),
    completedShrines: initialAdventure?.completedShrines || [],
    discoveredRelics: initialAdventure?.discoveredRelics || [],
    portalAwakened: Boolean(initialAdventure?.portalAwakened || initialAdventure?.guardianPurified),
  });

  const simRef = useRef<SimulationRefs | null>(null);
  if (!simRef.current) {
    setActiveTerritory(manifest.id);
    const player = createCharacterState(getActivePlayerSpawn());
    const cam = createCameraState(player.position);
    const combat = createCombatStats();
    const guardian = createGuardianState();
    const learning = createLearningProgress({
      discoveredClues: initialAdventure?.discoveredClues || [],
      springRestored: Boolean(initialAdventure?.springRestored),
      completedShrines: initialAdventure?.completedShrines || [],
      discoveredRelics: initialAdventure?.discoveredRelics || [],
      portalAwakened: Boolean(initialAdventure?.portalAwakened || initialAdventure?.guardianPurified),
    });
    combat.waterPulseUnlocked = learning.springRestored;
    combat.relicBonusMultiplier = 1 + learning.discoveredRelics.length * 0.1;
    if (initialAdventure?.guardianPurified) {
      guardian.purified = true;
      guardian.hp = 0;
      guardian.state = 'Purify';
    }
    simRef.current = {
      player,
      camera: cam,
      combat,
      guardian,
      companion: createCompanionState(player.position),
      learning,
      fxList: [],
    };
  }

  const playerRef = useRef(simRef.current.player);
  const guardianRef = useRef(simRef.current.guardian);
  const companionRef = useRef(simRef.current.companion);
  const fxListRef = useRef(simRef.current.fxList);

  const keysRef = useRef<Set<string>>(new Set());
  const pendingRef = useRef({
    jump: false,
    dodge: false,
    melee: false,
    magic: false,
    interact: false,
    recenter: false,
    deltaYaw: 0,
    deltaPitch: 0,
    deltaZoom: 0,
    touchMoveX: 0,
    touchMoveZ: 0,
  });
  const dragRef = useRef({ active: false, lastX: 0, lastY: 0, movedPx: 0 });
  const hudThrottleRef = useRef(0);
  const lastAudioModeRef = useRef<'explore' | 'boss'>('explore');

  const syncWorldVisuals = () => {
    const s = simRef.current!;
    setWorldVisuals({
      discoveredClues: [...s.learning.discoveredClues],
      springRestored: s.learning.springRestored,
      completedShrines: [...s.learning.completedShrines],
      discoveredRelics: [...s.learning.discoveredRelics],
      portalAwakened: s.learning.portalAwakened,
    });
    onPersistAdventure({
      discoveredClues: [...s.learning.discoveredClues],
      springRestored: s.learning.springRestored,
      completedShrines: [...s.learning.completedShrines],
      discoveredRelics: [...s.learning.discoveredRelics],
      guardianPurified: s.guardian.purified,
      portalAwakened: s.learning.portalAwakened,
    });
  };

  const handleInteraction = () => {
    const s = simRef.current!;
    const prompt = findNearestInteractivePrompt(s.player.position, s.learning, s.guardian.purified);
    if (!prompt) return;

    triggerCharacterAction(s.player, 'Interact', 0.45);
    forestAudio.unlockAndStart(s.guardian.active ? 'boss' : 'explore');

    const clues = getActiveEcologyClues();
    const shrines = getActiveKnowledgeShrines();
    const relics = getActiveWorldRelics();
    const focusPos = getActiveFocusSitePosition();

    if (prompt.kind === 'clue') {
      const clue = clues.find((c) => c.id === prompt.id);
      if (clue && !s.learning.discoveredClues.includes(clue.id)) {
        s.learning.discoveredClues.push(clue.id);
        forestAudio.playRelicPickup();
        triggerCompanionCelebrate(s.companion, `Beija-luz: ${clue.gameplayEffect}`);
        onDiscovery(clue.title, clue.summary, 'cyan');
        syncWorldVisuals();
      }
      return;
    }

    if (prompt.kind === 'spring') {
      if (s.learning.discoveredClues.length < clues.length) {
        onDiscovery(
          manifest.focusSiteName,
          `Investigue as ${clues.length - s.learning.discoveredClues.length} pistas restantes ao redor para restaurar o equilíbrio.`,
          'amber'
        );
        return;
      }
      if (!s.learning.springRestored) {
        s.learning.springRestored = true;
        s.combat.waterPulseUnlocked = true;
        healPlayer(s.combat, s.combat.maxHp);
        s.combat.energy = s.combat.maxEnergy;
        s.fxList.push({
          kind: 'water_pulse',
          position: { ...focusPos },
          yaw: 0,
          maxRadius: 7.5,
          age: 0,
          duration: 0.95,
        });
        forestAudio.playSpringRestore();
        triggerCompanionCelebrate(
          s.companion,
          `${manifest.abilityName} (Q) despertado! Use-o para estilhaçar o escudo de ${manifest.guardian.name}.`
        );
        onDiscovery(
          `${manifest.focusSiteName} Restaurado · ${manifest.abilityName} Desbloqueado!`,
          `Pressione Q (ou Clique Dir.) para lançar ${manifest.abilityName} em combate e quebrar o escudo de ${manifest.guardian.name}!`,
          'emerald'
        );
        syncWorldVisuals();
      }
      return;
    }

    if (prompt.kind === 'shrine') {
      const shrine = shrines.find((k) => k.id === prompt.id);
      if (shrine && !s.learning.completedShrines.includes(shrine.id)) {
        forestAudio.playUiTick();
        onOpenShrineChallenge(shrine.id, shrine.questionIndex, shrine.name, shrine.topic);
      }
      return;
    }

    if (prompt.kind === 'relic') {
      const relic = relics.find((r) => r.id === prompt.id);
      if (relic && !s.learning.discoveredRelics.includes(relic.id)) {
        s.learning.discoveredRelics.push(relic.id);
        s.combat.relicBonusMultiplier = 1 + s.learning.discoveredRelics.length * 0.1;
        forestAudio.playRelicPickup();
        triggerCompanionCelebrate(s.companion, `Relíquia encontrada (${s.learning.discoveredRelics.length}/${relics.length})!`);
        onDiscovery(relic.name, relic.fact, 'emerald');
        syncWorldVisuals();
      }
      return;
    }

    if (prompt.kind === 'portal' && s.guardian.purified) {
      s.learning.portalAwakened = true;
      s.learning.adventureCompleted = true;
      triggerCharacterAction(s.player, 'Celebrate', 1.4);
      forestAudio.playPortalAwaken();
      syncWorldVisuals();
      onAdventureComplete();
    }
  };

  // Expose HUD & Shrine bridge
  useEffect(() => {
    bridgeRef.current = {
      triggerAction: (action) => {
        const s = simRef.current!;
        forestAudio.unlockAndStart(s.guardian.active ? 'boss' : 'explore');
        if (action === 'melee') pendingRef.current.melee = true;
        if (action === 'magic') pendingRef.current.magic = true;
        if (action === 'dodge') pendingRef.current.dodge = true;
        if (action === 'jump') pendingRef.current.jump = true;
        if (action === 'interact') handleInteraction();
        if (action === 'lockon') {
          s.camera.lockOn = !s.camera.lockOn;
        }
      },
      setTouchMove: (x, z) => {
        pendingRef.current.touchMoveX = x;
        pendingRef.current.touchMoveZ = z;
      },
      completeShrine: (shrineId) => {
        const s = simRef.current!;
        if (!s.learning.completedShrines.includes(shrineId)) {
          s.learning.completedShrines.push(shrineId);
          if (shrineId === 'shrine-saberes-ancestrais') {
            s.combat.maxHp += 15;
            s.combat.hp = s.combat.maxHp;
          } else {
            s.combat.maxEnergy += 15;
            s.combat.energy = s.combat.maxEnergy;
          }
          forestAudio.playRelicPickup();
          triggerCompanionCelebrate(s.companion, 'Sabedoria integrada! Energia ancestral ampliada.');
          syncWorldVisuals();
        }
      },
    };
  });

  // Keyboard, Mouse (360 drag + wheel + attack/magic) & Touch input listeners
  useEffect(() => {
    const dom = gl.domElement;

    const onKeyDown = (e: KeyboardEvent) => {
      if (paused) return;
      const key = e.key.toLowerCase();
      if (['arrowup', 'arrowdown', 'arrowleft', 'arrowright', ' '].includes(key)) {
        e.preventDefault();
      }
      keysRef.current.add(key);
      forestAudio.unlockAndStart(simRef.current?.guardian.active ? 'boss' : 'explore');

      if (key === ' ') pendingRef.current.jump = true;
      if (key === 'alt' || key === 'k' || key === 'c') pendingRef.current.dodge = true;
      if (key === 'f') pendingRef.current.melee = true;
      if (key === 'q') pendingRef.current.magic = true;
      if (key === 'e') pendingRef.current.interact = true;
      if (key === 'r' || key === 'home') pendingRef.current.recenter = true;
      if (key === 'tab') {
        e.preventDefault();
        if (simRef.current) simRef.current.camera.lockOn = !simRef.current.camera.lockOn;
      }
    };

    const onKeyUp = (e: KeyboardEvent) => {
      keysRef.current.delete(e.key.toLowerCase());
    };

    const onPointerDown = (e: PointerEvent) => {
      if (paused) return;
      forestAudio.unlockAndStart(simRef.current?.guardian.active ? 'boss' : 'explore');
      dragRef.current = { active: true, lastX: e.clientX, lastY: e.clientY, movedPx: 0 };
    };

    const onPointerMove = (e: PointerEvent) => {
      if (paused) return;
      if (document.pointerLockElement === dom) {
        pendingRef.current.deltaYaw -= e.movementX * 0.0042;
        pendingRef.current.deltaPitch += e.movementY * 0.0034;
        return;
      }
      if (!dragRef.current.active) return;
      const dx = e.clientX - dragRef.current.lastX;
      const dy = e.clientY - dragRef.current.lastY;
      dragRef.current.lastX = e.clientX;
      dragRef.current.lastY = e.clientY;
      dragRef.current.movedPx += Math.hypot(dx, dy);
      pendingRef.current.deltaYaw -= dx * 0.0062;
      pendingRef.current.deltaPitch += dy * 0.0048;
    };

    const onPointerUp = (e: PointerEvent) => {
      const wasClick = dragRef.current.active && dragRef.current.movedPx < 8;
      dragRef.current.active = false;
      if (paused || !wasClick) return;
      if (e.button === 0) pendingRef.current.melee = true;
      if (e.button === 2) pendingRef.current.magic = true;
    };

    const onWheel = (e: WheelEvent) => {
      if (paused) return;
      pendingRef.current.deltaZoom += Math.sign(e.deltaY) * 0.45;
    };

    const onContextMenu = (e: MouseEvent) => e.preventDefault();

    window.addEventListener('keydown', onKeyDown);
    window.addEventListener('keyup', onKeyUp);
    dom.addEventListener('pointerdown', onPointerDown);
    window.addEventListener('pointermove', onPointerMove);
    window.addEventListener('pointerup', onPointerUp);
    dom.addEventListener('wheel', onWheel, { passive: true });
    dom.addEventListener('contextmenu', onContextMenu);

    return () => {
      window.removeEventListener('keydown', onKeyDown);
      window.removeEventListener('keyup', onKeyUp);
      dom.removeEventListener('pointerdown', onPointerDown);
      window.removeEventListener('pointermove', onPointerMove);
      window.removeEventListener('pointerup', onPointerUp);
      dom.removeEventListener('wheel', onWheel);
      dom.removeEventListener('contextmenu', onContextMenu);
    };
  }, [gl.domElement, paused]);

  // Ponte interna de QA (NC-V3-001: estritamente DEV; eliminada em tempo de build na producao mesmo com ?qa=1!)
  useEffect(() => {
    if (!import.meta.env.DEV) return;
    const win = window as unknown as Record<string, unknown>;
    win.__terravoxV2 = {
      getState: () => {
        const s = simRef.current!;
        return {
          player: { ...s.player.position, yaw: s.player.facingYaw, state: s.player.actionState, grounded: s.player.grounded },
          camera: { yaw: s.camera.yaw, pitch: s.camera.pitch, distance: s.camera.currentDistance },
          combat: { ...s.combat },
          guardian: {
            hp: s.guardian.hp,
            maxHp: s.guardian.maxHp,
            phase: s.guardian.phase,
            state: s.guardian.state,
            active: s.guardian.active,
            purified: s.guardian.purified,
            shieldActive: s.guardian.shieldActive,
            position: { ...s.guardian.position },
          },
          learning: { ...s.learning },
          zone: getZoneNameAt(s.player.position.x, s.player.position.z),
        };
      },
      rotateCamera: (dyaw: number, dpitch = 0, zoom = 0) => {
        pendingRef.current.deltaYaw += dyaw;
        pendingRef.current.deltaPitch += dpitch;
        pendingRef.current.deltaZoom += zoom;
      },
      setCameraAngles: (yaw: number, pitch: number, distance = 5.4) => {
        const s = simRef.current!;
        s.camera.lockOn = false;
        s.camera.yaw = yaw;
        s.camera.pitch = pitch;
        s.camera.distance = distance;
        s.camera.currentDistance = distance;
        const hd = Math.cos(pitch) * distance;
        s.camera.position = {
          x: s.player.position.x + Math.sin(yaw) * hd,
          y: s.player.position.y + 1.55 + Math.sin(pitch) * distance,
          z: s.player.position.z + Math.cos(yaw) * hd,
        };
        s.camera.lookAt = {
          x: s.player.position.x,
          y: s.player.position.y + 1.48,
          z: s.player.position.z,
        };
      },
      teleportPlayer: (x: number, z: number, facingYaw?: number) => {
        const s = simRef.current!;
        s.player.position = { x, y: sampleTerrainHeight(x, z), z };
        s.player.velocity = { x: 0, y: 0, z: 0 };
        if (typeof facingYaw === 'number') s.player.facingYaw = facingYaw;
      },
      triggerAction: (act: 'melee' | 'magic' | 'dodge' | 'jump' | 'interact' | 'lockon') => {
        bridgeRef.current?.triggerAction(act);
      },
      rendererInfo: () => ({
        drawCalls: gl.info.render.calls,
        triangles: gl.info.render.triangles,
        geometries: gl.info.memory.geometries,
        textures: gl.info.memory.textures,
        shadowsEnabled: gl.shadowMap.enabled,
      }),
      getWorldPoints: () => {
        const m = getActiveTerritory();
        return {
          territoryId: m.id,
          name: m.name,
          physicsMode: m.physicsMode,
          biomeKit: m.biomeKit,
          guardianArchetype: m.guardian.archetype,
          clues: m.clues.map((c) => ({ id: c.id, x: c.position.x, z: c.position.z })),
          focusSite: { x: m.focusSitePosition.x, z: m.focusSitePosition.z },
          shrines: m.shrines.map((s) => ({ id: s.id, x: s.position.x, z: s.position.z, answer: s.correctAnswer })),
          relics: m.relics.map((r) => ({ id: r.id, x: r.position.x, z: r.position.z })),
          guardianHome: { x: GUARDIAN_HOME.x, z: GUARDIAN_HOME.z },
          portal: { x: PORTAL_POSITION.x, z: PORTAL_POSITION.z },
        };
      },
    };
    return () => {
      delete win.__terravoxV2;
    };
  }, [gl, bridgeRef]);

  const prevPurifiedRef = useRef(simRef.current.guardian.purified);

  useFrame((_, delta) => {
    if (paused || !simRef.current) return;
    const s = simRef.current;
    const dt = Math.min(0.05, delta);
    const keys = keysRef.current;
    const pend = pendingRef.current;

    // 1. Leitura unificada Teclado + Toque + Gamepad API (Secoes 16 e 17)
    let moveX = pend.touchMoveX;
    let moveZ = pend.touchMoveZ;
    if (keys.has('a') || keys.has('arrowleft')) moveX -= 1;
    if (keys.has('d') || keys.has('arrowright')) moveX += 1;
    if (keys.has('w') || keys.has('arrowup')) moveZ += 1;
    if (keys.has('s') || keys.has('arrowdown')) moveZ -= 1;
    if (keys.has('[')) pend.deltaYaw += 1.9 * dt;
    if (keys.has(']')) pend.deltaYaw -= 1.9 * dt;

    const pads = typeof navigator !== 'undefined' && navigator.getGamepads ? navigator.getGamepads() : [];
    const gp = pads && pads[0];
    if (gp) {
      if (Math.abs(gp.axes[0] || 0) > 0.16) moveX += gp.axes[0];
      if (Math.abs(gp.axes[1] || 0) > 0.16) moveZ -= gp.axes[1];
      if (Math.abs(gp.axes[2] || 0) > 0.16) pend.deltaYaw -= gp.axes[2] * 2.4 * dt;
      if (Math.abs(gp.axes[3] || 0) > 0.16) pend.deltaPitch += gp.axes[3] * 1.8 * dt;
      if (gp.buttons[0]?.pressed) pend.jump = true;
      if (gp.buttons[1]?.pressed) pend.dodge = true;
      if (gp.buttons[2]?.pressed) pend.melee = true;
      if (gp.buttons[3]?.pressed) pend.magic = true;
    }

    if (pend.interact) {
      pend.interact = false;
      handleInteraction();
    }

    const dynamicBlockers =
      !s.guardian.purified
        ? [{ x: s.guardian.position.x, z: s.guardian.position.z, r: 1.45, kind: 'rock' as const }]
        : [];

    // 2. Controlador do Personagem (movimento relativo a camera, salto, esquiva, colisoes)
    const charStep = stepCharacterController(
      s.player,
      {
        moveX,
        moveZ,
        sprint: keys.has('shift'),
        jumpPressed: pend.jump,
        dodgePressed: pend.dodge,
        cameraYaw: s.camera.yaw,
      },
      dt,
      dynamicBlockers
    );
    pend.jump = false;
    pend.dodge = false;

    // Etapa 3.4: recuperacao segura caso o personagem atinja coordenadas invalidas ou queda fora do cenario
    if (
      !Number.isFinite(s.player.position.y) ||
      s.player.position.y < -6.0 ||
      Math.abs(s.player.position.x) > 34 ||
      s.player.position.z < -39 ||
      s.player.position.z > 27
    ) {
      const safeSpawn = getActivePlayerSpawn();
      s.player.position.x = safeSpawn.x;
      s.player.position.z = safeSpawn.z;
      s.player.position.y = sampleTerrainHeight(safeSpawn.x, safeSpawn.z) + 0.35;
      s.player.velocity.x = 0;
      s.player.velocity.y = 0;
      s.player.velocity.z = 0;
      s.player.grounded = true;
    }

    if (charStep.jumped) forestAudio.playJump();
    if (charStep.landed) forestAudio.playLand(charStep.surface);
    if (charStep.dodged) forestAudio.playDodge();
    if (charStep.footstep) forestAudio.playFootstep(s.player.horizontalSpeed > 5.0, charStep.surface);

    // 3. Motor de Combate em Tempo Real + IA Autonoma do Guardiao
    const combatEvents = stepCombatEngine(
      s.combat,
      s.player,
      s.guardian,
      { meleePressed: pend.melee, magicPressed: pend.magic },
      dt
    );
    pend.melee = false;
    pend.magic = false;

    for (const ev of combatEvents) {
      switch (ev.type) {
        case 'player_melee_swing':
          forestAudio.playStaffSwing(ev.comboStep || 1);
          s.fxList.push({
            kind: 'melee_arc',
            position: ev.position,
            yaw: s.player.facingYaw,
            maxRadius: 1.6,
            age: 0,
            duration: 0.24,
          });
          break;
        case 'player_melee_hit':
          forestAudio.playKnowledgeAttack();
          triggerCameraShake(s.camera, 0.08, 0.12);
          break;
        case 'player_magic_cast':
          forestAudio.playSpiritPulse();
          triggerCompanionAssist(s.companion);
          s.fxList.push({
            kind: 'water_pulse',
            position: ev.position,
            yaw: 0,
            maxRadius: ev.radius || 6.4,
            age: 0,
            duration: 0.65,
          });
          break;
        case 'player_magic_hit':
          triggerCameraShake(s.camera, 0.14, 0.18);
          break;
        case 'player_hit':
          forestAudio.playGuardianHit();
          triggerCameraShake(s.camera, 0.22, 0.24);
          break;
        case 'player_perfect_dodge':
          forestAudio.playRelicPickup();
          triggerCompanionCelebrate(s.companion, 'Esquiva perfeita! +16 Energia Espiritual');
          break;
        case 'guardian_awaken': {
          const copy = getTerritoryGameplayCopy(manifest);
          forestAudio.setMode('boss');
          lastAudioModeRef.current = 'boss';
          onDiscovery(copy.guardianAwakenTitle, copy.guardianAwakenBody, 'amber');
          break;
        }
        case 'guardian_phase_2': {
          const copy = getTerritoryGameplayCopy(manifest);
          forestAudio.playGuardianPhase2();
          triggerCameraShake(s.camera, 0.30, 0.35);
          onDiscovery(copy.guardianPhase2Title, copy.guardianPhase2Body, 'amber');
          break;
        }
        case 'guardian_shield_break':
          forestAudio.playShieldBreak();
          triggerCameraShake(s.camera, 0.24, 0.28);
          s.fxList.push({
            kind: 'shield_break',
            position: ev.position,
            yaw: 0,
            maxRadius: 6.2,
            age: 0,
            duration: 0.72,
          });
          break;
        case 'guardian_purified': {
          const copy = getTerritoryGameplayCopy(manifest);
          s.learning.portalAwakened = true;
          forestAudio.playVictory();
          forestAudio.setMode('explore');
          lastAudioModeRef.current = 'explore';
          s.fxList.push({
            kind: 'purify_burst',
            position: ev.position,
            yaw: 0,
            maxRadius: 11.5,
            age: 0,
            duration: 1.25,
          });
          triggerCompanionCelebrate(s.companion, copy.companionPurifiedHint);
          onDiscovery(copy.guardianPurifiedTitle, copy.guardianPurifiedBody, 'emerald');
          syncWorldVisuals();
          break;
        }
        default:
          break;
      }
    }

    if (s.guardian.purified !== prevPurifiedRef.current) {
      prevPurifiedRef.current = s.guardian.purified;
    }

    const desiredAudioMode = s.guardian.active && !s.guardian.purified ? 'boss' : 'explore';
    if (desiredAudioMode !== lastAudioModeRef.current) {
      lastAudioModeRef.current = desiredAudioMode;
      forestAudio.setMode(desiredAudioMode);
    }

    // 4. IA Contextual do Beija-luz
    const objective = resolveCurrentObjective(s.learning, s.guardian.purified);
    stepCompanionAI(s.companion, s.player.position, s.player.facingYaw, objective.target, s.guardian, dt);

    // 5. Camera Livre 360 em Terceira Pessoa
    stepCameraController(
      s.camera,
      {
        deltaYaw: pend.deltaYaw,
        deltaPitch: pend.deltaPitch,
        deltaZoom: pend.deltaZoom,
        recenter: pend.recenter,
        sensitivity: cameraSensitivity,
        reducedMotion,
        playerPosition: s.player.position,
        playerFacingYaw: s.player.facingYaw,
        lockTarget: s.guardian.active && !s.guardian.purified ? s.guardian.position : null,
      },
      dt
    );
    pend.deltaYaw = 0;
    pend.deltaPitch = 0;
    pend.deltaZoom = 0;
    pend.recenter = false;

    camera.position.set(s.camera.position.x, s.camera.position.y, s.camera.position.z);
    camera.lookAt(s.camera.lookAt.x, s.camera.lookAt.y, s.camera.lookAt.z);

    // 6. Publicacao throttled do snapshot para o HUD minimalista (~12 Hz)
    hudThrottleRef.current += dt;
    if (hudThrottleRef.current >= 0.085 || combatEvents.length > 0) {
      hudThrottleRef.current = 0;
      const activePrompt = findNearestInteractivePrompt(s.player.position, s.learning, s.guardian.purified);
      onSnapshot({
        zoneName: getZoneNameAt(s.player.position.x, s.player.position.z),
        objectiveTitle: objective.title,
        objectiveDetail: objective.detail,
        objectiveTarget: objective.target,
        playerHp: s.combat.hp,
        playerMaxHp: s.combat.maxHp,
        playerEnergy: s.combat.energy,
        playerMaxEnergy: s.combat.maxEnergy,
        playerStamina: s.player.stamina,
        playerMaxStamina: s.player.maxStamina,
        playerState: s.player.actionState,
        playerPosition: { ...s.player.position },
        cameraYaw: s.camera.yaw,
        lockOnActive: s.camera.lockOn,
        waterPulseUnlocked: s.combat.waterPulseUnlocked,
        waterPulseCooldown: s.combat.waterPulseCooldown,
        waterPulseMaxCooldown: s.combat.waterPulseMaxCooldown,
        dodgeCooldown: s.player.dodgeCooldown,
        comboStep: s.combat.comboStep,
        discoveredClues: [...s.learning.discoveredClues],
        springRestored: s.learning.springRestored,
        completedShrines: [...s.learning.completedShrines],
        discoveredRelics: [...s.learning.discoveredRelics],
        guardianActive: s.guardian.active,
        guardianPurified: s.guardian.purified,
        guardianPhase: s.guardian.phase,
        guardianHp: s.guardian.hp,
        guardianMaxHp: s.guardian.maxHp,
        guardianShielded: s.guardian.shieldActive,
        guardianVulnerable: s.guardian.vulnerableTimer > 0,
        guardianState: s.guardian.state,
        portalAwakened: s.learning.portalAwakened,
        adventureCompleted: s.learning.adventureCompleted,
        activePrompt,
        companionMood: s.companion.mood,
        companionHint: s.companion.hintText,
        territoryId: manifest.id,
        territoryName: manifest.name,
        territoryLevel: manifest.level,
        abilityName: manifest.abilityName,
        abilityColor: manifest.abilityColor,
        guardianName: manifest.guardian.name,
        guardianTitle: manifest.guardian.title,
        portalName: manifest.portalName,
        physicsMode: manifest.physicsMode,
      });
    }
  });

  useEffect(() => {
    gl.shadowMap.enabled = profile.shadows;
    gl.shadowMap.needsUpdate = true;
    gl.toneMappingExposure = profile.toneMappingExposure;
  }, [gl, profile.shadows, profile.toneMappingExposure]);

  return (
    <>
      <ForestLightingAndAtmosphere profile={profile} portalAwakened={worldVisuals.portalAwakened} manifest={manifest} />
      <Suspense fallback={null}>
        <ForestEnvironmentV2 springRestored={worldVisuals.springRestored} profile={profile} manifest={manifest} />
        <CompromisedSpringV2 restored={worldVisuals.springRestored} profile={profile} manifest={manifest} />
        <PortalOfWatersV2 awakened={worldVisuals.portalAwakened} profile={profile} manifest={manifest} />
        <EcologyCluesLayerV2 discoveredClues={worldVisuals.discoveredClues} manifest={manifest} />
        <KnowledgeShrinesLayerV2 completedShrines={worldVisuals.completedShrines} profile={profile} manifest={manifest} />
        <WorldRelicsLayerV2 discoveredRelics={worldVisuals.discoveredRelics} profile={profile} manifest={manifest} />
        <IaraCharacterV2 playerRef={playerRef} profile={profile} />
        <GuardianBossV2 guardianRef={guardianRef} profile={profile} manifest={manifest} />
        <BeijaLuzCompanionV2 companionRef={companionRef} profile={profile} />
        <CanopySunbeamsV2 profile={profile} />
        <AtlanticFirefliesV2 profile={profile} restored={worldVisuals.portalAwakened} />
        <RealTimeCombatFXV2 guardianRef={guardianRef} fxListRef={fxListRef} />
      </Suspense>
    </>
  );
}

export function Forest3D(props: Forest3DProps) {
  const territoryId = props.territoryId || 'brasil';
  const manifest = useMemo(() => setActiveTerritory(territoryId), [territoryId]);
  const profile = useMemo(() => GRAPHICS_PROFILES[props.profileId] || GRAPHICS_PROFILES.balanced, [props.profileId]);
  const [contextLost, setContextLost] = useState(false);

  return (
    <div className="relative h-full w-full overflow-hidden bg-[#1a332d]">
      <Canvas
        shadows={profile.shadows}
        dpr={profile.dpr}
        camera={{ fov: 50, near: 0.15, far: 210 }}
        gl={{
          antialias: true,
          powerPreference: 'high-performance',
          toneMapping: THREE.ACESFilmicToneMapping,
          toneMappingExposure: profile.toneMappingExposure,
        }}
        onCreated={({ gl }) => {
          gl.shadowMap.enabled = profile.shadows;
          gl.shadowMap.type = THREE.PCFSoftShadowMap;
          const dom = gl.domElement;
          dom.addEventListener('webglcontextlost', (e) => {
            e.preventDefault();
            setContextLost(true);
          });
          dom.addEventListener('webglcontextrestored', () => {
            setContextLost(false);
          });
        }}
      >
        <ForestSimulationScene
          key={manifest.id}
          manifest={manifest}
          profile={profile}
          cameraSensitivity={props.cameraSensitivity}
          reducedMotion={props.reducedMotion}
          paused={props.paused}
          initialAdventure={props.initialAdventure}
          bridgeRef={props.bridgeRef}
          onSnapshot={props.onSnapshot}
          onDiscovery={props.onDiscovery}
          onOpenShrineChallenge={props.onOpenShrineChallenge}
          onPersistAdventure={props.onPersistAdventure}
          onAdventureComplete={props.onAdventureComplete}
        />
      </Canvas>

      {contextLost && (
        <div className="fixed inset-0 z-50 grid place-items-center bg-slate-950/85 p-6 text-center text-white">
          <div className="max-w-sm rounded-3xl border border-emerald-300/35 bg-[#0b1918] p-6">
            <p className="text-lg font-black text-emerald-200">Restaurando contexto gráfico 3D...</p>
            <p className="mt-2 text-xs text-slate-300">
              Seu progresso em {manifest.name} permanece salvo. Aguarde um instante.
            </p>
          </div>
        </div>
      )}
    </div>
  );
}
