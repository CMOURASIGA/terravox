# BACKLOG — TerraVox (OS-TVX-004 — Fase 2 Lote 1 Concluído / Aguardando PO)

> Direção artística normativa vigente: [ART-BIBLE-TERRAVOX.md](./ART-BIBLE-TERRAVOX.md) + 10 referências originais do PO + [AGENTS.md](./AGENTS.md). Histórico V3 preservado em `4c58da7`.

## Épico 1 — Direção Artística Integral (OS-TVX-004 — GATE 01)

- [x] V3 publicada como referência histórica (`4c58da7`).
- [x] **Iara PoC v2 (`5f22557`):** Aprovada pelo PO como base artística (com ressalvas para polimento futuro; preservada integralmente).
- [x] **OS-TVX-004 Fase 0 (`71903d2` / Actions `#47108409327`):** Empacotamento Windows autocontido aprovado pelo PO.
- [x] **OS-TVX-004 Fase 1 (`52a9a87`):** **Beija-luz (`spirit.glb`)** aprovado pelo PO como base artística (preservado integralmente).
- [x] **OS-TVX-004 Fase 1B (`a8eda5a` / Actions `#47122205347`):** Reconstrução orgânica do **Guardião das Raízes v5** e reconstrução fotogramétrica da **Floresta do Brasil v5**.
- [x] **OS-TVX-004 Fase 2 — Lote 1 (`dde8f67` / Actions `#47158904033`) — APROVADO COMO BASE PELO PO (não reconstruir):**
  - [x] **Território 1 — México (`3a2c890`, Ref 06)**
  - [x] **Território 2 — Egito (`0ac3bf7`, Ref 07)**
  - [x] **Território 3 — Japão (`61dc701`, Ref 08)**
  - [x] **Pacote Windows Autocontido (`#47158904033`, `183,8 MB`, 42 GLBs verificados)**
- [x] Estimativa objetiva de recursos apresentada; **PO autorizou a opção 2** (Fundação Modular + Níveis 2 a 5).
- [ ] **OS-TVX-004 Fase 2 — Lote 2 (opção 2 — AUTORIZADO EM EXECUÇÃO CONTÍNUA):**
  - [x] Fundação Modular concluída: 8 Guardiões (6 anatomias não humanoides/temáticas, 14 clipes cada), 11 kits arquitetônicos PBR CC0 + 9 props botânicos/rochosos sob demanda, `Phase2WorldEnvironment.tsx` + `phase2Recipes.ts` (16 territórios).
  - [x] **Nível 2 concluído (0/0/0 erros WebGL2):** Cordilheira dos Andes, Recifes do Pacífico, Savanas da África e Estação Estelar (`docs/validation/os-tvx-004-phase2/nivel-02/prancha-nivel-02.jpg`).
  - [x] **Nível 3 concluído (0/0/0 erros WebGL2):** Templos da Índia, Muralhas da China, Ruínas da Grécia e Outback da Austrália (`docs/validation/os-tvx-004-phase2/nivel-03/prancha-nivel-03.jpg`).
  - [x] **Nível 4 concluído (0/0/0 erros WebGL2):** Florestas do Canadá, Estepes da Rússia, Ateliês da Itália e Desertos de Marrocos (`docs/validation/os-tvx-004-phase2/nivel-04/prancha-nivel-04.jpg`).
  - [x] **Nível 5 concluído (0/0/0 erros WebGL2):** Trilhas do Peru, Savana do Quênia, Fiordes da Noruega e Templos da Tailândia (`docs/validation/os-tvx-004-phase2/nivel-05/prancha-nivel-05.jpg`).
  - [x] **Entrega consolidada Níveis 2–5 concluída (PARADA AGUARDANDO PO):** mosaico 20 territórios (`mosaico-20-territorios-niveis-1a5.jpg`), prancha 8 novos Guardiões (`prancha-novos-guardioes-niveis-2a5.jpg`), relatório consolidado + estimativa Níveis 6–10 (`RELATORIO-NIVEIS-2A5.md`), smoke 63 GLBs, preview Vercel e pacote Windows autocontido.
- [x] **Níveis 6–10 (20 territórios) concluídos (`0/0/0` erros WebGL2) + refinamento artístico direcionado:** EUA, França, Nova Zelândia, Indonésia, Galápagos, Antártida, Islândia, Turquia, Coreia do Sul, Vietnã, Escócia, Chile, Suíça, Holanda, Portugal, Argentina, Alasca, Havaí, Base Lunar e **Templo Final do Saber (`#40`)**.
- [x] **Entrega Consolidada Fase 2 (40/40 territórios — PARADA AGUARDANDO PO):** `mosaico-40-territorios-completo.jpg`, `prancha-guardioes-40-territorios.jpg`, `RELATORIO-CONSOLIDADO-FASE2-40-TERRITORIOS.md`, smoke 75 GLBs, preview Vercel e pacote Windows autocontido.
- [ ] **Gate 01:** Homologação visual global pelo Product Owner.

## Épico 2 — Experiência Unificada e Nível 1 Completo (GATE 02)

- [x] Remoção definitiva do botão `"Explorar laboratório 3D"` e da rota `'ARENA_3D'` em `MapScreen.tsx` e `App.tsx`.
- [x] Tutorial rápido integrado e roteamento direto dos 40 territórios para a aventura 3D oficial (`BattleScreen.tsx` → `Arena3DPreview.tsx`).
- [x] Vídeos reais H.264 MP4 produzidos na Fase 1B (Brasil) e Fase 2 Lote 1 (México, Egito e Japão).
- [ ] **NC-V3-002 (PARCIAL — RT01):** Teste funcional sequencial dos 40 territórios sem teleporte/injeção PASS (`scripts/test-natural-campaign-40.mjs`, `report-40-territorios.json`) + E2E real no navegador sem injeção PASS (`zeroLocalStorageInjection: true`); playthrough manual completo pelo PO em GPU física pendente.
- [x] **NC-V3-004 (RESOLVIDA NA RC1 — `3722d76`):** `Shift + WASD` dedicado à corrida (`Run`), `C/Alt/K` para esquiva (`Dodge`), validado em `characterController` e E2E real.
- [x] **NC-V3-005 (RESOLVIDA NA RC1 — `3722d76`):** `territoryMessages.ts` + Diário dinâmico (`getActiveEcologyClues`/`getActiveWorldRelics`), `0` vazamentos nos 40 territórios.
- [ ] **Aguardando PO:** Homologação funcional do GATE 02.

## Épico 3 — 10 Níveis e 40 Territórios (GATE 03)

- [x] Framework unificado `src/game/territories/` com 40 territórios canônicos, 120 pistas, 120 desafios offline, 200 relíquias, 4 modos físicos e persistência **Schema v4**.
- [x] Nível 1 (4/40: Brasil, México, Egito e Japão) aprovado como base artística pelo PO.
- [x] **Níveis 2–5 (16 territórios — opção 2) concluídos e entregues para avaliação do PO** (20/40 territórios evoluídos); Níveis 6–10 (20 territórios) concluídos — **40/40 territórios evoluídos (Fase 2 completa, aguardando avaliação do PO)**.

## Épico 4 — Performance, Qualidade e Segurança (GATE 04)

- [x] `THREE.InstancedMesh` para flora/rochas/árvores nos 4 territórios do Nível 1 (`159–238` draw calls em `Equilibrado`, PBR + sombras reais, `0/0/0` erros), cabeçalhos HTTP de segurança e `/favicon.ico` (`HTTP 200`).
- [ ] **NC-V3-001 (ABERTA):** Isolamento completo dos mecanismos internos de QA no build de produção, inclusive com parâmetros de URL (`?qa=1`) (Fase 3).
- [ ] **BLK-002 (ABERTO):** Medição real de FPS em GPU física nos 3 perfis gráficos (`Econômico`, `Equilibrado`, `Cinematográfico`).

## Épico 5 — Empacotamento, Documentação e Distribuição (GATE 05)

- [x] Workflow Windows autocontido `.github/workflows/terravox-offline-preview.yml` (`windows-latest`, `runtime/node.exe`, `SHA256SUMS.txt`, 42 GLBs verificados no Run `#47158904033`).
- [ ] **NC-V3-003 (ABERTA):** Distribuição definitiva de produção do jogo (após homologação final).
- [ ] **BLK-002 (ABERTO):** Teste presencial em Windows 10/11 físico e autorização formal de publicação pelo PO.
