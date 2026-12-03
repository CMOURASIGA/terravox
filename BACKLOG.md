# BACKLOG — TerraVox (OS-TVX-004 — Fase 2 em Execução Controlada)

> Direção artística normativa vigente: [ART-BIBLE-TERRAVOX.md](./ART-BIBLE-TERRAVOX.md) + 10 referências originais do PO + [AGENTS.md](./AGENTS.md). Histórico V3 preservado em `4c58da7`.

## Épico 1 — Direção Artística Integral (OS-TVX-004 — GATE 01)

- [x] V3 publicada como referência histórica (`4c58da7`).
- [x] **Iara PoC v2 (`5f22557`):** Aprovada pelo PO como base artística (com ressalvas para polimento futuro; preservada integralmente).
- [x] **OS-TVX-004 Fase 0 (`71903d2` / Actions `#47108409327`):** Empacotamento Windows autocontido aprovado pelo PO.
- [x] **OS-TVX-004 Fase 1 (`52a9a87`):** **Beija-luz (`spirit.glb`)** aprovado pelo PO como base artística (preservado integralmente).
- [x] **OS-TVX-004 Fase 1B (`a8eda5a` / Actions `#47122205347`):** Reconstrução orgânica do **Guardião das Raízes v5** e reconstrução fotogramétrica da **Floresta do Brasil v5**, com evidências em `docs/validation/os-tvx-004-phase1b/` e novo pacote Windows autocontido (`176 MB`).
- [ ] **OS-TVX-004 Fase 2 — Lote 1 (AUTORIZADO — Execução Sequencial):**
  - [ ] **Território 1 — México (`mexico` — Ref 06):** Cenário mesoamericano distinto (`mexico_pyramid.glb` v5 + terreno/natureza CC0 + atmosfera/montanhas/água GLSL), Guardião do Sol esculpido exclusivo (`guardian-sunstone.glb`), validação interna e evidências completas + vídeo MP4.
  - [ ] **Território 2 — Egito (`egito` — Ref 07):** Cenário do Vale do Nilo/deserto distinto (`egypt_temple.glb` v5 + dunas/colunatas/Esfinge monumental + oásis GLSL + natureza desértica CC0), **Esfinge Guardiã** esculpida exclusiva (`guardian-sphinx.glb`, sem recolor do México), validação interna e evidências completas + vídeo MP4.
  - [ ] **Território 3 — Japão (`japao` — Ref 08):** Cenário Montanhas de Momiji distinto (`japan_pagoda.glb` v5 + bosques de bordos outonais carmesim/âmbar + pagodes/Torii/lanternas + riacho zen GLSL + névoa/folhas), Guardião dos Ventos esculpido exclusivo (`guardian-wind.glb`), validação interna e evidências completas + vídeo MP4.
  - [ ] **Entrega Consolidada Fase 2 — Lote 1:** Regressão completa, documentação sincronizada, relatório consolidado de homologação, push no GitHub e novo pacote Windows autocontido (`windows-latest`) com commit exato.
- [ ] **Demais 36 territórios (Lotes futuros da Fase 2):** Bloqueados — aguardam homologação formal do PO após a entrega do Lote 1.
- [ ] **Gate 01:** Homologação visual global pelo Product Owner.

## Épico 2 — Experiência Unificada e Nível 1 Completo (GATE 02)

- [x] Remoção definitiva do botão `"Explorar laboratório 3D"` e da rota `'ARENA_3D'` em `MapScreen.tsx` e `App.tsx`.
- [x] Tutorial rápido integrado e roteamento direto dos 40 territórios para a aventura 3D oficial (`BattleScreen.tsx` → `Arena3DPreview.tsx`).
- [x] Vídeos reais H.264 MP4 produzidos na V3, Fase 1 e Fase 1B (`docs/validation/os-tvx-004-phase1b/07-video-exploracao-e-combate.mp4`).
- [ ] **NC-V3-002 (ABERTA):** Validação da campanha completa sem teleporte ou injeção de estado (programada para Fase 3/4).
- [ ] **NC-V3-004 (ABERTA):** Correção/comprovação funcional da corrida (`Shift` → `Run`) em vídeo e telemetria (programada para Fase 3).
- [ ] **Aguardando PO:** Homologação funcional do GATE 02.

## Épico 3 — 10 Níveis e 40 Territórios (GATE 03)

- [x] Framework unificado `src/game/territories/` com 40 territórios canônicos, 120 pistas, 120 desafios offline, 200 relíquias, 4 modos físicos e persistência **Schema v4**.
- [ ] **Aguardando PO:** Expansão artística dos 36 territórios restantes (após homologação do Lote 1 da Fase 2) e homologação final do GATE 03.

## Épico 4 — Performance, Qualidade e Segurança (GATE 04)

- [x] `THREE.InstancedMesh` para flora/arquitetura natural, cabeçalhos de segurança HTTP, `/favicon.ico` (`HTTP 200`), `npm audit` sem vulnerabilidades críticas/altas.
- [ ] **NC-V3-001 (ABERTA):** Isolamento completo dos mecanismos internos de QA no build de produção, inclusive com parâmetros de URL (`?qa=1`) (programada para Fase 3).
- [ ] **BLK-002 (ABERTO):** Medição real de FPS em GPU física nos 3 perfis gráficos (`Econômico`, `Equilibrado`, `Cinematográfico`).

## Épico 5 — Empacotamento, Documentação e Distribuição (GATE 05)

- [x] Workflow Windows autocontido `.github/workflows/terravox-offline-preview.yml` (`windows-latest`, `runtime/node.exe`, `SHA256SUMS.txt`), aprovado na Fase 0 (`#47108409327`) e revalidado na Fase 1B (`#47122205347`).
- [ ] **NC-V3-003 (ABERTA):** Distribuição definitiva de produção do jogo (após homologação final).
- [ ] **BLK-002 (ABERTO):** Teste presencial em Windows 10/11 físico e autorização formal de publicação pelo PO.
