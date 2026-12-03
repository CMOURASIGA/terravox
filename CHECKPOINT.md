# CHECKPOINT — TerraVox V3 (OS-TVX-003 Release Candidate)

> Registro histórico da V3, preservado em [4c58da7](https://github.com/CMOURASIGA/terravox/blob/4c58da789046b58b112fd813b6cd98b13b257251/CHECKPOINT.md). Não constitui direção artística vigente. Em caso de conflito, siga exclusivamente [ART-BIBLE-TERRAVOX.md](./ART-BIBLE-TERRAVOX.md) e [AGENTS.md](./AGENTS.md).

**Novo checkpoint (03/12/2026 — branch `work/terravox-art-direction-reset`):**
- **PoC v1 da Iara (`e10cc4a`):** Metodologia esculpida CC0-1.0 validada pelo PO (superação da aparência blocada da V3), com solicitação de rodada única de refinamento artístico.
- **PoC v2 da Iara (refinamento único autorizado):** Concluída e integrada em `public/assets/forest-v2/explorer.glb` (`10,35 MB`, `93.142 tris`, `53 bones`, `14 mats`, `14 clipes` preservados), com refinamento facial/expressivo, olhos naturais, cabelo estilizado volumétrico sem abertura no topo e sem fitas soltas, vestuário sob medida (gola, alça contínua, cinto duplo + bolsa, tabardo frontal, bordado botânico dourado e botas detalhadas) e cajado orgânico vivo com cristal luminoso Água-da-Mata.
- **Evidências publicadas:** `docs/validation/poc-iara-v2/` (renders Cycles `01`–`04`, capturas reais in-game `05`–`06`, comparativo Ref 01 × PoC v1 × PoC v2 `07`, vídeo real H.264 MP4 + strip de animações `08` e `RELATORIO-REFINAMENTO-IARA.md`).
- **Escopo preservado:** Beija-luz, Guardiões, cenários, mecânicas e 100% da base funcional V3 permanecem inalterados (`validate:assets`, `lint`, `test:core`, `build` e `smoke-local-build` PASS, 0 erros).

- **Data / Ciclo:** Revisão de Direção Artística — Refinamento PoC v2 da Iara (sobre base V3.0 RC1 `4c58da7`)
- **Branch ativa:** `work/terravox-art-direction-reset`
- **Entregas anteriores preservadas:**
  - `main`: inalterada (`a87b0a2`)
  - `develop`: inalterada (`348568e`)
  - `work/antigravity-terravox-game`: preservada em `3abf58d`
  - `work/antigravity-terravox-art-gameplay-v2`: preservada em `b642f36`
  - `work/antigravity-terravox-production-v3`: preservada em `4c58da7`

## Marcos Concluídos nesta Sessão

1. **Fase 0 — Governança e Gap Artístico (`496f3b0`):** Análise das 10 imagens de referência anexadas e criação da fundação documental dos 40 territórios (`RELATORIO-GAP-ARTISTICO-V3.md`, `WORLD-BUILDING-TERRAVOX.md`, `TERRITORY-FRAMEWORK.md`, `TERRITORY-ART-MATRIX.md`, `MATRIZ-HOMOLOGACAO-40-TERRITORIOS.md`).
2. **Fase 1 — Pipeline Artístico Blender 4.0.2 PBR (`c8e6118`):** Refinamento iterativo de Iara V3, Beija-luz V3, Família de 6 Guardiões, Floresta do Brasil V3 (`380 → 14 prims`) e 7 kits arquitetônicos de bioma (`public/assets/v3/`), com fontes `.blend` em `art/v3/sources/` e 15 renders Cycles em `docs/validation/os-tvx-003/renders/`.
3. **Fase 2 — Motor Unificado dos 40 Territórios, Física Especial, Schema v4 e Remoção do Laboratório 3D (`1c0ae3f`):** Catálogo unificado (`src/game/territories/`), 4 modos físicos, `THREE.InstancedMesh` para flora CC0, remoção de `"Explorar laboratório 3D"` / `'ARENA_3D'`, Grand Finale com Créditos no `templodosaber` e servidor de produção limpo (`server.ts`).
4. **Fase 3 — Segurança, Hardening e Bateria Completa de QA Real (`17/17 checks PASS`):**
   - `npm audit fix` (0 vulnerabilidades críticas/altas), cabeçalhos HTTP de segurança em `server.ts`, polimento arenítico de México/Egito e cabeçalho de pausa dinâmico.
   - Execução real em navegador contra `node dist/server.cjs` (100% offline): vídeo MP4 (`6,42 MB`), Nível 1 → Nível 2 orgânico, 9 jornadas completas flagship, **40/40 territórios verificados** com memória WebGL plana (`geometries: 87→66`, `textures: 59→44`), mobile `390×844`, `noPublicDebugHookInProd: true` e **0 erros de console/página/HTTP**.
   - Painéis comparativos reais (`comparativo-v1-v2-v3.jpg`, `comparativo-referencias-v3.jpg`, `guardian_family_sheet.jpg`, `mosaico-40-territorios.jpg`).
5. **Fase 4 — Empacotamento Final (`SHA256SUMS.txt`) e 20 Documentos Sincronizados:** Pacotes `TerraVox-Offline.zip`, `TerraVox-Windows.zip`, `TerraVox-Source.zip` validados via `smoke-offline-package.mjs` e todos os 20 documentos obrigatórios sincronizados na branch V3.
6. **Reset Artístico — PoC v1 (`e10cc4a`) e Refinamento PoC v2 da Iara (`work/terravox-art-direction-reset`):** Transição validada para malha anatômica esculpida CC0-1.0 e conclusão do refinamento exclusivo da Iara, aguardando homologação do PO.

## Próximo passo vigente

**Aguardar avaliação e homologação explícita do Product Owner sobre a PoC v2 refinada da Iara (`docs/validation/poc-iara-v2/`).** Não iniciar novas iterações na Iara nem alterar Beija-luz, Guardiões ou cenários antes de nova autorização. Não promover para produção.
