# CHECKPOINT — TerraVox (TVX-FASE-003-RT02 — Integração da Campanha Validada · Aguardando Homologação PO)

> **Precedência documental:** Em caso de conflito estético, prevalecem exclusivamente [ART-BIBLE-TERRAVOX.md](./ART-BIBLE-TERRAVOX.md), as 10 referências originais do PO e [AGENTS.md](./AGENTS.md). Registros históricos anteriores estão explicitamente marcados na seção `[HISTÓRICO]` abaixo e preservados na V3 em [4c58da7](https://github.com/CMOURASIGA/terravox/blob/4c58da789046b58b112fd813b6cd98b13b257251/CHECKPOINT.md).

## Estado Atual Consolidado (04/12/2026 — TVX-FASE-003-RT02)

- **Branch ativa:** `work/terravox-art-direction-reset`
- **Fase vigente:** **Fase 3 — Release Candidate RC1 (Reteste RT02 concluído)**. Fases 4–5 e publicação em produção **não autorizadas**.
- **Parecer atual de produção:** **NO-GO para produção** até homologação externa pelo PO em GPU física (`BLK-002` / `HOM-12`) e aprovação formal dos Gates 01–05.
- **Regras de negócio unificadas (RT02 Item 1):**
  - `src/game/progressionRules.ts` concentra `emptyProfile`, `normalizeProfile`, `applyTerritoryCompletion`, `unlockedLevelFor`, `unlockedTerritoriesFor`, `isLevelComplete` e `territoriesForLevel` — utilizado diretamente por `src/App.tsx` e `scripts/test-natural-campaign-40.mjs` (zero duplicação de regra de desbloqueio ou recompensa).
  - `src/game/learningSystem.ts` exporta `applyOfficialInteraction` e `applyOfficialShrineAnswer` — utilizado diretamente por `src/components/Forest3D.tsx` e `scripts/test-natural-campaign-40.mjs` (zero mutação direta de `learning`/`profile` nos testes).
  - `src/components/Arena3DPreview.tsx` atualizado para refletir `Shift` (correr) e `C/Alt` (esquivar) no guia rápido.
- **Homologação real pelo navegador em build de produção (`dist/server.cjs`, RT02 Itens 2–7):**
  - Script `art/phase2/verify_rt02_real_browser_level1.py` executado com **zero `?qa=1`**, **zero `window.__terravoxV2`** (`qaHookAbsentInProd: true`), **zero injeção em `localStorage`**, **zero teleporte** e **zero chamadas externas** (`externalRequestsBlocked: []`, `consoleErrors: []`, `pageErrors: []`).
  - **Ciclo completo da Floresta do Brasil** por controles oficiais (`WASD`, `Shift`, `Space`, `E`, `F`, `Q`, `C`) gravado em vídeo H.264 MP4 (`docs/validation/fase-003/rt02/01-brasil-ciclo-completo-navegador.mp4`, `11,9 MB`): 3 pistas → restauração da nascente → combate e purificação do Guardião das Raízes (incluindo quebra do `ESCUDO DE CORRUPÇÃO` com `Q`) → ativação do Portal das Águas → retorno ao mapa (`1/40 territórios`).
  - **Nível 1 completo no navegador (`4/4`):** `Floresta do Brasil` (`438,3s`), `Vale do México` (`223,8s`), `Areias do Egito` (`214,5s`) e `Ilhas do Japão` (`177,9s`) concluídos no mesmo perfil (`ExploradorRT02`, `600 XP`, `170 moedas`) → **`Nv 2` efetivamente desbloqueado pela interface** (`level2UnlockedBeforeL1: false` → `level2UnlockedAfterL1: true`, `02-nivel1-completo-nivel2-desbloqueado.jpg`).
  - **Persistência após encerramento completo e reinicialização do navegador (em processo OS separado):** `ExploradorRT02`, `4/40 territórios`, `Nível 2/10` e `Nv 2` habilitado persistidos automaticamente; entrada validada em **`Cordilheira dos Andes`** (`03-pos-reinicio-persistencia-nivel2-andes.jpg`) e resposta oficial a **Marco do Saber** (`01b-santuario-marco-do-saber-modal.jpg`, `shrineAnsweredInBrowser: true`).
  - **Continuidade sequencial 40/40 pelas funções oficiais compartilhadas:** `npx tsx scripts/test-natural-campaign-40.mjs` PASS (`40/40`, `finalLevel: 10`, `9.770 XP`, `2.575 moedas`, `3.902,8 m`, `12.249` ticks de combate, `campaignConcluded: true`, verificação de idempotência contra recompensa duplicada).
- **Situação consolidada das Não Conformidades e Bloqueios:**
  - `NC-V3-001` (isolamento QA em produção): **RESOLVIDA** (`0` ocorrências de `__terravoxV2` em `dist/assets/*.js`).
  - `NC-V3-002` (campanha natural sem injeção/teleporte): **VALIDADA EM RT02 (NAVEGADOR NÍVEL 1 + DESBLOQUEIO NÍVEL 2 + PERSISTÊNCIA + 40/40 FUNÇÕES OFICIAIS COMPARTILHADAS)** — playthrough manual presencial em GPU física pendente PO.
  - `NC-V3-003` (distribuição offline / RC1): **RESOLVIDA PARA RC1** (0 chamadas externas + pacote Windows autocontido com SHA-256); distribuição final de produção aguarda homologação PO.
  - `NC-V3-004` (corrida `Shift` → `Run`, esquiva `C/Alt/K`): **RESOLVIDA** (`3722d76` + comprovada em vídeo RT02).
  - `NC-V3-005` (contextualização centralizada por território): **RESOLVIDA** (`src/game/territories/territoryMessages.ts` + Diário dinâmico nos 40 territórios).
  - `BLK-002` (GPU física / Windows físico / FPS real): **ABERTO (HARDWARE FÍSICO — `HOM-12` BLOQUEADO)** até teste presencial do PO.

## [HISTÓRICO] Marcos Anteriores Preservados

- **[HISTÓRICO] Fase 3 — RT01 (`9229636`, 04/12/2026 — aprovação parcial pelo PO):** Teste sequencial 40/40 inicial + remoção da injeção em `verify_fase3_production_e2e.py`; auditado em `TVX-FASE-003-RT02` por duplicar regra de desbloqueio e manipular `learning`/`profile` diretamente (corrigido integralmente no RT02).
- **[HISTÓRICO] Fase 3 — RC1 (`73b07e7` / `3722d76`, 04/12/2026 — NO-GO RT01):** Resolução de `NC-V3-001`, `NC-V3-003` (RC1), `NC-V3-004`, `NC-V3-005`, recuperação anti-queda e painel de encerramento 40/40.
- **[HISTÓRICO] Fase 3 — Etapa 3.1 (`7c5f162`, 04/12/2026):** Auditoria da linha de base (`AUDITORIA-FASE-003.md`).
- **[HISTÓRICO] Fase 2 Completa (`5eda3b6`, 04/12/2026):** 40/40 territórios evoluídos (Níveis 1–10 + `#40 Templo Final do Saber`), 16 Guardiões PBR (14 clipes cada), 75 GLBs verificados, `mosaico-40-territorios-completo.jpg` e `prancha-guardioes-40-territorios.jpg`.
- **[HISTÓRICO] Fase 2 — Opção 2 / Níveis 2–5 (`364fe7f`, 04/12/2026):** Fundação Modular aprovada pelo PO + 16 territórios dos Níveis 2–5 (totalizando 20/40).
- **[HISTÓRICO] Fase 2 — Lote 1 (`dde8f67` / Actions `#47158904033`, 03/12/2026 — APROVADO COMO BASE PELO PO):** México (`3a2c890`), Egito (`0ac3bf7`) e Japão (`61dc701`) — preservados integralmente (não reconstruir).
- **[HISTÓRICO] Fase 1B (`a8eda5a` / Actions `#47122205347`, 03/12/2026):** Floresta do Brasil v5 e Guardião das Raízes v5 — preservados integralmente.
- **[HISTÓRICO] Fase 1 (`52a9a87`, 03/12/2026):** Beija-luz (`spirit.glb`) aprovado pelo PO como base artística.
- **[HISTÓRICO] Fase 0 (`71903d2` / Actions `#47108409327`, 03/12/2026):** Empacotamento Windows autocontido aprovado pelo PO.
- **[HISTÓRICO] Iara PoC v2 (`5f22557`, 03/12/2026):** Aprovada pelo PO como base artística.
- **[HISTÓRICO] V3 RC1 (`4c58da7`):** Motor unificado dos 40 territórios, 4 modos físicos, Schema v4 e operação 100% offline.

## Entregas Anteriores Protegidas (Intocadas)

- `main`: `a87b0a2`
- `develop`: `348568e`
- `work/antigravity-terravox-game`: `3abf58d`
- `work/antigravity-terravox-art-gameplay-v2`: `b642f36`
- `work/antigravity-terravox-production-v3`: `4c58da7`
