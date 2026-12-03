import { LEVELS_1_TO_5_MANIFESTS } from './levels1to5';
import { LEVELS_6_TO_10_MANIFESTS } from './levels6to10';
import type { TerritoryManifest } from './types';

export const ALL_TERRITORY_MANIFESTS: TerritoryManifest[] = [
  ...LEVELS_1_TO_5_MANIFESTS,
  ...LEVELS_6_TO_10_MANIFESTS,
];

export const TERRITORY_MANIFEST_MAP: Record<string, TerritoryManifest> = Object.fromEntries(
  ALL_TERRITORY_MANIFESTS.map((m) => [m.id, m])
);

export const TOTAL_TERRITORIES = ALL_TERRITORY_MANIFESTS.length;
export const MAX_TERRITORY_LEVEL = Math.max(...ALL_TERRITORY_MANIFESTS.map((m) => m.level));

export function getTerritoryManifest(territoryId: string): TerritoryManifest {
  return TERRITORY_MANIFEST_MAP[territoryId] ?? TERRITORY_MANIFEST_MAP.brasil;
}

export function getTerritoriesByLevel(level: number): TerritoryManifest[] {
  return ALL_TERRITORY_MANIFESTS.filter((m) => m.level === level);
}

export function getAllTerritoryIds(): string[] {
  return ALL_TERRITORY_MANIFESTS.map((m) => m.id);
}
