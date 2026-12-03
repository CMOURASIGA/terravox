# BACKLOG — TerraVox (OS-TVX-004 — Fase 2 Lote 1 Concluído / Aguardando PO)

> Direção artística normativa vigente: [ART-BIBLE-TERRAVOX.md](./ART-BIBLE-TERRAVOX.md) + 10 referências originais do PO + [AGENTS.md](./AGENTS.md). Histórico V3 preservado em `4c58da7`.

## Épico 1 — Direção Artística Integral (OS-TVX-004 — GATE 01)

- [x] V3 publicada como referência histórica (`4c58da7`).
- [x] **Iara PoC v2 (`5f22557`):** Aprovada pelo PO como base artística (com ressalvas para polimento futuro; preservada integralmente).
- [x] **OS-TVX-004 Fase 0 (`71903d2` / Actions `#47108409327`):** Empacotamento Windows autocontido aprovado pelo PO.
- [x] **OS-TVX-004 Fase 1 (`52a9a87`):** **Beija-luz (`spirit.glb`)** aprovado pelo PO como base artística (preservado integralmente).
- [x] **OS-TVX-004 Fase 1B (`a8eda5a` / Actions `#47122205347`):** Reconstrução orgânica do **Guardião das Raízes v5** e reconstrução fotogramétrica da **Floresta do Brasil v5**.
- [x] **OS-TVX-004 Fase 2 — Lote 1 (ENTREGUE — Aguardando Homologação PO):**
  - [x] **Território 1 — México (`3a2c890`, Ref 06):** `mexico_terrain.glb`, `mexico_pyramid.glb` v5, `mexico_agave.glb`, `guardian-sunstone.glb` exclusivo, evidências + vídeo MP4 (`docs/validation/os-tvx-004-phase2/mexico/`).
  - [x] **Território 2 — Egito (`0ac3bf7`, Ref 07):** `egypt_terrain.glb`, `egypt_temple.glb` v5, `egypt_palm.glb`, `cc0_desert_rock.glb`, `guardian-sphinx.glb` exclusivo (zero recolor), evidências + vídeo MP4 (`docs/validation/os-tvx-004-phase2/egito/`).
  - [x] **Território 3 — Japão (`61dc701`, Ref 08):** `japan_terrain.glb`, `japan_pagoda.glb` v5, `japan_maple_crimson.glb`, `japan_maple_gold.glb`, `japan_cedar.glb`, `guardian-wind.glb` exclusivo, evidências + vídeo MP4 (`docs/validation/os-tvx-004-phase2/japao/`).
  - [x] **Entrega Consolidada Fase 2 — Lote 1:** Regressão completa (`validate:assets`, `lint`, `test:core` 9/9, `build`, `smoke-local-build`), documentação sincronizada, relatório consolidado (`RELATORIO-HOMOLOGACAO-FASE2.md`), push e novo pacote Windows autocontido (`windows-latest`, 42 GLBs).
- [ ] **Homologação PO da Fase 2 — Lote 1 (México, Egito e Japão):** Aguardando avaliação formal do Product Owner.
- [ ] **Demais 36 territórios (Lotes futuros da Fase 2):** Bloqueados — aguardam homologação formal do PO após o Lote 1.
- [ ] **Gate 01:** Homologação visual global pelo Product Owner.

## Épico 2 — Experiência Unificada e Nível 1 Completo (GATE 02)

- [x] Remoção definitiva do botão `"Explorar laboratório 3D"` e da rota `'ARENA_3D'` em `MapScreen.tsx` e `App.tsx`.
- [x] Tutorial rápido integrado e roteamento direto dos 40 territórios para a aventura 3D oficial (`BattleScreen.tsx` → `Arena3DPreview.tsx`).
- [x] Vídeos reais H.264 MP4 produzidos na Fase 1B (Brasil) e Fase 2 Lote 1 (México, Egito e Japão).
- [ ] **NC-V3-002 (ABERTA):** Validação da campanha completa sem teleporte ou injeção de estado (programada para Fase 3/4).
- [ ] **NC-V3-004 (ABERTA):** Correção/comprovação funcional da corrida (`Shift` → `Run`) em vídeo e telemetria (programada para Fase 3).
- [ ] **Aguardando PO:** Homologação funcional do GATE 02.

## Épico 3 — 10 Níveis e 40 Territórios (GATE 03)

- [x] Framework unificado `src/game/territories/` com 40 territórios canônicos, 120 pistas, 120 desafios offline, 200 relíquias, 4 modos físicos e persistência **Schema v4**.
- [x] Nível 1 completo evoluído artisticamente (Brasil na Fase 1B + México, Egito e Japão na Fase 2 — Lote 1).
- [ ] **Aguardando PO:** Expansão artística dos 36 territórios restantes (após homologação do Lote 1) e homologação final do GATE 03.

## Épico 4 — Performance, Qualidade e Segurança (GATE 04)

- [x] `THREE.InstancedMesh` para flora/rochas/árvores nos 4 territórios do Nível 1 (`159–238` draw calls em `Equilibrado`, PBR + sombras reais, `0/0/0` erros), cabeçalhos HTTP de segurança e `/favicon.ico` (`HTTP 200`).
- [ ] **NC-V3-001 (ABERTA):** Isolamento completo dos mecanismos internos de QA no build de produção, inclusive com parâmetros de URL (`?qa=1`) (programada para Fase 3).
- [ ] **BLK-002 (ABERTO):** Medição real de FPS em GPU física nos 3 perfis gráficos (`Econômico`, `Equilibrado`, `Cinematográfico`).

## Épico 5 — Empacotamento, Documentação e Distribuição (GATE 05)

- [x] Workflow Windows autocontido `.github/workflows/terravox-offline-preview.yml` (`windows-latest`, `runtime/node.exe`, `SHA256SUMS.txt`, 42 GLBs verificados).
- [ ] **NC-V3-003 (ABERTA):** Distribuição definitiva de produção do jogo (após homologação final).
- [ ] **BLK-002 (ABERTO):** Teste presencial em Windows 10/11 físico e autorização formal de publicação pelo PO.
