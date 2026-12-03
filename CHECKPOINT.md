# CHECKPOINT — TerraVox V3 (OS-TVX-003 Release Candidate)

> Registro histórico da V3, preservado em [4c58da7](https://github.com/CMOURASIGA/terravox/blob/4c58da789046b58b112fd813b6cd98b13b257251/CHECKPOINT.md). Não constitui direção artística vigente. Em caso de conflito, siga exclusivamente [ART-BIBLE-TERRAVOX.md](./ART-BIBLE-TERRAVOX.md) e [AGENTS.md](./AGENTS.md).

**Novo checkpoint (03/12/2026 — OS-TVX-004 Fases 0 e 1 na branch `work/terravox-art-direction-reset`):**
- **Iara PoC v2 (`5f22557`):** **Aprovada pelo PO como base artística** (com ressalvas de polimento futuro), preservada integralmente sem reconstrução.
- **OS-TVX-004 Fase 0 (`71903d2` — Concluída):** Pacote Windows autocontido da Iara PoC v2 + 40 territórios compilado, testado em runner real `windows-latest` com o próprio `runtime/node.exe` embarcado e disponibilizado no GitHub Actions (`https://github.com/CMOURASIGA/terravox/actions/runs/47108409327`, artefatos `TerraVox-Windows-Autocontido` 183 MB e `TerraVox-Offline-e-Source` 360 MB).
- **OS-TVX-004 Fase 1 (Concluída — Ponto de Controle Artístico):** Reconstrução artística integrada do **Beija-luz** (`spirit.glb`, `18.606 tris`, 50 penas individuais curvas + 11 plumas caudais turquesa estreladas, 6 clipes), **Guardião das Raízes** (`guardian.glb` / `guardian-roots.glb`, `2,28 MB`, `27.280 tris`, rosto arbóreo esculpido, olhos âmbar, galhada monumental, coração esmeralda + gema âmbar, 14 clipes) e **Floresta do Brasil** (`environment.glb` `4,36 MB`, terreno orgânico 2K, falésias/ruínas/ponte ancestral, 4 cachoeiras animadas, lagoa turquesa, cúpula celeste ensolarada e 26 árvores + 14 palmeiras + 12 rochas + 30 plantas via `THREE.InstancedMesh`).
- **Evidências publicadas:** `docs/validation/os-tvx-004-phase1/` (4 vistas Cycles + in-game + comparativos para Beija-luz e Guardião; panorâmica, 3ª pessoa, cachoeiras/ponte, combate, comparativo Antes×Depois, vídeo H.264 MP4 `1,29 MB` e `RELATORIO-FASE1-CONJUNTO-ARTISTICO.md`).
- **Regressão zero:** `validate:assets`, `lint`, `test:core` (9/9), `build`, `smoke-local-build` e captura WebGL2 offline (`184–249` draw calls, `shadowsEnabled: true`, `0` erros console/página/HTTP) 100% PASS.

- **Data / Ciclo:** OS-TVX-004 — Fases 0 e 1 concluídas (sobre base V3.0 RC1 `4c58da7` e Iara PoC v2 `5f22557`)
- **Branch ativa:** `work/terravox-art-direction-reset`
- **Entregas anteriores preservadas:**
  - `main`: inalterada (`a87b0a2`)
  - `develop`: inalterada (`348568e`)
  - `work/antigravity-terravox-game`: preservada em `3abf58d`
  - `work/antigravity-terravox-art-gameplay-v2`: preservada em `b642f36`
  - `work/antigravity-terravox-production-v3`: preservada em `4c58da7`

## Marcos Concluídos nesta Sessão

1. **Fase 0 — Governança e Gap Artístico (`496f3b0`):** Análise das 10 imagens de referência anexadas e criação da fundação documental dos 40 territórios.
2. **Fase 1 V3 (`c8e6118`), Fase 2 V3 (`1c0ae3f`), Fase 3–4 V3 (`4c58da7`):** Motor unificado dos 40 territórios, 4 físicas, Schema v4, remoção do Lab 3D e 20 documentos sincronizados.
3. **Reset Artístico — Iara PoC v1 (`e10cc4a`) e PoC v2 (`5f22557`):** Nova metodologia esculpida CC0-1.0 aprovada pelo PO como base artística da Iara.
4. **OS-TVX-004 Fase 0 (`71903d2` / Actions `#47108409327`):** Workflow multiplataforma e artefatos Windows autocontidos verificados em `windows-latest` e disponíveis para download pelo PO.
5. **OS-TVX-004 Fase 1 (`work/terravox-art-direction-reset`):** Novo Beija-luz, novo Guardião das Raízes e nova Floresta do Brasil integrados à Iara PoC v2 com pacote completo de evidências reais e vídeo MP4.

## Próximo passo vigente

**PARADA OBRIGATÓRIA — Aguardar avaliação e aprovação expressa do Product Owner sobre o pacote da Fase 0 e o conjunto artístico integrado da Fase 1 (`docs/validation/os-tvx-004-phase1/`).** Não expandir para os demais Guardiões e os outros 39 territórios (Fase 2) nem iniciar a Fase 3 antes de nova autorização. Não promover para produção.
