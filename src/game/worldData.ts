import {
  EcologyClue,
  KnowledgeShrinePoint,
  ObstacleCylinder,
  SurfaceType,
  Vec3,
  WorldRelicPoint,
} from './types';
import { getTerritoryManifest } from './territories/catalog';
import {
  getTerritoryColliders,
  getTerritorySurfaceAt,
  getTerritoryZoneNameAt,
  sampleBrazilExactHeight,
  sampleTerritoryHeight,
} from './territories/terrainMath';
import type { TerritoryManifest } from './territories/types';

let activeManifest: TerritoryManifest = getTerritoryManifest('brasil');

/**
 * Seleciona o territorio ativo para o motor compartilhado (OS-TVX-003).
 * Mantem 'brasil' como padrao retrocompativel para testes unitarios existentes.
 */
export function setActiveTerritory(territoryId: string): TerritoryManifest {
  activeManifest = getTerritoryManifest(territoryId);
  return activeManifest;
}

export function getActiveTerritory(): TerritoryManifest {
  return activeManifest;
}

export function sampleTerrainHeight(x: number, z: number): number {
  return sampleTerritoryHeight(activeManifest, x, z);
}

export function sampleSurfaceType(x: number, z: number): SurfaceType {
  return getTerritorySurfaceAt(activeManifest, x, z);
}

export function getZoneNameAt(x: number, z: number): string {
  return getTerritoryZoneNameAt(activeManifest, x, z);
}

export function getActiveStaticObstacles(): ObstacleCylinder[] {
  return getTerritoryColliders(activeManifest);
}

export function getActiveEcologyClues(): EcologyClue[] {
  return activeManifest.clues.map((c, idx) => ({
    id: c.id,
    title: c.title,
    shortLabel: c.title.split(' ').slice(0, 2).join(' '),
    position: c.position,
    summary: c.discoveryText,
    gameplayEffect: `Pista ${idx + 1}/3 de ${activeManifest.focusSiteName} — ${c.scientificNote}`,
  }));
}

export function getActiveKnowledgeShrines(): KnowledgeShrinePoint[] {
  const rewards = [
    '+15 Energia Espiritual Máxima',
    '+15 Energia Espiritual Máxima',
    '+15 Vida Máxima',
  ];
  return activeManifest.shrines.map((s, idx) => ({
    id: s.id,
    name: s.name,
    topic: s.topic,
    position: s.position,
    questionIndex: idx,
    rewardLabel: rewards[idx % rewards.length],
  }));
}

export function getActiveWorldRelics(): WorldRelicPoint[] {
  return activeManifest.relics.map((r) => ({
    id: r.id,
    name: r.name,
    region: r.zone,
    position: r.position,
    fact: r.description,
  }));
}

export function getActiveFocusSitePosition(): Vec3 {
  return { ...activeManifest.focusSitePosition };
}

export function getActivePlayerSpawn(): Vec3 {
  return { x: 0, y: sampleTerrainHeight(0, 14.5), z: 14.5 };
}

export function getActiveGuardianHome(): Vec3 {
  return { x: 0, y: sampleTerrainHeight(0, -17.5), z: -17.5 };
}

export function getActivePortalPosition(): Vec3 {
  return { x: 0, y: sampleTerrainHeight(0, -28.5), z: -28.5 };
}

export const WORLD_BOUNDS = {
  minX: -27,
  maxX: 27,
  minZ: -33,
  maxZ: 21,
};

// Exportacoes estaticas retrocompativeis (Brasil padrao)
export const PLAYER_SPAWN: Vec3 = {
  x: 0,
  y: sampleBrazilExactHeight(0, 14.5),
  z: 14.5,
};

export const GUARDIAN_HOME: Vec3 = {
  x: 0,
  y: sampleBrazilExactHeight(0, -17.5),
  z: -17.5,
};

export const PORTAL_POSITION: Vec3 = {
  x: 0,
  y: sampleBrazilExactHeight(0, -28.5),
  z: -28.5,
};

export const SPRING_BASIN_POSITION: Vec3 = {
  x: 10.5,
  y: sampleBrazilExactHeight(10.5, 4.5),
  z: 4.5,
};

export const ECOLOGY_CLUES: EcologyClue[] = getActiveEcologyClues();
export const KNOWLEDGE_SHRINES: KnowledgeShrinePoint[] = getActiveKnowledgeShrines();
export const WORLD_RELICS: WorldRelicPoint[] = getActiveWorldRelics();
export const STATIC_OBSTACLES: ObstacleCylinder[] = getTerritoryColliders(getTerritoryManifest('brasil'));
