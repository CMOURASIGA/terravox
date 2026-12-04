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
