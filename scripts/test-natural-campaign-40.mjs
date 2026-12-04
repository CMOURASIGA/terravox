#!/usr/bin/env npx tsx
/**
 * TVX-FASE-003-RT02 — Teste de Integracao Sequencial dos 40 Territorios (NC-V3-002).
 *
 * Usa EXCLUSIVAMENTE as mesmas funcoes oficiais de negocio da aplicacao:
 * - emptyProfile, applyTerritoryCompletion, unlockedLevelFor (src/game/progressionRules.ts — usado por App.tsx)
 * - findNearestInteractivePrompt, applyOfficialInteraction, applyOfficialShrineAnswer (src/game/learningSystem.ts)
 * - stepCharacterController (src/game/characterController.ts)
 * - stepCombatEngine + createGuardianState (src/game/combatEngine.ts / guardianAI.ts)
 * ZERO duplicacao de regras de negocio, ZERO manipulacao direta de learning/profile, ZERO teleporte!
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
  applyOfficialInteraction,
  applyOfficialShrineAnswer,
  createLearningProgress,
  findNearestInteractivePrompt,
  resolveCurrentObjective,
} from '../src/game/learningSystem';
import {
  applyTerritoryCompletion,
  emptyProfile,
  unlockedLevelFor,
} from '../src/game/progressionRules';

const DT = 1 / 30;

function walkTo(player, target, stopDist = 1.65, maxSteps = 900) {
  let steps = 0;
  let distMoved = 0;
  while (steps < maxSteps) {
    const dx = target.x - player.position.x;
    const dz = target.z - player.position.z;
    const dist = Math.hypot(dx, dz);
    if (dist <= stopDist) return { reached: true, steps, distMoved, finalDist: dist };
    const moveX = dx / dist;
    const moveZ = -dz / dist;
    const px = player.position.x;
    const pz = player.position.z;
    const sidestep = steps % 60 > 44 ? 0.55 : 0.0;
    stepCharacterController(
      player,
      {
        moveX: moveX + sidestep * -moveZ,
        moveZ: moveZ + sidestep * moveX,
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

let profile = emptyProfile('CampanhaNatural_40_RT02', '🦊');
const perTerritory = [];
let totalDistance = 0;
let totalCombatTicks = 0;

for (const manifest of ALL_TERRITORY_MANIFESTS) {
  if (!profile.unlockedTerritories.includes(manifest.id) || manifest.level > profile.level) {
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

  // 1. 3 pistas via applyOfficialInteraction
  for (const clue of clues) {
    const w = walkTo(player, clue.position, 0.85);
    walkedMeters += w.distMoved;
    if (player.actionState === 'Run') sawRunState = true;
    const prompt = findNearestInteractivePrompt(player.position, learning, guardian.purified);
    if (!prompt || prompt.kind !== 'clue') {
      throw new Error(`[${manifest.id}] Failed clue prompt at ${clue.id}`);
    }
    const res = applyOfficialInteraction(prompt, learning, combat, guardian.purified);
    if (!res.applied) throw new Error(`[${manifest.id}] Clue interaction not applied`);
  }

  // 2. Restauracao do foco via applyOfficialInteraction
  const wf = walkTo(player, focusPos, 2.2);
  walkedMeters += wf.distMoved;
  const fPrompt = findNearestInteractivePrompt(player.position, learning, guardian.purified);
  if (!fPrompt || fPrompt.kind !== 'spring') throw new Error(`[${manifest.id}] Failed focus prompt`);
  const fRes = applyOfficialInteraction(fPrompt, learning, combat, guardian.purified);
  if (!fRes.applied || !combat.waterPulseUnlocked) throw new Error(`[${manifest.id}] Focus restoration failed`);

  // 3. 3 santuarios via applyOfficialShrineAnswer
  for (const sh of shrines) {
    const ws = walkTo(player, sh.position, 2.0);
    walkedMeters += ws.distMoved;
    const sPrompt = findNearestInteractivePrompt(player.position, learning, guardian.purified);
    if (!sPrompt || sPrompt.kind !== 'shrine') throw new Error(`[${manifest.id}] Failed shrine prompt at ${sh.id}`);
    const manifestShrine = manifest.shrines.find((x) => x.id === sh.id);
    if (!manifestShrine) throw new Error(`[${manifest.id}] Missing shrine manifest ${sh.id}`);
    const ans = applyOfficialShrineAnswer(sh.id, manifestShrine.correctAnswer, learning, combat);
    if (!ans.correct) throw new Error(`[${manifest.id}] Official shrine answer rejected at ${sh.id}`);
  }

  // 4. Combate em tempo real contra o Guardiao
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
    const needJump = guardian.shockwaves.some(
      (sw) => Math.abs(Math.hypot(player.position.x - sw.origin.x, player.position.z - sw.origin.z) - sw.radius) < 1.8
    );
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
  if (!guardian.purified) throw new Error(`[${manifest.id}] Guardian not purified`);

  // 5. Ativacao do Portal via applyOfficialInteraction
  const wp = walkTo(player, portalPos, 2.8);
  walkedMeters += wp.distMoved;
  const pPrompt = findNearestInteractivePrompt(player.position, learning, guardian.purified);
  if (!pPrompt || pPrompt.kind !== 'portal') throw new Error(`[${manifest.id}] Failed portal prompt`);
  const pRes = applyOfficialInteraction(pPrompt, learning, combat, guardian.purified);
  if (!pRes.portalCompleted) throw new Error(`[${manifest.id}] Portal completion failed`);
  const finalObj = resolveCurrentObjective(learning, guardian.purified);

  // 6. Conclusao, recompensas (sem duplicidade) e desbloqueio via applyTerritoryCompletion (mesma funcao do App.tsx!)
  const prevLevel = profile.level;
  profile = applyTerritoryCompletion(profile, manifest.id, manifest.rewards.xp, manifest.rewards.coins);
  // Verifica idempotencia (repetir conclusao nao duplica XP/moedas)
  const xpBeforeDup = profile.xp;
  const coinsBeforeDup = profile.coins;
  profile = applyTerritoryCompletion(profile, manifest.id, manifest.rewards.xp, manifest.rewards.coins);
  if (profile.xp !== xpBeforeDup || profile.coins !== coinsBeforeDup) {
    throw new Error(`[${manifest.id}] Duplicate reward bug detected!`);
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

if (profile.completedMissions.length !== 40 || unlockedLevelFor(profile.completedMissions) !== 10) {
  throw new Error(`Campaign incomplete: ${profile.completedMissions.length}/40`);
}

const outDir = resolve('docs/validation/fase-003/campanha-natural-40');
mkdirSync(outDir, { recursive: true });
const summary = {
  ok: true,
  mode: 'shared_app_business_rules_zero_duplication_zero_teleport',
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
