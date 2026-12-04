import { useEffect, useMemo, useRef } from 'react';
import { useFrame } from '@react-three/fiber';
import { useGLTF } from '@react-three/drei';
import * as THREE from 'three';
import type { GraphicsProfileConfig } from '../game/graphicsProfiles';
import type { TerritoryManifest } from '../game/territories/types';
import {
  PHASE2_RECIPES,
  type FloraLayerRecipe,
  type TerrainStyleKind,
  type TerritoryVisualRecipe,
} from '../game/territories/phase2Recipes';
import { PHASE2_RECIPES_L6TO10 } from '../game/territories/phase2RecipesL6to10';
import { sampleTerrainHeight } from '../game/worldData';

export const ALL_PHASE2_RECIPES: Record<string, TerritoryVisualRecipe> = {
  ...PHASE2_RECIPES,
  ...PHASE2_RECIPES_L6TO10,
};
import {
  configureSceneForProfile,
  InstancedMultiMeshSpecies,
  type MultiMeshPlacement,
} from './ForestCinematicAssets';
import {
  AtmosphericSkyDome,
  CrystalWaterPool,
  LayeredMountainHorizon,
} from './Phase2Environments';

function mulberry32(seed: number) {
  let a = seed >>> 0;
  return () => {
    a |= 0;
    a = (a + 0x6d2b79f5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

/**
 * Gera texturas PBR procedurais 512x512 (albedo + bump) para dar relevo e micro-detalhe real
 * ao terreno 1:1 de cada territorio sem inflar o pacote com 16 GLBs de terreno de 1 MB cada.
 */
function createProceduralTerrainTextures(style: TerrainStyleKind): {
  map: THREE.CanvasTexture;
  bumpMap: THREE.CanvasTexture;
} {
  const size = 256;
  const cAlb = document.createElement('canvas');
  cAlb.width = size;
  cAlb.height = size;
  const gA = cAlb.getContext('2d')!;

  const cBmp = document.createElement('canvas');
  cBmp.width = size;
  cBmp.height = size;
  const gB = cBmp.getContext('2d')!;

  gA.fillStyle = '#d4d4d4';
  gA.fillRect(0, 0, size, size);
  gB.fillStyle = '#808080';
  gB.fillRect(0, 0, size, size);

  const rng = mulberry32(style.length * 997 + style.charCodeAt(0) * 31);
  const isFlagstone =
    style === 'marble_plaza' ||
    style === 'tuscan_cobble' ||
    style === 'india_sandstone' ||
    style === 'china_granite' ||
    style === 'inca_stone' ||
    style === 'thai_marble';
  const isRippled = style === 'morocco_dunes' || style === 'reef_sand';
  const isLunar = style === 'lunar_regolith';

  if (isFlagstone) {
    const step = 32;
    for (let y = 0; y < size; y += step) {
      const rowOff = (Math.floor(y / step) % 2) * (step * 0.5);
      for (let x = -step; x < size + step; x += step) {
        const v = Math.floor(206 + rng() * 34);
        gA.fillStyle = `rgb(${v},${v},${v})`;
        gA.fillRect(x + rowOff + 2, y + 2, step - 4, step - 4);
        const bv = Math.floor(150 + rng() * 45);
        gB.fillStyle = `rgb(${bv},${bv},${bv})`;
        gB.fillRect(x + rowOff + 2, y + 2, step - 4, step - 4);
      }
    }
  } else if (isRippled) {
    for (let y = 0; y < size; y += 2) {
      const wave = Math.sin((y / size) * Math.PI * 16) * 0.5 + 0.5;
      const v = Math.floor(195 + wave * 42);
      gA.fillStyle = `rgb(${v},${v},${v})`;
      gA.fillRect(0, y, size, 2);
      const bv = Math.floor(100 + wave * 110);
      gB.fillStyle = `rgb(${bv},${bv},${bv})`;
      gB.fillRect(0, y, size, 2);
    }
  } else if (isLunar) {
    for (let i = 0; i < 42; i += 1) {
      const cx = rng() * size;
      const cy = rng() * size;
      const r = 6 + rng() * 20;
      const grad = gB.createRadialGradient(cx, cy, r * 0.2, cx, cy, r);
      grad.addColorStop(0, '#444444');
      grad.addColorStop(0.75, '#727272');
      grad.addColorStop(0.92, '#c8c8c8');
      grad.addColorStop(1, '#808080');
      gB.fillStyle = grad;
      gB.beginPath();
      gB.arc(cx, cy, r, 0, Math.PI * 2);
      gB.fill();

      gA.fillStyle = 'rgba(120,125,135,0.22)';
      gA.beginPath();
      gA.arc(cx, cy, r * 0.85, 0, Math.PI * 2);
      gA.fill();
    }
  }

  // Granulacao organica de pedra / solo / neve em todas as texturas
  for (let i = 0; i < 1600; i += 1) {
    const x = rng() * size;
    const y = rng() * size;
    const r = 1 + rng() * 3.2;
    const lum = Math.floor(165 + rng() * 82);
    gA.fillStyle = `rgba(${lum},${lum},${lum},0.22)`;
    gA.fillRect(x, y, r, r);
    const bl = Math.floor(90 + rng() * 115);
    gB.fillStyle = `rgba(${bl},${bl},${bl},0.25)`;
    gB.fillRect(x, y, r, r);
  }

  const map = new THREE.CanvasTexture(cAlb);
  map.wrapS = THREE.RepeatWrapping;
  map.wrapT = THREE.RepeatWrapping;
  map.repeat.set(16, 16);
  map.colorSpace = THREE.SRGBColorSpace;

  const bumpMap = new THREE.CanvasTexture(cBmp);
  bumpMap.wrapS = THREE.RepeatWrapping;
  bumpMap.wrapT = THREE.RepeatWrapping;
  bumpMap.repeat.set(16, 16);

  return { map, bumpMap };
}

function Phase2PbrTerrain({
  manifest,
  recipe,
  profile,
}: {
  manifest: TerritoryManifest;
  recipe: TerritoryVisualRecipe;
  profile: GraphicsProfileConfig;
}) {
  const textures = useMemo(() => createProceduralTerrainTextures(recipe.terrainStyle), [recipe.terrainStyle]);

  useEffect(() => {
    return () => {
      textures.map.dispose();
      textures.bumpMap.dispose();
    };
  }, [textures]);

  const geometry = useMemo(() => {
    const segs = profile.id === 'economic' ? 48 : 80;
    const geom = new THREE.PlaneGeometry(82, 82, segs, segs);
    geom.rotateX(-Math.PI / 2);

    const pos = geom.attributes.position;
    const colors = new Float32Array(pos.count * 3);
    const cBase = new THREE.Color(recipe.terrainBase);
    const cSec = new THREE.Color(recipe.terrainSecondary);
    const cTrail = new THREE.Color(recipe.terrainTrail);
    const cSlope = new THREE.Color(recipe.terrainSlope);
    const tmp = new THREE.Color();

    for (let i = 0; i < pos.count; i += 1) {
      const x = pos.getX(i);
      const z = pos.getZ(i) - 5.0;
      pos.setZ(i, z);
      const h = sampleTerrainHeight(x, z);
      pos.setY(i, h);

      const trailCenter = 1.4 * Math.sin(z * 0.16);
      const trailDist = Math.abs(x - trailCenter);
      const arenaDist = Math.hypot(x, z + 16.5);
      const portalDist = Math.hypot(x, z + 28.5);
      const trailBlend = Math.max(
        z > -28 && z < 18 ? 1.0 - THREE.MathUtils.smoothstep(trailDist, 1.8, 3.8) : 0,
        1.0 - THREE.MathUtils.smoothstep(arenaDist, 7.6, 10.6),
        1.0 - THREE.MathUtils.smoothstep(portalDist, 3.2, 5.4)
      );

      const patch = 0.5 + 0.5 * Math.sin(x * 0.18 + z * 0.14) * Math.cos(x * 0.11 - z * 0.19);
      tmp.copy(cBase).lerp(cSec, patch * 0.62);
      if (trailBlend > 0.01) {
        tmp.lerp(cTrail, trailBlend * 0.88);
      }
      if (h > 2.2) {
        tmp.lerp(cSlope, Math.min(0.75, (h - 2.2) / 5.5));
      }
      const shade = 0.92 + 0.12 * Math.sin(x * 0.34 + z * 0.28);
      colors[i * 3] = Math.min(1, tmp.r * shade);
      colors[i * 3 + 1] = Math.min(1, tmp.g * shade);
      colors[i * 3 + 2] = Math.min(1, tmp.b * shade);
    }

    geom.setAttribute('color', new THREE.BufferAttribute(colors, 3));
    geom.computeVertexNormals();
    return geom;
  }, [manifest.id, recipe, profile.id]);

  useEffect(() => () => geometry.dispose(), [geometry]);

  return (
    <mesh geometry={geometry} receiveShadow={profile.shadows} castShadow={false}>
      {profile.preservePbrMaterials ? (
        <meshStandardMaterial
          vertexColors
          map={textures.map}
          bumpMap={textures.bumpMap}
          bumpScale={0.18}
          roughness={recipe.terrainRoughness}
          metalness={0.04}
        />
      ) : (
        <meshLambertMaterial vertexColors map={textures.map} />
      )}
    </mesh>
  );
}

function SpecialSkyFeature({ recipe }: { recipe: TerritoryVisualRecipe }) {
  const planetRef = useRef<THREE.Mesh>(null);
  const auroraMatRef = useRef<THREE.ShaderMaterial>(null);

  const starGeom = useMemo(() => {
    if (recipe.sky.special !== 'stars_planet') return null;
    const count = 650;
    const positions = new Float32Array(count * 3);
    const rng = mulberry32(9001);
    for (let i = 0; i < count; i += 1) {
      const theta = rng() * Math.PI * 2;
      const phi = Math.acos(0.12 + rng() * 0.88);
      const r = 132;
      positions[i * 3] = r * Math.sin(phi) * Math.cos(theta);
      positions[i * 3 + 1] = r * Math.cos(phi);
      positions[i * 3 + 2] = r * Math.sin(phi) * Math.sin(theta);
    }
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.BufferAttribute(positions, 3));
    return g;
  }, [recipe.sky.special]);

  const auroraMat = useMemo(() => {
    if (recipe.sky.special !== 'aurora') return null;
    return new THREE.ShaderMaterial({
      transparent: true,
      depthWrite: false,
      side: THREE.DoubleSide,
      blending: THREE.AdditiveBlending,
      uniforms: {
        uTime: { value: 0 },
        uColA: { value: new THREE.Color(recipe.sky.auroraColorA || '#34d399') },
        uColB: { value: new THREE.Color(recipe.sky.auroraColorB || '#38bdf8') },
      },
      vertexShader: /* glsl */ `
        uniform float uTime;
        varying vec2 vUv;
        void main() {
          vUv = uv;
          vec3 p = position;
          p.z += sin(p.x * 0.08 + uTime * 0.55) * 4.5;
          p.y += cos(p.x * 0.05 - uTime * 0.4) * 1.8;
          gl_Position = projectionMatrix * modelViewMatrix * vec4(p, 1.0);
        }
      `,
      fragmentShader: /* glsl */ `
        uniform float uTime;
        uniform vec3 uColA;
        uniform vec3 uColB;
        varying vec2 vUv;
        void main() {
          float curtain = sin(vUv.x * 22.0 + uTime * 0.8) * 0.5 + 0.5;
          float curtain2 = sin(vUv.x * 38.0 - uTime * 1.1) * 0.5 + 0.5;
          float vertical = smoothstep(0.0, 0.25, vUv.y) * (1.0 - smoothstep(0.45, 1.0, vUv.y));
          float edge = smoothstep(0.0, 0.14, vUv.x) * (1.0 - smoothstep(0.86, 1.0, vUv.x));
          vec3 col = mix(uColA, uColB, vUv.y * 0.85 + curtain2 * 0.25);
          float alpha = vertical * edge * (0.35 + 0.45 * curtain);
          gl_FragColor = vec4(col, alpha * 0.72);
        }
      `,
    });
  }, [recipe.sky.special, recipe.sky.auroraColorA, recipe.sky.auroraColorB]);

  useEffect(() => {
    return () => {
      starGeom?.dispose();
      auroraMat?.dispose();
    };
  }, [starGeom, auroraMat]);

  useFrame(({ clock }) => {
    if (planetRef.current) {
      planetRef.current.rotation.y = clock.elapsedTime * 0.035;
    }
    if (auroraMatRef.current) {
      auroraMatRef.current.uniforms.uTime.value = clock.elapsedTime;
    }
  });

  if (recipe.sky.special === 'stars_planet') {
    return (
      <group name="Phase2_SpaceSky">
        {starGeom && (
          <points geometry={starGeom} renderOrder={-8} frustumCulled={false}>
            <pointsMaterial color="#e0f2fe" size={0.85} sizeAttenuation={false} fog={false} />
          </points>
        )}
        <mesh ref={planetRef} position={[12, 26, -78]} renderOrder={-7}>
          <sphereGeometry args={[16, 32, 24]} />
          <meshStandardMaterial
            color="#2563eb"
            emissive="#1d4ed8"
            emissiveIntensity={0.55}
            roughness={0.48}
            fog={false}
          />
        </mesh>
        <mesh position={[12, 26, -78]} rotation={[0.45, 0.2, 0.35]} renderOrder={-7}>
          <ringGeometry args={[20, 26, 48]} />
          <meshBasicMaterial color="#93c5fd" transparent opacity={0.28} side={THREE.DoubleSide} fog={false} />
        </mesh>
      </group>
    );
  }

  if (recipe.sky.special === 'aurora' && auroraMat) {
    return (
      <group name="Phase2_AuroraBorealis">
        <mesh position={[0, 28, -58]} rotation={[0.18, 0, 0.05]} renderOrder={-4} frustumCulled={false}>
          <planeGeometry args={[110, 22, 36, 6]} />
          <primitive ref={auroraMatRef} object={auroraMat} attach="material" />
        </mesh>
      </group>
    );
  }

  if (recipe.sky.special === 'underwater') {
    return (
      <group name="Phase2_UnderwaterLightShafts">
        {[-12, -4, 5, 13].map((x, idx) => (
          <mesh key={x} position={[x, 14, -10 - idx * 6]} rotation={[0.12, 0, -0.18]} renderOrder={2}>
            <coneGeometry args={[3.4, 28, 12, 1, true]} />
            <meshBasicMaterial
              color="#67e8f9"
              transparent
              opacity={0.07}
              side={THREE.DoubleSide}
              depthWrite={false}
              blending={THREE.AdditiveBlending}
            />
          </mesh>
        ))}
      </group>
    );
  }

  return null;
}

function buildFloraPlacements(
  layer: FloraLayerRecipe,
  densityScale: number
): MultiMeshPlacement[] {
  const rng = mulberry32(layer.seed * 7919);
  const target = Math.max(4, Math.round(layer.count * densityScale));
  const corridorX = layer.corridorClearX ?? 6.2;
  const arenaR = layer.arenaClearRadius ?? 10.9;
  const out: MultiMeshPlacement[] = [];
  let attempts = 0;

  while (out.length < target && attempts < target * 14) {
    attempts += 1;
    const ang = rng() * Math.PI * 2;
    const rad = layer.minRadius + rng() * (layer.maxRadius - layer.minRadius);
    const x = Math.cos(ang) * rad;
    const z = Math.sin(ang) * rad - 4.0;

    if (x < -28 || x > 28 || z < -34 || z > 22) continue;
    if (Math.abs(x) < corridorX && z > -26 && z < 17) continue;
    if (Math.hypot(x, z + 16.5) < arenaR) continue;
    if (Math.hypot(x - 10.5, z - 4.5) < 4.6) continue;
    if (Math.hypot(x, z + 28.5) < 6.8) continue;

    const sc = layer.scaleMin + rng() * (layer.scaleMax - layer.scaleMin);
    const y = sampleTerrainHeight(x, z) + (layer.yOffset ?? 0);
    out.push({
      pos: [x, y, z],
      rot: rng() * Math.PI * 2,
      scale: sc,
    });
  }
  return out;
}

function OnDemandKitScene({
  url,
  tintHex,
  profile,
}: {
  url: string;
  tintHex?: string;
  profile: GraphicsProfileConfig;
}) {
  const gltf = useGLTF(url);
  const model = useMemo(() => {
    const cloned = gltf.scene.clone(true);
    configureSceneForProfile(cloned, profile, true, true, tintHex);
    return cloned;
  }, [gltf.scene, profile, tintHex]);
  return <primitive object={model} />;
}

/**
 * Renderizador modular unificado da Fase 2 (Niveis 2 a 5 — 16 territorios).
 * Preserva 100% Brasil, Mexico, Egito e Japao em seus renderizadores dedicados aprovados.
 */
export function Phase2WorldEnvironment({
  manifest,
  springRestored,
  profile,
}: {
  manifest: TerritoryManifest;
  springRestored: boolean;
  profile: GraphicsProfileConfig;
}) {
  const recipe = ALL_PHASE2_RECIPES[manifest.id];

  const floraBatches = useMemo(() => {
    if (!recipe) return [];
    return recipe.flora.map((layer) => ({
      layer,
      placements: buildFloraPlacements(layer, profile.vegetationDensity),
    }));
  }, [recipe, profile.vegetationDensity]);

  if (!recipe) return null;

  return (
    <group name={`Phase2World_${manifest.id}`}>
      <AtmosphericSkyDome
        zenith={recipe.sky.zenith}
        mid={recipe.sky.mid}
        horizon={recipe.sky.horizon}
        sunGlow={recipe.sky.sunGlow}
        sunDir={recipe.sky.sunDir}
        sunDiscSize={recipe.sky.sunDiscSize ?? 0.008}
      />
      <SpecialSkyFeature recipe={recipe} />
      <LayeredMountainHorizon
        nearBase={recipe.horizon.nearBase}
        nearPeak={recipe.horizon.nearPeak}
        farBase={recipe.horizon.farBase}
        farPeak={recipe.horizon.farPeak}
        sunTint={recipe.horizon.sunTint}
        nearMaxH={recipe.horizon.nearMaxH}
        farMaxH={recipe.horizon.farMaxH}
        seed={recipe.horizon.seed}
      />

      <Phase2PbrTerrain manifest={manifest} recipe={recipe} profile={profile} />
      <OnDemandKitScene url={recipe.kitUrl} tintHex={recipe.kitTint} profile={profile} />

      {recipe.water && (
        <CrystalWaterPool
          position={[
            recipe.water.position[0],
            sampleTerrainHeight(recipe.water.position[0], recipe.water.position[1]) + (recipe.water.yOffset ?? 0.16),
            recipe.water.position[1],
          ]}
          size={recipe.water.size}
          deepColor={recipe.water.deepColor}
          shallowColor={recipe.water.shallowColor}
          skyColor={recipe.water.skyColor}
          restored={springRestored}
          profile={profile}
        />
      )}

      {floraBatches.map(({ layer, placements }, idx) => (
        <InstancedMultiMeshSpecies
          key={`${recipe.id}_${layer.url}_${idx}`}
          url={layer.url}
          placements={placements}
          profile={profile}
          castShadow={layer.castShadow ?? false}
          doubleSideFoliage={layer.doubleSideFoliage ?? false}
        />
      ))}
    </group>
  );
}
