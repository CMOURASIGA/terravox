# INVENTÁRIO DE ASSETS 3D, TEXTURAS PBR E FONTES — TerraVox (OS-TVX-004 — Fase 2 Lote 1)

> **Precedência documental (03/12/2026 — OS-TVX-004):** inventário sincronizado na branch `work/terravox-art-direction-reset` preservando o histórico V3 (`4c58da7`). **Iara PoC v2 (`5f22557`)** e **Beija-luz (`52a9a87`)** aprovados como base; **Fase 1B concluída (`a8eda5a`)** (Guardião das Raízes v5 + Floresta do Brasil v5); **Fase 2 — Lote 1 entregue** (**México `3a2c890`**, **Egito `0ac3bf7`**, **Japão `61dc701`**), com cenários, flora/arquitetura e Guardiões exclusivos aguardando homologação do PO.

Inventário auditado diretamente sobre os binários `.glb` servidos em `public/assets/`, fontes editáveis em `art/poc-iara/`, `art/phase1/sources/`, `art/v3_phase1b/` e `art/phase2/sources/`. Todos os assets são **100% livres de royalties / autorais do projeto ou CC0-1.0 (MakeHuman MPFB2 / Poly Haven)** e operam **100% offline**.

---

## 1. Personagens e Criaturas (Iara PoC v2 + Beija-luz + Fase 1B + Fase 2 Lote 1 + Demais V3)

| Asset GLB | Fonte `.blend` / Script | Tamanho | Bones | Clipes | Licença / Origem |
|---|---|---:|---:|---:|---|
| `public/assets/forest-v2/explorer.glb` (**Iara PoC v2 — aprovada base**) | `art/poc-iara/iara_poc.blend` | 10,35 MB (`93.142 tris`) | 53 | 14 | Base MakeHuman/MPFB2 **CC0-1.0** + traje, cabelo, cajado e texturas autorais TerraVox |
| `public/assets/forest-v2/spirit.glb` (**Beija-luz — aprovado base**) | `art/phase1/sources/beijaluz_v4.blend` | 7,59 MB (`18.606 tris`) | 14 | 6 | 100% Autoral TerraVox |
| `public/assets/forest-v2/guardian.glb` & `guardian-roots.glb` (**Guardião das Raízes v5 — Fase 1B**) | `art/v3_phase1b/sources/guardian_roots_v5.blend` | 2,67 MB (`41.458 tris`) | 53 | 14 | Base MPFB2 **CC0-1.0** + Poly Haven `bark_willow`/`mossy_rock` **CC0-1.0** + galhos/chifres autorais |
| `public/assets/v3/guardians/guardian-sunstone.glb` (**Guardião do Sol — Fase 2 México**) | `art/phase2/sources/guardian_sunstone_v5.blend` | 2,40 MB | 53 | 14 | Base MPFB2 **CC0-1.0** + Poly Haven `red_sandstone_tiles` **CC0-1.0** + regalia maia autoral |
| `public/assets/v3/guardians/guardian-sphinx.glb` (**Esfinge Guardiã — Fase 2 Egito — EXCLUSIVO**) | `art/phase2/sources/guardian_sphinx_v5.blend` | 2,50 MB | 53 | 14 | Base MPFB2 **CC0-1.0** + Poly Haven `old_sandstone_02` **CC0-1.0** + Nemes/asas de Hórus/Shendyt autorais |
| `public/assets/v3/guardians/guardian-wind.glb` (**Guardião dos Ventos — Fase 2 Japão**) | `art/phase2/sources/guardian_wind_v5.blend` | 2,37 MB | 53 | 14 | Base MPFB2 **CC0-1.0** + Poly Haven `japanese_cedar_bark` **CC0-1.0** + Kabuto/Halo Fujin/armadura samurai autorais |
| `public/assets/v3/guardians/guardian-coral.glb` (V3 — Fase 2 futura) | `art/v3/sources/guardian_coral_v3.blend` | 446 KB | 24 | 14 | Autoral TerraVox + PBR CC0 |
| `public/assets/v3/guardians/guardian-frost.glb` (V3 — Fase 2 futura) | `art/v3/sources/guardian_frost_v3.blend` | 1,95 MB | 24 | 14 | Autoral TerraVox + PBR CC0 |
| `public/assets/v3/guardians/guardian-astral.glb` (V3 — Fase 2 futura) | `art/v3/sources/guardian_astral_v3.blend` | 446 KB | 24 | 14 | Autoral TerraVox + PBR CC0 |

### 1.1 Novos Assets Exclusivos de Cenário & Vegetação — Fase 2 Lote 1 (`public/assets/v3/biomes/`)

| Asset GLB | Território | Tamanho | Licença / Origem |
|---|---|---:|---|
| `mexico_terrain.glb` / `mexico_pyramid.glb` (v5) / `mexico_agave.glb` | **Vale do México (Ref 06)** | `986 KB` / `1,15 MB` / `40 KB` | Poly Haven `mossy_sandstone`, `red_sandstone_tiles`, `cobblestone_02` (**CC0-1.0**) + arquitetura/flora autoral |
| `egypt_terrain.glb` / `egypt_temple.glb` (v5) / `egypt_palm.glb` / `cc0_desert_rock.glb` | **Areias do Egito (Ref 07)** | `859 KB` / `858 KB` / `34 KB` / `493 KB` | Poly Haven `coast_sand_01`, `large_sandstone_blocks_01`, `old_sandstone_02`, `coast_land_rocks_02` (**CC0-1.0**) + Karnak/Esfinge autoral |
| `japan_terrain.glb` / `japan_pagoda.glb` (v5) / `japan_maple_crimson.glb` / `japan_maple_gold.glb` / `japan_cedar.glb` | **Ilhas do Japão (Ref 08)** | `878 KB` / `854 KB` / `433 KB` / `441 KB` / `378 KB` | Poly Haven `japanese_stone_wall`, `japanese_cedar_planks`, `japanese_cedar_bark`, `mossy_rock` (**CC0-1.0**) + Pagode/Torii/Momiji autoral |

---

## 2. Floresta do Brasil (Fase 1 Evoluída) & Props Interativos Globais

| Asset GLB | Fonte `.blend` / Script | Tamanho | Meshes / Prims | Triângulos | Animações | Papel na Cena |
|---|---|---:|---:|---:|---:|---|
| `public/assets/forest-v2/environment.glb` (**Floresta do Brasil Fase 1 — aguardando PO**) | `art/phase1/sources/brazil_forest_v4.blend` (`art/phase1/build_brazil_forest.py`) | 4,25 MB (`4.356 KB`) | 5 (`4 mats`, `12 tex`) | 16.310 | 0 | Terreno orgânico 2K 1:1 com física + falésias musgosas + ponte/ruínas ancestrais + escadarias |
| `public/assets/forest-v2/nature/brazil_canopy_tree.glb` (**Árvore Monumental Fase 1**) | `art/phase1/build_brazil_forest.py` | 753 KB | 3 (`InstancedMesh` × 26) | — | 0 | Copa pictórica tropical com sapopemas e cipós (renderizada em lote via `InstancedMesh`) |
| `public/assets/forest-v2/nature/brazil_palm.glb` (**Palmeira Tropical Fase 1**) | `art/phase1/build_brazil_forest.py` | 489 KB | 2 (`InstancedMesh` × 14) | — | 0 | Palmeira tropical arqueada emoldurando lagoa turquesa e cachoeiras (Ref 05) |
| `public/assets/forest-v2/portal.glb` | `art/v3/optimize_forest_and_props_v3.py` | 5,46 MB | 1 / 6 | 8.188 | 0 | Portal Elemental de conclusão em todos os territórios |
| `public/assets/forest-v2/spring.glb` | `art/v3/optimize_forest_and_props_v3.py` | 5,28 MB | 1 / 5 | 5.072 | 0 | Sítio Focal / Nascente restaurável |
| `public/assets/forest-v2/shrine.glb` | `art/v2/` | 5,16 MB | 7 / 7 | 914 | 1 | Marco do Saber (Santuário educacional 3D) |
| `public/assets/forest-v2/relic.glb` | `art/v2/` | 24 KB | 6 / 6 | 620 | 1 | Relíquia / Semente de Luz coletável |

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
