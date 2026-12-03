import {
  CombatEvent,
  GuardianProjectile,
  GuardianShockwave,
  GuardianStateId,
  Vec3,
} from './types';
import { getActiveGuardianHome, getActiveTerritory, sampleTerrainHeight } from './worldData';

export interface GuardianState {
  position: Vec3;
  facingYaw: number;
  hp: number;
  maxHp: number;
  phase: 1 | 2;
  state: GuardianStateId;
  stateTimer: number;
  active: boolean;
  purified: boolean;
  shieldActive: boolean;
  shieldHp: number;
  vulnerableTimer: number;
  attackCooldown: number;
  shieldCooldown: number;
  nextAttackType: 'melee' | 'magic' | 'aoe';
  attackTriggered: boolean;
  hitFlashTimer: number;
  projectiles: GuardianProjectile[];
  shockwaves: GuardianShockwave[];
  nextFxId: number;
  speedScale?: number;
  damageScale?: number;
  attackFocus?: 'balanced' | 'melee' | 'ranged' | 'aoe';
}

export const GUARDIAN_MAX_HP = 240;
export const GUARDIAN_HURT_RADIUS = 1.55;
const AGGRO_RADIUS = 14.5;
const MELEE_RANGE = 3.9;
const ARENA_MAX_RADIUS = 10.5;

export function createGuardianState(): GuardianState {
  const manifest = getActiveTerritory();
  const home = getActiveGuardianHome();
  const maxHp = manifest.guardian.maxHp || GUARDIAN_MAX_HP;
  const startAttack: 'melee' | 'magic' | 'aoe' =
    manifest.guardian.attackFocus === 'ranged'
      ? 'magic'
      : manifest.guardian.attackFocus === 'aoe'
        ? 'aoe'
        : 'melee';
  return {
    position: { ...home },
    facingYaw: 0,
    hp: maxHp,
    maxHp,
    phase: 1,
    state: 'Rest',
    stateTimer: 0,
    active: false,
    purified: false,
    shieldActive: false,
    shieldHp: 0,
    vulnerableTimer: 0,
    attackCooldown: 1.4,
    shieldCooldown: 6.0,
    nextAttackType: startAttack,
    attackTriggered: false,
    hitFlashTimer: 0,
    projectiles: [],
    shockwaves: [],
    nextFxId: 1,
    speedScale: manifest.guardian.speedScale,
    damageScale: manifest.guardian.damageScale,
    attackFocus: manifest.guardian.attackFocus,
  };
}

function shortestAngle(from: number, to: number): number {
  let d = ((to - from + Math.PI) % (Math.PI * 2)) - Math.PI;
  if (d < -Math.PI) d += Math.PI * 2;
  return d;
}

export function applyDamageToGuardian(
  g: GuardianState,
  rawDamage: number,
  source: 'melee' | 'water_pulse',
  events: CombatEvent[]
): number {
  if (g.purified || g.state === 'PhaseChange' || g.state === 'Awaken' || g.state === 'Rest') {
    return 0;
  }

  // Escudo de corrupcao na Fase 2: Pulso das Aguas estilhaca instantaneamente!
  if (g.shieldActive) {
    if (source === 'water_pulse') {
      g.shieldActive = false;
      g.shieldHp = 0;
      g.vulnerableTimer = 3.8;
      g.state = 'Hit';
      g.stateTimer = 0.55;
      g.hitFlashTimer = 0.3;
      events.push({ type: 'guardian_shield_break', position: { ...g.position } });
    } else {
      g.shieldHp -= rawDamage;
      const reduced = Math.max(3, Math.round(rawDamage * 0.25));
      g.hp = Math.max(0, g.hp - reduced);
      g.hitFlashTimer = 0.14;
      if (g.shieldHp <= 0) {
        g.shieldActive = false;
        g.vulnerableTimer = 2.6;
        events.push({ type: 'guardian_shield_break', position: { ...g.position } });
      }
      return reduced;
    }
  }

  let mult = 1.0;
  if (g.vulnerableTimer > 0) mult = 1.5;
  const dealt = Math.round(rawDamage * mult);
  g.hp = Math.max(0, g.hp - dealt);
  g.hitFlashTimer = 0.22;

  if (source === 'water_pulse' && g.vulnerableTimer <= 0) {
    g.vulnerableTimer = 2.5;
  }

  // Verifica transicao de Fase 2 (<= 50% HP) com mudanca real de comportamento!
  if (g.phase === 1 && g.hp > 0 && g.hp <= g.maxHp * 0.5) {
    g.phase = 2;
    g.state = 'PhaseChange';
    g.stateTimer = 1.85;
    g.shieldActive = true;
    g.shieldHp = 48;
    g.shieldCooldown = 11.0;
    g.attackCooldown = 0.7;
    events.push({ type: 'guardian_phase_2', position: { ...g.position } });
    events.push({ type: 'guardian_shield_up', position: { ...g.position } });
    return dealt;
  }

  // Derrota / Purificacao
  if (g.hp <= 0) {
    g.purified = true;
    g.active = false;
    g.shieldActive = false;
    g.state = 'Purify';
    g.stateTimer = 3.2;
    g.projectiles = [];
    g.shockwaves = [];
    events.push({ type: 'guardian_purified', position: { ...g.position } });
    return dealt;
  }

  if (g.state === 'Recover' || g.state === 'Alert' || g.state === 'Move') {
    g.state = 'Hit';
    g.stateTimer = 0.36;
  }
  return dealt;
}

/**
 * Atualiza a IA autonoma do Guardiao em tempo real, independente de qualquer pergunta.
 */
export function stepGuardianAI(
  g: GuardianState,
  playerPos: Vec3,
  dtRaw: number,
  events: CombatEvent[]
): void {
  const dt = Math.min(0.05, Math.max(0.001, dtRaw));

  g.hitFlashTimer = Math.max(0, g.hitFlashTimer - dt);
  g.vulnerableTimer = Math.max(0, g.vulnerableTimer - dt);
  g.attackCooldown = Math.max(0, g.attackCooldown - dt);
  g.shieldCooldown = Math.max(0, g.shieldCooldown - dt);

  // Atualiza projeteis e ondas sismicas ativos
  for (let i = g.projectiles.length - 1; i >= 0; i -= 1) {
    const p = g.projectiles[i];
    p.ttl -= dt;
    p.position.x += p.velocity.x * dt;
    p.position.y += p.velocity.y * dt;
    p.position.z += p.velocity.z * dt;
    if (p.ttl <= 0 || !p.active) {
      g.projectiles.splice(i, 1);
    }
  }
  for (let i = g.shockwaves.length - 1; i >= 0; i -= 1) {
    const w = g.shockwaves[i];
    w.radius += w.speed * dt;
    if (w.radius >= w.maxRadius || !w.active) {
      g.shockwaves.splice(i, 1);
    }
  }

  if (g.purified) {
    g.stateTimer = Math.max(0, g.stateTimer - dt);
    return;
  }

  const dx = playerPos.x - g.position.x;
  const dz = playerPos.z - g.position.z;
  const distToPlayer = Math.hypot(dx, dz);
  const desiredYaw = Math.atan2(dx, dz);

  // 1. Estado dormente ate o jogador entrar na arena
  if (g.state === 'Rest') {
    if (distToPlayer < AGGRO_RADIUS) {
      g.state = 'Awaken';
      g.stateTimer = 0.85;
      g.active = true;
      events.push({ type: 'guardian_awaken', position: { ...g.position } });
    }
    return;
  }

  // Se o jogador sair muito da arena, entra em observacao
  if (distToPlayer > 22.0 && g.state !== 'Awaken') {
    g.active = false;
    g.state = 'Rest';
    g.projectiles = [];
    g.shockwaves = [];
    return;
  }
  g.active = true;

  // Rotacao suave para encarar Iara durante estados nao-travados
  if (g.state !== 'AttackMelee' && g.state !== 'AttackAoE' && g.state !== 'Purify') {
    const turnRate = g.phase === 2 ? 4.8 : 3.4;
    g.facingYaw += shortestAngle(g.facingYaw, desiredYaw) * Math.min(1, turnRate * dt);
  }

  g.stateTimer = Math.max(0, g.stateTimer - dt);

  switch (g.state) {
    case 'Awaken':
    case 'PhaseChange':
    case 'Hit':
    case 'Recover': {
      if (g.stateTimer <= 0) {
        g.state = 'Alert';
        g.stateTimer = g.phase === 2 ? 0.35 : 0.6;
      }
      break;
    }

    case 'Defend': {
      if (g.stateTimer <= 0 || !g.shieldActive) {
        g.state = 'Alert';
        g.stateTimer = 0.3;
      }
      break;
    }

    case 'Alert':
    case 'Move': {
      // Fase 2 pode reativar escudo de corrupcao periodicamente
      if (g.phase === 2 && !g.shieldActive && g.shieldCooldown <= 0 && g.vulnerableTimer <= 0) {
        g.shieldActive = true;
        g.shieldHp = 44;
        g.shieldCooldown = 13.5;
        g.state = 'Defend';
        g.stateTimer = 1.25;
        events.push({ type: 'guardian_shield_up', position: { ...g.position } });
        break;
      }

      // Decisao autonoma de ataque baseada em distancia e fase
      if (g.attackCooldown <= 0) {
        if (distToPlayer <= MELEE_RANGE) {
          g.nextAttackType = g.phase === 2 && Math.sin(g.hp * 0.7) > 0.2 ? 'aoe' : 'melee';
        } else if (g.phase === 2 && distToPlayer <= 8.2) {
          g.nextAttackType = 'aoe';
        } else if (distToPlayer <= 14.5) {
          g.nextAttackType = 'magic';
        } else {
          g.nextAttackType = 'melee';
        }

        if (distToPlayer <= 14.5) {
          g.state = 'Windup';
          g.attackTriggered = false;
          g.stateTimer =
            g.nextAttackType === 'aoe'
              ? g.phase === 2 ? 0.85 : 1.05
              : g.phase === 2 ? 0.62 : 0.84;
          events.push({ type: 'guardian_windup', position: { ...g.position } });
          break;
        }
      }

      // Deslocamento autonomo em direcao ao jogador respeitando raio da arena
      if (distToPlayer > MELEE_RANGE * 0.86) {
        g.state = 'Move';
        const speed = g.phase === 2 ? 3.55 : 2.55;
        const step = speed * dt;
        const nx = dx / Math.max(0.01, distToPlayer);
        const nz = dz / Math.max(0.01, distToPlayer);
        let nextX = g.position.x + nx * step;
        let nextZ = g.position.z + nz * step;
        const home = getActiveGuardianHome();
        const fromHomeX = nextX - home.x;
        const fromHomeZ = nextZ - home.z;
        const fromHomeDist = Math.hypot(fromHomeX, fromHomeZ);
        if (fromHomeDist > ARENA_MAX_RADIUS) {
          nextX = home.x + (fromHomeX / fromHomeDist) * ARENA_MAX_RADIUS;
          nextZ = home.z + (fromHomeZ / fromHomeDist) * ARENA_MAX_RADIUS;
        }
        g.position.x = nextX;
        g.position.z = nextZ;
        g.position.y = sampleTerrainHeight(nextX, nextZ);
      } else {
        g.state = 'Alert';
      }
      break;
    }

    case 'Windup': {
      if (g.stateTimer <= 0) {
        g.attackTriggered = false;
        if (g.nextAttackType === 'melee') {
          g.state = 'AttackMelee';
          g.stateTimer = 0.62;
        } else if (g.nextAttackType === 'magic') {
          g.state = 'AttackMagic';
          g.stateTimer = 0.72;
        } else {
          g.state = 'AttackAoE';
          g.stateTimer = 0.88;
        }
      }
      break;
    }

    case 'AttackMelee': {
      if (!g.attackTriggered && g.stateTimer <= 0.36) {
        g.attackTriggered = true;
        events.push({
          type: 'guardian_melee',
          position: {
            x: g.position.x + Math.sin(g.facingYaw) * 2.2,
            y: g.position.y + 1.1,
            z: g.position.z + Math.cos(g.facingYaw) * 2.2,
          },
          damage: g.phase === 2 ? 22 : 16,
          radius: 3.6,
        });
      }
      if (g.stateTimer <= 0) {
        g.state = 'Recover';
        g.stateTimer = g.phase === 2 ? 0.78 : 1.15;
        g.attackCooldown = g.phase === 2 ? 1.15 : 1.75;
      }
      break;
    }

    case 'AttackMagic': {
      if (!g.attackTriggered && g.stateTimer <= 0.42) {
        g.attackTriggered = true;
        const dirLen = Math.max(0.01, Math.hypot(dx, dz));
        const baseVx = dx / dirLen;
        const baseVz = dz / dirLen;
        const speed = g.phase === 2 ? 11.2 : 8.8;
        // Fase 2 dispara leque de 3 projeteis; Fase 1 dispara 1 projetil mirado!
        const angles = g.phase === 2 ? [-0.24, 0, 0.24] : [0];
        for (const a of angles) {
          const ca = Math.cos(a);
          const sa = Math.sin(a);
          const vx = (baseVx * ca - baseVz * sa) * speed;
          const vz = (baseVx * sa + baseVz * ca) * speed;
          g.projectiles.push({
            id: g.nextFxId++,
            position: {
              x: g.position.x + baseVx * 1.4,
              y: g.position.y + 2.0,
              z: g.position.z + baseVz * 1.4,
            },
            velocity: { x: vx, y: -0.25, z: vz },
            radius: 0.52,
            ttl: 2.8,
            damage: g.phase === 2 ? 16 : 13,
            active: true,
          });
        }
        events.push({ type: 'guardian_magic', position: { ...g.position } });
      }
      if (g.stateTimer <= 0) {
        g.state = 'Recover';
        g.stateTimer = g.phase === 2 ? 0.85 : 1.1;
        g.attackCooldown = g.phase === 2 ? 1.3 : 2.0;
      }
      break;
    }

    case 'AttackAoE': {
      if (!g.attackTriggered && g.stateTimer <= 0.45) {
        g.attackTriggered = true;
        g.shockwaves.push({
          id: g.nextFxId++,
          origin: { x: g.position.x, y: g.position.y + 0.25, z: g.position.z },
          radius: 1.5,
          maxRadius: g.phase === 2 ? 10.5 : 8.0,
          speed: g.phase === 2 ? 7.6 : 6.0,
          damage: g.phase === 2 ? 22 : 18,
          hitPlayer: false,
          active: true,
        });
        events.push({ type: 'guardian_aoe', position: { ...g.position }, radius: 10.5 });
      }
      if (g.stateTimer <= 0) {
        g.state = 'Recover';
        g.stateTimer = g.phase === 2 ? 1.15 : 1.4;
        g.attackCooldown = g.phase === 2 ? 1.65 : 2.3;
      }
      break;
    }

    default:
      break;
  }
}
