import { CompanionStateId, Vec3 } from './types';
import { GuardianState } from './guardianAI';

export interface CompanionState {
  position: Vec3;
  facingYaw: number;
  mood: CompanionStateId;
  orbitPhase: number;
  hintText: string | null;
  hintTimer: number;
  magicAssistTimer: number;
  celebrateTimer: number;
}

export function createCompanionState(playerPos: Vec3): CompanionState {
  return {
    position: { x: playerPos.x + 1.0, y: playerPos.y + 1.65, z: playerPos.z - 0.5 },
    facingYaw: Math.PI,
    mood: 'Hover',
    orbitPhase: 0,
    hintText: null,
    hintTimer: 0,
    magicAssistTimer: 0,
    celebrateTimer: 0,
  };
}

export function triggerCompanionAssist(c: CompanionState, hint?: string): void {
  c.magicAssistTimer = 1.1;
  if (hint) {
    c.hintText = hint;
    c.hintTimer = 4.2;
  }
}

export function triggerCompanionCelebrate(c: CompanionState, hint?: string): void {
  c.celebrateTimer = 2.6;
  if (hint) {
    c.hintText = hint;
    c.hintTimer = 4.8;
  }
}

export function stepCompanionAI(
  c: CompanionState,
  playerPos: Vec3,
  playerYaw: number,
  nearestPoi: Vec3 | null,
  guardian: GuardianState,
  dtRaw: number
): void {
  const dt = Math.min(0.05, Math.max(0.001, dtRaw));
  c.orbitPhase += dt * 2.1;
  c.magicAssistTimer = Math.max(0, c.magicAssistTimer - dt);
  c.celebrateTimer = Math.max(0, c.celebrateTimer - dt);
  if (c.hintTimer > 0) {
    c.hintTimer = Math.max(0, c.hintTimer - dt);
    if (c.hintTimer === 0) c.hintText = null;
  }

  let targetX = playerPos.x + Math.cos(playerYaw) * 0.95 + Math.sin(c.orbitPhase) * 0.35;
  let targetY = playerPos.y + 1.78 + Math.sin(c.orbitPhase * 1.9) * 0.16;
  let targetZ = playerPos.z - Math.sin(playerYaw) * 0.95 + Math.cos(c.orbitPhase) * 0.35;

  if (c.magicAssistTimer > 0 && guardian.active && !guardian.purified) {
    // Mergulha espiralando em direcao ao Guardiao durante o Pulso das Aguas
    c.mood = 'MagicAssist';
    const t = 1 - c.magicAssistTimer / 1.1;
    const arc = Math.sin(t * Math.PI);
    targetX = playerPos.x + (guardian.position.x - playerPos.x) * arc * 0.72 + Math.cos(c.orbitPhase * 5) * 0.6;
    targetY = playerPos.y + 2.1 + arc * 1.1;
    targetZ = playerPos.z + (guardian.position.z - playerPos.z) * arc * 0.72 + Math.sin(c.orbitPhase * 5) * 0.6;
  } else if (c.celebrateTimer > 0) {
    c.mood = 'Celebrate';
    targetX = playerPos.x + Math.cos(c.orbitPhase * 3.2) * 1.15;
    targetY = playerPos.y + 2.15 + Math.sin(c.orbitPhase * 4.5) * 0.25;
    targetZ = playerPos.z + Math.sin(c.orbitPhase * 3.2) * 1.15;
  } else if (guardian.active && !guardian.purified) {
    // Reage ao perigo: paira atento e avisa escudo de corrupcao!
    c.mood = guardian.state === 'Windup' || guardian.shieldActive ? 'Alert' : 'Dart';
    if (guardian.shieldActive && c.hintTimer <= 0) {
      c.hintText = 'Beija-luz: Use o Pulso das Águas (Q) para quebrar o escudo de raízes!';
      c.hintTimer = 3.8;
    }
    targetX = playerPos.x + Math.cos(c.orbitPhase * 2.4) * 1.4;
    targetY = playerPos.y + 2.05 + Math.sin(c.orbitPhase * 3.2) * 0.22;
    targetZ = playerPos.z + Math.sin(c.orbitPhase * 2.4) * 1.4;
  } else if (nearestPoi) {
    const poiDist = Math.hypot(nearestPoi.x - playerPos.x, nearestPoi.z - playerPos.z);
    if (poiDist < 10.5 && poiDist > 1.8) {
      // Explora e orbita o objeto de interesse proximo para guiar a curiosidade!
      c.mood = 'Guide';
      const pull = Math.min(0.68, Math.max(0.25, 1 - poiDist / 12));
      targetX = playerPos.x + (nearestPoi.x - playerPos.x) * pull + Math.cos(c.orbitPhase * 1.8) * 0.7;
      targetY = Math.max(playerPos.y, nearestPoi.y) + 1.55 + Math.sin(c.orbitPhase * 2.3) * 0.22;
      targetZ = playerPos.z + (nearestPoi.z - playerPos.z) * pull + Math.sin(c.orbitPhase * 1.8) * 0.7;
    } else {
      c.mood = 'Hover';
    }
  } else {
    c.mood = 'Hover';
  }

  const speed = c.mood === 'MagicAssist' ? 11.0 : c.mood === 'Alert' ? 7.5 : 4.8;
  const alpha = 1 - Math.exp(-speed * dt);
  const prevX = c.position.x;
  const prevZ = c.position.z;
  c.position.x += (targetX - c.position.x) * alpha;
  c.position.y += (targetY - c.position.y) * alpha;
  c.position.z += (targetZ - c.position.z) * alpha;

  const moveX = c.position.x - prevX;
  const moveZ = c.position.z - prevZ;
  if (Math.hypot(moveX, moveZ) > 0.005) {
    c.facingYaw = Math.atan2(moveX, moveZ);
  }
}
