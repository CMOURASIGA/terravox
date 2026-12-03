# INVENTÁRIO DE ASSETS 3D, TEXTURAS PBR E FONTES — TerraVox V3 (OS-TVX-003)

> **Precedência documental (03/12/2026):** registro sincronizado na branch `work/terravox-art-direction-reset` a partir da V3 em [4c58da7](https://github.com/CMOURASIGA/terravox/blob/4c58da789046b58b112fd813b6cd98b13b257251/INVENTARIO-ASSETS.md). A única direção artística vigente é [ART-BIBLE-TERRAVOX.md](./ART-BIBLE-TERRAVOX.md). Nesta branch, **apenas `explorer.glb` (Iara)** foi substituído pela **PoC v2 refinada** (aguardando homologação do PO); Beija-luz, Guardiões, Floresta e kits de bioma permanecem inalterados da V3. As não conformidades técnicas NC-V3-001/002/003 constam do backlog e continuam pendentes.

Inventário auditado diretamente sobre os binários `.glb` servidos em `public/assets/`, fonte `art/poc-iara/iara_poc.blend` (Iara PoC v2) e fontes `.blend` em `art/v3/sources/` (demais assets V3). Todos os assets são **100% livres de royalties / autorais do projeto ou CC0-1.0 (MakeHuman MPFB2 / Poly Haven)** e operam **100% offline**.

---

## 1. Personagens e Criaturas (Iara PoC v2 + Demais Assets V3 Preservados)

| Asset GLB | Fonte `.blend` / Script | Tamanho | Meshes / Prims | Triângulos | Bones | Clipes de Animação | Licença / Origem |
|---|---|---:|---:|---:|---:|---:|---|
| `public/assets/forest-v2/explorer.glb` (**Iara PoC v2 Refinada — aguardando PO**) | `art/poc-iara/iara_poc.blend` (`build_iara_poc.py` + `generate_textures.py`) | 10,35 MB (`10.599 KB`) | 20 / 23 (`14 mats`, `21 tex`) | 93.142 | 53 | 14 | Base anatômica MakeHuman/MPFB2 **CC0-1.0** + traje, cabelo, cajado e texturas autorais TerraVox |
| `public/assets/forest-v2/spirit.glb` (**Beija-luz V3 — inalterado**) | `art/v3/sources/spirit_v3.blend` | 196 KB | 1 / 7 | 2.880 | 10 | 6 | Autoral TerraVox |
| `public/assets/forest-v2/guardian.glb` (**Guardião das Raízes V3 — alias core**) | `art/v3/sources/guardian_roots_v3.blend` | 6,31 MB | 1 / 7 | 7.064 | 24 | 14 | Autoral TerraVox + PBR CC0 |
| `public/assets/v3/guardians/guardian-roots.glb` (**Arquétipo Raízes**) | `art/v3/sources/guardian_roots_v3.blend` | 6,31 MB | 1 | 7 | 7.064 | 24 | 14 | Autoral TerraVox + PBR CC0 |
| `public/assets/v3/guardians/guardian-sunstone.glb` (**Arquétipo Pedra Solar**) | `art/v3/sources/guardian_sunstone_v3.blend` | 434 KB | 1 | 5 | 2.912 | 24 | 14 | Autoral TerraVox + PBR CC0 |
| `public/assets/v3/guardians/guardian-wind.glb` (**Arquétipo Ventos**) | `art/v3/sources/guardian_wind_v3.blend` | 2,01 MB | 1 | 5 | 3.560 | 24 | 14 | Autoral TerraVox + PBR CC0 |
| `public/assets/v3/guardians/guardian-coral.glb` (**Arquétipo Corais**) | `art/v3/sources/guardian_coral_v3.blend` | 446 KB | 1 | 5 | 3.082 | 24 | 14 | Autoral TerraVox + PBR CC0 |
| `public/assets/v3/guardians/guardian-frost.glb` (**Arquétipo Glacial**) | `art/v3/sources/guardian_frost_v3.blend` | 1,95 MB | 1 | 4 | 2.076 | 24 | 14 | Autoral TerraVox + PBR CC0 |
| `public/assets/v3/guardians/guardian-astral.glb` (**Arquétipo Astral**) | `art/v3/sources/guardian_astral_v3.blend` | 446 KB | 1 | 4 | 3.636 | 24 | 14 | Autoral TerraVox + PBR CC0 |

---

## 2. Floresta do Brasil V3 & Props Interativos Globais

| Asset GLB | Fonte `.blend` / Script | Tamanho | Meshes | Primitivas (V2 → V3) | Triângulos | Animações | Papel na Cena |
|---|---|---:|---:|---:|---:|---:|---|
| `public/assets/forest-v2/environment.glb` | `art/v3/sources/environment_v3.blend` | 9,20 MB | 1 | **380 → 14** | 46.144 | 0 | Vale da Floresta do Brasil + ruínas monumentais + arcos + raízes |
| `public/assets/forest-v2/portal.glb` | `art/v3/optimize_forest_and_props_v3.py` | 5,46 MB | 1 | **32 → 6** | 8.188 | 0 | Portal Elemental de conclusão em todos os territórios |
| `public/assets/forest-v2/spring.glb` | `art/v3/optimize_forest_and_props_v3.py` | 5,28 MB | 1 | **19 → 5** | 5.072 | 0 | Sítio Focal / Nascente restaurável |
| `public/assets/forest-v2/shrine.glb` | `art/v2/` | 5,16 MB | 7 | 7 | 914 | 1 | Marco do Saber (Santuário educacional 3D) |
| `public/assets/forest-v2/relic.glb` | `art/v2/` | 24 KB | 6 | 6 | 620 | 1 | Relíquia / Semente de Luz coletável |

---

## 3. Kits Arquitetônicos 3D de Bioma V3 (`public/assets/v3/biomes/`)

Carregados **sob demanda** conforme o manifesto do território ativo (`src/game/territories/catalog.ts`):

| Kit GLB | Script Gerador | Tamanho | Meshes | Primitivas | Triângulos | Territórios Atendidos (Exemplos) |
|---|---|---:|---:|---:|---:|---|
| `mexico_pyramid.glb` | `art/v3/build_biome_kits_v3.py` | 3,20 MB | 1 | 4 | 568 | Vale do México, Trilhas do Peru, Arquipélago da Indonésia, Havaí |
| `egypt_temple.glb` | `art/v3/build_biome_kits_v3.py` | 1,64 MB | 1 | 3 | 1.716 | Areias do Egito, Desertos de Marrocos, Outback da Austrália, Savanas, Chile |
| `japan_pagoda.glb` | `art/v3/build_biome_kits_v3.py` | 3,64 MB | 1 | 6 | 4.132 | Ilhas do Japão, Muralhas da China, Templos da Tailândia, Índia, Coreia do Sul, Vietnã |
| `ocean_ruins.glb` | `art/v3/build_biome_kits_v3.py` | 1,73 MB | 1 | 5 | 5.800 | Recifes do Pacífico, Ilhas Galápagos, Canais da Holanda, Nova Zelândia |
| `lunar_outpost.glb` | `art/v3/build_biome_kits_v3.py` | 1,61 MB | 1 | 4 | 1.044 | Estação Estelar, Base Lunar, Inovação dos EUA |
| `classical_monument.glb` | `art/v3/build_biome_kits_v3.py` | 1,63 MB | 1 | 3 | 1.516 | Ruínas da Grécia, Ateliês da Itália, França, Turquia, Escócia, Portugal, Templo Final do Saber |
| `alpine_peak.glb` | `art/v3/build_biome_kits_v3.py` | 1,60 MB | 1 | 3 | 808 | Cordilheira dos Andes, Canadá, Rússia, Noruega, Antártida, Islândia, Suíça, Argentina, Alasca |

---

## 4. Flora e Texturas Fotogramétricas CC0-1.0 (Poly Haven)

Renderizados via **`THREE.InstancedMesh`** (`InstancedBotanicalSpecies` em `src/components/ForestCinematicAssets.tsx`), reduzindo 23 árvores individuais para **3 draw calls totais**:

| Asset GLB | Tamanho | Meshes | Primitivas (V2 → V3) | Triângulos | Licença |
|---|---:|---:|---:|---:|---|
| `public/assets/forest-v2/nature/fern_02.glb` | 1,05 MB | 1 | **4 → 1** | 6.232 | CC0-1.0 (Poly Haven) |
| `public/assets/forest-v2/cc0/anthurium_botany_01.glb` | 1,06 MB | 1 | **6 → 1** | 23.499 | CC0-1.0 (Poly Haven) |
| `public/assets/forest-v2/cc0/calathea_orbifolia_01.glb` | 567 KB | 1 | **5 → 1** | 6.337 | CC0-1.0 (Poly Haven) |
| `public/assets/forest-v2/cc0/dead_tree_trunk.glb` | 722 KB | 1 | 1 | 25.450 | CC0-1.0 (Poly Haven) |
| `public/assets/forest-v2/nature/pine_roots.glb` | 4,79 MB | 1 | 2 | 162.693 | CC0-1.0 (Poly Haven) |
| `public/assets/forest-v2/nature/boulder_01.glb` | 3,36 MB | 1 | 1 | 66.122 | CC0-1.0 (Poly Haven) |
| `public/assets/forest-v2/nature/moss_01.glb` | 206 KB | 12 | 12 | 204 | CC0-1.0 (Poly Haven) |

- **Texturas PBR CC0-1.0 embutidas via Blender 4.0.2:** `bark_brown_02`, `forest_leaves_02`, `mossy_rock`, `brown_mud_leaves_01`, `rock_face` (Poly Haven — `https://polyhaven.com/license`, domínio público CC0-1.0, sem exigência de atribuição comercial e sem dependências externas em tempo de execução).

---

## 5. Áudio Procedural e Feedback Sonoro (100% Offline)

- **`src/lib/forestAudio.ts`:** Síntese Web Audio API 100% offline sem arquivos externos pesados, com timbres temáticos adaptados por bioma, passos diferenciados por superfície (`grass`, `dirt`, `stone`, `water`), efeitos de golpe de cajado, pulso elemental, esquiva perfeita, despertar do Guardião e purificação do Portal.
