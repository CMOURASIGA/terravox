import { ObstacleCylinder, PlayerActionState, SurfaceType, Vec3 } from './types';
import { PLAYER_SPAWN, getActiveTerritory, sampleTerrainHeight } from './worldData';
import { recoverInvalidPosition, resolveHorizontalCollision } from './physicsSystem';

function resolvedApproxFloor(pos: Vec3): number {
  return sampleTerrainHeight(pos.x, pos.z);
}

export interface CharacterInput {
  moveX: number; // -1..1 (A/D ou stick X)
  moveZ: number; // -1..1 (W/S ou stick Y; +1 = frente da camera)
  sprint: boolean;
  jumpPressed: boolean;
  dodgePressed: boolean;
  cameraYaw: number; // angulo horizontal da camera em radianos
}

export interface CharacterControllerState {
  position: Vec3;
  velocity: Vec3;
  facingYaw: number;
  grounded: boolean;
  surface: SurfaceType;
  coyoteTimer: number;
  jumpBufferTimer: number;
  landTimer: number;
  dodgeTimer: number;
  dodgeCooldown: number;
  dodgeIFrames: number;
  dodgeDirX: number;
  dodgeDirZ: number;
  stamina: number;
  maxStamina: number;
  staminaRegenDelay: number;
  actionLockTimer: number;
  actionOverride: PlayerActionState | null;
  idleTime: number;
  stepAccumulator: number;
  lastSafePosition: Vec3;
  horizontalSpeed: number;
  actionState: PlayerActionState;
}

export interface CharacterStepResult {
  jumped: boolean;
  landed: boolean;
  dodged: boolean;
  footstep: boolean;
  surface: SurfaceType;
}

const GRAVITY = -22.5;
const WALK_SPEED = 4.35;
const RUN_SPEED = 7.25;
const GROUND_ACCEL = 28.0;
const GROUND_DECEL = 23.0;
const AIR_ACCEL = 11.5;
const JUMP_VELOCITY = 8.6;
const DODGE_SPEED = 10.6;
const DODGE_DURATION = 0.30;
const DODGE_IFRAMES = 0.36;
const DODGE_COOLDOWN = 0.82;
const DODGE_STAMINA_COST = 24;
const TURN_SPEED = 12.0;

export function createCharacterState(spawn: Vec3 = PLAYER_SPAWN): CharacterControllerState {
  const safe = { x: spawn.x, y: sampleTerrainHeight(spawn.x, spawn.z), z: spawn.z };
  return {
    position: { ...safe },
    velocity: { x: 0, y: 0, z: 0 },
    facingYaw: Math.PI, // olhando para o norte (-Z, em direcao a floresta)
    grounded: true,
    surface: 'dirt',
    coyoteTimer: 0,
    jumpBufferTimer: 0,
    landTimer: 0,
    dodgeTimer: 0,
    dodgeCooldown: 0,
    dodgeIFrames: 0,
    dodgeDirX: 0,
    dodgeDirZ: -1,
    stamina: 100,
    maxStamina: 100,
    staminaRegenDelay: 0,
    actionLockTimer: 0,
    actionOverride: null,
    idleTime: 0,
    stepAccumulator: 0,
    lastSafePosition: { ...safe },
    horizontalSpeed: 0,
    actionState: 'Idle',
  };
}

export function triggerCharacterAction(
  state: CharacterControllerState,
  action: PlayerActionState,
  duration: number
): void {
  state.actionOverride = action;
  state.actionLockTimer = Math.max(state.actionLockTimer, duration);
  state.idleTime = 0;
}

function shortestAngleDiff(from: number, to: number): number {
  let diff = ((to - from + Math.PI) % (Math.PI * 2)) - Math.PI;
  if (diff < -Math.PI) diff += Math.PI * 2;
  return diff;
}

export function stepCharacterController(
  state: CharacterControllerState,
  input: CharacterInput,
  dtRaw: number,
  dynamicBlockers: ObstacleCylinder[] = []
): CharacterStepResult {
  const dt = Math.min(0.05, Math.max(0.001, dtRaw));
  const result: CharacterStepResult = {
    jumped: false,
    landed: false,
    dodged: false,
    footstep: false,
    surface: state.surface,
  };

  // Cooldowns & timers
  state.dodgeCooldown = Math.max(0, state.dodgeCooldown - dt);
  state.dodgeIFrames = Math.max(0, state.dodgeIFrames - dt);
  state.landTimer = Math.max(0, state.landTimer - dt);
  state.staminaRegenDelay = Math.max(0, state.staminaRegenDelay - dt);
  if (state.actionLockTimer > 0) {
    state.actionLockTimer = Math.max(0, state.actionLockTimer - dt);
    if (state.actionLockTimer === 0) {
      state.actionOverride = null;
    }
  }

  // Coyote time & jump buffer
  if (state.grounded) {
    state.coyoteTimer = 0.12;
  } else {
    state.coyoteTimer = Math.max(0, state.coyoteTimer - dt);
  }
  if (input.jumpPressed) {
    state.jumpBufferTimer = 0.12;
  } else {
    state.jumpBufferTimer = Math.max(0, state.jumpBufferTimer - dt);
  }

  // Camera-relative desired movement vector
  const sinY = Math.sin(input.cameraYaw);
  const cosY = Math.cos(input.cameraYaw);
  // Forward da camera no plano XZ e (-sin(yaw), -cos(yaw)); Right e (cos(yaw), -sin(yaw))
  let wishX = input.moveZ * -sinY + input.moveX * cosY;
  let wishZ = input.moveZ * -cosY + input.moveX * -sinY;
  const wishMag = Math.hypot(wishX, wishZ);
  if (wishMag > 1e-4) {
    const clamped = Math.min(1, wishMag);
    wishX = (wishX / wishMag) * clamped;
    wishZ = (wishZ / wishMag) * clamped;
  } else {
    wishX = 0;
    wishZ = 0;
  }

  // Trigger Dodge (Esquiva com i-frames!)
  if (
    input.dodgePressed &&
    state.dodgeTimer <= 0 &&
    state.dodgeCooldown <= 0 &&
    state.stamina >= DODGE_STAMINA_COST
  ) {
    state.dodgeTimer = DODGE_DURATION;
    state.dodgeIFrames = DODGE_IFRAMES;
    state.dodgeCooldown = DODGE_COOLDOWN;
    state.stamina = Math.max(0, state.stamina - DODGE_STAMINA_COST);
    state.staminaRegenDelay = 0.55;
    state.actionOverride = null;
    state.actionLockTimer = 0;
    if (wishMag > 0.15) {
      const len = Math.hypot(wishX, wishZ);
      state.dodgeDirX = wishX / len;
      state.dodgeDirZ = wishZ / len;
    } else {
      state.dodgeDirX = Math.sin(state.facingYaw);
      state.dodgeDirZ = Math.cos(state.facingYaw);
    }
    state.facingYaw = Math.atan2(state.dodgeDirX, state.dodgeDirZ);
    result.dodged = true;
  }

  // Territory-aware physics (standard / underwater / low_gravity / icy)
  const manifest = getActiveTerritory();
  const speedScale = manifest.moveSpeedScale;
  const jumpVel = JUMP_VELOCITY * manifest.jumpImpulseScale;
  const gravityVal = -manifest.gravity;
  const groundDecel = manifest.physicsMode === 'icy' ? 7.5 : GROUND_DECEL;
  const groundAccel = manifest.physicsMode === 'icy' ? 14.0 : GROUND_ACCEL;

  // Horizontal velocity update
  let isSprinting = false;
  if (state.dodgeTimer > 0) {
    state.dodgeTimer = Math.max(0, state.dodgeTimer - dt);
    const boost = 0.65 + 0.35 * (state.dodgeTimer / DODGE_DURATION);
    state.velocity.x = state.dodgeDirX * DODGE_SPEED * speedScale * boost;
    state.velocity.z = state.dodgeDirZ * DODGE_SPEED * speedScale * boost;
  } else {
    const canSprint = input.sprint && wishMag > 0.25 && state.stamina > 2 && state.actionLockTimer <= 0;
    isSprinting = canSprint;
    const lockScale = state.actionLockTimer > 0 ? 0.28 : 1.0;
    const targetSpeed = (canSprint ? RUN_SPEED : WALK_SPEED) * speedScale * lockScale;
    const targetVx = wishX * targetSpeed;
    const targetVz = wishZ * targetSpeed;

    if (canSprint) {
      state.stamina = Math.max(0, state.stamina - 10 * dt);
      state.staminaRegenDelay = 0.45;
    }

    const rate = state.grounded
      ? wishMag > 0.05
        ? groundAccel
        : groundDecel
      : AIR_ACCEL;
    const factor = 1 - Math.exp(-rate * dt);
    state.velocity.x += (targetVx - state.velocity.x) * factor;
    state.velocity.z += (targetVz - state.velocity.z) * factor;

    if (wishMag > 0.08 && state.actionLockTimer <= 0.08) {
      const desiredYaw = Math.atan2(wishX, wishZ);
      const diff = shortestAngleDiff(state.facingYaw, desiredYaw);
      state.facingYaw += diff * Math.min(1, TURN_SPEED * dt);
    }
  }

  // Stamina regeneration
  if (state.staminaRegenDelay <= 0 && !isSprinting && state.dodgeTimer <= 0) {
    state.stamina = Math.min(state.maxStamina, state.stamina + 28 * dt);
  }

  // Jump execution (supports coyote time + jump buffer; underwater allows buoyancy hop!)
  const canBuoyantHop = manifest.physicsMode === 'underwater' && state.position.y < resolvedApproxFloor(state.position) + 3.2;
  if (state.jumpBufferTimer > 0 && (state.coyoteTimer > 0 || canBuoyantHop) && state.dodgeTimer <= 0) {
    state.velocity.y = jumpVel;
    state.grounded = false;
    state.coyoteTimer = 0;
    state.jumpBufferTimer = 0;
    result.jumped = true;
  }

  // Gravity & vertical integration
  state.velocity.y += gravityVal * dt;
  if (manifest.physicsMode === 'underwater' && state.velocity.y < -4.2) {
    state.velocity.y = -4.2; // Gentle underwater terminal sink speed
  }
  const nextX = state.position.x + state.velocity.x * dt;
  const nextZ = state.position.z + state.velocity.z * dt;
  const nextY = state.position.y + state.velocity.y * dt;

  const resolved = resolveHorizontalCollision(nextX, nextZ, {
    radius: 0.48,
    dynamicBlockers,
  });

  state.position.x = resolved.x;
  state.position.z = resolved.z;
  state.surface = resolved.surface;
  result.surface = resolved.surface;

  const wasGrounded = state.grounded;
  if (nextY <= resolved.groundY + 0.03 && state.velocity.y <= 0) {
    if (!wasGrounded && state.velocity.y < -3.2) {
      result.landed = true;
      state.landTimer = 0.16;
    }
    state.position.y = resolved.groundY;
    state.velocity.y = 0;
    state.grounded = true;
    state.lastSafePosition = { ...state.position };
  } else {
    state.position.y = nextY;
    state.grounded = false;
  }

  // Anti-stuck recovery
  state.position = recoverInvalidPosition(state.position, state.lastSafePosition);

  const horizSpeed = Math.hypot(state.velocity.x, state.velocity.z);
  state.horizontalSpeed = horizSpeed;

  // Footstep cadence synchronized with actual ground distance traveled
  if (state.grounded && horizSpeed > 0.65 && state.dodgeTimer <= 0) {
    state.stepAccumulator += horizSpeed * dt;
    const strideLen = horizSpeed > 5.2 ? 2.15 : 1.55;
    if (state.stepAccumulator >= strideLen) {
      state.stepAccumulator -= strideLen;
      result.footstep = true;
    }
    state.idleTime = 0;
  } else {
    state.idleTime += dt;
  }

  // Derive Animation State for 14-clip machine
  if (state.dodgeTimer > 0) {
    state.actionState = 'Dodge';
  } else if (state.actionOverride && state.actionLockTimer > 0) {
    state.actionState = state.actionOverride;
  } else if (!state.grounded) {
    state.actionState = 'Jump';
  } else if (state.landTimer > 0) {
    state.actionState = 'Land';
  } else if (horizSpeed > 5.0) {
    state.actionState = 'Run';
  } else if (horizSpeed > 0.35) {
    state.actionState = 'Walk';
  } else if (state.idleTime > 5.5 && Math.floor(state.idleTime / 4.5) % 2 === 1) {
    state.actionState = 'IdleAlt';
  } else {
    state.actionState = 'Idle';
  }

  return result;
}
