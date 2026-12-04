# STATUS DE DESENVOLVIMENTO — TerraVox (TVX-FASE-003-RT02 — 04/12/2026)

> Direção artística normativa vigente: [ART-BIBLE-TERRAVOX.md](./ART-BIBLE-TERRAVOX.md) + 10 referências originais do PO + [AGENTS.md](./AGENTS.md). Registro histórico V3 preservado em [4c58da7](https://github.com/CMOURASIGA/terravox/blob/4c58da789046b58b112fd813b6cd98b13b257251/STATUS-DESENVOLVIMENTO.md).

## Estado Atual Consolidado (04/12/2026 — TVX-FASE-003-RT02)

- **Branch ativa:** `work/terravox-art-direction-reset`
- **Fase atual:** **Fase 3 — Release Candidate RC1 (Reteste RT02 concluído)**. Fases 4–5, merge em `develop`/`main` e publicação em produção **não autorizados**.
- **Parecer atual:** **NO-GO para produção** até homologação externa pelo PO em GPU física (`BLK-002` / `HOM-12`) e aceite formal dos Gates 01–05.

| Disciplina | Estado Atual Consolidado (RT02) | Verificação Automatizada & Navegador Real | Situação de Homologação |
|---|---|---|---|
| **Direção Artística & Pipeline 3D PBR** | **40/40 territórios evoluídos** (Nível 1 aprovado base + Níveis 2–10 + `#40 Templo Final do Saber`), 16 Guardiões PBR (14 clipes cada), 75 GLBs verificados | `lint`, `test:core` (9/9), `build`, WebGL2 `0/0/0` erros | **AGUARDANDO HOMOLOGAÇÃO GLOBAL PO (GATE 01)** |
| **Regras de Negócio & Campanha Natural (`NC-V3-002`)** | Regras de progressão (`progressionRules.ts`) e interação/santuário (`learningSystem.ts`) **100% compartilhadas** entre aplicação e testes; `0` mutação direta ou duplicação | Navegador real (`dist/server.cjs`, controles oficiais): **4/4 Nível 1 concluídos**, vídeo H.264 Brasil (`11,9 MB`), **`Nv 2` desbloqueado pela UI**, persistência pós-reinício em processo separado, entrada em `Cordilheira dos Andes` e Marco do Saber respondido + sequencial 40/40 PASS (`report-40-territorios.json`) | **VALIDADA EM RT02 · PLAYTHROUGH PRESENCIAL PO PENDENTE (GATE 02/03)** |
| **Controles & Contextualização (`NC-V3-004` / `NC-V3-005`)** | `Shift + WASD` → `Run`, `C/Alt/K` → `Dodge`, guia rápido sincronizado em `Arena3DPreview.tsx`; `territoryMessages.ts` + Diário dinâmico nos 40 territórios | `test:core` (9/9) + navegador real RT02 + vídeo H.264 PASS | **RESOLVIDAS (AGUARDANDO ACEITE PO)** |
| **Segurança, Offline & Performance (`NC-V3-001` / `BLK-002`)** | `window.__terravoxV2` eliminado do bundle de produção (`0` ocorrências em `dist/assets/*.js`); `externalRequestsBlocked: []`; 3 perfis gráficos PBR preservados | `qaHookAbsentInProd: true`, `externalRequestsBlocked: []`, `0` console/page errors | **`NC-V3-001` RESOLVIDA · `BLK-002` (`HOM-12` GPU FÍSICA) ABERTO** |
| **Empacotamento & Distribuição (`NC-V3-003`)** | Pacote Windows autocontido (`runtime/node.exe`, 75 GLBs, `SHA256SUMS.txt`) via GitHub Actions `windows-latest` + preview Vercel vinculado ao commit final RT02 | GitHub Actions `terravox-offline-preview.yml` + SHA-256 confirmados | **RESOLVIDA PARA RC1 · PRODUÇÃO AGUARDA PO (GATE 05)** |

## [HISTÓRICO] Evolução por Marcos

- **V3 RC1 (`4c58da7`):** Motor unificado dos 40 territórios, 4 modos físicos e Schema v4.
- **OS-TVX-004 Fase 0–1B (`71903d2`, `52a9a87`, `a8eda5a`):** Pacote Windows aprovado, Iara PoC v2 (`5f22557`), Beija-luz e Floresta do Brasil v5 aprovados como base.
- **OS-TVX-004 Fase 2 (`dde8f67` Lote 1 → `364fe7f` Níveis 2–5 → `5eda3b6` 40/40 territórios):** Expansão artística completa dos 40 territórios e 16 Guardiões PBR.
- **TVX-FASE-003 RC1 (`3722d76`, `73b07e7`) & RT01 (`9229636`):** Resolução das NCs `001`/`003`/`004`/`005` e primeiro teste sequencial 40/40 (aprovado parcialmente em `TVX-FASE-003-RT02`, culminando na unificação de regras e validação integral no navegador em RT02).
