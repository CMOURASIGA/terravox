# CHECKPOINT — TerraVox V3 (OS-TVX-003 Release Candidate)

> Registro histórico da V3, preservado em [4c58da7](https://github.com/CMOURASIGA/terravox/blob/4c58da789046b58b112fd813b6cd98b13b257251/CHECKPOINT.md). Não constitui direção artística vigente. Em caso de conflito, siga exclusivamente [ART-BIBLE-TERRAVOX.md](./ART-BIBLE-TERRAVOX.md) e [AGENTS.md](./AGENTS.md).

**Novo checkpoint:** revisão documental apenas. Iara e Beija-luz não atendem ao padrão visual; demais assets pendentes. A próxima intervenção autorizável é uma única prova de Iara conforme a Art Bible, sem alterar motor ou gerar lotes. Nenhum novo desenvolvimento foi iniciado.

- **Data / Ciclo:** OS-TVX-003 — Entrega Completa da Versão Candidata à Produção (V3.0 RC1)
- **Branch ativa:** `work/antigravity-terravox-production-v3` (derivada do commit `b642f36`)
- **Entregas anteriores preservadas:**
  - `main`: inalterada
  - `develop`: inalterada
  - `work/antigravity-terravox-game`: preservada em `3abf58d`
  - `work/antigravity-terravox-art-gameplay-v2`: preservada em `b642f36`

## Marcos Concluídos nesta Sessão

1. **Fase 0 — Governança e Gap Artístico (`496f3b0`):** Análise das 10 imagens de referência anexadas e criação da fundação documental dos 40 territórios (`RELATORIO-GAP-ARTISTICO-V3.md`, `WORLD-BUILDING-TERRAVOX.md`, `TERRITORY-FRAMEWORK.md`, `TERRITORY-ART-MATRIX.md`, `MATRIZ-HOMOLOGACAO-40-TERRITORIOS.md`).
2. **Fase 1 — Pipeline Artístico Blender 4.0.2 PBR (`c8e6118`):** Refinamento iterativo de Iara V3, Beija-luz V3, Família de 6 Guardiões, Floresta do Brasil V3 (`380 → 14 prims`) e 7 kits arquitetônicos de bioma (`public/assets/v3/`), com fontes `.blend` em `art/v3/sources/` e 15 renders Cycles em `docs/validation/os-tvx-003/renders/`.
3. **Fase 2 — Motor Unificado dos 40 Territórios, Física Especial, Schema v4 e Remoção do Laboratório 3D (`1c0ae3f`):** Catálogo unificado (`src/game/territories/`), 4 modos físicos, `THREE.InstancedMesh` para flora CC0, remoção de `"Explorar laboratório 3D"` / `'ARENA_3D'`, Grand Finale com Créditos no `templodosaber` e servidor de produção limpo (`server.ts`).
4. **Fase 3 — Segurança, Hardening e Bateria Completa de QA Real (`17/17 checks PASS`):**
   - `npm audit fix` (0 vulnerabilidades críticas/altas), cabeçalhos HTTP de segurança em `server.ts`, polimento arenítico de México/Egito e cabeçalho de pausa dinâmico.
   - Execução real em navegador contra `node dist/server.cjs` (100% offline): vídeo MP4 (`6,42 MB`), Nível 1 → Nível 2 orgânico, 9 jornadas completas flagship, **40/40 territórios verificados** com memória WebGL plana (`geometries: 87→66`, `textures: 59→44`), mobile `390×844`, `noPublicDebugHookInProd: true` e **0 erros de console/página/HTTP**.
   - Painéis comparativos reais (`comparativo-v1-v2-v3.jpg`, `comparativo-referencias-v3.jpg`, `guardian_family_sheet.jpg`, `mosaico-40-territorios.jpg`).
5. **Fase 4 — Empacotamento Final (`SHA256SUMS.txt`) e 20 Documentos Sincronizados:** Pacotes `TerraVox-Offline.zip`, `TerraVox-Windows.zip`, `TerraVox-Source.zip` validados via `smoke-offline-package.mjs` e todos os 20 documentos obrigatórios sincronizados na branch V3.

## Próximo passo vigente

Aguardar autorização do PO para a prova única de Iara. A homologação técnica, correções e distribuição permanecem separadas. Não promover para produção.
