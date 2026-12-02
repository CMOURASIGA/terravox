import { Vec3 } from './types';
import { STATIC_OBSTACLES, sampleTerrainHeight } from './worldData';

export interface CameraState {
  yaw: number;          // livre 360 graus (radianos)
  pitch: number;        // limitado [-0.20, +0.90]
  distance: number;     // zoom desejado [3.2, 8.8]
  currentDistance: number;
  position: Vec3;
  lookAt: Vec3;
  lockOn: boolean;
  shakeTimer: number;
  shakeStrength: number;
}

export interface CameraUpdateInput {
  deltaYaw: number;
  deltaPitch: number;
  deltaZoom: number;
  recenter: boolean;
  sensitivity: number;
  reducedMotion: boolean;
  playerPosition: Vec3;
  playerFacingYaw: number;
  lockTarget: Vec3 | null;
}

const MIN_PITCH = -0.20;
const MAX_PITCH = 0.90;
const MIN_DISTANCE = 3.2;
const MAX_DISTANCE = 8.8;

export function createCameraState(playerPos: Vec3): CameraState {
  const initialYaw = 0; // Olha de +Z para -Z (frente da floresta)
  const initialPitch = 0.28;
  const dist = 5.4;
  return {
    yaw: initialYaw,
    pitch: initialPitch,
    distance: dist,
    currentDistance: dist,
    position: {
      x: playerPos.x + Math.sin(initialYaw) * dist,
      y: playerPos.y + 1.55 + Math.sin(initialPitch) * dist,
      z: playerPos.z + Math.cos(initialYaw) * dist,
    },
    lookAt: { x: playerPos.x, y: playerPos.y + 1.45, z: playerPos.z },
    lockOn: false,
    shakeTimer: 0,
    shakeStrength: 0,
  };
}

export function triggerCameraShake(state: CameraState, strength: number, duration: number): void {
  state.shakeStrength = Math.max(state.shakeStrength, strength);
  state.shakeTimer = Math.max(state.shakeTimer, duration);
}

function shortestAngle(from: number, to: number): number {
  let d = ((to - from + Math.PI) % (Math.PI * 2)) - Math.PI;
  if (d < -Math.PI) d += Math.PI * 2;
  return d;
}

/**
 * Ray-march simples entre o pivo do personagem e a posicao desejada da camera
 * para impedir que a camera atravesse o solo ou troncos/rochas proximos.
 */
function resolveCameraOcclusion(pivot: Vec3, desired: Vec3, maxDist: number): number {
  const dx = desired.x - pivot.x;
  const dy = desired.y - pivot.y;
  const dz = desired.z - pivot.z;
  let safeDist = maxDist;

  const steps = 8;
  for (let s = 1; s <= steps; s += 1) {
    const t = s / steps;
    const px = pivot.x + dx * t;
    const py = pivot.y + dy * t;
    const pz = pivot.z + dz * t;
    const ground = sampleTerrainHeight(px, pz) + 0.42;
    if (py < ground) {
      safeDist = Math.min(safeDist, Math.max(2.1, maxDist * (t - 0.1)));
      break;
    }
    for (let i = 0; i < STATIC_OBSTACLES.length; i += 1) {
      const obs = STATIC_OBSTACLES[i];
      const ox = px - obs.x;
      const oz = pz - obs.z;
      const pad = obs.r + 0.35;
      if (ox * ox + oz * oz < pad * pad && py < ground + 4.5) {
        safeDist = Math.min(safeDist, Math.max(2.4, maxDist * (t - 0.12)));
        break;
      }
    }
  }
  return safeDist;
}

export function stepCameraController(
  state: CameraState,
  input: CameraUpdateInput,
  dtRaw: number
): void {
  const dt = Math.min(0.05, Math.max(0.001, dtRaw));
  const sens = Math.max(0.35, Math.min(2.5, input.sensitivity));

  // Free 360 horizontal & clamped vertical orbital rotation
  state.yaw += input.deltaYaw * sens;
  state.pitch = Math.max(MIN_PITCH, Math.min(MAX_PITCH, state.pitch + input.deltaPitch * sens));
  state.distance = Math.max(MIN_DISTANCE, Math.min(MAX_DISTANCE, state.distance + input.deltaZoom));

  // Optional recenter smoothly behind player
  if (input.recenter) {
    const behindYaw = input.playerFacingYaw + Math.PI;
    state.yaw += shortestAngle(state.yaw, behindYaw) * Math.min(1, 8.5 * dt);
    state.pitch += (0.28 - state.pitch) * Math.min(1, 6.0 * dt);
  }

  // Optional Lock-On framing during Guardian combat
  let targetLook: Vec3 = {
    x: input.playerPosition.x,
    y: input.playerPosition.y + 1.48,
    z: input.playerPosition.z,
  };
  let effectiveDist = state.distance;

  if (state.lockOn && input.lockTarget) {
    const toBossX = input.lockTarget.x - input.playerPosition.x;
    const toBossZ = input.lockTarget.z - input.playerPosition.z;
    const desiredYaw = Math.atan2(-toBossX, -toBossZ);
    state.yaw += shortestAngle(state.yaw, desiredYaw) * Math.min(1, 5.2 * dt);
    state.pitch += (0.24 - state.pitch) * Math.min(1, 4.0 * dt);
    effectiveDist = Math.max(state.distance, 6.4);
    targetLook = {
      x: input.playerPosition.x * 0.64 + input.lockTarget.x * 0.36,
      y: input.playerPosition.y * 0.65 + (input.lockTarget.y + 2.0) * 0.35,
      z: input.playerPosition.z * 0.64 + input.lockTarget.z * 0.36,
    };
  }

  const pivot: Vec3 = {
    x: input.playerPosition.x,
    y: input.playerPosition.y + 1.52,
    z: input.playerPosition.z,
  };

  // Right shoulder slight offset for cinematic third-person adventure readability
  const shoulderOffset = state.lockOn ? 0.55 : 0.32;
  const rightX = Math.cos(state.yaw) * shoulderOffset;
  const rightZ = -Math.sin(state.yaw) * shoulderOffset;

  const horizDist = Math.cos(state.pitch) * effectiveDist;
  const desiredPos: Vec3 = {
    x: pivot.x + rightX + Math.sin(state.yaw) * horizDist,
    y: pivot.y + Math.sin(state.pitch) * effectiveDist,
    z: pivot.z + rightZ + Math.cos(state.yaw) * horizDist,
  };

  const safeDist = resolveCameraOcclusion(pivot, desiredPos, effectiveDist);
  const distLerp = 1 - Math.exp(-(safeDist < state.currentDistance ? 16 : 6) * dt);
  state.currentDistance += (safeDist - state.currentDistance) * distLerp;

  const clampedHoriz = Math.cos(state.pitch) * state.currentDistance;
  const finalPos: Vec3 = {
    x: pivot.x + rightX + Math.sin(state.yaw) * clampedHoriz,
    y: Math.max(
      sampleTerrainHeight(
        pivot.x + Math.sin(state.yaw) * clampedHoriz,
        pivot.z + Math.cos(state.yaw) * clampedHoriz
      ) + 0.45,
      pivot.y + Math.sin(state.pitch) * state.currentDistance
    ),
    z: pivot.z + rightZ + Math.cos(state.yaw) * clampedHoriz,
  };

  // Smooth exponential damping
  const posAlpha = 1 - Math.exp(-10.5 * dt);
  const lookAlpha = 1 - Math.exp(-13.0 * dt);
  state.position.x += (finalPos.x - state.position.x) * posAlpha;
  state.position.y += (finalPos.y - state.position.y) * posAlpha;
  state.position.z += (finalPos.z - state.position.z) * posAlpha;

  state.lookAt.x += (targetLook.x - state.lookAt.x) * lookAlpha;
  state.lookAt.y += (targetLook.y - state.lookAt.y) * lookAlpha;
  state.lookAt.z += (targetLook.z - state.lookAt.z) * lookAlpha;

  // Impact camera shake (respecting reducedMotion!)
  if (state.shakeTimer > 0) {
    state.shakeTimer = Math.max(0, state.shakeTimer - dt);
    if (!input.reducedMotion) {
      const decay = state.shakeStrength * (state.shakeTimer / 0.25);
      state.position.x += (Math.sin(state.shakeTimer * 71) * 0.5) * decay;
      state.position.y += (Math.cos(state.shakeTimer * 89) * 0.5) * decay;
    }
    if (state.shakeTimer === 0) state.shakeStrength = 0;
  }
}
