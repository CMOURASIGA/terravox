# Relatório Consolidado — OS-TVX-004 | Fase 2 — Opção 2 (Fundação Modular + Níveis 2 a 5)

**Data:** 04/12/2026  
**Branch:** `work/terravox-art-direction-reset`  
**Escopo autorizado (Opção 2):** Fundação Modular + Níveis 2, 3, 4 e 5 (16 novos territórios), totalizando **20/40 territórios evoluídos** (preservando integralmente Iara PoC v2, Beija-luz e o Nível 1 aprovado como base: Brasil, México, Egito e Japão).  
**Status global de produção:** **NO-GO para produção** (Gates 01–05 e `NC-V3-001` a `NC-V3-005` / `BLK-002` abertos; Níveis 6–10 e Fases 3–5 **não iniciados**, aguardando autorização explícita do PO).

---

## 1. Fundação Modular Entregue (Reaproveitamento Inteligente & Sob Demanda)

- **8 novos Guardiões PBR não obrigatoriamente humanoides (`public/assets/v3/guardians/`):**
  1. `guardian-frost.glb` — **Colosso Glacial** (anatomia quadrúpede/gorila de granito, neve e cristais glaciais) — Andes, Canadá, Rússia.
  2. `guardian-coral.glb` — **Titã dos Corais** (caranguejo-recife gigante com corais staghorn, anêmonas e núcleo náutilo) — Recifes do Pacífico.
  3. `guardian-astral.glb` — **Astrolábio Celeste** (construto levitante sem corpo humano, 3 anéis armilares dourados e asas prismáticas) — Estação Estelar.
  4. `guardian-lion.glb` — **Fera-Baobá Solar** (leão quadrúpede de casca de baobá com juba solar radiante) — Savanas da África, Quênia.
  5. `guardian-naga.glb` — **Naga de 3 Cabeças** (serpente dourada tricéfala com coroa escalonada) — Índia, Tailândia.
  6. `guardian-dragon.glb` — **Dragão Serpente** (dragão imperial de jade/escamas com chifres e juba flamejante) — China, Noruega.
  7. `guardian-citadel.glb` — **Autômato Clássico** (mármore estriado e bronze com asas, escudo e lança) — Grécia, Itália.
  8. `guardian-monolith.glb` — **Titã de Arenito** (colosso de arenito vermelho/ocre em lajes) — Austrália, Marrocos.
  - Todos exportam integralmente os **14 clipes oficiais de combate** (`Rest`, `Awaken`, `Alert`, `Move`, `Windup`, `AttackMelee`, `AttackMagic`, `AttackAoE`, `Defend`, `Hit`, `Recover`, `PhaseChange`, `Purify`, `Defeat`) e materiais emissivos `Heart`/`Mask`.
- **11 kits arquitetônicos culturais PBR CC0-1.0 + 9 props modulares (`public/assets/v3/biomes/`):** `ocean_ruins.glb`, `lunar_outpost.glb`, `alpine_peak.glb`, `classical_monument.glb`, `savanna_monolith.glb`, `india_lotus_temple.glb`, `china_great_wall.glb`, `morocco_kasbah.glb`, `peru_machu_terrace.glb`, `nordic_fjord_hall.glb`, `thailand_wat_temple.glb` + pinheiros alpinos/nevados, baobás, ciprestes mediterrâneos, corais, algas kelp, espiras de gelo, rochas lunares e blocos de arenito.
- **Renderizador modular unificado (`src/components/Phase2WorldEnvironment.tsx` + `src/game/territories/phase2Recipes.ts`):** carregamento sob demanda por território, terreno PBR 1:1 com `sampleTerritoryHeight` e micro-textura procedural (`albedo` + `bumpMap`), cúpulas atmosféricas + efeitos celestes dedicados (estrelas + planeta Terra em `espaco`, cortinas GLSL de Aurora Boreal em `canada`/`noruega`, feixes cáusticos subaquáticos em `oceano`), horizonte de montanhas em 2 camadas, água GLSL (`CrystalWaterPool`) e flora instanciada (`InstancedMultiMeshSpecies`).

---

## 2. Consolidação dos Testes & Evidências (Níveis 2 a 5)

| Lote / Nível | Territórios (4 por nível) | Erros WebGL2 (Console / Page / HTTP) | Prancha Consolidada |
|---|---|---|---|
| **Nível 2** | Cordilheira dos Andes · Recifes do Pacífico · Savanas da África · Estação Estelar | `0 / 0 / 0` (todos os 4) | [`nivel-02/prancha-nivel-02.jpg`](./nivel-02/prancha-nivel-02.jpg) |
| **Nível 3** | Templos da Índia · Muralhas da China · Ruínas da Grécia · Outback da Austrália | `0 / 0 / 0` (todos os 4) | [`nivel-03/prancha-nivel-03.jpg`](./nivel-03/prancha-nivel-03.jpg) |
| **Nível 4** | Florestas do Canadá · Estepes da Rússia · Ateliês da Itália · Desertos de Marrocos | `0 / 0 / 0` (todos os 4) | [`nivel-04/prancha-nivel-04.jpg`](./nivel-04/prancha-nivel-04.jpg) |
| **Nível 5** | Trilhas do Peru · Savana do Quênia · Fiordes da Noruega · Templos da Tailândia | `0 / 0 / 0` (todos os 4) | [`nivel-05/prancha-nivel-05.jpg`](./nivel-05/prancha-nivel-05.jpg) |

- **Mosaico consolidado dos 20 territórios (Níveis 1 a 5):** [`mosaico-20-territorios-niveis-1a5.jpg`](./mosaico-20-territorios-niveis-1a5.jpg)
- **Prancha representativa dos 8 novos Guardiões:** [`prancha-novos-guardioes-niveis-2a5.jpg`](./prancha-novos-guardioes-niveis-2a5.jpg)
- **Testes automatizados (regressão completa):**
  - `npm run validate:assets`: **PASS**
  - `npm run lint` (`tsc --noEmit`): **PASS**
  - `npm run test:core`: **9/9 PASS** (`physicsAndCollisions`, `characterController`, `camera360`, `realTimeCombatAndAI`, `companionAndLearning`, `graphicsProfiles`, `persistenceAndRewards`, `fortyTerritoriesCatalogAndPhysics`, `noPublic3DLabAndSchemaV4`)
  - `npm run build` + `node scripts/smoke-local-build.mjs`: **PASS**
  - `scripts/smoke-offline-package.mjs`: expandido para validar **63 ativos GLB** embarcados no pacote Windows autocontido (`windows-latest`).

---

## 3. Pendências & Não Conformidades Mantidas Abertas (Fase 3 / Homologação)

- **`NC-V3-001` (ABERTA — Fase 3):** Remoção de ganchos de QA em produção (`?qa=1`).
- **`NC-V3-002` (ABERTA — Fase 3/4):** Validação da campanha natural sem teleporte ou injeção de estado.
- **`NC-V3-003` (ABERTA — Fase 3):** Endurecimento de distribuição/empacotamento final de produção.
- **`NC-V3-004` (ABERTA — Fase 3):** Comprovação funcional da corrida (`Shift` → `Run`) em vídeo e telemetria.
- **`NC-V3-005` (ABERTA — Fase 3):** Contextualização centralizada das mensagens de gameplay em `Forest3D.tsx` e `GameHUD.tsx` (observado também nas capturas dos Níveis 2–5, onde o banner de despertar ainda exibe o texto legado do Guardião das Raízes — correção programada para a Fase 3).
- **`BLK-002` (ABERTO):** Medição de FPS em GPU física Windows/Mac (SwiftShader não representa FPS real de GPU).
- **Branches protegidas intactas:** `main`, `develop`, `work/antigravity-terravox-game`, `work/antigravity-terravox-art-gameplay-v2` e `work/antigravity-terravox-production-v3` **não foram alteradas**.

---

## 4. Estimativa Objetiva de Recursos para Concluir os Níveis 6 a 10 (20 Territórios Restantes)

Com base nas métricas reais medidas na execução dos Níveis 2 a 5 (onde a Fundação Modular já está 100% pronta e reaproveitável):

| Componente (Níveis 6 a 10 — 20 territórios) | Esforço Estimado | Observação Técnica |
|---|---|---|
| **3–4 novos Guardiões temáticos** (ex.: Titã Magmático/Obsidiana para vulcões `islandia`/`havai`, Fênix/Espírito Solar para `sahara`/`atacama`, Guardião Abissal/Cristalino para `patagonia`/`antartida`, Arconte Prismático para `templodosaber`) | ~15–20 min (~2–3 turnos) | Reutiliza 100% `creature_common.py` (32s de build em lote para 8 guardiões). |
| **6–8 kits arquitetônicos adicionais** (vulcão/caldeira, base lunar avançada, catedral/observatório, ruínas polinésias, fortaleza antártica, **Templo do Saber** final) + 4 props | ~20–25 min (~2–3 turnos) | Reutiliza `build_levels2to5_kits.py` + cache CC0 Poly Haven existente (custo financeiro: **R$ 0**). |
| **20 receitas em `phase2Recipes.ts`** (Níveis 6–10) + atribuição de Guardiões em `levels6to10.ts` | ~15 min (~1–2 turnos) | Zero alteração no motor de jogo (`Phase2WorldEnvironment.tsx` já suporta qualquer território em `PHASE2_RECIPES`). |
| **Captura real WebGL2 por nível (5 níveis × ~4 min)** + inspeção visual + commit/push incremental por nível | ~25 min (~6–8 turnos) | `capture_level_batch.py` já pronto (~4 min/nível para 4 territórios). |
| **Mosaico consolidado dos 40 territórios + pacote Windows final + documentação sincronizada** | ~15 min (~2–3 turnos) | 1 único build Windows no GitHub Actions ao concluir o Nível 10 (`templodosaber`). |
| **TOTAL ESTIMADO (Níveis 6 a 10 — 20 territórios)** | **~1h30 de execução · ~14–18 turnos de agente** | **Consumo ~35% menor que os Níveis 2–5** graças à Fundação Modular já concluída; **R$ 0 de custo externo**. |
