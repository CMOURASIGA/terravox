> **Telemetria RC1 — TVX-FASE-003 (04/12/2026 · Commit `3722d76` · VM Linux Ubuntu 24.04 / Chrome Headless SwiftShader):** Carga inicial SPA: `2.887,9 ms` · Carga território 3D (`brasil`): `2.016,3 ms` · JS Heap usado: `129,8 MB` · Chamadas externas: `0` · Erros WebGL/Console/HTTP: `0/0/0`. **Limitação explícita (`BLK-002`):** renderização por software SwiftShader não representa FPS real de GPU física; validação de 60/30 FPS em GPU Windows/Mac deve seguir o roteiro em [`MATRIZ-HOMOLOGACAO-FASE-003.md`](./MATRIZ-HOMOLOGACAO-FASE-003.md).

# RELATÓRIO DE PERFORMANCE — TerraVox V3 (OS-TVX-003)

## 1. Resumo Executivo e Transparência Metodológica

A versão **V3 (OS-TVX-003)** atacou diretamente o principal gargalo técnico identificado na V2 (`1.216 draw calls` no perfil `Equilibrado`) através da **unificação de malhas multi-material no Blender 4.0.2** (`art/v3/common_v3.py`, `optimize_forest_and_props_v3.py`) e do uso de **`THREE.InstancedMesh`** para toda a flora fotogramétrica CC0 (`InstancedBotanicalSpecies` em `src/components/ForestCinematicAssets.tsx`).

> **Nota de Honestidade Técnica (`BLK-002`):** Todas as medições desta VM foram obtidas em **Linux Ubuntu 24.04 headless (2 vCPUs)** com **WebGL por software (Vulkan SwiftShader em CPU)**. Conforme as regras da OS-TVX-003, **FPS medido em SwiftShader NÃO comprova nem extrapola FPS real em GPU física (30/60 FPS)**; as métricas objetivas válidas neste ambiente são *draw calls*, contagem de triângulos, memória de geometrias/texturas WebGL, tamanho dos assets e estabilidade sem vazamentos em trocas consecutivas de território. A validação final de FPS em GPU dedicada/integrada física permanece registrada como pendência de homologação em hardware real (`BLK-002`).

---

## 2. Evolução Real de Draw Calls e Primitivas (V2 `b642f36` × V3 `OS-TVX-003`)

### 2.1. Otimização de Assets 3D no Blender 4.0.2 (Primitivas por GLB)

| Asset GLB | Primitivas V2 (`b642f36`) | Primitivas V3 (`OS-TVX-003`) | Redução | Observação |
|---|---:|---:|---:|---|
| `environment.glb` (Floresta do Brasil) | 380 | **14** | **−96,3%** | Unificada em 1 malha multi-material **mesmo adicionando** ruínas monumentais, arcos e cachoeiras |
| `explorer.glb` (Iara) | 60 | **13** | **−78,3%** | Unificada com cabelo ondulado contínuo e 28 bones / 14 animações |
| `guardian.glb` (Guardião das Raízes) | 86 | **7** | **−91,9%** | Unificada com galhada monumental, joias peitorais e 24 bones / 14 animações |
| `spirit.glb` (Beija-luz) | 35 | **7** | **−80,0%** | Unificada com asas em camadas e cauda plumada |
| `portal.glb` | 32 | **6** | **−81,3%** | Unificada em 1 malha PBR |
| `spring.glb` | 19 | **5** | **−73,7%** | Unificada em 1 malha PBR |
| Flora CC0 (`fern_02`, `anthurium`, `calathea`) | 23 árvores clonadas | **3 `THREE.InstancedMesh`** | **−87,0%** | 3 *draw calls* totais para toda a vegetação CC0 na floresta |

### 2.2. Medição Real no WebGL (`gl.info.render` / `gl.info.memory`)

Medições coletadas via `window.__terravoxV2.rendererInfo()` em `1280×720` rodando contra `node dist/server.cjs`:

| Cenário / Território | Perfil `Equilibrado` (PBR + Sombras Reais) | Perfil `Econômico` (PBR sem shadow pass) | Sombras `Equilibrado` |
|---|---:|---:|---|
| **Floresta do Brasil — V2 (`b642f36`)** | **1.216 draw calls** | ~608 draw calls | Sim (`PCFSoftShadowMap`) |
| **Floresta do Brasil — V3 (`OS-TVX-003`)** | **204 draw calls** (**−83,2%**) · 578.910 tris | **31–129 draw calls** · 186.888–404.345 tris | **Sim (`PCFSoftShadowMap`)** |
| **Vale do México (V3)** | **170 draw calls** · 69.938 tris | **94 draw calls** · 35.910 tris | **Sim** |
| **Areias do Egito (V3)** | **168 draw calls** · 72.234 tris | **93 draw calls** · 37.058 tris | **Sim** |
| **Ilhas do Japão (V3)** | **174 draw calls** · 78.362 tris | **96 draw calls** · 40.122 tris | **Sim** |
| **Recifes do Pacífico (V3)** | **172 draw calls** · 80.742 tris | **96 draw calls** · 41.356 tris | **Sim** |
| **Base Lunar (V3)** | **168 draw calls** · 73.400 tris | **94 draw calls** · 38.216 tris | **Sim** |
| **Templo Final do Saber (V3)** | **167 draw calls** · 73.250 tris | **93 draw calls** · 37.550 tris | **Sim** |
| **Média dos 40 Territórios (V3 `Econômico`)** | — | **106,7 draw calls** (mín `91` / máx `129`) · média **47.388 tris** | — |

---

## 3. Estabilidade de Memória WebGL em 40 Trocas Consecutivas

Durante o teste automatizado `all40`, o mesmo contexto Chromium carregou, renderizou, interagiu e desmontou sequencialmente **todos os 40 territórios (Níveis 1 a 10)**:

| Amostra | Território | `geometries` em GPU/WebGL | `textures` em GPU/WebGL |
|---|---|---:|---:|
| #01 | `brasil` | 87 | 59 |
| #02 | `mexico` | 68 | 46 |
| #03 | `egito` | 67 | 45 |
| #04 | `japao` | 66 | 47 |
| #05 | `andes` | 62 | 45 |
| #36 | `argentina` | 66 | 46 |
| #37 | `alasca` | 67 | 45 |
| #38 | `havai` | 67 | 46 |
| #39 | `estacaolunar` | 67 | 44 |
| #40 | `templodosaber` | **66** | **44** |

- **Conclusão de Memória:** As contagens de `geometries` (`62–87`) e `textures` (`44–59`) permanecem **totalmente estacionárias** do 1º ao 40º território graças ao descarte explícito (`geometry.dispose()` em `ParametricTerritoryTerrain`, reaproveitamento em cache do `useGLTF` e carregamento sob demanda apenas do arquétipo de Guardião e kit de bioma do território ativo). **Nenhum vazamento de memória WebGL foi observado.**

---

## 4. Perfis Gráficos e Orçamento de Carregamento

- **Troca em tempo real sem recarregamento:** Validada no navegador (`Equilibrado` → `Econômico` via menu `Esc`), desativando `gl.shadowMap.enabled` instantaneamente e mantendo 100% dos materiais `MeshStandardMaterial` (PBR).
- **Bundle JavaScript (Vite 6.4.6 + code splitting):**
  - `dist/assets/index-*.js`: `295,36 kB` (`87,22 kB` gzip)
  - `dist/assets/r3f-*.js`: `428,43 kB` (`133,25 kB` gzip)
  - `dist/assets/three-*.js`: `734,03 kB` (`190,00 kB` gzip)
  - `dist/assets/index-*.css`: `83,83 kB` (`11,27 kB` gzip)
- **Cache HTTP para assets 3D:** `server.ts` configura `Cache-Control: public, max-age=604800` para arquivos `.glb`, acelerando reentradas e revisitas de territórios.
- **Pendência para Hardware Físico (`BLK-002`):** Medir FPS real em desktop/notebook com GPU integrada e dedicada nos perfis `Econômico`, `Equilibrado` e `Cinematográfico` durante a homologação presencial do Product Owner.
