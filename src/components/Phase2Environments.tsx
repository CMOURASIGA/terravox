import { useEffect, useMemo, useRef } from 'react';
import { useFrame } from '@react-three/fiber';
import { useGLTF } from '@react-three/drei';
import * as THREE from 'three';
import type { GraphicsProfileConfig } from '../game/graphicsProfiles';
import { sampleTerrainHeight } from '../game/worldData';
import {
  CORE_ASSETS,
  configureSceneForProfile,
  InstancedBotanicalSpecies,
  InstancedMultiMeshSpecies,
  type MultiMeshPlacement,
} from './ForestCinematicAssets';

/**
 * Cupula celeste atmosferica parametrizada por territorio (Mexico Ref 06, Egito Ref 07, Japao Ref 08).
 */
export function AtmosphericSkyDome({
  zenith,
  mid,
  horizon,
  sunGlow,
  sunDir,
  sunDiscSize = 0.0,
}: {
  zenith: string;
  mid: string;
  horizon: string;
  sunGlow: string;
  sunDir: [number, number, number];
  sunDiscSize?: number;
}) {
  const skyGeom = useMemo(() => {
    const geom = new THREE.SphereGeometry(152, 32, 22);
    const pos = geom.attributes.position;
    const colors = new Float32Array(pos.count * 3);
    const cZenith = new THREE.Color(zenith);
    const cMid = new THREE.Color(mid);
    const cHorizon = new THREE.Color(horizon);
    const cSun = new THREE.Color(sunGlow);
    const cDisc = new THREE.Color('#fffef0');
    const tmp = new THREE.Color();
    const sDir = new THREE.Vector3(sunDir[0], sunDir[1], sunDir[2]).normalize();
    const v = new THREE.Vector3();

    for (let i = 0; i < pos.count; i += 1) {
      v.fromBufferAttribute(pos, i).normalize();
      const elev = Math.max(0, v.y);
      if (elev < 0.30) {
        tmp.copy(cHorizon).lerp(cMid, elev / 0.30);
      } else {
        tmp.copy(cMid).lerp(cZenith, (elev - 0.30) / 0.70);
      }
      const sunDot = Math.max(0, v.dot(sDir));
      if (sunDot > 0.62) {
        const halo = Math.pow((sunDot - 0.62) / 0.38, 2.1);
        tmp.lerp(cSun, Math.min(0.92, halo));
      }
      if (sunDiscSize > 0 && sunDot > 1.0 - sunDiscSize) {
        const disc = Math.min(1, (sunDot - (1.0 - sunDiscSize)) / (sunDiscSize * 0.45));
        tmp.lerp(cDisc, disc);
      }
      colors[i * 3] = tmp.r;
      colors[i * 3 + 1] = tmp.g;
      colors[i * 3 + 2] = tmp.b;
    }
    geom.setAttribute('color', new THREE.BufferAttribute(colors, 3));
    return geom;
  }, [zenith, mid, horizon, sunGlow, sunDir, sunDiscSize]);

  useEffect(() => () => skyGeom.dispose(), [skyGeom]);

  return (
    <mesh geometry={skyGeom} renderOrder={-10} frustumCulled={false}>
      <meshBasicMaterial vertexColors side={THREE.BackSide} fog={false} depthWrite={false} />
    </mesh>
  );
}

/**
 * Cordilheiras atmosfericas em 2 camadas para horizonte monumental aberto.
 */
export function LayeredMountainHorizon({
  nearBase,
  nearPeak,
  farBase,
  farPeak,
  sunTint,
  nearMaxH = 27,
  farMaxH = 44,
  seed = 1.0,
}: {
  nearBase: string;
  nearPeak: string;
  farBase: string;
  farPeak: string;
  sunTint: string;
  nearMaxH?: number;
  farMaxH?: number;
  seed?: number;
}) {
  const { nearGeom, farGeom } = useMemo(() => {
    const buildRidge = (
      radius: number,
      baseY: number,
      minH: number,
      maxH: number,
      cBaseHex: string,
      cPeakHex: string,
      s: number
    ) => {
      const segs = 96;
      const positions: number[] = [];
      const colors: number[] = [];
      const indices: number[] = [];
      const cBase = new THREE.Color(cBaseHex);
      const cPeak = new THREE.Color(cPeakHex);
      const cSun = new THREE.Color(sunTint);
      const tmp = new THREE.Color();

      for (let i = 0; i <= segs; i += 1) {
        const a = (i / segs) * Math.PI * 2;
        const x = Math.cos(a) * radius;
        const z = Math.sin(a) * radius - 8.0;
        const n1 = Math.sin(a * 3.0 + s) * 0.44 + 0.50;
        const n2 = Math.sin(a * 7.0 - s * 1.5) * 0.28;
        const n3 = Math.cos(a * 13.0 + s * 2.3) * 0.16;
        const northBoost = Math.max(0, -Math.sin(a)) * 0.36;
        const peakNorm = Math.max(0.08, Math.min(1.0, n1 + n2 + n3 + northBoost));
        const h = minH + (maxH - minH) * peakNorm;

        positions.push(x, baseY, z);
        colors.push(cBase.r, cBase.g, cBase.b);

        positions.push(x, baseY + h, z);
        tmp.copy(cBase).lerp(cPeak, 0.55 + 0.45 * peakNorm);
        if (Math.sin(a) < -0.15) {
          tmp.lerp(cSun, 0.30 * peakNorm);
        }
        colors.push(tmp.r, tmp.g, tmp.b);

        if (i < segs) {
          const b0 = i * 2;
          indices.push(b0, b0 + 2, b0 + 1, b0 + 1, b0 + 2, b0 + 3);
        }
      }
      const geom = new THREE.BufferGeometry();
      geom.setAttribute('position', new THREE.Float32BufferAttribute(positions, 3));
      geom.setAttribute('color', new THREE.Float32BufferAttribute(colors, 3));
      geom.setIndex(indices);
      geom.computeVertexNormals();
      return geom;
    };

    return {
      nearGeom: buildRidge(72, -5.0, 10.0, nearMaxH, nearBase, nearPeak, seed),
      farGeom: buildRidge(112, -6.5, 17.0, farMaxH, farBase, farPeak, seed + 1.9),
    };
  }, [nearBase, nearPeak, farBase, farPeak, sunTint, nearMaxH, farMaxH, seed]);

  useEffect(() => () => {
    nearGeom.dispose();
    farGeom.dispose();
  }, [nearGeom, farGeom]);

  return (
    <group name="Phase2_MountainHorizon">
      <mesh geometry={farGeom} renderOrder={-6} frustumCulled={false}>
        <meshBasicMaterial vertexColors side={THREE.DoubleSide} fog={false} />
      </mesh>
      <mesh geometry={nearGeom} renderOrder={-5} frustumCulled={false}>
        <meshBasicMaterial vertexColors side={THREE.DoubleSide} fog={false} />
      </mesh>
    </group>
  );
}

/**
 * Espelho d'agua GLSL animado reutilizavel (Cenote Maia, Oasis do Nilo, Lago Zen).
 */
export function CrystalWaterPool({
  position,
  size,
  deepColor,
  shallowColor,
  skyColor,
  restored,
  profile,
}: {
  position: [number, number, number];
  size: [number, number];
  deepColor: string;
  shallowColor: string;
  skyColor: string;
  restored: boolean;
  profile: GraphicsProfileConfig;
}) {
  const matRef = useRef<THREE.ShaderMaterial>(null);

  const shaderMat = useMemo(
    () =>
      new THREE.ShaderMaterial({
        transparent: true,
        depthWrite: false,
        uniforms: {
          uTime: { value: 0 },
          uDeep: { value: new THREE.Color(deepColor) },
          uShallow: { value: new THREE.Color(shallowColor) },
          uSky: { value: new THREE.Color(skyColor) },
          uBoost: { value: 0.4 },
        },
        vertexShader: /* glsl */ `
          uniform float uTime;
          varying vec2 vUv;
          varying vec3 vWorldPos;
          void main() {
            vUv = uv;
            vec3 p = position;
            p.z += sin(p.x * 1.6 + uTime * 2.0) * cos(p.y * 1.2 - uTime * 1.5) * 0.028;
            vec4 wp = modelMatrix * vec4(p, 1.0);
            vWorldPos = wp.xyz;
            gl_Position = projectionMatrix * viewMatrix * wp;
          }
        `,
        fragmentShader: /* glsl */ `
          uniform float uTime;
          uniform vec3 uDeep;
          uniform vec3 uShallow;
          uniform vec3 uSky;
          uniform float uBoost;
          varying vec2 vUv;
          varying vec3 vWorldPos;
          void main() {
            vec2 c = (vUv - 0.5) * 2.0;
            float r = length(c);
            float mask = 1.0 - smoothstep(0.72, 1.0, r);
            if (mask < 0.02) discard;

            vec2 flow = vUv * 4.5 + vec2(0.0, -uTime * 0.18);
            float caust = pow(0.5 + 0.5 * sin(flow.x * 5.2 + uTime * 1.6) * cos(flow.y * 5.6 - uTime * 1.3), 3.0);
            vec3 N = normalize(vec3(sin(flow.x * 7.0 + uTime * 2.4) * 0.08, 1.0, cos(flow.y * 6.0 - uTime * 2.0) * 0.08));
            vec3 V = normalize(cameraPosition - vWorldPos);
            float fresnel = pow(1.0 - max(dot(N, V), 0.0), 2.6);
            vec3 col = mix(uDeep, uShallow, smoothstep(0.25, 0.92, r));
            col += vec3(0.20, 0.44, 0.40) * caust * (0.45 + 0.45 * uBoost);
            col = mix(col, uSky, clamp(fresnel * 0.58, 0.0, 0.58));
            float foam = smoothstep(0.66, 0.92, r) * (0.5 + 0.5 * sin(atan(c.y, c.x) * 14.0 + uTime * 2.2));
            col = mix(col, vec3(0.92, 1.0, 0.99), foam * 0.55);
            gl_FragColor = vec4(col, clamp(mask * 0.90, 0.0, 0.94));
          }
        `,
      }),
    [deepColor, shallowColor, skyColor]
  );

  useEffect(() => () => shaderMat.dispose(), [shaderMat]);

  useFrame(({ clock }) => {
    if (!matRef.current) return;
    if (profile.waterShimmer) {
      matRef.current.uniforms.uTime.value = clock.elapsedTime;
    }
    matRef.current.uniforms.uBoost.value = restored ? 1.0 : 0.45;
  });

  return (
    <mesh position={position} rotation={[-Math.PI / 2, 0, 0]} renderOrder={1}>
      <planeGeometry args={[size[0], size[1], 18, 24]} />
      <primitive ref={matRef} object={shaderMat} attach="material" />
    </mesh>
  );
}

/**
 * FASE 2 — TERRITORIO 1: VALE DO MEXICO (TEMPLOS DO SOL — REF 06)
 */
export function MexicoValleyEnvironment({
  springRestored,
  profile,
}: {
  springRestored: boolean;
  profile: GraphicsProfileConfig;
}) {
  const terrainGltf = useGLTF(CORE_ASSETS.mexicoTerrain);
  const pyramidGltf = useGLTF(CORE_ASSETS.mexicoPyramid);

  const terrainScene = useMemo(() => {
    const c = terrainGltf.scene.clone(true);
    configureSceneForProfile(c, profile, false, true);
    return c;
  }, [terrainGltf.scene, profile]);

  const pyramidScene = useMemo(() => {
    const c = pyramidGltf.scene.clone(true);
    configureSceneForProfile(c, profile, true, true);
    return c;
  }, [pyramidGltf.scene, profile]);

  const placements = useMemo(() => {
    // Flanking natural limestone cliffs (open sunlit Sierra Madre valley gap behind El Castillo!)
    const cliffs1: MultiMeshPlacement[] = [
      { pos: [-26.5, -2.0, -34.5], rot: 0.55, scale: [1.18, 1.05, 1.08], tilt: [0.02, -0.04] },
      { pos: [26.8, -2.0, -34.0], rot: 2.55, scale: [1.18, 1.02, 1.06], tilt: [0.03, 0.03] },
      { pos: [26.0, -1.8, -11.5], rot: 4.65, scale: [1.12, 0.96, 1.04] },
      { pos: [-26.5, -1.8, -14.0], rot: 1.65, scale: [1.12, 0.92, 1.04] },
    ];
    const cliffs2: MultiMeshPlacement[] = [
      { pos: [26.5, -2.2, 8.5], rot: 5.05, scale: [1.05, 0.85, 0.98] },
      { pos: [-26.2, -2.2, 9.5], rot: 1.25, scale: [1.05, 0.84, 0.98] },
    ];

    // Mesoamerican tropical canopy trees framing the stepped temples & causeway (clear sightline to El Castillo!)
    const trees: MultiMeshPlacement[] = [
      { pos: [-11.5, sampleTerrainHeight(-11.5, 13.5) - 0.2, 13.5], rot: 0.4, scale: 1.08 },
      { pos: [11.8, sampleTerrainHeight(11.8, 13.0) - 0.2, 13.0], rot: 2.1, scale: 1.04 },
      { pos: [-16.2, sampleTerrainHeight(-16.2, 5.2) - 0.2, 5.2], rot: 1.2, scale: 1.18 },
      { pos: [19.0, sampleTerrainHeight(19.0, 2.5) - 0.2, 2.5], rot: 3.8, scale: 1.16 },
      { pos: [-19.5, sampleTerrainHeight(-19.5, -15.5) - 0.2, -15.5], rot: 2.7, scale: 1.24 },
      { pos: [19.8, sampleTerrainHeight(19.8, -16.0) - 0.2, -16.0], rot: 4.5, scale: 1.22 },
      { pos: [-16.0, sampleTerrainHeight(-16.0, -29.0) - 0.2, -29.0], rot: 0.9, scale: 1.28 },
      { pos: [16.4, sampleTerrainHeight(16.4, -29.2) - 0.2, -29.2], rot: 3.1, scale: 1.26 },
      { pos: [-9.5, sampleTerrainHeight(-9.5, 21.0) - 0.2, 21.0], rot: 5.1, scale: 1.12 },
      { pos: [10.2, sampleTerrainHeight(10.2, 20.5) - 0.2, 20.5], rot: 1.8, scale: 1.10 },
    ];

    // Broad-leaf Mesoamerican Jungle Palms echoing Ref 06!
    const palms: MultiMeshPlacement[] = [
      { pos: [-8.2, sampleTerrainHeight(-8.2, 11.8) - 0.1, 11.8], rot: 0.7, scale: 1.12 },
      { pos: [8.6, sampleTerrainHeight(8.6, 11.4) - 0.1, 11.4], rot: 2.4, scale: 1.10 },
      { pos: [14.2, sampleTerrainHeight(14.2, 7.6) - 0.1, 7.6], rot: 4.1, scale: 1.08 },
      { pos: [14.5, sampleTerrainHeight(14.5, 1.0) - 0.1, 1.0], rot: 1.5, scale: 1.14 },
      { pos: [-10.8, sampleTerrainHeight(-10.8, 1.2) - 0.1, 1.2], rot: 3.2, scale: 1.06 },
      { pos: [-12.2, sampleTerrainHeight(-12.2, -12.5) - 0.1, -12.5], rot: 5.0, scale: 1.16 },
      { pos: [12.5, sampleTerrainHeight(12.5, -12.8) - 0.1, -12.8], rot: 2.1, scale: 1.16 },
      { pos: [-11.4, sampleTerrainHeight(-11.4, -25.8) - 0.1, -25.8], rot: 0.5, scale: 1.20 },
      { pos: [11.6, sampleTerrainHeight(11.6, -25.6) - 0.1, -25.6], rot: 3.7, scale: 1.18 },
    ];

    // Iconic Mesoamerican Blue-Green Agave / Maguey rosettes lining stone plazas & temple steps!
    const agaves: MultiMeshPlacement[] = [
      { pos: [-5.2, sampleTerrainHeight(-5.2, 13.8), 13.8], rot: 0.3, scale: 1.12 },
      { pos: [5.4, sampleTerrainHeight(5.4, 13.4), 13.4], rot: 1.7, scale: 1.08 },
      { pos: [-6.8, sampleTerrainHeight(-6.8, 7.4), 7.4], rot: 2.8, scale: 1.22 },
      { pos: [6.4, sampleTerrainHeight(6.4, 6.2), 6.2], rot: 4.2, scale: 1.05 },
      { pos: [-7.4, sampleTerrainHeight(-7.4, 1.0), 1.0], rot: 0.9, scale: 1.18 },
      { pos: [13.2, sampleTerrainHeight(13.2, 8.2), 8.2], rot: 3.4, scale: 1.15 },
      { pos: [13.8, sampleTerrainHeight(13.8, 1.6), 1.6], rot: 5.1, scale: 1.20 },
      { pos: [-8.8, sampleTerrainHeight(-8.8, -8.8), -8.8], rot: 1.4, scale: 1.25 },
      { pos: [9.2, sampleTerrainHeight(9.2, -9.2), -9.2], rot: 2.6, scale: 1.22 },
      { pos: [-11.2, sampleTerrainHeight(-11.2, -16.8), -16.8], rot: 4.5, scale: 1.28 },
      { pos: [11.4, sampleTerrainHeight(11.4, -17.0), -17.0], rot: 0.6, scale: 1.26 },
      { pos: [-7.2, sampleTerrainHeight(-7.2, -26.2), -26.2], rot: 3.1, scale: 1.18 },
      { pos: [7.4, sampleTerrainHeight(7.4, -26.2), -26.2], rot: 1.9, scale: 1.18 },
    ];

    const mossRocks: MultiMeshPlacement[] = [
      { pos: [-7.2, sampleTerrainHeight(-7.2, 14.5) - 0.2, 14.5], rot: 0.6, scale: [1.1, 0.85, 1.0] },
      { pos: [7.6, sampleTerrainHeight(7.6, 14.0) - 0.2, 14.0], rot: 2.2, scale: [1.05, 0.80, 1.0] },
      { pos: [14.2, sampleTerrainHeight(14.2, 4.5) - 0.2, 4.5], rot: 3.8, scale: [1.3, 1.0, 1.2] },
      { pos: [-11.8, sampleTerrainHeight(-11.8, -4.2) - 0.2, -4.2], rot: 1.4, scale: [1.4, 1.1, 1.3] },
      { pos: [12.6, sampleTerrainHeight(12.6, -4.8) - 0.2, -4.8], rot: 4.7, scale: [1.35, 1.05, 1.25] },
      { pos: [-11.4, sampleTerrainHeight(-11.4, -21.5) - 0.2, -21.5], rot: 2.9, scale: [1.45, 1.15, 1.35] },
      { pos: [11.8, sampleTerrainHeight(11.8, -21.8) - 0.2, -21.8], rot: 0.4, scale: [1.45, 1.15, 1.35] },
    ];

    const shrubs: MultiMeshPlacement[] = [
      { pos: [-8.6, sampleTerrainHeight(-8.6, 15.2) - 0.08, 15.2], rot: 0.5, scale: 1.05 },
      { pos: [8.8, sampleTerrainHeight(8.8, 14.8) - 0.08, 14.8], rot: 2.1, scale: 1.02 },
      { pos: [-9.8, sampleTerrainHeight(-9.8, 4.8) - 0.08, 4.8], rot: 3.4, scale: 1.15 },
      { pos: [15.4, sampleTerrainHeight(15.4, 6.4) - 0.08, 6.4], rot: 1.2, scale: 1.12 },
      { pos: [-12.8, sampleTerrainHeight(-12.8, -11.5) - 0.08, -11.5], rot: 4.8, scale: 1.22 },
      { pos: [13.2, sampleTerrainHeight(13.2, -11.8) - 0.08, -11.8], rot: 0.9, scale: 1.20 },
      { pos: [-11.8, sampleTerrainHeight(-11.8, -24.0) - 0.08, -24.0], rot: 2.6, scale: 1.18 },
      { pos: [12.0, sampleTerrainHeight(12.0, -24.2) - 0.08, -24.2], rot: 5.2, scale: 1.18 },
    ];

    const ferns: Array<{ pos: [number, number, number]; rot: number; scale: number }> = [
      { pos: [-4.8, sampleTerrainHeight(-4.8, 11.8), 11.8], rot: 0.5, scale: 1.7 },
      { pos: [5.0, sampleTerrainHeight(5.0, 11.4), 11.4], rot: 2.0, scale: 1.75 },
      { pos: [-5.8, sampleTerrainHeight(-5.8, 4.0), 4.0], rot: 1.2, scale: 1.85 },
      { pos: [7.6, sampleTerrainHeight(7.6, 3.8), 3.8], rot: 3.1, scale: 1.85 },
      { pos: [-7.8, sampleTerrainHeight(-7.8, -6.5), -6.5], rot: 0.8, scale: 1.95 },
      { pos: [8.2, sampleTerrainHeight(8.2, -6.8), -6.8], rot: 2.7, scale: 1.95 },
      { pos: [-10.2, sampleTerrainHeight(-10.2, -14.5), -14.5], rot: 1.6, scale: 2.0 },
      { pos: [10.4, sampleTerrainHeight(10.4, -14.8), -14.8], rot: 4.1, scale: 2.0 },
    ];

    const keep = profile.vegetationDensity;
    return {
      cliffs1,
      cliffs2,
      trees: trees.slice(0, Math.max(6, Math.round(trees.length * keep))),
      palms: palms.slice(0, Math.max(5, Math.round(palms.length * keep))),
      agaves: agaves.slice(0, Math.max(6, Math.round(agaves.length * keep))),
      mossRocks: mossRocks.slice(0, Math.max(4, Math.round(mossRocks.length * keep))),
      shrubs: shrubs.slice(0, Math.max(4, Math.round(shrubs.length * keep))),
      ferns: ferns.slice(0, Math.max(4, Math.round(ferns.length * keep))),
    };
  }, [profile.vegetationDensity]);

  return (
    <group name="MexicoValley_Phase2_V5">
      {/* Ref 06: Ceu turquesa-dourado luminoso + Cordilheira vulcânica Sierra Madre em névoa */}
      <AtmosphericSkyDome
        zenith="#369eb8"
        mid="#8edcd4"
        horizon="#ffe8b4"
        sunGlow="#fff7d6"
        sunDir={[0.28, 0.25, -0.92]}
        sunDiscSize={0.008}
      />
      <LayeredMountainHorizon
        nearBase="#28584e"
        nearPeak="#549686"
        farBase="#6caeb2"
        farPeak="#c2ece2"
        sunTint="#ffecc2"
        nearMaxH={26}
        farMaxH={42}
        seed={2.4}
      />

      {/* Terreno fotogrametrico CC0 1:1 + Piramide Escalonada, Santuario Terracota/Jade e Estelas */}
      <primitive object={terrainScene} />
      <primitive object={pyramidScene} />

      {/* Cenote turquesa cristalino GLSL sob o Altar do Calendario Solar */}
      <CrystalWaterPool
        position={[10.5, sampleTerrainHeight(10.5, 4.5) + 0.16, 4.5]}
        size={[7.4, 7.4]}
        deepColor="#085662"
        shallowColor="#22d3cc"
        skyColor="#e8faf4"
        restored={springRestored}
        profile={profile}
      />

      {/* Penhascos naturais CC0 + vegetacao mesoamericana (Agave + Palmeiras + Mata Tropical) */}
      <InstancedMultiMeshSpecies url={CORE_ASSETS.cc0Cliff1} placements={placements.cliffs1} profile={profile} castShadow={false} />
      <InstancedMultiMeshSpecies url={CORE_ASSETS.cc0Cliff2} placements={placements.cliffs2} profile={profile} castShadow={false} />
      <InstancedMultiMeshSpecies url={CORE_ASSETS.cc0IslandTree} placements={placements.trees} profile={profile} castShadow doubleSideFoliage />
      <InstancedMultiMeshSpecies url={CORE_ASSETS.palm} placements={placements.palms} profile={profile} castShadow />
      <InstancedMultiMeshSpecies url={CORE_ASSETS.mexicoAgave} placements={placements.agaves} profile={profile} castShadow={false} doubleSideFoliage />
      <InstancedMultiMeshSpecies url={CORE_ASSETS.cc0MossRock} placements={placements.mossRocks} profile={profile} castShadow={false} />
      <InstancedMultiMeshSpecies url={CORE_ASSETS.cc0Shrub} placements={placements.shrubs} profile={profile} castShadow={false} doubleSideFoliage />
      <InstancedBotanicalSpecies url={CORE_ASSETS.fern} placements={placements.ferns} profile={profile} />
    </group>
  );
}

/**
 * FASE 2 — TERRITORIO 2: AREIAS DO EGITO (VALE DO NILO & TEMPLO DE KARNAK — REF 07)
 */
export function EgyptNileEnvironment({
  springRestored,
  profile,
}: {
  springRestored: boolean;
  profile: GraphicsProfileConfig;
}) {
  const terrainGltf = useGLTF(CORE_ASSETS.egyptTerrain);
  const templeGltf = useGLTF(CORE_ASSETS.egyptTemple);

  const terrainScene = useMemo(() => {
    const c = terrainGltf.scene.clone(true);
    configureSceneForProfile(c, profile, false, true);
    return c;
  }, [terrainGltf.scene, profile]);

  const templeScene = useMemo(() => {
    const c = templeGltf.scene.clone(true);
    configureSceneForProfile(c, profile, true, true);
    return c;
  }, [templeGltf.scene, profile]);

  const placements = useMemo(() => {
    // cc0_desert_rock.glb native size is 19.2m x 5.4m x 41.1m (photogrammetric sandstone mesa!)
    // Place full canyon ridges along outer valley flanks (±33m) + small scaled boulders (0.12-0.16) near dunes & oasis!
    const desertRocks: MultiMeshPlacement[] = [
      // Outer Nile Canyon Sandstone Mesa Flanks (leaving wide sunlit desert corridor straight to Karnak & Sphinx!)
      { pos: [-33.0, -1.2, -16.0], rot: 0.08, scale: [0.72, 1.45, 0.78] },
      { pos: [33.5, -1.2, -16.0], rot: Math.PI - 0.08, scale: [0.72, 1.42, 0.78] },
      { pos: [-34.0, -1.4, 14.0], rot: -0.10, scale: [0.68, 1.15, 0.65] },
      { pos: [34.5, -1.4, 14.0], rot: Math.PI + 0.10, scale: [0.68, 1.12, 0.65] },
      // Natural wind-sculpted sandstone boulders (~2.5-4.5m wide) accenting dunes & oasis shore
      { pos: [-14.2, sampleTerrainHeight(-14.2, 14.8) - 0.2, 14.8], rot: 0.7, scale: [0.16, 0.28, 0.14] },
      { pos: [15.4, sampleTerrainHeight(15.4, 9.2) - 0.2, 9.2], rot: 2.1, scale: [0.15, 0.25, 0.13] },
      { pos: [15.2, sampleTerrainHeight(15.2, -0.4) - 0.2, -0.4], rot: 4.0, scale: [0.15, 0.26, 0.13] },
      { pos: [-15.8, sampleTerrainHeight(-15.8, -14.2) - 0.25, -14.2], rot: 1.5, scale: [0.18, 0.32, 0.16] },
      { pos: [16.0, sampleTerrainHeight(16.0, -14.8) - 0.25, -14.8], rot: 3.6, scale: [0.18, 0.30, 0.16] },
    ];

    // Curved Egyptian Date Palms clustering around Nile Oasis (10.5, 4.5) & flanking the Karnak colonnade!
    const datePalms: MultiMeshPlacement[] = [
      { pos: [14.2, sampleTerrainHeight(14.2, 6.2) - 0.12, 6.2], rot: 0.6, scale: 1.15 },
      { pos: [13.8, sampleTerrainHeight(13.8, 1.8) - 0.12, 1.8], rot: 2.3, scale: 1.22 },
      { pos: [7.6, sampleTerrainHeight(7.6, 7.6) - 0.12, 7.6], rot: 4.1, scale: 1.05 },
      { pos: [12.4, sampleTerrainHeight(12.4, 8.6) - 0.12, 8.6], rot: 1.4, scale: 1.10 },
      { pos: [-9.8, sampleTerrainHeight(-9.8, 12.2) - 0.12, 12.2], rot: 3.0, scale: 1.18 },
      { pos: [10.4, sampleTerrainHeight(10.4, 12.6) - 0.12, 12.6], rot: 5.2, scale: 1.14 },
      { pos: [-13.6, sampleTerrainHeight(-13.6, 1.4) - 0.12, 1.4], rot: 0.9, scale: 1.20 },
      { pos: [-12.4, sampleTerrainHeight(-12.4, -13.2) - 0.12, -13.2], rot: 2.7, scale: 1.24 },
      { pos: [12.8, sampleTerrainHeight(12.8, -13.4) - 0.12, -13.4], rot: 4.6, scale: 1.24 },
      { pos: [-14.2, sampleTerrainHeight(-14.2, -25.4) - 0.12, -25.4], rot: 1.8, scale: 1.28 },
      { pos: [14.6, sampleTerrainHeight(14.6, -25.6) - 0.12, -25.6], rot: 3.5, scale: 1.28 },
    ];

    // Nile Oasis papyrus/reeds hugging the turquoise oasis shore
    const oasisReeds: MultiMeshPlacement[] = [
      { pos: [7.4, sampleTerrainHeight(7.4, 5.2), 5.2], rot: 0.4, scale: 1.35 },
      { pos: [8.2, sampleTerrainHeight(8.2, 2.0), 2.0], rot: 1.9, scale: 1.45 },
      { pos: [12.8, sampleTerrainHeight(12.8, 2.6), 2.6], rot: 3.2, scale: 1.40 },
      { pos: [13.2, sampleTerrainHeight(13.2, 6.0), 6.0], rot: 4.7, scale: 1.45 },
      { pos: [10.2, sampleTerrainHeight(10.2, 7.6), 7.6], rot: 2.5, scale: 1.35 },
      { pos: [10.8, sampleTerrainHeight(10.8, 1.4), 1.4], rot: 0.8, scale: 1.40 },
    ];

    const keep = profile.vegetationDensity;
    return {
      desertRocks: desertRocks.slice(0, Math.max(7, Math.round(desertRocks.length * keep))),
      datePalms: datePalms.slice(0, Math.max(7, Math.round(datePalms.length * keep))),
      oasisReeds: oasisReeds.slice(0, Math.max(4, Math.round(oasisReeds.length * keep))),
    };
  }, [profile.vegetationDensity]);

  return (
    <group name="EgyptNile_Phase2_V5">
      {/* Ref 07: Por-do-sol dourado-ambar intenso sobre dunas e desfiladeiro do Vale do Nilo */}
      <AtmosphericSkyDome
        zenith="#4c5c94"
        mid="#e28a46"
        horizon="#ffd482"
        sunGlow="#fff3b8"
        sunDir={[0.24, 0.14, -0.96]}
        sunDiscSize={0.014}
      />
      <LayeredMountainHorizon
        nearBase="#744224"
        nearPeak="#c4783e"
        farBase="#9c5e34"
        farPeak="#ebb26c"
        sunTint="#ffe296"
        nearMaxH={18}
        farMaxH={30}
        seed={4.1}
      />

      {/* Terreno de dunas fotogrametricas CC0 1:1 + Colunata de Karnak, Pilones, Busto Colossal da Esfinge, Obeliscos e Piramides */}
      <primitive object={terrainScene} />
      <primitive object={templeScene} />

      {/* Oasis cristalino do Nilo (GLSL) */}
      <CrystalWaterPool
        position={[10.5, sampleTerrainHeight(10.5, 4.5) + 0.18, 4.5]}
        size={[7.8, 7.6]}
        deepColor="#0c4c5c"
        shallowColor="#2ec4b6"
        skyColor="#ffdca2"
        restored={springRestored}
        profile={profile}
      />

      {/* Afloramentos rochosos deserticos CC0 + Tamareiras curvas + Juncos do Oasis */}
      <InstancedMultiMeshSpecies url={CORE_ASSETS.cc0DesertRock} placements={placements.desertRocks} profile={profile} castShadow={false} />
      <InstancedMultiMeshSpecies url={CORE_ASSETS.egyptPalm} placements={placements.datePalms} profile={profile} castShadow doubleSideFoliage />
      <InstancedMultiMeshSpecies url={CORE_ASSETS.cc0GrassTuft} placements={placements.oasisReeds} profile={profile} castShadow={false} doubleSideFoliage />
    </group>
  );
}

/**
 * FASE 2 — TERRITORIO 3: ILHAS DO JAPAO (MONTANHAS DE MOMIJI & JARDIM DOS VENTOS — REF 08)
 */
export function JapanMomijiEnvironment({
  springRestored,
  profile,
}: {
  springRestored: boolean;
  profile: GraphicsProfileConfig;
}) {
  const terrainGltf = useGLTF(CORE_ASSETS.japanTerrain);
  const pagodaGltf = useGLTF(CORE_ASSETS.japanPagoda);

  const terrainScene = useMemo(() => {
    const c = terrainGltf.scene.clone(true);
    configureSceneForProfile(c, profile, false, true);
    return c;
  }, [terrainGltf.scene, profile]);

  const pagodaScene = useMemo(() => {
    const c = pagodaGltf.scene.clone(true);
    configureSceneForProfile(c, profile, true, true);
    return c;
  }, [pagodaGltf.scene, profile]);

  const placements = useMemo(() => {
    // Fiery Ref 08 Crimson-Scarlet Japanese Momiji Maples ablaze across terraces & framing the Torii Avenue!
    const crimsonMaples: MultiMeshPlacement[] = [
      { pos: [-8.6, sampleTerrainHeight(-8.6, 13.8) - 0.12, 13.8], rot: 0.4, scale: 1.15 },
      { pos: [8.8, sampleTerrainHeight(8.8, 13.4) - 0.12, 13.4], rot: 2.1, scale: 1.12 },
      { pos: [-11.4, sampleTerrainHeight(-11.4, 5.4) - 0.12, 5.4], rot: 1.2, scale: 1.25 },
      { pos: [14.8, sampleTerrainHeight(14.8, 6.2) - 0.12, 6.2], rot: 3.6, scale: 1.22 },
      { pos: [-9.8, sampleTerrainHeight(-9.8, -1.6) - 0.12, -1.6], rot: 2.8, scale: 1.18 },
      { pos: [10.4, sampleTerrainHeight(10.4, -1.2) - 0.12, -1.2], rot: 4.5, scale: 1.16 },
      { pos: [-12.6, sampleTerrainHeight(-12.6, -13.2) - 0.12, -13.2], rot: 0.9, scale: 1.32 },
      { pos: [12.8, sampleTerrainHeight(12.8, -13.6) - 0.12, -13.6], rot: 3.1, scale: 1.30 },
      { pos: [-13.8, sampleTerrainHeight(-13.8, -25.4) - 0.12, -25.4], rot: 5.0, scale: 1.36 },
      { pos: [14.0, sampleTerrainHeight(14.0, -25.8) - 0.12, -25.8], rot: 1.8, scale: 1.36 },
      { pos: [-21.0, sampleTerrainHeight(-21.0, -16.5) - 0.15, -16.5], rot: 2.4, scale: 1.48 },
      { pos: [21.5, sampleTerrainHeight(21.5, -17.0) - 0.15, -17.0], rot: 4.1, scale: 1.46 },
    ];

    // Warm Burnt-Amber & Autumn Gold Momiji Maples harmonizing with crimson slopes (Ref 08!)
    const goldMaples: MultiMeshPlacement[] = [
      { pos: [-14.2, sampleTerrainHeight(-14.2, 11.2) - 0.12, 11.2], rot: 1.4, scale: 1.24 },
      { pos: [15.4, sampleTerrainHeight(15.4, 11.8) - 0.12, 11.8], rot: 3.9, scale: 1.20 },
      { pos: [14.6, sampleTerrainHeight(14.6, 1.4) - 0.12, 1.4], rot: 0.7, scale: 1.18 },
      { pos: [-15.8, sampleTerrainHeight(-15.8, 1.6) - 0.12, 1.6], rot: 2.6, scale: 1.28 },
      { pos: [-19.4, sampleTerrainHeight(-19.4, -10.8) - 0.15, -10.8], rot: 4.8, scale: 1.38 },
      { pos: [19.8, sampleTerrainHeight(19.8, -11.2) - 0.15, -11.2], rot: 1.1, scale: 1.36 },
      { pos: [-11.5, sampleTerrainHeight(-11.5, -31.0) - 0.15, -31.0], rot: 3.3, scale: 1.42 },
      { pos: [11.8, sampleTerrainHeight(11.8, -31.4) - 0.15, -31.4], rot: 5.4, scale: 1.42 },
    ];

    // Tall Misty Japanese Mountain Sugi Cedars anchoring outer mountain rims behind fiery Momiji!
    const sugiCedars: MultiMeshPlacement[] = [
      { pos: [-22.5, sampleTerrainHeight(-22.5, 4.0) - 0.2, 4.0], rot: 0.5, scale: 1.28 },
      { pos: [23.0, sampleTerrainHeight(23.0, 3.5) - 0.2, 3.5], rot: 2.1, scale: 1.25 },
      { pos: [-24.5, sampleTerrainHeight(-24.5, -22.0) - 0.2, -22.0], rot: 1.2, scale: 1.42 },
      { pos: [24.8, sampleTerrainHeight(24.8, -22.5) - 0.2, -22.5], rot: 3.7, scale: 1.40 },
      { pos: [-18.0, sampleTerrainHeight(-18.0, -34.5) - 0.2, -34.5], rot: 2.8, scale: 1.50 },
      { pos: [18.4, sampleTerrainHeight(18.4, -34.8) - 0.2, -34.8], rot: 4.9, scale: 1.48 },
      { pos: [-9.2, sampleTerrainHeight(-9.2, -39.5) - 0.2, -39.5], rot: 0.8, scale: 1.36 },
      { pos: [9.6, sampleTerrainHeight(9.6, -39.5) - 0.2, -39.5], rot: 3.4, scale: 1.36 },
    ];

    // Mossy Zen Garden Boulders framing pond & shrines
    const mossRocks: MultiMeshPlacement[] = [
      { pos: [7.6, sampleTerrainHeight(7.6, 5.2) - 0.15, 5.2], rot: 0.4, scale: [1.1, 0.82, 1.0] },
      { pos: [13.2, sampleTerrainHeight(13.2, 5.4) - 0.15, 5.4], rot: 2.0, scale: [1.2, 0.88, 1.1] },
      { pos: [12.4, sampleTerrainHeight(12.4, 2.0) - 0.15, 2.0], rot: 3.7, scale: [1.05, 0.76, 1.0] },
      { pos: [-8.4, sampleTerrainHeight(-8.4, 9.6) - 0.15, 9.6], rot: 1.5, scale: [1.25, 0.90, 1.15] },
      { pos: [-11.8, sampleTerrainHeight(-11.8, -16.8) - 0.18, -16.8], rot: 4.3, scale: [1.35, 1.0, 1.25] },
      { pos: [12.2, sampleTerrainHeight(12.2, -17.2) - 0.18, -17.2], rot: 2.6, scale: [1.35, 1.0, 1.25] },
    ];

    const ferns: Array<{ pos: [number, number, number]; rot: number; scale: number }> = [
      { pos: [8.0, sampleTerrainHeight(8.0, 6.2), 6.2], rot: 0.6, scale: 1.5 },
      { pos: [12.8, sampleTerrainHeight(12.8, 3.6), 3.6], rot: 2.2, scale: 1.55 },
      { pos: [-5.8, sampleTerrainHeight(-5.8, 10.2), 10.2], rot: 1.3, scale: 1.6 },
      { pos: [6.2, sampleTerrainHeight(6.2, -3.5), -3.5], rot: 3.4, scale: 1.6 },
      { pos: [-7.2, sampleTerrainHeight(-7.2, -11.4), -11.4], rot: 0.9, scale: 1.7 },
      { pos: [7.6, sampleTerrainHeight(7.6, -11.6), -11.6], rot: 2.8, scale: 1.7 },
    ];

    const keep = profile.vegetationDensity;
    return {
      crimsonMaples: crimsonMaples.slice(0, Math.max(8, Math.round(crimsonMaples.length * keep))),
      goldMaples: goldMaples.slice(0, Math.max(5, Math.round(goldMaples.length * keep))),
      sugiCedars: sugiCedars.slice(0, Math.max(5, Math.round(sugiCedars.length * keep))),
      mossRocks: mossRocks.slice(0, Math.max(4, Math.round(mossRocks.length * keep))),
      ferns: ferns.slice(0, Math.max(4, Math.round(ferns.length * keep))),
    };
  }, [profile.vegetationDensity]);

  return (
    <group name="JapanMomiji_Phase2_V5">
      {/* Ref 08: Manha de outono nevoenta em perola-rosa + Montanhas de Momiji em camadas */}
      <AtmosphericSkyDome
        zenith="#7c8ea8"
        mid="#d8c0b8"
        horizon="#f6dcd0"
        sunGlow="#fff0d8"
        sunDir={[0.32, 0.24, -0.91]}
        sunDiscSize={0.010}
      />
      <LayeredMountainHorizon
        nearBase="#4e302c"
        nearPeak="#9c4836"
        farBase="#6d788a"
        farPeak="#cbd4dc"
        sunTint="#f6d8c4"
        nearMaxH={26}
        farMaxH={44}
        seed={5.5}
      />

      {/* Terreno fotogrametrico CC0 1:1 + Pagode 4 andares, Pavilhoes de Encosta, Torii, Lanternas e Ponte Zen */}
      <primitive object={terrainScene} />
      <primitive object={pagodaScene} />

      {/* Fonte do Jardim Zen (GLSL espelhado sereno) */}
      <CrystalWaterPool
        position={[10.5, sampleTerrainHeight(10.5, 4.5) + 0.16, 4.5]}
        size={[7.4, 7.2]}
        deepColor="#123842"
        shallowColor="#48a8a8"
        skyColor="#f6ded4"
        restored={springRestored}
        profile={profile}
      />

      {/* Floresta de Outono Momiji (Bordos Carmim + Bordos Ouro + Cedros Sugi + Pedras Musgosas Zen) */}
      <InstancedMultiMeshSpecies url={CORE_ASSETS.japanMapleCrimson} placements={placements.crimsonMaples} profile={profile} castShadow doubleSideFoliage />
      <InstancedMultiMeshSpecies url={CORE_ASSETS.japanMapleGold} placements={placements.goldMaples} profile={profile} castShadow doubleSideFoliage />
      <InstancedMultiMeshSpecies url={CORE_ASSETS.japanCedar} placements={placements.sugiCedars} profile={profile} castShadow={false} />
      <InstancedMultiMeshSpecies url={CORE_ASSETS.cc0MossRock} placements={placements.mossRocks} profile={profile} castShadow={false} />
      <InstancedBotanicalSpecies url={CORE_ASSETS.fern} placements={placements.ferns} profile={profile} />
    </group>
  );
}
