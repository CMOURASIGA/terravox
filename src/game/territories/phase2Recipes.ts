export type TerrainStyleKind =
  | 'alpine_snow'
  | 'reef_sand'
  | 'savanna_ochre'
  | 'lunar_regolith'
  | 'india_sandstone'
  | 'china_granite'
  | 'marble_plaza'
  | 'red_outback'
  | 'boreal_snow'
  | 'russian_steppe'
  | 'tuscan_cobble'
  | 'morocco_dunes'
  | 'inca_stone'
  | 'kenya_savanna'
  | 'fjord_slate'
  | 'thai_marble';

export type SpecialSkyKind = 'none' | 'stars_planet' | 'aurora' | 'underwater';

export interface FloraLayerRecipe {
  url: string;
  count: number;
  seed: number;
  minRadius: number;
  maxRadius: number;
  scaleMin: number;
  scaleMax: number;
  yOffset?: number;
  castShadow?: boolean;
  doubleSideFoliage?: boolean;
  corridorClearX?: number;
  arenaClearRadius?: number;
}

export interface TerritoryVisualRecipe {
  id: string;
  kitUrl: string;
  kitTint?: string;
  terrainStyle: TerrainStyleKind;
  terrainBase: string;
  terrainSecondary: string;
  terrainTrail: string;
  terrainSlope: string;
  terrainRoughness: number;
  sky: {
    zenith: string;
    mid: string;
    horizon: string;
    sunGlow: string;
    sunDir: [number, number, number];
    sunDiscSize?: number;
    special?: SpecialSkyKind;
    auroraColorA?: string;
    auroraColorB?: string;
  };
  horizon: {
    nearBase: string;
    nearPeak: string;
    farBase: string;
    farPeak: string;
    sunTint: string;
    nearMaxH: number;
    farMaxH: number;
    seed: number;
  };
  water?: {
    position: [number, number];
    size: [number, number];
    deepColor: string;
    shallowColor: string;
    skyColor: string;
    yOffset?: number;
  };
  flora: FloraLayerRecipe[];
}

const B = '/assets/v3/biomes';
const N = '/assets/forest-v2/nature';

export const PHASE2_RECIPES: Record<string, TerritoryVisualRecipe> = {
  // ========================================================================= NIVEL 2
  andes: {
    id: 'andes',
    kitUrl: `${B}/alpine_peak.glb`,
    terrainStyle: 'alpine_snow',
    terrainBase: '#7c8b96',
    terrainSecondary: '#e6eff6',
    terrainTrail: '#a89a88',
    terrainSlope: '#52606d',
    terrainRoughness: 0.78,
    sky: {
      zenith: '#1d62a8',
      mid: '#6fb4df',
      horizon: '#e6f3fc',
      sunGlow: '#fff5d8',
      sunDir: [0.32, 0.34, -0.88],
      sunDiscSize: 0.008,
    },
    horizon: {
      nearBase: '#45596a',
      nearPeak: '#eef6fc',
      farBase: '#7aa4c2',
      farPeak: '#ffffff',
      sunTint: '#fff3d6',
      nearMaxH: 34,
      farMaxH: 52,
      seed: 5.1,
    },
    water: {
      position: [10.5, 4.5],
      size: [7.6, 7.6],
      deepColor: '#0c5b78',
      shallowColor: '#5eead4',
      skyColor: '#e8f7ff',
    },
    flora: [
      { url: `${B}/l25_snow_pine.glb`, count: 16, seed: 51, minRadius: 11, maxRadius: 27, scaleMin: 0.9, scaleMax: 1.35, yOffset: -0.1, castShadow: true, doubleSideFoliage: true },
      { url: `${B}/l25_ice_spire.glb`, count: 10, seed: 52, minRadius: 12, maxRadius: 26, scaleMin: 0.75, scaleMax: 1.25, yOffset: -0.25 },
      { url: `${N}/cc0_moss_rock.glb`, count: 8, seed: 53, minRadius: 12, maxRadius: 26, scaleMin: 1.0, scaleMax: 1.4, yOffset: -0.2 },
    ],
  },

  oceano: {
    id: 'oceano',
    kitUrl: `${B}/ocean_ruins.glb`,
    terrainStyle: 'reef_sand',
    terrainBase: '#2d939c',
    terrainSecondary: '#64c5bc',
    terrainTrail: '#c2b99b',
    terrainSlope: '#14586a',
    terrainRoughness: 0.84,
    sky: {
      zenith: '#053a54',
      mid: '#0e7490',
      horizon: '#2dd4bf',
      sunGlow: '#a5f3fc',
      sunDir: [0.15, 0.65, -0.74],
      sunDiscSize: 0.014,
      special: 'underwater',
    },
    horizon: {
      nearBase: '#0a4a62',
      nearPeak: '#1c7c92',
      farBase: '#0e6078',
      farPeak: '#38b2ac',
      sunTint: '#99f6e4',
      nearMaxH: 22,
      farMaxH: 36,
      seed: 6.2,
    },
    water: {
      position: [10.5, 4.5],
      size: [8.2, 8.2],
      deepColor: '#064e63',
      shallowColor: '#22d3ee',
      skyColor: '#a5f3fc',
    },
    flora: [
      { url: `${B}/l25_coral_cluster.glb`, count: 20, seed: 61, minRadius: 8, maxRadius: 24, scaleMin: 0.85, scaleMax: 1.45, yOffset: -0.05 },
      { url: `${B}/l25_kelp_frond.glb`, count: 16, seed: 62, minRadius: 10, maxRadius: 26, scaleMin: 0.9, scaleMax: 1.4, yOffset: -0.1 },
      { url: `${N}/cc0_moss_rock.glb`, count: 10, seed: 63, minRadius: 11, maxRadius: 26, scaleMin: 1.1, scaleMax: 1.6, yOffset: -0.2 },
    ],
  },

  savana: {
    id: 'savana',
    kitUrl: `${B}/savanna_monolith.glb`,
    terrainStyle: 'savanna_ochre',
    terrainBase: '#c6934b',
    terrainSecondary: '#a97a38',
    terrainTrail: '#d9b578',
    terrainSlope: '#8c5a2c',
    terrainRoughness: 0.90,
    sky: {
      zenith: '#2f72a8',
      mid: '#e69f58',
      horizon: '#ffe19e',
      sunGlow: '#fff4c2',
      sunDir: [0.35, 0.22, -0.91],
      sunDiscSize: 0.012,
    },
    horizon: {
      nearBase: '#7c4c28',
      nearPeak: '#b8763e',
      farBase: '#b87f4a',
      farPeak: '#f0be7a',
      sunTint: '#ffe8a8',
      nearMaxH: 15,
      farMaxH: 24,
      seed: 7.3,
    },
    water: {
      position: [10.5, 4.5],
      size: [7.8, 7.8],
      deepColor: '#1e5b63',
      shallowColor: '#5eb8a8',
      skyColor: '#ffedc2',
    },
    flora: [
      { url: `${B}/l25_baobab_tree.glb`, count: 10, seed: 71, minRadius: 12, maxRadius: 27, scaleMin: 0.85, scaleMax: 1.25, yOffset: -0.15, castShadow: true },
      { url: `${B}/l25_red_mesa_rock.glb`, count: 10, seed: 72, minRadius: 11, maxRadius: 26, scaleMin: 0.75, scaleMax: 1.35, yOffset: -0.2 },
      { url: `${N}/cc0_grass_tuft.glb`, count: 24, seed: 73, minRadius: 6, maxRadius: 22, scaleMin: 1.2, scaleMax: 1.8, yOffset: -0.05, doubleSideFoliage: true },
    ],
  },

  espaco: {
    id: 'espaco',
    kitUrl: `${B}/lunar_outpost.glb`,
    terrainStyle: 'lunar_regolith',
    terrainBase: '#586476',
    terrainSecondary: '#3b4454',
    terrainTrail: '#8896a8',
    terrainSlope: '#2c3342',
    terrainRoughness: 0.72,
    sky: {
      zenith: '#030714',
      mid: '#0a1632',
      horizon: '#162b52',
      sunGlow: '#60a5fa',
      sunDir: [-0.2, 0.36, -0.91],
      sunDiscSize: 0.006,
      special: 'stars_planet',
    },
    horizon: {
      nearBase: '#273142',
      nearPeak: '#4e5f7a',
      farBase: '#1b2436',
      farPeak: '#3b4b68',
      sunTint: '#60a5fa',
      nearMaxH: 18,
      farMaxH: 30,
      seed: 8.4,
    },
    water: {
      position: [10.5, 4.5],
      size: [6.8, 6.8],
      deepColor: '#0d3b66',
      shallowColor: '#38bdf8',
      skyColor: '#bae6fd',
    },
    flora: [
      { url: `${B}/l25_lunar_rock.glb`, count: 16, seed: 81, minRadius: 10, maxRadius: 27, scaleMin: 0.7, scaleMax: 1.45, yOffset: -0.15, castShadow: true },
      { url: `${B}/l25_ice_spire.glb`, count: 6, seed: 82, minRadius: 14, maxRadius: 26, scaleMin: 0.6, scaleMax: 1.0, yOffset: -0.2 },
    ],
  },

  // ========================================================================= NIVEL 3
  india: {
    id: 'india',
    kitUrl: `${B}/india_lotus_temple.glb`,
    terrainStyle: 'india_sandstone',
    terrainBase: '#c98856',
    terrainSecondary: '#5f8a48',
    terrainTrail: '#e2c598',
    terrainSlope: '#995634',
    terrainRoughness: 0.80,
    sky: {
      zenith: '#2c76b4',
      mid: '#e8a268',
      horizon: '#ffe5b4',
      sunGlow: '#fff4ce',
      sunDir: [0.24, 0.28, -0.93],
      sunDiscSize: 0.010,
    },
    horizon: {
      nearBase: '#6e4e3a',
      nearPeak: '#b8825e',
      farBase: '#8e7c8a',
      farPeak: '#f2d8bc',
      sunTint: '#ffe8b8',
      nearMaxH: 20,
      farMaxH: 36,
      seed: 9.1,
    },
    water: {
      position: [10.5, 4.5],
      size: [7.8, 7.8],
      deepColor: '#0e5b68',
      shallowColor: '#34d399',
      skyColor: '#ffeed2',
    },
    flora: [
      { url: `${N}/brazil_palm.glb`, count: 12, seed: 91, minRadius: 11, maxRadius: 25, scaleMin: 0.95, scaleMax: 1.25, yOffset: -0.1, castShadow: true },
      { url: `${N}/cc0_island_tree.glb`, count: 8, seed: 92, minRadius: 14, maxRadius: 27, scaleMin: 0.95, scaleMax: 1.2, yOffset: -0.15, castShadow: true, doubleSideFoliage: true },
      { url: `${N}/cc0_shrub.glb`, count: 12, seed: 93, minRadius: 8, maxRadius: 22, scaleMin: 0.9, scaleMax: 1.25, yOffset: -0.05, doubleSideFoliage: true },
    ],
  },

  china: {
    id: 'china',
    kitUrl: `${B}/china_great_wall.glb`,
    terrainStyle: 'china_granite',
    terrainBase: '#6b7e58',
    terrainSecondary: '#9c7448',
    terrainTrail: '#b6afa2',
    terrainSlope: '#5c605c',
    terrainRoughness: 0.82,
    sky: {
      zenith: '#38769e',
      mid: '#9ec2c8',
      horizon: '#f8e6c6',
      sunGlow: '#fff5d8',
      sunDir: [-0.26, 0.28, -0.92],
      sunDiscSize: 0.009,
    },
    horizon: {
      nearBase: '#3c5448',
      nearPeak: '#6d8a78',
      farBase: '#729498',
      farPeak: '#d6e6df',
      sunTint: '#ffedd0',
      nearMaxH: 30,
      farMaxH: 48,
      seed: 10.2,
    },
    water: {
      position: [10.5, 4.5],
      size: [7.4, 7.4],
      deepColor: '#165b5c',
      shallowColor: '#4fd1c5',
      skyColor: '#eef8f4',
    },
    flora: [
      { url: `${B}/l25_pine_tree.glb`, count: 14, seed: 101, minRadius: 12, maxRadius: 27, scaleMin: 0.9, scaleMax: 1.35, yOffset: -0.1, castShadow: true, doubleSideFoliage: true },
      { url: `${B}/japan_maple_gold.glb`, count: 8, seed: 102, minRadius: 11, maxRadius: 24, scaleMin: 0.85, scaleMax: 1.15, yOffset: -0.1, castShadow: true, doubleSideFoliage: true },
      { url: `${N}/cc0_moss_rock.glb`, count: 9, seed: 103, minRadius: 10, maxRadius: 25, scaleMin: 1.0, scaleMax: 1.45, yOffset: -0.2 },
    ],
  },

  grecia: {
    id: 'grecia',
    kitUrl: `${B}/classical_monument.glb`,
    terrainStyle: 'marble_plaza',
    terrainBase: '#c2b698',
    terrainSecondary: '#869664',
    terrainTrail: '#e4ddd0',
    terrainSlope: '#9c9282',
    terrainRoughness: 0.76,
    sky: {
      zenith: '#1a6cc4',
      mid: '#6cb8f0',
      horizon: '#e8f5ff',
      sunGlow: '#fffbe2',
      sunDir: [0.30, 0.40, -0.86],
      sunDiscSize: 0.008,
    },
    horizon: {
      nearBase: '#4f7086',
      nearPeak: '#94b2c4',
      farBase: '#7caad0',
      farPeak: '#dceeff',
      sunTint: '#fff8de',
      nearMaxH: 20,
      farMaxH: 32,
      seed: 11.3,
    },
    water: {
      position: [10.5, 4.5],
      size: [7.6, 7.6],
      deepColor: '#0b5c94',
      shallowColor: '#38bdf8',
      skyColor: '#e8f7ff',
    },
    flora: [
      { url: `${B}/l25_cypress_tree.glb`, count: 14, seed: 111, minRadius: 11, maxRadius: 26, scaleMin: 0.88, scaleMax: 1.28, yOffset: -0.1, castShadow: true },
      { url: `${N}/cc0_shrub.glb`, count: 12, seed: 112, minRadius: 8, maxRadius: 22, scaleMin: 0.85, scaleMax: 1.15, yOffset: -0.05, doubleSideFoliage: true },
      { url: `${N}/cc0_moss_rock.glb`, count: 7, seed: 113, minRadius: 12, maxRadius: 25, scaleMin: 0.9, scaleMax: 1.35, yOffset: -0.2 },
    ],
  },

  australia: {
    id: 'australia',
    kitUrl: `${B}/savanna_monolith.glb`,
    kitTint: '#d85c38',
    terrainStyle: 'red_outback',
    terrainBase: '#c85b34',
    terrainSecondary: '#a44424',
    terrainTrail: '#e08956',
    terrainSlope: '#87331c',
    terrainRoughness: 0.92,
    sky: {
      zenith: '#2068b4',
      mid: '#7eb2de',
      horizon: '#ffd2a4',
      sunGlow: '#fff2cc',
      sunDir: [-0.34, 0.34, -0.88],
      sunDiscSize: 0.011,
    },
    horizon: {
      nearBase: '#8a3922',
      nearPeak: '#c95c38',
      farBase: '#b86446',
      farPeak: '#f0a67c',
      sunTint: '#ffd8b0',
      nearMaxH: 18,
      farMaxH: 26,
      seed: 12.4,
    },
    water: {
      position: [10.5, 4.5],
      size: [6.8, 6.8],
      deepColor: '#155e75',
      shallowColor: '#38b2ac',
      skyColor: '#ffe4c4',
    },
    flora: [
      { url: `${B}/l25_red_mesa_rock.glb`, count: 15, seed: 121, minRadius: 11, maxRadius: 27, scaleMin: 0.85, scaleMax: 1.65, yOffset: -0.25, castShadow: true },
      { url: `${B}/l25_baobab_tree.glb`, count: 6, seed: 122, minRadius: 13, maxRadius: 26, scaleMin: 0.72, scaleMax: 1.0, yOffset: -0.15, castShadow: true },
      { url: `${B}/mexico_agave.glb`, count: 12, seed: 123, minRadius: 8, maxRadius: 22, scaleMin: 0.95, scaleMax: 1.25, yOffset: -0.05, doubleSideFoliage: true },
    ],
  },

  // ========================================================================= NIVEL 4
  canada: {
    id: 'canada',
    kitUrl: `${B}/alpine_peak.glb`,
    kitTint: '#c8dce8',
    terrainStyle: 'boreal_snow',
    terrainBase: '#dce8f2',
    terrainSecondary: '#86a2b4',
    terrainTrail: '#b8c8d6',
    terrainSlope: '#5c7282',
    terrainRoughness: 0.70,
    sky: {
      zenith: '#0a1f3c',
      mid: '#19496e',
      horizon: '#68b6c8',
      sunGlow: '#7efce0',
      sunDir: [0.22, 0.24, -0.94],
      sunDiscSize: 0.006,
      special: 'aurora',
      auroraColorA: '#34d399',
      auroraColorB: '#38bdf8',
    },
    horizon: {
      nearBase: '#27465a',
      nearPeak: '#d8ecf8',
      farBase: '#345e78',
      farPeak: '#eef8ff',
      sunTint: '#8efce8',
      nearMaxH: 28,
      farMaxH: 44,
      seed: 13.1,
    },
    water: {
      position: [10.5, 4.5],
      size: [8.0, 8.0],
      deepColor: '#0b4a68',
      shallowColor: '#67e8f9',
      skyColor: '#c4f8f4',
    },
    flora: [
      { url: `${B}/l25_snow_pine.glb`, count: 20, seed: 131, minRadius: 11, maxRadius: 27, scaleMin: 0.95, scaleMax: 1.45, yOffset: -0.1, castShadow: true, doubleSideFoliage: true },
      { url: `${B}/l25_ice_spire.glb`, count: 10, seed: 132, minRadius: 11, maxRadius: 26, scaleMin: 0.7, scaleMax: 1.2, yOffset: -0.2 },
    ],
  },

  russia: {
    id: 'russia',
    kitUrl: `${B}/nordic_fjord_hall.glb`,
    kitTint: '#d4dce6',
    terrainStyle: 'russian_steppe',
    terrainBase: '#cfd9e2',
    terrainSecondary: '#9aa8b4',
    terrainTrail: '#b8ada0',
    terrainSlope: '#6c7c8a',
    terrainRoughness: 0.74,
    sky: {
      zenith: '#3c5b82',
      mid: '#8ca9c8',
      horizon: '#f4dfd0',
      sunGlow: '#ffe8d2',
      sunDir: [-0.30, 0.20, -0.93],
      sunDiscSize: 0.009,
    },
    horizon: {
      nearBase: '#586e82',
      nearPeak: '#dce8f2',
      farBase: '#7c94aa',
      farPeak: '#f5f0ea',
      sunTint: '#ffe4cc',
      nearMaxH: 20,
      farMaxH: 32,
      seed: 14.2,
    },
    water: {
      position: [10.5, 4.5],
      size: [7.8, 7.8],
      deepColor: '#1e4e6e',
      shallowColor: '#93c5fd',
      skyColor: '#eef4fb',
    },
    flora: [
      { url: `${B}/l25_snow_pine.glb`, count: 15, seed: 141, minRadius: 12, maxRadius: 27, scaleMin: 0.88, scaleMax: 1.32, yOffset: -0.1, castShadow: true, doubleSideFoliage: true },
      { url: `${B}/l25_ice_spire.glb`, count: 8, seed: 142, minRadius: 12, maxRadius: 26, scaleMin: 0.65, scaleMax: 1.15, yOffset: -0.2 },
      { url: `${N}/cc0_moss_rock.glb`, count: 8, seed: 143, minRadius: 11, maxRadius: 25, scaleMin: 0.95, scaleMax: 1.4, yOffset: -0.2 },
    ],
  },

  italia: {
    id: 'italia',
    kitUrl: `${B}/classical_monument.glb`,
    kitTint: '#f2d4ae',
    terrainStyle: 'tuscan_cobble',
    terrainBase: '#7a9252',
    terrainSecondary: '#b8945c',
    terrainTrail: '#d2c2a8',
    terrainSlope: '#786c58',
    terrainRoughness: 0.80,
    sky: {
      zenith: '#2c76bc',
      mid: '#8cc2e8',
      horizon: '#ffe8c2',
      sunGlow: '#fff4d4',
      sunDir: [0.36, 0.30, -0.88],
      sunDiscSize: 0.010,
    },
    horizon: {
      nearBase: '#4f6d42',
      nearPeak: '#8ea66a',
      farBase: '#8aa4b2',
      farPeak: '#f0dfbe',
      sunTint: '#ffe8c0',
      nearMaxH: 18,
      farMaxH: 28,
      seed: 15.3,
    },
    water: {
      position: [10.5, 4.5],
      size: [7.2, 7.2],
      deepColor: '#115e72',
      shallowColor: '#48c8c4',
      skyColor: '#fff2d8',
    },
    flora: [
      { url: `${B}/l25_cypress_tree.glb`, count: 18, seed: 151, minRadius: 11, maxRadius: 26, scaleMin: 0.92, scaleMax: 1.38, yOffset: -0.1, castShadow: true },
      { url: `${B}/japan_maple_gold.glb`, count: 6, seed: 152, minRadius: 13, maxRadius: 26, scaleMin: 0.8, scaleMax: 1.05, yOffset: -0.1, castShadow: true, doubleSideFoliage: true },
      { url: `${N}/cc0_shrub.glb`, count: 12, seed: 153, minRadius: 8, maxRadius: 22, scaleMin: 0.85, scaleMax: 1.15, yOffset: -0.05, doubleSideFoliage: true },
    ],
  },

  marrocos: {
    id: 'marrocos',
    kitUrl: `${B}/morocco_kasbah.glb`,
    terrainStyle: 'morocco_dunes',
    terrainBase: '#dca062',
    terrainSecondary: '#c47b46',
    terrainTrail: '#ebd09e',
    terrainSlope: '#a65d34',
    terrainRoughness: 0.88,
    sky: {
      zenith: '#285a98',
      mid: '#d8885c',
      horizon: '#ffd8a4',
      sunGlow: '#fff0c2',
      sunDir: [-0.28, 0.24, -0.93],
      sunDiscSize: 0.011,
    },
    horizon: {
      nearBase: '#9c5a34',
      nearPeak: '#d89258',
      farBase: '#c68256',
      farPeak: '#f8c894',
      sunTint: '#ffe4b4',
      nearMaxH: 17,
      farMaxH: 28,
      seed: 16.4,
    },
    water: {
      position: [10.5, 4.5],
      size: [7.4, 7.4],
      deepColor: '#0d5e6c',
      shallowColor: '#2dd4bf',
      skyColor: '#ffe8c4',
    },
    flora: [
      { url: `${B}/egypt_palm.glb`, count: 14, seed: 161, minRadius: 11, maxRadius: 26, scaleMin: 0.92, scaleMax: 1.28, yOffset: -0.1, castShadow: true },
      { url: `${B}/l25_red_mesa_rock.glb`, count: 10, seed: 162, minRadius: 12, maxRadius: 27, scaleMin: 0.7, scaleMax: 1.3, yOffset: -0.2 },
    ],
  },

  // ========================================================================= NIVEL 5
  peru: {
    id: 'peru',
    kitUrl: `${B}/peru_machu_terrace.glb`,
    terrainStyle: 'inca_stone',
    terrainBase: '#5b8a4e',
    terrainSecondary: '#7e8674',
    terrainTrail: '#c2b69e',
    terrainSlope: '#5c665a',
    terrainRoughness: 0.82,
    sky: {
      zenith: '#2272b8',
      mid: '#7ac4dc',
      horizon: '#eef4df',
      sunGlow: '#fff7d4',
      sunDir: [0.26, 0.36, -0.90],
      sunDiscSize: 0.008,
    },
    horizon: {
      nearBase: '#2d5c44',
      nearPeak: '#649872',
      farBase: '#5d8a88',
      farPeak: '#d8eee4',
      sunTint: '#fff4cf',
      nearMaxH: 34,
      farMaxH: 52,
      seed: 17.1,
    },
    water: {
      position: [10.5, 4.5],
      size: [7.2, 7.2],
      deepColor: '#0e6068',
      shallowColor: '#34d399',
      skyColor: '#e8f7f2',
    },
    flora: [
      { url: `${B}/l25_pine_tree.glb`, count: 14, seed: 171, minRadius: 12, maxRadius: 27, scaleMin: 0.85, scaleMax: 1.25, yOffset: -0.1, castShadow: true, doubleSideFoliage: true },
      { url: `${B}/mexico_agave.glb`, count: 12, seed: 172, minRadius: 8, maxRadius: 22, scaleMin: 0.95, scaleMax: 1.25, yOffset: -0.05, doubleSideFoliage: true },
      { url: `${N}/cc0_moss_rock.glb`, count: 8, seed: 173, minRadius: 12, maxRadius: 25, scaleMin: 1.0, scaleMax: 1.4, yOffset: -0.2 },
    ],
  },

  quenia: {
    id: 'quenia',
    kitUrl: `${B}/savanna_monolith.glb`,
    kitTint: '#d89b56',
    terrainStyle: 'kenya_savanna',
    terrainBase: '#b89448',
    terrainSecondary: '#7e8a42',
    terrainTrail: '#d4b47c',
    terrainSlope: '#7d5a34',
    terrainRoughness: 0.88,
    sky: {
      zenith: '#226eb2',
      mid: '#84bce0',
      horizon: '#ffe8b8',
      sunGlow: '#fff6d0',
      sunDir: [0.34, 0.30, -0.89],
      sunDiscSize: 0.010,
    },
    horizon: {
      nearBase: '#5c6638',
      nearPeak: '#9ea86c',
      farBase: '#7c9eb8',
      farPeak: '#f2f6f8', // Kilimanjaro snowcap hint in far distance!
      sunTint: '#fff0c8',
      nearMaxH: 18,
      farMaxH: 38,
      seed: 18.2,
    },
    water: {
      position: [10.5, 4.5],
      size: [8.0, 8.0],
      deepColor: '#135a68',
      shallowColor: '#48c8b0',
      skyColor: '#fff2d2',
    },
    flora: [
      { url: `${B}/l25_baobab_tree.glb`, count: 12, seed: 181, minRadius: 11, maxRadius: 27, scaleMin: 0.9, scaleMax: 1.32, yOffset: -0.15, castShadow: true },
      { url: `${N}/cc0_grass_tuft.glb`, count: 24, seed: 182, minRadius: 6, maxRadius: 22, scaleMin: 1.25, scaleMax: 1.85, yOffset: -0.05, doubleSideFoliage: true },
      { url: `${B}/l25_red_mesa_rock.glb`, count: 8, seed: 183, minRadius: 12, maxRadius: 26, scaleMin: 0.7, scaleMax: 1.2, yOffset: -0.2 },
    ],
  },

  noruega: {
    id: 'noruega',
    kitUrl: `${B}/nordic_fjord_hall.glb`,
    terrainStyle: 'fjord_slate',
    terrainBase: '#566878',
    terrainSecondary: '#cfe2f0',
    terrainTrail: '#8c9aa6',
    terrainSlope: '#384858',
    terrainRoughness: 0.74,
    sky: {
      zenith: '#071932',
      mid: '#123e60',
      horizon: '#4ea8b8',
      sunGlow: '#6ee7b7',
      sunDir: [-0.20, 0.22, -0.95],
      sunDiscSize: 0.005,
      special: 'aurora',
      auroraColorA: '#22d3ee',
      auroraColorB: '#a855f7',
    },
    horizon: {
      nearBase: '#22384c',
      nearPeak: '#a8cbe0',
      farBase: '#2c4e68',
      farPeak: '#e2f4ff',
      sunTint: '#6ee7b7',
      nearMaxH: 34,
      farMaxH: 50,
      seed: 19.3,
    },
    water: {
      position: [10.5, 4.5],
      size: [8.4, 8.4],
      deepColor: '#083a56',
      shallowColor: '#22d3ee',
      skyColor: '#a7f3d0',
    },
    flora: [
      { url: `${B}/l25_snow_pine.glb`, count: 16, seed: 191, minRadius: 11, maxRadius: 27, scaleMin: 0.9, scaleMax: 1.38, yOffset: -0.1, castShadow: true, doubleSideFoliage: true },
      { url: `${B}/l25_ice_spire.glb`, count: 9, seed: 192, minRadius: 12, maxRadius: 26, scaleMin: 0.75, scaleMax: 1.25, yOffset: -0.2 },
      { url: `${N}/cc0_moss_rock.glb`, count: 8, seed: 193, minRadius: 12, maxRadius: 25, scaleMin: 1.0, scaleMax: 1.4, yOffset: -0.2 },
    ],
  },

  tailandia: {
    id: 'tailandia',
    kitUrl: `${B}/thailand_wat_temple.glb`,
    terrainStyle: 'thai_marble',
    terrainBase: '#5d8e4e',
    terrainSecondary: '#d8cfa8',
    terrainTrail: '#eae2ce',
    terrainSlope: '#4b6e44',
    terrainRoughness: 0.78,
    sky: {
      zenith: '#287cb8',
      mid: '#7ed0d4',
      horizon: '#ffe8b8',
      sunGlow: '#fff7d4',
      sunDir: [0.28, 0.28, -0.92],
      sunDiscSize: 0.010,
    },
    horizon: {
      nearBase: '#265c4a',
      nearPeak: '#52987c',
      farBase: '#68a6a4',
      farPeak: '#d2eee4',
      sunTint: '#ffefc4',
      nearMaxH: 28,
      farMaxH: 42,
      seed: 20.4,
    },
    water: {
      position: [10.5, 4.5],
      size: [8.0, 8.0],
      deepColor: '#0b6268',
      shallowColor: '#2dd4bf',
      skyColor: '#fff4d4',
    },
    flora: [
      { url: `${N}/brazil_palm.glb`, count: 14, seed: 201, minRadius: 11, maxRadius: 26, scaleMin: 0.95, scaleMax: 1.3, yOffset: -0.1, castShadow: true },
      { url: `${N}/cc0_island_tree.glb`, count: 10, seed: 202, minRadius: 13, maxRadius: 27, scaleMin: 0.95, scaleMax: 1.22, yOffset: -0.15, castShadow: true, doubleSideFoliage: true },
      { url: `${N}/cc0_shrub.glb`, count: 12, seed: 203, minRadius: 8, maxRadius: 22, scaleMin: 0.9, scaleMax: 1.25, yOffset: -0.05, doubleSideFoliage: true },
    ],
  },
};
