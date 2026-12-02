import { InteractivePrompt, Vec3 } from './types';
import {
  ECOLOGY_CLUES,
  GUARDIAN_HOME,
  KNOWLEDGE_SHRINES,
  PORTAL_POSITION,
  SPRING_BASIN_POSITION,
  WORLD_RELICS,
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
  if (progress.adventureCompleted) {
    return {
      title: 'Floresta do Brasil Restaurada',
      detail: 'Explore livremente o vale ou atravesse o Portal das Águas quando desejar.',
      target: PORTAL_POSITION,
    };
  }
  if (guardianPurified) {
    return {
      title: 'Ative o Portal das Águas',
      detail: 'O Guardião foi purificado. Aproxime-se do Portal das Águas ao norte.',
      target: PORTAL_POSITION,
    };
  }
  if (!progress.springRestored) {
    if (progress.discoveredClues.length < ECOLOGY_CLUES.length) {
      const nextClue =
        ECOLOGY_CLUES.find((c) => !progress.discoveredClues.includes(c.id)) || ECOLOGY_CLUES[0];
      return {
        title: `Investigue a Nascente (${progress.discoveredClues.length}/${ECOLOGY_CLUES.length})`,
        detail: `Siga o Beija-luz para examinar: ${nextClue.title}.`,
        target: nextClue.position,
      };
    }
    return {
      title: 'Restaure a Bacia da Nascente',
      detail: 'Integre as 3 descobertas ecológicas na Nascente para despertar o Pulso das Águas.',
      target: SPRING_BASIN_POSITION,
    };
  }
  return {
    title: 'Purifique o Guardião das Raízes',
    detail: 'Avance à Arena Norte. Use o cajado, esquiva e o Pulso das Águas (Q) no escudo.',
    target: GUARDIAN_HOME,
  };
}

export function findNearestInteractivePrompt(
  playerPos: Vec3,
  progress: LearningProgressState,
  guardianPurified: boolean
): InteractivePrompt | null {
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

  for (const clue of ECOLOGY_CLUES) {
    if (!progress.discoveredClues.includes(clue.id)) {
      pushIfClose(clue.id, 'clue', `Examinar ${clue.shortLabel}`, clue.title, clue.position, 2.9);
    }
  }

  if (!progress.springRestored) {
    const ready = progress.discoveredClues.length >= ECOLOGY_CLUES.length;
    pushIfClose(
      'spring-basin',
      'spring',
      ready ? 'Restaurar Nascente' : `Nascente (${progress.discoveredClues.length}/3 pistas)`,
      ready ? 'Desbloqueia o Pulso das Águas' : 'Investigue as 3 pistas ao redor',
      SPRING_BASIN_POSITION,
      3.4
    );
  }

  for (const shrine of KNOWLEDGE_SHRINES) {
    if (!progress.completedShrines.includes(shrine.id)) {
      pushIfClose(shrine.id, 'shrine', `Despertar ${shrine.name}`, shrine.rewardLabel, shrine.position, 3.0);
    }
  }

  for (const relic of WORLD_RELICS) {
    if (!progress.discoveredRelics.includes(relic.id)) {
      pushIfClose(relic.id, 'relic', `Coletar ${relic.name}`, relic.region, relic.position, 2.6);
    }
  }

  if (guardianPurified) {
    pushIfClose(
      'portal-aguas',
      'portal',
      'Ativar Portal das Águas',
      'Concluir a Floresta do Brasil',
      PORTAL_POSITION,
      4.2
    );
  }

  candidates.sort((a, b) => a.distance - b.distance);
  return candidates[0] || null;
}
