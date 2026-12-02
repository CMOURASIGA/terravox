# INVENTARIO-ASSETS.md — Inventário Completo de Assets 3D e 2D do TerraVox

Última atualização: 2026-12-02 | Branch: `work/antigravity-terravox-game`

## 1. Assets 3D Ativos da Floresta do Brasil (`public/assets/forest-v2/`)

| Arquivo | Tamanho | Triângulos | Skins | Materiais | Clipes de Animação | Procedência / Script | Status |
|---|---:|---:|---:|---|---|---|---|
| `explorer.glb` | 2.849.332 B (2,72 MiB) | 27.404 | 1 | `Pigment`, `Face`, `Manto` | `Idle`, `Interact`, `Run`, `Turn`, `Walking` | Original TerraVox (`art/igarape/build.py`) | Ativo / Validado |
| `environment.glb` | 6.547.196 B (6,24 MiB) | 111.224 | 0 | `Pigment`, `Botanica_recortada` | — | Original TerraVox (`art/igarape/build.py`) | Ativo / Validado |
| `portal.glb` | 86.128 B (84 KiB) | 3.350 | 0 | `Pigment` | — | Original TerraVox (`art/igarape/build.py`) | Ativo / Validado |
| `spirit.glb` | 84.384 B (82 KiB) | 3.336 | 0 | `Pigment` | `idle` | Original TerraVox (`art/igarape/build.py`) | Ativo / Validado |
| `guardian.glb` | 385.804 B (377 KiB) | 7.184 | 1 | `Guardian_StoneRoot`, `Guardian_Runes` | `Idle`, `Telegraph`, `Hit`, `Purify` | Original TerraVox (`art/igarape/build_brazil_props.py`) | Ativo / Validado |
| `shrine.glb` | 62.584 B (61 KiB) | 1.968 | 0 | `Shrine_Stone`, `Shrine_Gold`, `Shrine_Crystal` | `Idle` | Original TerraVox (`art/igarape/build_brazil_props.py`) | Ativo / Validado |
| `relic.glb` | 11.576 B (11 KiB) | 228 | 0 | `Relic_Seed`, `Relic_Petals` | `Idle` | Original TerraVox (`art/igarape/build_brazil_props.py`) | Ativo / Validado |
| **Subtotal GLBs Ativos** | **10.027.004 B (9,56 MiB)** | **154.694** | **2** | — | **12 clipes** | 100% autoral TerraVox | **PASS (`validate-forest-v2-assets.mjs`)** |

### Texturas Ativas da Floresta do Brasil (`public/assets/forest-v2/`)
| Arquivo | Tamanho | Função | Procedência |
|---|---:|---|---|
| `solo.webp` | 377.492 B (369 KiB) | Sombra de copa pré-calculada + mapa de trilha (1536×1536) | Original TerraVox (`art/igarape/soil.py`) |
| `materiais.webp` | 519.654 B (508 KiB) | Atlas de pigmentos (trilha, musgo, casca, seixos) | Original TerraVox |
| `mata-distante.webp` | 599.658 B (586 KiB) | Horizonte pictórico de serras da Mata Atlântica | Original TerraVox |

> **Orçamento de Geometria:** ~155 mil triângulos base (≤180 mil com instâncias de Marcos purificados e Sementes de Luz), abaixo do teto de 200 mil triângulos especificado em `docs/validation/os-tvx-001/auditoria.md`. Nenhum elemento geométrico provisório é utilizado nos checkpoints ou no chefe 3D.

## 2. Assets 3D Preservados da Cena Clássica (`?floresta=classica`)

| Arquivo | Tamanho | Procedência / Licença |
|---|---:|---|
| `nature/fern_02.glb` | 415.216 B | Poly Haven (CC0 — `nature/manifest.json`) |
| `nature/boulder_01.glb` | 3.522.676 B | Poly Haven (CC0 — `nature/manifest.json`) |
| `nature/moss_01.glb` | 210.848 B | Poly Haven (CC0 — `nature/manifest.json`) |
| `nature/pine_roots.glb` | 6.003.420 B | Poly Haven (CC0 — `nature/manifest.json`) |
| `stylized/tree1.glb`, `tree2.glb`, `tree3.glb`, `bush.glb` | 1.403.736 B | Quaternius (CC0) |

## 3. Assets 2D de Interface e Territórios (`public/assets/`)
- `brazil-adventure-world.webp` (166 KB), `terravox-explorer.webp` (45 KB), `forest-guardian.webp` (61 KB)
- `worlds/{andes,egito,espaco,japao,mexico,oceano,savana}-world.webp` (1,08 MB total)

## 4. Fontes do Pipeline Blender (`art/igarape/`)
- `build.py` — gera `explorer.glb`, `environment.glb`, `portal.glb`, `spirit.glb` e `src/lib/forest-obstacles.json`
- `build_brazil_props.py` — gera `guardian.glb`, `shrine.glb`, `relic.glb`
- `soil.py`, `folhagem.py`, `botanica.png`, `folhagem.png`, `rosto.jpg`, `tecido.jpg`
