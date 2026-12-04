import { InteractivePrompt, Vec3 } from './types';
import {
  getActiveEcologyClues,
  getActiveFocusSitePosition,
  getActiveGuardianHome,
  getActiveKnowledgeShrines,
  getActivePortalPosition,
  getActiveTerritory,
  getActiveWorldRelics,
} from './worldData';

export interface LearningProgressState {
  discoveredClues: string[];
  springRestored: boolean;
  completedShrines: string[];
  discoveredRelics: string[];
  portalAwakened: boolean;
  adventureCompleted: boolean;
}

export function createLearningProgress(
  initial?: Partial<LearningProgressState>
): LearningProgressState {
  return {
    discoveredClues: [...(initial?.discoveredClues || [])],
    springRestored: Boolean(initial?.springRestored),
    completedShrines: [...(initial?.completedShrines || [])],
    discoveredRelics: [...(initial?.discoveredRelics || [])],
    portalAwakened: Boolean(initial?.portalAwakened),
    adventureCompleted: Boolean(initial?.adventureCompleted),
  };
}

export interface CurrentObjective {
  title: string;
  detail: string;
  target: Vec3;
}

export function resolveCurrentObjective(
  progress: LearningProgressState,
  guardianPurified: boolean
): CurrentObjective {
  const manifest = getActiveTerritory();
  const clues = getActiveEcologyClues();
  const portalPos = getActivePortalPosition();
  const focusPos = getActiveFocusSitePosition();
  const guardianPos = getActiveGuardianHome();

  if (progress.adventureCompleted) {
    return {
      title: `${manifest.name} Restaurada`,
      detail: `Explore livremente ou atravesse o ${manifest.portalName} quando desejar.`,
      target: portalPos,
    };
  }
  if (guardianPurified) {
    return {
      title: `Ative o ${manifest.portalName}`,
      detail: `${manifest.guardian.name} foi purificado! Aproxime-se do ${manifest.portalName} ao norte.`,
      target: portalPos,
    };
  }
  if (!progress.springRestored) {
    if (progress.discoveredClues.length < clues.length) {
      const nextClue = clues.find((c) => !progress.discoveredClues.includes(c.id)) || clues[0];
      return {
        title: `Investigue ${manifest.focusSiteName} (${progress.discoveredClues.length}/${clues.length})`,
        detail: `Siga o Beija-luz para examinar: ${nextClue.title}.`,
        target: nextClue.position,
      };
    }
    return {
      title: `Restaure ${manifest.focusSiteName}`,
      detail: `Integre as 3 descobertas para despertar ${manifest.abilityName}.`,
      target: focusPos,
    };
  }
  return {
    title: `Purifique ${manifest.guardian.name}`,
    detail: manifest.guardian.vulnerabilityHint,
    target: guardianPos,
  };
}

export function findNearestInteractivePrompt(
  playerPos: Vec3,
  progress: LearningProgressState,
  guardianPurified: boolean
): InteractivePrompt | null {
  const manifest = getActiveTerritory();
  const clues = getActiveEcologyClues();
  const shrines = getActiveKnowledgeShrines();
  const relics = getActiveWorldRelics();
  const focusPos = getActiveFocusSitePosition();
  const portalPos = getActivePortalPosition();
  const candidates: InteractivePrompt[] = [];

  const pushIfClose = (
    id: string,
    kind: InteractivePrompt['kind'],
    label: string,
    sublabel: string,
    pos: Vec3,
    maxDist: number
  ) => {
    const dist = Math.hypot(playerPos.x - pos.x, playerPos.z - pos.z);
    if (dist <= maxDist) {
      candidates.push({ id, kind, label, sublabel, position: pos, distance: dist });
    }
  };

  for (const clue of clues) {
    if (!progress.discoveredClues.includes(clue.id)) {
      pushIfClose(clue.id, 'clue', `Examinar ${clue.shortLabel}`, clue.title, clue.position, 2.9);
    }
  }

  if (!progress.springRestored) {
    const ready = progress.discoveredClues.length >= clues.length;
    pushIfClose(
      'spring-basin',
      'spring',
      ready ? `Restaurar ${manifest.focusSiteName}` : `${manifest.focusSiteName} (${progress.discoveredClues.length}/3 pistas)`,
      ready ? `Desbloqueia ${manifest.abilityName}` : 'Investigue as 3 pistas ao redor',
      focusPos,
      3.5
    );
  }

  for (const shrine of shrines) {
    if (!progress.completedShrines.includes(shrine.id)) {
      pushIfClose(shrine.id, 'shrine', `Despertar ${shrine.name}`, shrine.rewardLabel, shrine.position, 3.0);
    }
  }

  for (const relic of relics) {
    if (!progress.discoveredRelics.includes(relic.id)) {
      pushIfClose(relic.id, 'relic', `Coletar ${relic.name}`, relic.region, relic.position, 2.6);
    }
  }

  if (guardianPurified) {
    pushIfClose(
      'portal-aguas',
      'portal',
      `Ativar ${manifest.portalName}`,
      `Concluir ${manifest.name}`,
      portalPos,
      4.4
    );
  }

  const springReady = progress.discoveredClues.length >= clues.length;
  candidates.sort((a, b) => {
    const aUnreadySpring = a.kind === 'spring' && !springReady ? 1 : 0;
    const bUnreadySpring = b.kind === 'spring' && !springReady ? 1 : 0;
    if (aUnreadySpring !== bUnreadySpring) return aUnreadySpring - bUnreadySpring;
    return a.distance - b.distance;
  });
  return candidates[0] || null;
}

export interface InteractionOutcome {
  applied: boolean;
  kind: InteractivePrompt['kind'];
  portalCompleted?: boolean;
  requiresShrineModal?: boolean;
}

/**
 * Regra oficial unica de execucao de interacao contextual [E] (pistas, foco, reliquias, portal).
 * Compartilhada entre o fluxo oficial da aplicacao e testes funcionais da campanha (TVX-FASE-003-RT02).
 */
export function applyOfficialInteraction(
  prompt: InteractivePrompt,
  progress: LearningProgressState,
  combat: { waterPulseUnlocked: boolean; energy: number; maxEnergy: number; relicBonusMultiplier: number },
  guardianPurified: boolean
): InteractionOutcome {
  const clues = getActiveEcologyClues();

  if (prompt.kind === 'clue') {
    if (!progress.discoveredClues.includes(prompt.id)) {
      progress.discoveredClues.push(prompt.id);
      combat.energy = Math.min(combat.maxEnergy, combat.energy + 18);
      return { applied: true, kind: 'clue' };
    }
    return { applied: false, kind: 'clue' };
  }

  if (prompt.kind === 'spring') {
    if (!progress.springRestored && progress.discoveredClues.length >= clues.length) {
      progress.springRestored = true;
      combat.waterPulseUnlocked = true;
      combat.energy = combat.maxEnergy;
      return { applied: true, kind: 'spring' };
    }
    return { applied: false, kind: 'spring' };
  }

  if (prompt.kind === 'relic') {
    if (!progress.discoveredRelics.includes(prompt.id)) {
      progress.discoveredRelics.push(prompt.id);
      combat.relicBonusMultiplier = +(1 + progress.discoveredRelics.length * 0.1).toFixed(2);
      return { applied: true, kind: 'relic' };
    }
    return { applied: false, kind: 'relic' };
  }

  if (prompt.kind === 'shrine') {
    return { applied: false, kind: 'shrine', requiresShrineModal: true };
  }

  if (prompt.kind === 'portal') {
    if (guardianPurified) {
      progress.portalAwakened = true;
      progress.adventureCompleted = true;
      return { applied: true, kind: 'portal', portalCompleted: true };
    }
    return { applied: false, kind: 'portal' };
  }

  return { applied: false, kind: prompt.kind };
}

/**
 * Regra oficial unica de validacao de resposta de santuario (Marco do Saber).
 */
export function applyOfficialShrineAnswer(
  shrineId: string,
  answer: string,
  progress: LearningProgressState,
  combat: { energy: number; maxEnergy: number }
): { correct: boolean; explanation: string } {
  const manifest = getActiveTerritory();
  const shrine = manifest.shrines.find((s) => s.id === shrineId);
  if (!shrine) return { correct: false, explanation: '' };
  const correct = answer === shrine.correctAnswer;
  if (correct && !progress.completedShrines.includes(shrineId)) {
    progress.completedShrines.push(shrineId);
    combat.energy = Math.min(combat.maxEnergy, combat.energy + 35);
  }
  return { correct, explanation: shrine.explanation };
}

