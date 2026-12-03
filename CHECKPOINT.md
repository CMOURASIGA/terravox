# CHECKPOINT — TerraVox (OS-TVX-004 — Fase 2 Autorizada)

> Registro histórico da V3 preservado em [4c58da7](https://github.com/CMOURASIGA/terravox/blob/4c58da789046b58b112fd813b6cd98b13b257251/CHECKPOINT.md). Em caso de conflito estético, prevalecem exclusivamente [ART-BIBLE-TERRAVOX.md](./ART-BIBLE-TERRAVOX.md), as 10 referências originais do PO e [AGENTS.md](./AGENTS.md).

## Estado Atual Consolidado (03/12/2026)

- **Branch ativa:** `work/terravox-art-direction-reset`
- **Commit de referência da Fase 1B concluída:** `a8eda5a`
- **Pacote Windows autocontido Fase 1B:** GitHub Actions Run `#47122205347` (`windows-latest`, `TerraVox-Windows-Autocontido` 176 MB + `TerraVox-Offline-e-Source` 394 MB, 32 GLBs validados com `runtime/node.exe` embarcado)
- **Ciclo vigente:** **Fase 2 — Lote 1 Autorizado pelo PO (México, Egito e Japão)**, com execução **estritamente sequencial** (México → Egito → Japão) e validação técnica/artística interna entre cada território.
- **Status global de produção:** **NO-GO para produção** até homologação formal do PO nos Gates 01–05 e encerramento verificável das não conformidades técnicas (`NC-V3-001` a `NC-V3-004` e `BLK-002`).

## Marcos Concluídos e Preservados

1. **V3 RC1 (`4c58da7`):** Motor unificado dos 40 territórios (10 níveis), 4 modos físicos, Schema v4, remoção do Lab 3D e operação 100% offline.
2. **Iara PoC v2 (`5f22557`):** Aprovada pelo PO como base artística (com ressalvas de polimento futuro) — preservada integralmente.
3. **OS-TVX-004 Fase 0 (`71903d2` / Actions `#47108409327`):** Empacotamento Windows autocontido aprovado pelo PO.
4. **OS-TVX-004 Fase 1 (`52a9a87`):** Beija-luz (`spirit.glb`, `18.606 tris`, 6 clipes) aprovado pelo PO como base artística — preservado integralmente.
5. **OS-TVX-004 Fase 1B (`a8eda5a` / Actions `#47122205347`):** Concluída com reconstrução orgânica do **Guardião das Raízes v5** (`guardian.glb`, `41.458 tris`, `53 ossos`, `14 clipes`) e reconstrução fotogramétrica da **Floresta do Brasil v5** (`environment.glb` + 8 modelos naturais Poly Haven CC0-1.0 `8,9 MB`, cordilheiras distantes, lagoa GLSL e 4 cachoeiras 3D curvas), validada com evidências em `docs/validation/os-tvx-004-phase1b/` e pacote Windows autocontido.

## Critérios de Aceite da Fase 2 — Lote 1 (México, Egito e Japão)

1. **Identidade cultural e visual única por território (proibida reutilização por mera troca de cor/textura):**
   - **México (`mexico` — Ref 06):** Vale mesoamericano ensolarado com pirâmide escalonada maia/asteca, templos de terracota/pedra/jade, calçadas cerimoniais, penhascos/vegetação tropical CC0, céu/montanhas distantes e **Guardião do Sol** (`guardian-sunstone.glb`) esculpido exclusivo (53 ossos, 14 clipes).
   - **Egito (`egito` — Ref 07):** Dunas douradas ao pôr-do-sol, colunata monumental de Karnak com relevos hieroglíficos, monumento colossal do Faraó/Esfinge, oásis do Nilo com água GLSL, palmeiras/rochas desérticas CC0 e **Esfinge Guardiã** (`guardian-sphinx.glb`) esculpida exclusiva (sem reaproveitar o modelo do México; 53 ossos, 14 clipes).
   - **Japão (`japao` — Ref 08):** Montanhas de Momiji envoltas em névoa com bosques de bordos outonais carmesim/âmbar, pagodes/templos tradicionais de telhados curvos, portais Torii, lanternas Tōrō, riacho/lago zen GLSL, pétalas/folhas ao vento e **Guardião dos Ventos** (`guardian-wind.glb`) esculpido exclusivo (53 ossos, 14 clipes).
2. **Coerência artística e integração real:** Compatibilidade visual com a Iara PoC v2, Beija-luz e padrão da Floresta do Brasil v5; integração integral com terreno (`sampleTerrainHeight`), colisões, pistas, 3 santuários offline, 5 relíquias, portal, foco e combate em tempo real.
3. **Qualidade técnica e desempenho local:** `validate:assets`, `lint`, `test:core` (9/9), `build`, `smoke-local-build` e captura WebGL2 (`Equilibrado`, PBR + sombras reais) com `0` erros de console, página ou HTTP; orçamento de triângulos e draw calls controlado para execução local.
4. **Licenciamento comercial gratuito:** 100% de recursos autorais originais e/ou CC0-1.0 gratuitos, documentados em inventário por território, sem serviços pagos.
5. **Evidências obrigatórias por território (`docs/validation/os-tvx-004-phase2/{mexico,egito,japao}/`):** Capturas reais do cenário, capturas do guardião/personagens, vídeo curto H.264 MP4 (exploração, movimentação e combate), comparativo V3 × Fase 2 (com referência original), inventário de assets/licenças, relatório técnico/funcional e registro de limitações.
6. **Entrega consolidada e parada obrigatória:** Testes de regressão, documentação sincronizada, push no GitHub, novo pacote Windows autocontido via GitHub Actions (`windows-latest`) informando o commit exato, relatório consolidado de homologação e parada formal aguardando decisão do PO.

## Pendências Técnicas Mantidas Abertas (Não Encerradas na Fase 2 salvo Bloqueio Direto)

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
