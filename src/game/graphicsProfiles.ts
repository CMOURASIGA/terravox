import { GraphicsProfileId } from './types';

export interface GraphicsProfileConfig {
  id: GraphicsProfileId;
  label: string;
  description: string;
  dpr: [number, number];
  shadows: boolean;
  shadowMapSize: number;
  preservePbrMaterials: boolean;
  toneMappingExposure: number;
  fogDensityScale: number;
  particleDensity: number;
  vegetationDensity: number;
  waterShimmer: boolean;
  sunbeamsEnabled: boolean;
  antialias: boolean;
}

export const GRAPHICS_PROFILES: Record<GraphicsProfileId, GraphicsProfileConfig> = {
  economic: {
    id: 'economic',
    label: 'Econômico',
    description: 'Prioriza estabilidade e fluidez em GPUs modestas ou renderização por software.',
    dpr: [0.72, 1.0],
    shadows: false,
    shadowMapSize: 512,
    preservePbrMaterials: false,
    toneMappingExposure: 1.04,
    fogDensityScale: 0.9,
    particleDensity: 0.35,
    vegetationDensity: 0.55,
    waterShimmer: false,
    sunbeamsEnabled: false,
    antialias: false,
  },
  balanced: {
    id: 'balanced',
    label: 'Equilibrado',
    description: 'Materiais PBR completos, sombras suaves e atmosfera equilibrada para 60 FPS.',
    dpr: [1.0, 1.35],
    shadows: true,
    shadowMapSize: 1024,
    preservePbrMaterials: true,
    toneMappingExposure: 1.06,
    fogDensityScale: 1.0,
    particleDensity: 0.72,
    vegetationDensity: 0.82,
    waterShimmer: true,
    sunbeamsEnabled: true,
    antialias: true,
  },
  cinematic: {
    id: 'cinematic',
    label: 'Cinematográfico',
    description: 'Máxima fidelidade PBR, sombras de alta definição, raios solares e vegetação rica.',
    dpr: [1.15, 1.85],
    shadows: true,
    shadowMapSize: 2048,
    preservePbrMaterials: true,
    toneMappingExposure: 1.08,
    fogDensityScale: 1.05,
    particleDensity: 1.0,
    vegetationDensity: 1.0,
    waterShimmer: true,
    sunbeamsEnabled: true,
    antialias: true,
  },
};

export function detectSoftwareRenderer(): boolean {
  if (typeof window === 'undefined' || typeof document === 'undefined') return false;
  try {
    const canvas = document.createElement('canvas');
    const gl = canvas.getContext('webgl2') || canvas.getContext('webgl');
    if (!gl) return false;
    const ext = gl.getExtension('WEBGL_debug_renderer_info');
    if (!ext) return false;
    const renderer = String(gl.getParameter(ext.UNMASKED_RENDERER_WEBGL) || '');
    return /swiftshader|llvmpipe|softpipe|mesa offscreen|basic render driver/i.test(renderer);
  } catch {
    return false;
  }
}

export function resolveDefaultGraphicsProfile(saved?: GraphicsProfileId | null): GraphicsProfileId {
  if (saved && saved in GRAPHICS_PROFILES) return saved;
  return detectSoftwareRenderer() ? 'economic' : 'balanced';
}
