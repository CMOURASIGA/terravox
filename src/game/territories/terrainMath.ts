import type { ObstacleCylinder, SurfaceType, Vec3 } from '../types';
import type { TerritoryManifest } from './types';

export const SHARED_PLAYER_SPAWN: Vec3 = { x: 0, y: 0, z: 14.5 };
export const SHARED_GUARDIAN_HOME: Vec3 = { x: 0, y: 0, z: -17.5 };
export const SHARED_PORTAL_POS: Vec3 = { x: 0, y: 0.65, z: -28.5 };
export const SHARED_ARENA_CENTER = { x: 0, z: -16.5 };
export const SHARED_ARENA_RADIUS = 10.6;
export const SHARED_WORLD_BOUNDS = {
  minX: -27,
  maxX: 27,
  minZ: -33,
  maxZ: 21,
};

/**
 * Formula exata do terreno da Floresta do Brasil (1:1 com environment.glb do Blender!).
 */
export function sampleBrazilExactHeight(x: number, z: number): number {
  const springDx = x - 10.5;
  const springDz = z - 4.5;
  const springBasin = -0.72 * Math.exp(-(springDx * springDx + springDz * springDz) / 22.0);

  const streamCx = 10.5 + 2.4 * Math.sin(z * 0.14);
  const streamDist = Math.abs(x - streamCx);
  const streamMask = z > -10 && z < 16 ? Math.exp(-(streamDist * streamDist) / 5.2) : 0;
  const streamBed = -0.42 * streamMask;

  const miranteDx = x - 14.8;
  const miranteDz = z + 5.5;
  const mirantePlateau = 1.65 * Math.exp(-(miranteDx * miranteDx + miranteDz * miranteDz) / 28.0);

  const ruinsDx = x + 13.5;
  const ruinsDz = z + 5.0;
  const ruinsTerrace = 0.85 * Math.exp(-(ruinsDx * ruinsDx + ruinsDz * ruinsDz) / 34.0);

  const arenaDist = Math.hypot(x, z + 16.5);
  const arenaFlat = Math.min(1, Math.max(0, (arenaDist - 7.5) / 5.5));

  const portalDais = 0.65 * Math.exp(-(x * x + (z + 28.5) * (z + 28.5)) / 20.0);

  const undulation =
    (0.28 * Math.sin(x * 0.14 + z * 0.09) + 0.22 * Math.cos(z * 0.16 - x * 0.08)) * arenaFlat;
  const rimRadial = Math.max(0, Math.hypot(x * 0.92, (z + 4.0) * 0.72) - 22.0);
  const valleyWalls = Math.min(8.5, rimRadial * rimRadial * 0.048);

  return (
    (springBasin + streamBed + mirantePlateau + ruinsTerrace + undulation) * (0.2 + 0.8 * arenaFlat) +
    portalDais +
    valleyWalls
  );
}

/**
 * Amostrador deterministico de altura 3D compartilhado 1:1 entre a malha de terreno
 * do territorio ativo e o motor de fisica (`physicsSystem.ts`).
 */
export function sampleTerritoryHeight(manifest: TerritoryManifest, x: number, z: number): number {
  if (manifest.terrain.useBrazilExact) {
    return sampleBrazilExactHeight(x, z);
  }
  const t = manifest.terrain;
  const focusDx = x - manifest.focusSitePosition.x;
  const focusDz = z - manifest.focusSitePosition.z;
  const focusBasin = -t.basinDepth * Math.exp(-(focusDx * focusDx + focusDz * focusDz) / 24.0);

  const miranteDx = x - 14.5;
  const miranteDz = z + 5.5;
  const mirantePlateau = t.miranteHeight * Math.exp(-(miranteDx * miranteDx + miranteDz * miranteDz) / 30.0);

  const westDx = x + 13.5;
  const westDz = z + 4.5;
  const westTerrace = t.miranteHeight * 0.55 * Math.exp(-(westDx * westDx + westDz * westDz) / 34.0);

  const arenaDist = Math.hypot(x, z + 16.5);
  const arenaFlat = Math.min(1, Math.max(0, (arenaDist - 7.8) / 5.5));
  const portalDais = 0.65 * Math.exp(-(x * x + (z + 28.5) * (z + 28.5)) / 22.0);

  const spawnDist = Math.hypot(x, z - 14.5);
  const spawnFlat = Math.min(1, Math.max(0, (spawnDist - 3.5) / 4.0));

  const ph = t.seed * 0.73;
  const undulation =
    (t.hillAmp * Math.sin(x * t.hillFreq + z * (t.hillFreq * 0.7) + ph) +
      t.hillAmp * 0.75 * Math.cos(z * (t.hillFreq * 1.1) - x * (t.hillFreq * 0.6) - ph)) *
    arenaFlat *
    spawnFlat;

  const rimRadial = Math.max(0, Math.hypot(x * 0.92, (z + 4.0) * 0.72) - 22.5);
  const valleyWalls = Math.min(t.valleyRimHeight, rimRadial * rimRadial * 0.045);

  return (
    (focusBasin + mirantePlateau + westTerrace + undulation) * (0.22 + 0.78 * arenaFlat) +
    portalDais +
    valleyWalls
  );
}

export function getTerritorySurfaceAt(manifest: TerritoryManifest, x: number, z: number): SurfaceType {
  if (manifest.physicsMode === 'underwater') return 'water';
  if (manifest.terrain.useBrazilExact) {
    const streamCenterX = 10.5 + 2.4 * Math.sin(z * 0.14);
    if (z > -9 && z < 14 && Math.abs(x - streamCenterX) < 1.85) return 'water';
    if (Math.hypot(x, z + 28.5) < 4.5 || Math.hypot(x + 13.5, z + 5.0) < 5.5) return 'stone';
    if (Math.hypot(x, z + 16.5) < 9.2) return 'dirt';
    const trailX = 1.6 * Math.sin(z * 0.18);
    if (z > -12 && z < 18 && Math.abs(x - trailX) < 2.2) return 'dirt';
    return 'grass';
  }
  if (manifest.waterStyle === 'turquoise' || manifest.waterStyle === 'deep_ocean') {
    const dFocus = Math.hypot(x - manifest.focusSitePosition.x, z - manifest.focusSitePosition.z);
    if (dFocus < 2.9) return 'water';
  }
  const dPortal = Math.hypot(x - SHARED_PORTAL_POS.x, z - SHARED_PORTAL_POS.z);
  if (dPortal < 4.5) return 'stone';
  if (Math.hypot(x + 13.5, z + 5.0) < 5.5) return 'stone';
  return manifest.groundSurface;
}

export function getTerritoryZoneNameAt(manifest: TerritoryManifest, x: number, z: number): string {
  if (Math.hypot(x, z + 28.5) < 6.8) return `Santuário — ${manifest.portalName}`;
  if (Math.hypot(x - SHARED_ARENA_CENTER.x, z - SHARED_ARENA_CENTER.z) < 11.2) {
    return `Arena — ${manifest.guardian.name}`;
  }
  if (Math.hypot(x - manifest.focusSitePosition.x, z - manifest.focusSitePosition.z) < 7.0) {
    return manifest.focusSiteName;
  }
  if (x > 10.5 && z < 0) return `Mirante de ${manifest.name}`;
  if (x < -9.0 && z < 2) return `Santuário Oeste — ${manifest.subtitle}`;
  return `${manifest.name} · ${manifest.regionTitle}`;
}

export function getTerritoryColliders(manifest: TerritoryManifest): ObstacleCylinder[] {
  if (manifest.terrain.useBrazilExact) {
    return [
      { x: -6.8, z: 13.8, r: 1.05, kind: 'tree' },
      { x: -7.6, z: 12.2, r: 1.05, kind: 'tree' },
      { x: 7.4, z: 12.6, r: 1.05, kind: 'tree' },
      { x: -11.5, z: 4.5, r: 1.15, kind: 'tree' },
      { x: -14.2, z: -1.5, r: 1.1, kind: 'tree' },
      { x: 16.2, z: 10.2, r: 1.1, kind: 'tree' },
      { x: -12.8, z: -15.2, r: 1.25, kind: 'tree' },
      { x: 13.4, z: -14.8, r: 1.25, kind: 'tree' },
      { x: -9.8, z: -26.4, r: 1.2, kind: 'tree' },
      { x: 9.8, z: -26.4, r: 1.2, kind: 'tree' },
      { x: -2.4, z: -28.5, r: 0.95, kind: 'portal' },
      { x: 2.4, z: -28.5, r: 0.95, kind: 'portal' },
    ];
  }
  return [
    { x: -2.4, z: -28.5, r: 0.95, kind: 'portal' },
    { x: 2.4, z: -28.5, r: 0.95, kind: 'portal' },
    { x: -10.5, z: 10.0, r: 1.05, kind: 'ruin' },
    { x: 10.5, z: 10.0, r: 1.05, kind: 'ruin' },
    { x: -10.5, z: -2.0, r: 1.05, kind: 'ruin' },
    { x: 10.5, z: -2.0, r: 1.05, kind: 'ruin' },
    { x: -12.5, z: -14.0, r: 1.15, kind: 'ruin' },
    { x: 12.5, z: -14.0, r: 1.15, kind: 'ruin' },
  ];
}
