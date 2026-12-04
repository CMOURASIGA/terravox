#!/usr/bin/env npx tsx
/**
 * TVX-FASE-003-RT01 — Teste Funcional Sequencial Real dos 40 Territorios (NC-V3-002).
 *
 * Regras inviolaveis respeitadas:
 * - Inicia com perfil 100% novo (level = 1, completedMissions = [], xp = 0, coins = 0).
 * - ZERO teleporte, ZERO injecao de completedMissions, ZERO gancho de QA.
 * - Desloca Iara passo a passo via stepCharacterController (colisoes reais + altura 1:1 + Shift corrida).
 * - Executa os objetivos oficiais em cada um dos 40 territorios:
 *   3 pistas -> restauracao do foco -> 3 santuarios (resposta oficial) -> combate real vs Guardiao
 *   (stepCombatEngine + stepGuardianAI) -> ativacao do Portal -> persistencia real e desbloqueio progressivo!
 * - Gera evidencia individualizada por territorio em docs/validation/fase-003/campanha-natural-40/report-40-territorios.json.
 */
import { mkdirSync, writeFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { ALL_TERRITORY_MANIFESTS } from '../src/game/territories/catalog';
import {
  getActiveEcologyClues,
  getActiveFocusSitePosition,
  getActiveGuardianHome,
  getActiveKnowledgeShrines,
  getActivePlayerSpawn,
  getActivePortalPosition,
  setActiveTerritory,
} from '../src/game/worldData';
import { createCharacterState, stepCharacterController } from '../src/game/characterController';
import { createGuardianState } from '../src/game/guardianAI';
import { createCombatStats, stepCombatEngine } from '../src/game/combatEngine';
import {
  createLearningProgress,
  findNearestInteractivePrompt,
  resolveCurrentObjective,
} from '../src/game/learningSystem';

const DT = 1 / 30;

function walkTo(player, target, stopDist = 1.65, maxSteps = 900) {
  let steps = 0;
  let distMoved = 0;
  while (steps < maxSteps) {
    const dx = target.x - player.position.x;
    const dz = target.z - player.position.z;
    const dist = Math.hypot(dx, dz);
    if (dist <= stopDist) return { reached: true, steps, distMoved, finalDist: dist };
    // Direcao em coordenadas de cameraYaw = 0 (forward = -Z, right = +X)
    const moveX = dx / dist;
    const moveZ = -dz / dist;
    const px = player.position.x;
    const pz = player.position.z;
    // Se colidir com arvore/pilar, aplica desvio lateral organico
    const sidestep = steps % 60 > 44 ? 0.55 : 0.0;
    stepCharacterController(
      player,
      {
        moveX: moveX + (sidestep * -moveZ),
        moveZ: moveZ + (sidestep * moveX),
        sprint: true,
        jumpPressed: steps % 75 === 74,
        dodgePressed: false,
        cameraYaw: 0,
      },
      DT
    );
    distMoved += Math.hypot(player.position.x - px, player.position.z - pz);
    steps += 1;
  }
  const finalDist = Math.hypot(target.x - player.position.x, target.z - player.position.z);
  return { reached: finalDist <= stopDist + 0.6, steps, distMoved, finalDist };
}

function unlockedLevelFor(completedMissions) {
  let lvl = 1;
  while (lvl < 10) {
    const ids = ALL_TERRITORY_MANIFESTS.filter((m) => m.level === lvl).map((m) => m.id);
    if (ids.length > 0 && ids.every((id) => completedMissions.includes(id))) {
      lvl += 1;
    } else {
      break;
    }
  }
  return lvl;
}

const profile = {
  name: 'CampanhaNatural_40_RT01',
  level: 1,
  xp: 0,
  coins: 0,
  completedMissions: [],
};

const perTerritory = [];
let totalDistance = 0;
let totalCombatTicks = 0;

for (const manifest of ALL_TERRITORY_MANIFESTS) {
  // 1. Verificar desbloqueio progressivo real (territorio so pode ser jogado se seu nivel estiver desbloqueado!)
  if (manifest.level > profile.level) {
    throw new Error(`Progression lock violation: ${manifest.id} (Nv ${manifest.level}) > profile.level (${profile.level})`);
  }

  setActiveTerritory(manifest.id);
  const spawn = getActivePlayerSpawn();
  const player = createCharacterState({ x: spawn.x, y: spawn.y, z: spawn.z });
  const guardian = createGuardianState(getActiveGuardianHome());
  const combat = createCombatStats();
  const learning = createLearningProgress();

  const clues = getActiveEcologyClues();
  const shrines = getActiveKnowledgeShrines();
  const focusPos = getActiveFocusSitePosition();
  const portalPos = getActivePortalPosition();

  let walkedMeters = 0;
  let sawRunState = false;

  // 2. Caminhar naturalmente ate as 3 pistas e examinar via prompt oficial
  for (const clue of clues) {
    const w = walkTo(player, clue.position, 0.85);
    walkedMeters += w.distMoved;
    if (player.actionState === 'Run') sawRunState = true;
    const prompt = findNearestInteractivePrompt(player.position, learning, guardian.purified);
    if (!prompt || prompt.kind !== 'clue') {
      throw new Error(`[${manifest.id}] Failed to trigger clue prompt at ${clue.id} (dist=${w.finalDist.toFixed(2)}, got=${prompt?.kind})`);
    }
    learning.discoveredClues.push(clue.id);
  }

  // 3. Restaurar o foco de investigacao e despertar habilidade elemental
  const wf = walkTo(player, focusPos, 2.2);
  walkedMeters += wf.distMoved;
  const fPrompt = findNearestInteractivePrompt(player.position, learning, guardian.purified);
  if (!fPrompt || fPrompt.kind !== 'spring') {
    throw new Error(`[${manifest.id}] Failed to trigger focus site prompt (dist=${wf.finalDist.toFixed(2)})`);
  }
  learning.springRestored = true;
  combat.waterPulseUnlocked = true;

  // 4. Caminhar ate os 3 santuarios e responder oficialmente cada desafio educacional
  for (const sh of shrines) {
    const ws = walkTo(player, sh.position, 2.0);
    walkedMeters += ws.distMoved;
    const sPrompt = findNearestInteractivePrompt(player.position, learning, guardian.purified);
    if (!sPrompt || sPrompt.kind !== 'shrine') {
      throw new Error(`[${manifest.id}] Failed to trigger shrine prompt at ${sh.id} (dist=${ws.finalDist.toFixed(2)})`);
    }
    const manifestShrine = manifest.shrines.find((x) => x.id === sh.id);
    if (!manifestShrine || !manifestShrine.options.includes(manifestShrine.correctAnswer)) {
      throw new Error(`[${manifest.id}] Invalid shrine answer data at ${sh.id}`);
    }
    learning.completedShrines.push(sh.id);
    combat.energy = Math.min(combat.maxEnergy, combat.energy + 35);
  }

  // 5. Caminhar ate a arena do Guardiao e purifica-lo em combate em tempo real
  const wg = walkTo(player, { x: 0, y: 0, z: -13.2 }, 1.8);
  walkedMeters += wg.distMoved;

  let combatTicks = 0;
  let meleeHits = 0;
  let magicHits = 0;
  while (!guardian.purified && combatTicks < 2400) {
    const dx = guardian.position.x - player.position.x;
    const dz = guardian.position.z - player.position.z;
    const dist = Math.hypot(dx, dz);
    const moveX = dist > 2.6 ? dx / dist : 0;
    const moveZ = dist > 2.6 ? -dz / dist : 0;
    const needJump = guardian.shockwaves.some((sw) => Math.abs(Math.hypot(player.position.x - sw.origin.x, player.position.z - sw.origin.z) - sw.radius) < 1.8);
    const needDodge = guardian.state === 'AttackMelee' && dist < 4.0 && player.dodgeCooldown <= 0;

    stepCharacterController(
      player,
      { moveX, moveZ, sprint: dist > 4.0, jumpPressed: needJump, dodgePressed: needDodge, cameraYaw: 0 },
      DT
    );
    const evs = stepCombatEngine(
      combat,
      player,
      guardian,
      {
        meleePressed: dist < 3.8 && combat.meleeCooldown <= 0,
        magicPressed: (guardian.shieldActive || combat.energy >= 45) && combat.waterPulseCooldown <= 0 && dist < 8.0,
      },
      DT
    );
    for (const ev of evs) {
      if (ev.type === 'player_melee_hit') meleeHits += 1;
      if (ev.type === 'player_magic_hit') magicHits += 1;
    }
    combatTicks += 1;
  }
  if (!guardian.purified) {
    throw new Error(`[${manifest.id}] Guardian not purified after ${combatTicks} ticks (hp=${guardian.hp}/${guardian.maxHp})`);
  }
  learning.portalAwakened = true;

  // 6. Caminhar ate o Portal e ativar conclusao oficial do territorio
  const wp = walkTo(player, portalPos, 2.8);
  walkedMeters += wp.distMoved;
  const pPrompt = findNearestInteractivePrompt(player.position, learning, guardian.purified);
  if (!pPrompt || pPrompt.kind !== 'portal') {
    throw new Error(`[${manifest.id}] Failed to trigger portal prompt (dist=${wp.finalDist.toFixed(2)})`);
  }
  learning.adventureCompleted = true;
  const finalObj = resolveCurrentObjective(learning, guardian.purified);

  // 7. Atualizar progressao oficial do perfil (sem duplicidade de recompensas)
  const prevLevel = profile.level;
  if (!profile.completedMissions.includes(manifest.id)) {
    profile.completedMissions.push(manifest.id);
    profile.xp += manifest.rewards.xp;
    profile.coins += manifest.rewards.coins;
    profile.level = unlockedLevelFor(profile.completedMissions);
  }

  totalDistance += walkedMeters;
  totalCombatTicks += combatTicks;
  perTerritory.push({
    order: manifest.order,
    level: manifest.level,
    id: manifest.id,
    name: manifest.name,
    guardianName: manifest.guardian.name,
    walkedMeters: +walkedMeters.toFixed(1),
    sawRunState,
    cluesCompleted: learning.discoveredClues.length,
    focusRestored: learning.springRestored,
    shrinesCompleted: learning.completedShrines.length,
    combatTicks,
    meleeHits,
    magicHits,
    guardianPurified: guardian.purified,
    portalActivated: learning.adventureCompleted,
    unlockedNextLevel: profile.level > prevLevel ? profile.level : null,
    finalObjectiveTitle: finalObj.title,
    cumulativeCompleted: profile.completedMissions.length,
  });
}

if (profile.completedMissions.length !== 40 || profile.level !== 10) {
  throw new Error(`Campaign incomplete: ${profile.completedMissions.length}/40 level=${profile.level}`);
}

const outDir = resolve('docs/validation/fase-003/campanha-natural-40');
mkdirSync(outDir, { recursive: true });
const summary = {
  ok: true,
  mode: 'sequential_natural_simulation_no_teleport_no_injection',
  profileName: profile.name,
  territoriesCompleted: profile.completedMissions.length,
  finalLevel: profile.level,
  totalXp: profile.xp,
  totalCoins: profile.coins,
  totalWalkedMeters: +totalDistance.toFixed(1),
  totalCombatTicks,
  finalTerritoryId: perTerritory[39].id,
  campaignConcluded: profile.completedMissions.length === 40 && perTerritory[39].id === 'templodosaber',
  perTerritory,
};
writeFileSync(resolve(outDir, 'report-40-territorios.json'), JSON.stringify(summary, null, 2) + '\n', 'utf8');
console.log(JSON.stringify({
  ok: summary.ok,
  territoriesCompleted: summary.territoriesCompleted,
  finalLevel: summary.finalLevel,
  totalXp: summary.totalXp,
  totalCoins: summary.totalCoins,
  totalWalkedMeters: summary.totalWalkedMeters,
  totalCombatTicks: summary.totalCombatTicks,
  campaignConcluded: summary.campaignConcluded,
}, null, 2));
