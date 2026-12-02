import { CombatEvent, Vec3 } from './types';
import {
  CharacterControllerState,
  triggerCharacterAction,
} from './characterController';
import {
  GUARDIAN_HURT_RADIUS,
  GuardianState,
  applyDamageToGuardian,
  stepGuardianAI,
} from './guardianAI';
import { sampleTerrainHeight } from './worldData';

export interface CombatPlayerStats {
  hp: number;
  maxHp: number;
  energy: number;
  maxEnergy: number;
  waterPulseUnlocked: boolean;
  waterPulseCooldown: number;
  waterPulseMaxCooldown: number;
  meleeCooldown: number;
  comboStep: number;
  comboResetTimer: number;
  hurtInvulnTimer: number;
  hitstopTimer: number;
  relicBonusMultiplier: number; // +10% dano magico por Semente de Luz coletada
}

export interface CombatStepInput {
  meleePressed: boolean;
  magicPressed: boolean;
}

const MELEE_RANGE = 3.15;
const MELEE_COS_HALF_ANGLE = Math.cos((62 * Math.PI) / 180);
const WATER_PULSE_COST = 32;
const WATER_PULSE_COOLDOWN = 3.2;
const WATER_PULSE_RADIUS = 6.8;

export function createCombatStats(): CombatPlayerStats {
  return {
    hp: 100,
    maxHp: 100,
    energy: 65,
    maxEnergy: 100,
    waterPulseUnlocked: false,
    waterPulseCooldown: 0,
    waterPulseMaxCooldown: WATER_PULSE_COOLDOWN,
    meleeCooldown: 0,
    comboStep: 0,
    comboResetTimer: 0,
    hurtInvulnTimer: 0,
    hitstopTimer: 0,
    relicBonusMultiplier: 1.0,
  };
}

export function healPlayer(stats: CombatPlayerStats, amount: number): void {
  stats.hp = Math.min(stats.maxHp, stats.hp + amount);
}

/**
 * Executa um passo do Motor de Combate 3D em tempo real (hitboxes, hurtboxes,
 * esquiva com i-frames, combo de cajado, Pulso das Aguas e IA do Guardiao).
 */
export function stepCombatEngine(
  stats: CombatPlayerStats,
  player: CharacterControllerState,
  guardian: GuardianState,
  input: CombatStepInput,
  dtRaw: number
): CombatEvent[] {
  const dt = Math.min(0.05, Math.max(0.001, dtRaw));
  const events: CombatEvent[] = [];

  if (stats.hitstopTimer > 0) {
    stats.hitstopTimer = Math.max(0, stats.hitstopTimer - dt);
    return events;
  }

  stats.meleeCooldown = Math.max(0, stats.meleeCooldown - dt);
  stats.waterPulseCooldown = Math.max(0, stats.waterPulseCooldown - dt);
  stats.hurtInvulnTimer = Math.max(0, stats.hurtInvulnTimer - dt);
  if (stats.comboResetTimer > 0) {
    stats.comboResetTimer = Math.max(0, stats.comboResetTimer - dt);
    if (stats.comboResetTimer === 0) stats.comboStep = 0;
  }

  // Regeneracao passiva suave de energia espiritual
  stats.energy = Math.min(stats.maxEnergy, stats.energy + 4.5 * dt);
  if (!guardian.active && stats.hp < stats.maxHp) {
    stats.hp = Math.min(stats.maxHp, stats.hp + 3.5 * dt);
  }

  // 1. Ataque Basico de Iara (Combo 3 golpes com Cajado)
  if (input.meleePressed && stats.meleeCooldown <= 0 && player.dodgeTimer <= 0) {
    const nextCombo = (stats.comboStep % 3) + 1;
    stats.comboStep = nextCombo;
    stats.comboResetTimer = 1.15;
    stats.meleeCooldown = nextCombo === 3 ? 0.56 : 0.36;
    triggerCharacterAction(player, 'AttackBasic', nextCombo === 3 ? 0.42 : 0.32);

    // Leve auto-orientacao para o Guardiao se estiver perto
    if (guardian.active && !guardian.purified) {
      const gx = guardian.position.x - player.position.x;
      const gz = guardian.position.z - player.position.z;
      if (Math.hypot(gx, gz) < 4.8) {
        player.facingYaw = Math.atan2(gx, gz);
      }
    }

    const fx = Math.sin(player.facingYaw);
    const fz = Math.cos(player.facingYaw);
    events.push({
      type: 'player_melee_swing',
      position: {
        x: player.position.x + fx * 1.1,
        y: player.position.y + 1.15,
        z: player.position.z + fz * 1.1,
      },
      comboStep: nextCombo,
    });

    // Teste de Hitbox (setor frontal) contra Hurtbox do Guardiao
    if (guardian.active && !guardian.purified) {
      const dx = guardian.position.x - player.position.x;
      const dz = guardian.position.z - player.position.z;
      const dist = Math.hypot(dx, dz);
      if (dist <= MELEE_RANGE + GUARDIAN_HURT_RADIUS) {
        const dot = (dx * fx + dz * fz) / Math.max(0.01, dist);
        if (dot >= MELEE_COS_HALF_ANGLE || dist < GUARDIAN_HURT_RADIUS + 0.8) {
          const baseDmg = nextCombo === 3 ? 22 : 13;
          const dealt = applyDamageToGuardian(guardian, baseDmg, 'melee', events);
          if (dealt > 0) {
            stats.energy = Math.min(stats.maxEnergy, stats.energy + (nextCombo === 3 ? 16 : 9));
            stats.hitstopTimer = nextCombo === 3 ? 0.05 : 0.03;
            events.push({
              type: 'player_melee_hit',
              position: { x: guardian.position.x, y: guardian.position.y + 1.8, z: guardian.position.z },
              damage: dealt,
              comboStep: nextCombo,
            });
          }
        }
      }
    }
  }

  // 2. Habilidade Magica: Pulso das Aguas (desbloqueada restaurando a Nascente — ou pulso basico mais fraco antes)
  if (input.magicPressed && stats.waterPulseCooldown <= 0 && stats.energy >= WATER_PULSE_COST && player.dodgeTimer <= 0) {
    stats.energy = Math.max(0, stats.energy - WATER_PULSE_COST);
    stats.waterPulseCooldown = stats.waterPulseMaxCooldown;
    triggerCharacterAction(player, 'AttackMagic', 0.55);

    const pulseRadius = stats.waterPulseUnlocked ? WATER_PULSE_RADIUS : 4.2;
    events.push({
      type: 'player_magic_cast',
      position: { x: player.position.x, y: player.position.y + 0.9, z: player.position.z },
      radius: pulseRadius,
    });

    if (guardian.active && !guardian.purified) {
      const dist = Math.hypot(guardian.position.x - player.position.x, guardian.position.z - player.position.z);
      if (dist <= pulseRadius + GUARDIAN_HURT_RADIUS) {
        const baseMagic = stats.waterPulseUnlocked ? 28 : 14;
        const dmg = Math.round(baseMagic * stats.relicBonusMultiplier);
        const dealt = applyDamageToGuardian(
          guardian,
          dmg,
          stats.waterPulseUnlocked ? 'water_pulse' : 'melee',
          events
        );
        if (dealt > 0) {
          stats.hitstopTimer = 0.055;
          events.push({
            type: 'player_magic_hit',
            position: { x: guardian.position.x, y: guardian.position.y + 2.1, z: guardian.position.z },
            damage: dealt,
          });
        }
      }
    }
  }

  // 3. Avanca IA Autonoma do Guardiao
  const prevLen = events.length;
  stepGuardianAI(guardian, player.position, dt, events);

  // 4. Avalia impacto dos ataques do Guardiao contra Hurtbox de Iara (respeitando i-frames e salto!)
  const applyHitToPlayer = (damage: number, sourcePos: Vec3) => {
    if (stats.hurtInvulnTimer > 0) return;
    if (player.dodgeIFrames > 0) {
      // Esquiva Perfeita! Recompensa com energia espiritual
      stats.energy = Math.min(stats.maxEnergy, stats.energy + 16);
      events.push({ type: 'player_perfect_dodge', position: { ...player.position } });
      return;
    }
    stats.hp = Math.max(0, stats.hp - damage);
    stats.hurtInvulnTimer = 0.72;
    triggerCharacterAction(player, 'Hit', 0.34);

    // Leve knockback horizontal afastando da fonte
    const kx = player.position.x - sourcePos.x;
    const kz = player.position.z - sourcePos.z;
    const kl = Math.max(0.01, Math.hypot(kx, kz));
    player.velocity.x = (kx / kl) * 5.2;
    player.velocity.z = (kz / kl) * 5.2;

    events.push({ type: 'player_hit', position: { ...player.position }, damage });

    if (stats.hp <= 0) {
      // Derrota limpa: recua Iara para entrada da arena com vida cheia e reinicia confronto
      stats.hp = stats.maxHp;
      stats.energy = Math.max(55, stats.energy);
      player.position = { x: 0, y: sampleTerrainHeight(0, -5.5), z: -5.5 };
      player.velocity = { x: 0, y: 0, z: 0 };
      triggerCharacterAction(player, 'Recover', 0.55);
      guardian.hp = guardian.maxHp;
      guardian.phase = 1;
      guardian.shieldActive = false;
      guardian.state = 'Rest';
      guardian.active = false;
      guardian.projectiles = [];
      guardian.shockwaves = [];
      events.push({ type: 'player_defeated', position: { ...player.position } });
    }
  };

  // Verifica Melee do Guardiao disparado neste frame
  for (let i = prevLen; i < events.length; i += 1) {
    const ev = events[i];
    if (ev.type === 'guardian_melee') {
      const dist = Math.hypot(player.position.x - ev.position.x, player.position.z - ev.position.z);
      if (dist <= (ev.radius || 3.4)) {
        applyHitToPlayer(ev.damage || 18, guardian.position);
      }
    }
  }

  // Verifica Projeteis Magicos do Guardiao
  for (const proj of guardian.projectiles) {
    if (!proj.active) continue;
    const dist = Math.hypot(
      player.position.x - proj.position.x,
      player.position.z - proj.position.z
    );
    const verticalOk = Math.abs((player.position.y + 0.9) - proj.position.y) < 1.35;
    if (dist <= proj.radius + 0.48 && verticalOk) {
      proj.active = false;
      applyHitToPlayer(proj.damage, proj.position);
    }
  }

  // Verifica Ondas Sismicas (AoE) — EVITAVEIS COM SALTO! (playerHeightAboveGround > 0.72m)
  const playerHeightAboveGround =
    player.position.y - sampleTerrainHeight(player.position.x, player.position.z);
  for (const wave of guardian.shockwaves) {
    if (!wave.active || wave.hitPlayer) continue;
    const dist = Math.hypot(player.position.x - wave.origin.x, player.position.z - wave.origin.z);
    if (Math.abs(dist - wave.radius) < 0.85 && playerHeightAboveGround < 0.72) {
      wave.hitPlayer = true;
      applyHitToPlayer(wave.damage, wave.origin);
    }
  }

  return events;
}
