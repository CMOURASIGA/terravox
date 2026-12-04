import type { PlayerProfile } from '../types';
import { ALL_TERRITORY_MANIFESTS, MAX_TERRITORY_LEVEL } from './territories/catalog';

export function territoriesForLevel(level: number): string[] {
  return ALL_TERRITORY_MANIFESTS.filter((t) => t.level === level).map((t) => t.id);
}

export function isLevelComplete(level: number, completedMissions: string[]): boolean {
  const territories = territoriesForLevel(level);
  return territories.length > 0 && territories.every((id) => completedMissions.includes(id));
}

export function unlockedLevelFor(completedMissions: string[]): number {
  let level = 1;
  while (level < MAX_TERRITORY_LEVEL && isLevelComplete(level, completedMissions)) {
    level += 1;
  }
  return level;
}

export function unlockedTerritoriesFor(completedMissions: string[]): string[] {
  const level = unlockedLevelFor(completedMissions);
  return ALL_TERRITORY_MANIFESTS.filter((t) => t.level <= level).map((t) => t.id);
}

export function emptyProfile(name = '', avatar = '🦊'): PlayerProfile {
  return {
    name,
    avatar,
    xp: 0,
    coins: 10,
    level: 1,
    unlockedTerritories: territoriesForLevel(1),
    completedMissions: [],
    adventureXp: {},
  };
}

export function normalizeProfile(value: Partial<PlayerProfile>): PlayerProfile {
  const base = emptyProfile();
  const completedMissions = value.completedMissions || [];
  const level = unlockedLevelFor(completedMissions);
  return {
    ...base,
    ...value,
    avatar: value.avatar || base.avatar,
    level,
    completedMissions,
    unlockedTerritories: [
      ...new Set([
        ...(value.unlockedTerritories || base.unlockedTerritories),
        ...unlockedTerritoriesFor(completedMissions),
      ]),
    ],
    adventureXp: value.adventureXp || {},
  };
}

/**
 * Regra oficial unica de conclusao de territorio, recompensas (sem duplicidade) e desbloqueio progressivo.
 * Compartilhada entre App.tsx e testes funcionais da campanha (TVX-FASE-003-RT02).
 */
export function applyTerritoryCompletion(
  prev: PlayerProfile,
  territoryId: string,
  xp: number,
  coins: number
): PlayerProfile {
  const alreadyEarned = prev.completedMissions.includes(territoryId);
  const earnedXp = alreadyEarned ? 0 : xp;
  const completedMissions = alreadyEarned
    ? prev.completedMissions
    : [...prev.completedMissions, territoryId];
  const level = unlockedLevelFor(completedMissions);
  return {
    ...prev,
    xp: prev.xp + earnedXp,
    coins: prev.coins + (alreadyEarned ? 0 : coins),
    level,
    unlockedTerritories: [
      ...new Set([...prev.unlockedTerritories, ...unlockedTerritoriesFor(completedMissions)]),
    ],
    completedMissions,
    adventureXp: {
      ...prev.adventureXp,
      [territoryId]: (prev.adventureXp[territoryId] || 0) + earnedXp,
    },
  };
}
