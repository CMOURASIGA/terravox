# CHECKPOINT — TerraVox V3 (OS-TVX-003 Release Candidate)

> Registro histórico da V3, preservado em [4c58da7](https://github.com/CMOURASIGA/terravox/blob/4c58da789046b58b112fd813b6cd98b13b257251/CHECKPOINT.md). Não constitui direção artística vigente. Em caso de conflito, siga exclusivamente [ART-BIBLE-TERRAVOX.md](./ART-BIBLE-TERRAVOX.md) e [AGENTS.md](./AGENTS.md).

**Novo checkpoint (03/12/2026 — OS-TVX-004 Intervenção Fase 1B na branch `work/terravox-art-direction-reset`):**
- **Fase 0 (`71903d2` / Actions `#47108409327`):** **Aprovada pelo PO.**
- **Iara PoC v2 (`5f22557`) e Beija-luz (`52a9a87`):** **Preservados integralmente sem alterações** (ambos aprovados como base artística com ressalvas de polimento futuro).
- **OS-TVX-004 Intervenção Fase 1B (Concluída — Aguardando Avaliação PO):**
  - **Guardião das Raízes v5 (`public/assets/forest-v2/guardian.glb` + `public/assets/v3/guardians/guardian-roots.glb`, `2,73 MB`, `41.458 tris`, `53 ossos`, `14 clipes`):** Reconstrução anatômica orgânica contínua sobre base escultórica MPFB2 CC0-1.0 (eliminação total do aspecto de boneco articulado), rosto ancestral entalhado com olhos High-Poly CC0 âmbar sob pálpebras esculpidas, casca/musgo PBR alinhados às UVs, raízes vivas em spline Catmull-Rom envolvendo o Coração Esmeralda e a Gema Âmbar, musgo esmeralda aveludado nos ombros e galhada monumental de cervo-árvore.
  - **Floresta do Brasil v5 (`public/assets/forest-v2/environment.glb`, `2,35 MB` + 8 modelos naturais fotogramétricos Poly Haven CC0-1.0 otimizados `8,9 MB` em `public/assets/forest-v2/nature/cc0_*.glb`):** Eliminação total das falésias de tijolo, pedras ovais brancas e aspecto de arena fechada; terreno 100% fotogramétrico CC0 (`aerial_grass_rock` + `brown_mud_leaves_01` + `cliff_side` + `moss_01`), falésias rochosas naturais (`cc0_cliff_01/02`), árvores tropicais e jacarandás fotogramétricos (`cc0_island_tree`, `cc0_jacaranda_tree`, `cc0_pachira`), arbustos (`cc0_shrub`), tufos de grama (`cc0_grass_tuft`), blocos musgosos (`cc0_moss_rock`), cordilheiras distantes em camadas atmosféricas, lagoa/riacho com shader GLSL animado e 4 cachoeiras 3D curvas com neblina.
- **Evidências publicadas:** `docs/validation/os-tvx-004-phase1b/` (`01-comparativo-guardiao-ref02.jpg`, `02-comparativo-floresta-refs04-05.jpg`, capturas integradas `03..06b`, vídeo real H.264 MP4 `07-video-exploracao-e-combate.mp4` + `07-video-strip.jpg` + `phase1b-report.json`).
- **Regressão zero:** `validate:assets` PASS, `lint` PASS, `test:core` (9/9) PASS, `build` PASS, `smoke-local-build` PASS, WebGL2 offline (`182–241` draw calls, `shadowsEnabled: true`, `0` erros console/página/HTTP) e novo pacote Windows autocontido publicado no GitHub Actions (`windows-latest`).

- **Data / Ciclo:** OS-TVX-004 — Intervenção Fase 1B concluída (sobre V3.0 RC1 `4c58da7`, Iara PoC v2 `5f22557`, Fase 0 `71903d2` e Beija-luz `52a9a87`)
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
3. **Reset Artístico — Iara PoC v1 (`e10cc4a`) e PoC v2 (`5f22557`):** Base artística da Iara aprovada pelo PO.
4. **OS-TVX-004 Fase 0 (`71903d2` / Actions `#47108409327`):** Empacotamento Windows autocontido aprovado pelo PO.
5. **OS-TVX-004 Fase 1 (`52a9a87`):** Beija-luz aprovado pelo PO como base artística.
6. **OS-TVX-004 Fase 1B (`work/terravox-art-direction-reset`):** Reconstrução orgânica do Guardião das Raízes v5 e fotogramétrica da Floresta do Brasil v5 + evidências comparativas, vídeo H.264 MP4 e novo pacote Windows autocontido.

## Próximo passo vigente

**PARADA OBRIGATÓRIA — Aguardar avaliação e aprovação expressa do Product Owner sobre o Guardião das Raízes v5, a Floresta do Brasil v5 (`docs/validation/os-tvx-004-phase1b/`) e o novo pacote Windows autocontido.** Não expandir para os demais Guardiões e os outros 39 territórios (Fase 2) nem iniciar a Fase 3 antes de nova autorização. Não promover para produção.
