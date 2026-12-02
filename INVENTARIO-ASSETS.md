# INVENTÁRIO DE ASSETS — TerraVox V2 (OS-TVX-002)

> **Data:** 2026-12-02
> **Branch:** `work/antigravity-terravox-art-gameplay-v2`
> **Orçamento Ativo da Cena Base (8 GLBs V2):** `87.508 triângulos` | `36 animações esqueléticas/props`
> **Arquivos-Fonte Editáveis:** Todos os scripts Python reprodutíveis (`art/v2/*.py`) e os 8 arquivos-fonte Blender (`art/v2/sources/*.blend`) acompanham a entrega (Seção 23).

---

## 1. Assets 3D Originais Reconstruídos em Blender 4.0.2 (Autorais TerraVox)

| ID | Asset | Caminho GLB | Arquivo-Fonte | Triângulos | Ossos | Materiais PBR / Texturas | Animações | Origem & Licença |
|---|---|---|---|---:|---:|---|---|---|
| **TVX-CHR-01** | **Cartógrafa Iara V2** | `public/assets/forest-v2/explorer.glb` | `art/v2/build_iara_v2.py` + `art/v2/sources/explorer.blend` | `12.092` | `28` | 13 PBR (pele, olhos 3D, linho bordado + normal `cotton_jersey`, couro `brown_leather`, madeira `bark_brown_01`, latão, cristal) | **14:** `Idle`, `IdleAlt`, `Walk`, `Run`, `Turn`, `Jump`, `Land`, `Dodge`, `Interact`, `AttackBasic`, `AttackMagic`, `Hit`, `Recover`, `Celebrate` | Original TerraVox (texturas PBR CC0-1.0 integradas) |
| **TVX-BOS-01** | **Guardião das Raízes V2** | `public/assets/forest-v2/guardian.glb` | `art/v2/build_guardian_v2.py` + `art/v2/sources/guardian.blend` | `13.254` | `24` | 8 PBR (`bark_brown_01`, `bark_willow`, `dark_rock`, `aerial_grass_rock`, máscara rúnica talhada, núcleo luminoso, bromélias) | **14:** `Rest`, `Awaken`, `Alert`, `Move`, `Windup`, `AttackMelee`, `AttackMagic`, `AttackAoE`, `Defend`, `Hit`, `Recover`, `PhaseChange`, `Purify`, `Defeat` | Original TerraVox (texturas PBR CC0-1.0 integradas) |
| **TVX-CMP-01** | **Beija-luz V2** | `public/assets/forest-v2/spirit.glb` | `art/v2/build_spirit_v2.py` + `art/v2/sources/spirit.blend` | `2.352` | `10` | 7 PBR (plumagem iridescente, peito luminoso, fitas caudais, olhos com pupila e reflexo) | **6:** `Hover`, `Dart`, `Alert`, `Guide`, `Celebrate`, `MagicAssist` | Original TerraVox |
| **TVX-ARC-01** | **Portal das Águas V2** | `public/assets/forest-v2/portal.glb` | `art/v2/build_portal_props_v2.py` + `art/v2/sources/portal.blend` | `8.188` | `0` | 6 PBR (`dark_rock`, `aerial_grass_rock`, `bark_brown_01`, runas gravadas turquesa, bromélias) | Cortina d'água e vórtice animados em tempo real | Original TerraVox |
| **TVX-PRP-01** | **Marco do Saber V2** | `public/assets/forest-v2/shrine.glb` | `art/v2/build_portal_props_v2.py` + `art/v2/sources/shrine.blend` | `914` | `0` | 5 PBR (estela talhada, musgo, raízes, runas, cristal suspenso) | **1:** `Idle` | Original TerraVox |
| **TVX-PRP-02** | **Nascente Comprometida V2** | `public/assets/forest-v2/spring.glb` | `art/v2/build_portal_props_v2.py` + `art/v2/sources/spring.blend` | `5.072` | `0` | 5 PBR (pedras úmidas/musgosas, raízes ciliares, bromélias) | Espelho d'água reativo (turvo → cristalino) | Original TerraVox |
| **TVX-PRP-03** | **Semente de Luz V2** | `public/assets/forest-v2/relic.glb` | `art/v2/build_portal_props_v2.py` + `art/v2/sources/relic.blend` | `620` | `0` | 2 PBR (cálice botânico em espiral + núcleo bioluminescente) | **1:** `Idle` | Original TerraVox |
| **TVX-ENV-01** | **Floresta do Brasil V2 (Terreno, Serras 3D, Árvores e Ruínas)** | `public/assets/forest-v2/environment.glb` | `art/v2/build_forest_v2.py` + `art/v2/sources/environment.blend` | `45.016` | `0` | 11 PBR (`aerial_grass_rock`, `brown_mud_leaves_01`, `bark_brown_01`, `dark_rock`, jacarandá, bromélias, serra distante) | Riacho e cachoeira animados | Original TerraVox |

---

## 2. Texturas PBR Fotogramétricas CC0-1.0 (Poly Haven — Licenciamento Verificável)

Baixadas de forma reproduzível por `scripts/fetch-polyhaven-cc0.mjs` e registradas em `public/assets/forest-v2/cc0/manifest.json`. Condição de distribuição: **CC0-1.0 (Domínio Público — uso comercial, modificação e redistribuição offline permitidos sem restrições)**.

| ID | Nome | Autores | Licença | Origem | Alterações Realizadas | Uso no Projeto |
|---|---|---|---|---|---|---|
| `bark_brown_01` | Bark Brown 01 (1K Diffuse/Normal/Rough) | Poly Haven / Rob Tuytel | `CC0-1.0` | `https://polyhaven.com/a/bark_brown_01` | Tintagem leve e empacotamento JPEG 82% no GLB | Guardião, Jequitibás, Cajado da Iara, Raízes do Portal |
| `bark_willow` | Bark Willow (1K Diffuse/Normal/Rough) | Dario Barresi, Dimitrios Savva | `CC0-1.0` | `https://polyhaven.com/a/bark_willow` | Tintagem casca avermelhada | Braço assimétrico do Guardião |
| `dark_rock` | Dark Rock (1K Diffuse/Normal/Rough) | Amal Kumar | `CC0-1.0` | `https://polyhaven.com/a/dark_rock` | Escala UV e mesclagem de runas | Portal das Águas, Marcos do Saber, Joelhos do Guardião, Ruínas |
| `aerial_grass_rock` | Aerial Grass Rock (1K Diffuse/Normal/Rough) | Rob Tuytel | `CC0-1.0` | `https://polyhaven.com/a/aerial_grass_rock` | Tintagem Mata Atlântica | Solo da floresta, Ombros musgosos do Guardião, Nascente |
| `brown_mud_leaves_01` | Brown Mud Leaves 01 (1K Diffuse/Normal/Rough) | Rob Tuytel | `CC0-1.0` | `https://polyhaven.com/a/brown_mud_leaves_01` | Escala UV contínua | Trilha batida e solo da Arena |
| `brown_leather` | Brown Leather (1K Diffuse/Normal/Rough) | Rob Tuytel | `CC0-1.0` | `https://polyhaven.com/a/brown_leather` | Variação clara/escura para contraste | Bolsa, mochila, cinto, braçadeiras e botas de Iara |
| `cotton_jersey` | Cotton Jersey (1K Diffuse/Normal/Rough) | colormass, Rico Cilliers | `CC0-1.0` | `https://polyhaven.com/a/cotton_jersey` | Normal map combinado à pintura esmeralda bordada | Túnica e calças de exploração de Iara |

---

## 3. Modelos Naturais Fotogramétricos CC0-1.0 Integrados na Cena (Poly Haven)

| ID | Caminho no Projeto | Autores | Licença | Origem | Alterações Realizadas |
|---|---|---|---|---|---|
| `anthurium_botany_01` | `public/assets/forest-v2/cc0/anthurium_botany_01.glb` | Rob Tuytel, Rico Cilliers | `CC0-1.0` | `https://polyhaven.com/a/anthurium_botany_01` | Decimate 35% + texturas 512px via `optimize_cc0_nature.py` |
| `calathea_orbifolia_01` | `public/assets/forest-v2/cc0/calathea_orbifolia_01.glb` | Rob Tuytel, Rico Cilliers | `CC0-1.0` | `https://polyhaven.com/a/calathea_orbifolia_01` | Decimate 38% + texturas 512px via `optimize_cc0_nature.py` |
| `dead_tree_trunk` | `public/assets/forest-v2/cc0/dead_tree_trunk.glb` | Rob Tuytel | `CC0-1.0` | `https://polyhaven.com/a/dead_tree_trunk` | Decimate 25% + texturas 512px via `optimize_cc0_nature.py` |
| `fern_02` | `public/assets/forest-v2/nature/fern_02.glb` | Poly Haven | `CC0-1.0` | `https://polyhaven.com/a/fern_02` | Integrado em primeiro/médio plano |
| `pine_roots` | `public/assets/forest-v2/nature/pine_roots.glb` | Poly Haven | `CC0-1.0` | `https://polyhaven.com/a/pine_roots` | Integrado na margem da Nascente Comprometida |
| `moss_01` | `public/assets/forest-v2/nature/moss_01.glb` | Poly Haven | `CC0-1.0` | `https://polyhaven.com/a/moss_01` | Catalogado no manifesto CC0 |
| `boulder_01` | `public/assets/forest-v2/nature/boulder_01.glb` | Poly Haven | `CC0-1.0` | `https://polyhaven.com/a/boulder_01` | Catalogado no manifesto CC0 |

---

## 4. Áudio Procedural Offline & Artes Conceituais

- **Áudio:** 100% sintetizado localmente em tempo real via Web Audio API (`src/lib/forestAudio.ts`) — zero dependências externas ou licenças de terceiros.
- **Artes Conceituais (exclusivamente Art Bible — NÃO são screenshots do jogo):** `docs/art-bible/concepts/concept-{iara,guardian,forest,beijaluz-portal,hud}.jpg`.
