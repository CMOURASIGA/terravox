import type { SurfaceType, Vec3 } from '../types';

export type BiomeKind =
  | 'rainforest'
  | 'mesoamerican'
  | 'desert'
  | 'autumn_temple'
  | 'alpine'
  | 'underwater'
  | 'savanna'
  | 'orbital'
  | 'sacred_temple'
  | 'ancient_citadel'
  | 'boreal'
  | 'volcanic'
  | 'polar'
  | 'coastal'
  | 'futuristic'
  | 'lunar'
  | 'final_sanctum';

export type GuardianArchetype = 'roots' | 'sunstone' | 'wind' | 'coral' | 'frost' | 'astral';

export type BiomeKitId =
  | 'forest_brazil'
  | 'mexico_pyramid'
  | 'egypt_temple'
  | 'japan_pagoda'
  | 'ocean_ruins'
  | 'lunar_outpost'
  | 'classical_monument'
  | 'alpine_peak';

export type PhysicsMode = 'standard' | 'underwater' | 'low_gravity' | 'icy';

export type SkyEffectKind =
  | 'sunbeams'
  | 'aurora'
  | 'stars'
  | 'caustics'
  | 'embers'
  | 'petals'
  | 'sand_motes'
  | 'snow';

export type WaterStyleKind = 'turquoise' | 'deep_ocean' | 'lava' | 'ice' | 'none' | 'starfield';

export type AudioThemeKind =
  | 'forest'
  | 'desert'
  | 'oriental'
  | 'ocean'
  | 'ice'
  | 'volcanic'
  | 'space'
  | 'citadel';

export type FloraPresetKind =
  | 'atlantic_forest'
  | 'jungle_palms'
  | 'desert_palms'
  | 'autumn_maple'
  | 'alpine_pines'
  | 'coral_reef'
  | 'savanna_baobab'
  | 'crystal_spires'
  | 'cyber_beacons'
  | 'volcanic_vents'
  | 'lunar_rocks'
  | 'garden_cypress';

export interface TerritoryClueManifest {
  id: string;
  title: string;
  position: Vec3;
  discoveryText: string;
  scientificNote: string;
}

export interface TerritoryShrineManifest {
  id: string;
  name: string;
  topic: string;
  position: Vec3;
  prompt: string;
  options: [string, string, string, string];
  correctAnswer: string;
  explanation: string;
}

export interface TerritoryRelicManifest {
  id: string;
  name: string;
  zone: string;
  description: string;
  position: Vec3;
}

export interface TerritoryGuardianManifest {
  archetype: GuardianArchetype;
  modelUrl?: string;
  name: string;
  title: string;
  maxHp: number;
  speedScale: number;
  damageScale: number;
  scale: number;
  colorPrimary: string;
  colorPhase2: string;
  tintHex?: string;
  attackFocus: 'balanced' | 'melee' | 'ranged' | 'aoe';
  vulnerabilityHint: string;
}

export interface TerrainMathProfile {
  seed: number;
  hillAmp: number;
  hillFreq: number;
  miranteHeight: number;
  basinDepth: number;
  valleyRimHeight: number;
  useBrazilExact?: boolean;
}

export interface TerritoryManifest {
  id: string;
  order: number;
  level: number;
  name: string;
  subtitle: string;
  regionTitle: string;
  portalName: string;
  emoji: string;
  biome: BiomeKind;
  biomeKit: BiomeKitId;
  floraPreset: FloraPresetKind;
  physicsMode: PhysicsMode;
  gravity: number;
  moveSpeedScale: number;
  jumpImpulseScale: number;
  groundSurface: SurfaceType;
  loadingFact: string;
  narrativeIntro: string;
  narrativeVictory: string;
  cardGradient: string;
  skyColor: string;
  fogColor: string;
  fogDensity: number;
  sunColor: string;
  sunIntensity: number;
  sunPosition: [number, number, number];
  hemiSky: string;
  hemiGround: string;
  groundColor: string;
  trailColor: string;
  accentColor: string;
  waterStyle: WaterStyleKind;
  skyEffect: SkyEffectKind;
  audioTheme: AudioThemeKind;
  terrain: TerrainMathProfile;
  focusSiteName: string;
  focusSitePosition: Vec3;
  abilityName: string;
  abilityColor: string;
  clues: [TerritoryClueManifest, TerritoryClueManifest, TerritoryClueManifest];
  shrines: [TerritoryShrineManifest, TerritoryShrineManifest, TerritoryShrineManifest];
  relics: TerritoryRelicManifest[];
  guardian: TerritoryGuardianManifest;
  rewards: {
    xp: number;
    coins: number;
  };
}
