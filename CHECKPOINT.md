# CHECKPOINT — TerraVox (OS-TVX-004 — Fase 2 Lote 1 Concluído / Aguardando PO)

> Registro histórico da V3 preservado em [4c58da7](https://github.com/CMOURASIGA/terravox/blob/4c58da789046b58b112fd813b6cd98b13b257251/CHECKPOINT.md). Em caso de conflito estético, prevalecem exclusivamente [ART-BIBLE-TERRAVOX.md](./ART-BIBLE-TERRAVOX.md), as 10 referências originais do PO e [AGENTS.md](./AGENTS.md).

## Estado Atual Consolidado (03/12/2026)

- **Branch ativa:** `work/terravox-art-direction-reset`
- **Marcos concluídos da Fase 2 — Lote 1 (aguardando homologação formal do PO):**
  - Regularização documental prévia: `631ebf1`
  - **México (`mexico` — Ref 06):** `3a2c890` (`mexico_terrain.glb`, `mexico_pyramid.glb` v5, `mexico_agave.glb`, `guardian-sunstone.glb` exclusivo, `159–222` draw calls, `0/0/0` erros, vídeo MP4 + pranchas)
  - **Egito (`egito` — Ref 07):** `0ac3bf7` (`egypt_terrain.glb`, `egypt_temple.glb` v5, `egypt_palm.glb`, `cc0_desert_rock.glb`, `guardian-sphinx.glb` exclusivo sem recolor, `173–227` draw calls, `0/0/0` erros, vídeo MP4 + pranchas)
  - **Japão (`japao` — Ref 08):** `61dc701` (`japan_terrain.glb`, `japan_pagoda.glb` v5, `japan_maple_crimson.glb`, `japan_maple_gold.glb`, `japan_cedar.glb`, `guardian-wind.glb` exclusivo, `178–238` draw calls, `0/0/0` erros, vídeo MP4 + pranchas)
  - **Relatório Consolidado:** [docs/validation/os-tvx-004-phase2/RELATORIO-HOMOLOGACAO-FASE2.md](./docs/validation/os-tvx-004-phase2/RELATORIO-HOMOLOGACAO-FASE2.md)
- **Parada obrigatória ativa:** execução pausada após entrega consolidada do Lote 1 e novo pacote Windows autocontido (`windows-latest`, 42 GLBs verificados) — **demais 36 territórios e Fases 3–5 bloqueados até decisão explícita do PO**.
- **Status global de produção:** **NO-GO para produção** até homologação formal do PO nos Gates 01–05 e encerramento verificável das não conformidades técnicas (`NC-V3-001` a `NC-V3-004` e `BLK-002`).

## Marcos Concluídos e Preservados

1. **V3 RC1 (`4c58da7`):** Motor unificado dos 40 territórios (10 níveis), 4 modos físicos, Schema v4, remoção do Lab 3D e operação 100% offline.
2. **Iara PoC v2 (`5f22557`):** Aprovada pelo PO como base artística (com ressalvas de polimento futuro) — preservada integralmente.
3. **OS-TVX-004 Fase 0 (`71903d2` / Actions `#47108409327`):** Empacotamento Windows autocontido aprovado pelo PO.
4. **OS-TVX-004 Fase 1 (`52a9a87`):** Beija-luz (`spirit.glb`, `18.606 tris`, 6 clipes) aprovado pelo PO como base artística — preservado integralmente.
5. **OS-TVX-004 Fase 1B (`a8eda5a` / Actions `#47122205347`):** Guardião das Raízes v5 (`guardian.glb`) e Floresta do Brasil v5 (`environment.glb` + 8 modelos naturais CC0) — preservados integralmente.
6. **OS-TVX-004 Fase 2 — Lote 1 (`3a2c890`, `0ac3bf7`, `61dc701`):** México, Egito e Japão evoluídos sequencialmente com cenários, flora/arquitetura e Guardiões exclusivos (CC0-1.0 / autorais), vídeos H.264 MP4, pranchas comparativas e novo pacote Windows autocontido (`windows-latest`).

## Pendências Técnicas Mantidas Abertas (Não Encerradas na Fase 2)

- `NC-V3-001`: Isolamento completo dos ganchos internos de QA em produção (inclusive via query string).
- `NC-V3-002`: Validação integral da campanha sem injeção de estado ou teleporte.
- `NC-V3-003`: Definição/execução da distribuição definitiva de produção.
- `NC-V3-004`: Comprovação funcional da corrida (`Shift` → `Run`) em vídeo e telemetria.
- `BLK-002`: Validação de desempenho (FPS real) e teste presencial em GPU física / Windows real.

## Entregas Anteriores Protegidas (Intocadas)

- `main`: `a87b0a2`
- `develop`: `348568e`
- `work/antigravity-terravox-game`: `3abf58d`
- `work/antigravity-terravox-art-gameplay-v2`: `b642f36`
- `work/antigravity-terravox-production-v3`: `4c58da7`
