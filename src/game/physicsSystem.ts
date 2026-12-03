import { ObstacleCylinder, SurfaceType, Vec3 } from './types';
import {
  WORLD_BOUNDS,
  getActiveStaticObstacles,
  sampleSurfaceType,
  sampleTerrainHeight,
} from './worldData';

export interface PhysicsResolveOptions {
  radius: number;
  obstacles?: ObstacleCylinder[];
  dynamicBlockers?: ObstacleCylinder[];
  bounds?: typeof WORLD_BOUNDS;
}

export interface PhysicsResolveResult {
  x: number;
  z: number;
  groundY: number;
  surface: SurfaceType;
  collided: boolean;
}

/**
 * Resolve colisoes suaves contra cilindros estaticos/dinamicos e limites do vale,
 * retornando altura exata do terreno e tipo de superficie para audio/fisica.
 */
export function resolveHorizontalCollision(
  x: number,
  z: number,
  options: PhysicsResolveOptions
): PhysicsResolveResult {
  const {
    radius,
    obstacles = getActiveStaticObstacles(),
    dynamicBlockers = [],
    bounds = WORLD_BOUNDS,
  } = options;
  let rx = x;
  let rz = z;
  let collided = false;

  const allObstacles = dynamicBlockers.length > 0 ? [...obstacles, ...dynamicBlockers] : obstacles;

  // 3 iteracoes para deslizamento suave em cantos/entre obstaculos
  for (let pass = 0; pass < 3; pass += 1) {
    for (let i = 0; i < allObstacles.length; i += 1) {
      const obs = allObstacles[i];
      const dx = rx - obs.x;
      const dz = rz - obs.z;
      const minDist = radius + obs.r;
      const distSq = dx * dx + dz * dz;
      if (distSq < minDist * minDist) {
        const dist = Math.sqrt(distSq);
        const nx = dist > 1e-4 ? dx / dist : 1;
        const nz = dist > 1e-4 ? dz / dist : 0;
        const push = minDist - dist;
        rx += nx * push;
        rz += nz * push;
        collided = true;
      }
    }

    if (rx < bounds.minX) {
      rx = bounds.minX;
      collided = true;
    } else if (rx > bounds.maxX) {
      rx = bounds.maxX;
      collided = true;
    }
    if (rz < bounds.minZ) {
      rz = bounds.minZ;
      collided = true;
    } else if (rz > bounds.maxZ) {
      rz = bounds.maxZ;
      collided = true;
    }
  }

  const groundY = sampleTerrainHeight(rx, rz);
  const surface = sampleSurfaceType(rx, rz);
  return { x: rx, z: rz, groundY, surface, collided };
}

/**
 * Calcula a inclinacao do terreno no ponto (x, z) em radianos.
 */
export function sampleTerrainSlope(x: number, z: number): number {
  const eps = 0.35;
  const hx = (sampleTerrainHeight(x + eps, z) - sampleTerrainHeight(x - eps, z)) / (2 * eps);
  const hz = (sampleTerrainHeight(x, z + eps) - sampleTerrainHeight(x, z - eps)) / (2 * eps);
  const grad = Math.hypot(hx, hz);
  return Math.atan(grad);
}

/**
 * Garante recuperacao segura caso uma entidade entre em coordenadas invalidas (NaN ou fora do mapa).
 */
export function recoverInvalidPosition(pos: Vec3, fallback: Vec3): Vec3 {
  if (
    !Number.isFinite(pos.x) ||
    !Number.isFinite(pos.y) ||
    !Number.isFinite(pos.z) ||
    Math.abs(pos.x) > 45 ||
    Math.abs(pos.z) > 55 ||
    pos.y < -8 ||
    pos.y > 40
  ) {
    return { ...fallback };
  }
  const floor = sampleTerrainHeight(pos.x, pos.z);
  if (pos.y < floor - 1.5) {
    return { x: pos.x, y: floor, z: pos.z };
  }
  return pos;
}
