import {
  EcologyClue,
  KnowledgeShrinePoint,
  ObstacleCylinder,
  SurfaceType,
  Vec3,
  WorldRelicPoint,
} from './types';

/**
 * Funcao analitica exata de relevo da Floresta do Brasil V2.
 * IMPORTANTE: Esta mesma formula e replicada em `art/v2/build_forest_v2.py`
 * para garantir alinhamento perfeito entre colisao fisica e malha 3D do solo.
 */
export function sampleTerrainHeight(x: number, z: number): number {
  // 1. Clareira de entrada (x~0, z~14) e trilha central suave
  // 2. Bacia da Nascente Comprometida (x~+10.5, z~+4.5): leve depressao para o riacho
  const springDx = x - 10.5;
  const springDz = z - 4.5;
  const springDist2 = springDx * springDx + springDz * springDz;
  const springBasin = -0.72 * Math.exp(-springDist2 / 22.0);

  // Canal sinuoso do riacho fluindo da cachoeira norte-leste ate a nascente
  const streamCenterX = 10.5 + 2.4 * Math.sin(z * 0.14);
  const streamDist = Math.abs(x - streamCenterX);
  const streamMask = z > -10 && z < 16 ? Math.exp(-(streamDist * streamDist) / 5.2) : 0;
  const streamBed = -0.42 * streamMask;

  // 3. Mirante das Samambaias (leste elevado: x~+14.5, z~-5.5) - navegavel por rampa/salto
  const miranteDx = x - 14.8;
  const miranteDz = z + 5.5;
  const mirantePlateau = 1.65 * Math.exp(-(miranteDx * miranteDx + miranteDz * miranteDz) / 28.0);

  // 4. Ruinas do Saber (oeste suavemente elevado: x~-13.5, z~-5.0)
  const ruinsDx = x + 13.5;
  const ruinsDz = z + 5.0;
  const ruinsTerrace = 0.85 * Math.exp(-(ruinsDx * ruinsDx + ruinsDz * ruinsDz) / 34.0);

  // 5. Arena Circular do Guardiao (x=0, z=-16.5, r~10): solo nivelado e firme para combate justo
  const arenaDx = x;
  const arenaDz = z + 16.5;
  const arenaDist = Math.hypot(arenaDx, arenaDz);
  const arenaFlatness = Math.max(0, Math.min(1, (arenaDist - 7.5) / 5.5));

  // 6. Santuario do Portal das Aguas (x=0, z=-28.5): patamar sagrado levemente elevado
  const portalDx = x;
  const portalDz = z + 28.5;
  const portalDais = 0.65 * Math.exp(-(portalDx * portalDx + portalDz * portalDz) / 20.0);

  // 7. Ondulacao organica da mata + bordas suaves do vale
  const undulation =
    (0.28 * Math.sin(x * 0.14 + z * 0.09) + 0.22 * Math.cos(z * 0.16 - x * 0.08)) * arenaFlatness;

  const rimRadial = Math.max(0, Math.hypot(x * 0.92, (z + 4) * 0.72) - 22.0);
  const valleyWalls = Math.min(8.5, rimRadial * rimRadial * 0.048);

  return (
    (springBasin + streamBed + mirantePlateau + ruinsTerrace + undulation) *
      (0.2 + 0.8 * arenaFlatness) +
    portalDais +
    valleyWalls
  );
}

export function sampleSurfaceType(x: number, z: number): SurfaceType {
  // Riacho / Nascente
  const streamCenterX = 10.5 + 2.4 * Math.sin(z * 0.14);
  if (z > -9 && z < 14 && Math.abs(x - streamCenterX) < 1.85) {
    return 'water';
  }
  // Santuario do Portal e Ruinas do Saber
  if (Math.hypot(x, z + 28.5) < 4.5 || Math.hypot(x + 13.5, z + 5.0) < 5.5) {
    return 'stone';
  }
  // Arena do Guardiao e trilha central batida
  if (Math.hypot(x, z + 16.5) < 9.2) {
    return 'dirt';
  }
  const trailX = 1.6 * Math.sin(z * 0.18);
  if (z > -12 && z < 18 && Math.abs(x - trailX) < 2.2) {
    return 'dirt';
  }
  return 'grass';
}

export function getZoneNameAt(x: number, z: number): string {
  if (Math.hypot(x, z + 28.5) < 6.8) return 'Santuário do Portal das Águas';
  if (Math.hypot(x, z + 16.5) < 11.2) return 'Arena do Guardião das Raízes';
  if (Math.hypot(x - 10.5, z - 4.5) < 7.2) return 'Nascente Comprometida';
  if (Math.hypot(x - 14.8, z + 5.5) < 6.8) return 'Mirante das Samambaias';
  if (Math.hypot(x + 13.5, z + 5.0) < 7.4) return 'Ruínas do Saber';
  if (x < -5.5 && z > 1.5) return 'Bosque dos Jacarandás';
  return 'Clareira da Mata Atlântica';
}

export const WORLD_BOUNDS = {
  minX: -27,
  maxX: 27,
  minZ: -33,
  maxZ: 21,
};

export const PLAYER_SPAWN: Vec3 = {
  x: 0,
  y: sampleTerrainHeight(0, 14.5),
  z: 14.5,
};

export const GUARDIAN_HOME: Vec3 = {
  x: 0,
  y: sampleTerrainHeight(0, -17.5),
  z: -17.5,
};

export const PORTAL_POSITION: Vec3 = {
  x: 0,
  y: sampleTerrainHeight(0, -28.5),
  z: -28.5,
};

export const SPRING_BASIN_POSITION: Vec3 = {
  x: 10.2,
  y: sampleTerrainHeight(10.2, 4.4),
  z: 4.4,
};

export const ECOLOGY_CLUES: EcologyClue[] = [
  {
    id: 'clue-raizes-ciliares',
    title: 'Raízes da Mata Ciliar',
    shortLabel: 'Raízes protetoras',
    position: { x: 7.4, y: sampleTerrainHeight(7.4, 6.4), z: 6.4 },
    summary:
      'As raízes entrelaçadas da mata ciliar seguram o barranco, evitam erosão e impedem que a lama sufoque a nascente.',
    gameplayEffect: 'Pista 1/3 da Nascente — revela como a força das raízes depende da água limpa.',
  },
  {
    id: 'clue-serapilheira',
    title: 'Esponja de Serapilheira',
    shortLabel: 'Solo e folhas',
    position: { x: 12.6, y: sampleTerrainHeight(12.6, 5.8), z: 5.8 },
    summary:
      'A camada de folhas e húmus no chão da Mata Atlântica age como esponja natural, filtrando a chuva e alimentando o lençol freático.',
    gameplayEffect: 'Pista 2/3 da Nascente — purificar a água renova a energia vital de Iara.',
  },
  {
    id: 'clue-bromelia-tanque',
    title: 'Bromélia-Tanque Epífita',
    shortLabel: 'Bromélia viva',
    position: { x: 11.4, y: sampleTerrainHeight(11.4, 1.2), z: 1.2 },
    summary:
      'Bromélias acumulam água da chuva entre suas folhas, criando micro-ecossistemas para pererecas e insetos da floresta.',
    gameplayEffect: 'Pista 3/3 da Nascente — pronta para canalizar o Pulso das Águas!',
  },
];

export const KNOWLEDGE_SHRINES: KnowledgeShrinePoint[] = [
  {
    id: 'shrine-mata-atlantica',
    name: 'Marco da Biodiversidade',
    topic: 'Bioma Mata Atlântica',
    position: { x: -11.4, y: sampleTerrainHeight(-11.4, -2.5), z: -2.5 },
    questionIndex: 0,
    rewardLabel: '+15 Energia Espiritual Máxima',
  },
  {
    id: 'shrine-aguas-brasil',
    name: 'Marco das Nascentes',
    topic: 'Hidrografia Brasileira',
    position: { x: -15.2, y: sampleTerrainHeight(-15.2, -5.8), z: -5.8 },
    questionIndex: 1,
    rewardLabel: '+15 Energia Espiritual Máxima',
  },
  {
    id: 'shrine-saberes-ancestrais',
    name: 'Marco dos Saberes',
    topic: 'Cultura e Preservação',
    position: { x: -11.8, y: sampleTerrainHeight(-11.8, -8.8), z: -8.8 },
    questionIndex: 2,
    rewardLabel: '+15 Vida Máxima',
  },
];

export const WORLD_RELICS: WorldRelicPoint[] = [
  {
    id: 'semente-jequitiba',
    name: 'Semente do Jequitibá',
    region: 'Clareira Sul',
    position: { x: -5.4, y: sampleTerrainHeight(-5.4, 10.6), z: 10.6 },
    fact: 'O jequitibá-rosa pode viver mais de mil anos e ultrapassar 40 metros na Mata Atlântica.',
  },
  {
    id: 'semente-jacaranda',
    name: 'Semente do Jacarandá',
    region: 'Bosque dos Jacarandás',
    position: { x: -11.8, y: sampleTerrainHeight(-11.8, 5.4), z: 5.4 },
    fact: 'Os jacarandás florescem em tons violetas na primavera e atraem beija-flores e abelhas nativas.',
  },
  {
    id: 'semente-mirante',
    name: 'Semente das Samambaias',
    region: 'Mirante das Samambaias',
    position: { x: 15.2, y: sampleTerrainHeight(15.2, -5.6), z: -5.6 },
    fact: 'Samambaias arborescentes (xaxins) protegem a umidade do sub-bosque desde a era dos dinossauros.',
  },
  {
    id: 'semente-ruinas',
    name: 'Semente da Pedra Antiga',
    region: 'Ruínas do Saber',
    position: { x: -16.2, y: sampleTerrainHeight(-16.2, -3.4), z: -3.4 },
    fact: 'A conservação florestal integra conhecimentos científicos modernos e saberes tradicionais dos povos da floresta.',
  },
  {
    id: 'semente-cachoeira',
    name: 'Semente das Águas Claras',
    region: 'Borda da Arena',
    position: { x: 8.8, y: sampleTerrainHeight(8.8, -14.8), z: -14.8 },
    fact: 'Florestas preservadas regulam o ciclo das chuvas e abastecem mais de 70% da população brasileira.',
  },
];

export const STATIC_OBSTACLES: ObstacleCylinder[] = [
  // Arvores monumentais de primeiro/medio plano (coordenadas sincronizadas com build_forest_v2.py)
  { x: -6.8, z: 13.8, r: 1.05, kind: 'tree' },
  { x: 6.4, z: 13.2, r: 1.05, kind: 'tree' },
  { x: -8.5, z: 7.4, r: 1.1, kind: 'tree' },
  { x: -14.5, z: 9.2, r: 1.15, kind: 'tree' },
  { x: -6.4, z: 1.2, r: 1.0, kind: 'tree' },
  { x: 5.6, z: -1.4, r: 1.0, kind: 'tree' },
  { x: 16.5, z: 8.5, r: 1.15, kind: 'tree' },
  { x: 18.8, z: -1.2, r: 1.15, kind: 'tree' },
  { x: -18.5, z: -1.5, r: 1.15, kind: 'tree' },
  { x: -17.5, z: -11.5, r: 1.2, kind: 'tree' },
  { x: 16.2, z: -12.5, r: 1.2, kind: 'tree' },
  { x: -12.8, z: -18.8, r: 1.25, kind: 'tree' },
  { x: 12.8, z: -18.5, r: 1.25, kind: 'tree' },
  { x: -9.5, z: -25.8, r: 1.2, kind: 'tree' },
  { x: 9.8, z: -25.6, r: 1.2, kind: 'tree' },
  // Rochas de composicao
  { x: -4.6, z: 5.2, r: 0.95, kind: 'rock' },
  { x: 4.8, z: 9.0, r: 0.9, kind: 'rock' },
  { x: 14.2, z: 2.2, r: 1.1, kind: 'rock' },
  { x: -9.2, z: -11.8, r: 1.05, kind: 'rock' },
  { x: 9.6, z: -9.8, r: 1.05, kind: 'rock' },
  // Pilares do Portal das Aguas (colisao nas colunas laterais, vao livre no centro!)
  { x: -2.45, z: -28.5, r: 0.85, kind: 'portal' },
  { x: 2.45, z: -28.5, r: 0.85, kind: 'portal' },
];
