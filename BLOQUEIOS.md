# BLOQUEIOS — TerraVox (TVX-FASE-003-RT02 — Estado Atual Consolidado)

> **Estado consolidado RT02 (04/12/2026 — TVX-FASE-003-RT02):** `NC-V3-001`, `NC-V3-003` (RC1), `NC-V3-004` e `NC-V3-005` **RESOLVIDAS**; `NC-V3-002` **VALIDADA EM RT02** (ciclo completo da Floresta do Brasil em vídeo H.264 + 4/4 territórios do Nível 1 no navegador + desbloqueio efetivo do Nível 2 pela UI + persistência após encerramento e reinicialização do navegador + 40/40 sequencial pelas funções oficiais compartilhadas da aplicação; playthrough manual em GPU física pendente PO); `BLK-002` **ABERTO** (`HOM-12 BLOQUEADO` — GPU física / Windows físico). **Parecer atual: NO-GO para produção.**

Registro transparente dos bloqueios reais, não conformidades técnicas e mitigações gratuitas aplicadas.

## Bloqueios Ativos e Mitigados

| ID | Severidade | Descrição | Causa Raiz | Impacto | Mitigação Aplicada / Plano | Estado |
|---|---|---|---|---|---|---|
| **BLK-002** | Média | Ausência de GPU física dedicada e Windows físico na VM remota | VM Linux Ubuntu 24.04 headless (WebGL via Vulkan SwiftShader em CPU) | 1) FPS medido em SwiftShader **não comprova** FPS real em GPU física; 2) Teste presencial em Windows 10/11 depende de máquina física do PO | 1) Orçamento controlado (`THREE.InstancedMesh`, 3 perfis gráficos PBR preservados); 2) Workflow `windows-latest` valida 75 GLBs com `runtime/node.exe` embarcado e publica pacote baixável + SHA-256 para teste presencial do PO (roteiro em `MATRIZ-HOMOLOGACAO-FASE-003.md`). | **ABERTO (HARDWARE FÍSICO — `HOM-12` BLOQUEADO)** |
| **BLK-004** | Baixa | Homologação formal do Product Owner nos Gates 01–05 | Governança obrigatória | Nenhum merge em `develop`/`main` ou publicação em produção pode ocorrer sem aceite expresso | Parada formal após entrega RT02 com evidências em navegador, preview Vercel e pacote Windows SHA-256. | **ABERTO (GOVERNANÇA)** |
| **BLK-005** | Baixa | Upload direto de binários `>100 MB` via API `uploads.github.com` a partir da VM | Proxy OAuth desta VM retorna `401` em `uploads.github.com` | Impede anexo direto de ZIPs `>100 MB` em GitHub Releases a partir da VM | Mitigado 100% gratuitamente via GitHub Actions `.github/workflows/terravox-offline-preview.yml` (`windows-latest`), gerando artifacts e `SHA256SUMS.txt`. | **MITIGADO (VIA GITHUB ACTIONS)** |

## Situação Atual das Não Conformidades Técnicas (RT02 — 04/12/2026)

| NC | Descrição | Situação Atual | Evidência Verificável |
|---|---|---|---|
| **NC-V3-001** | Isolamento completo dos mecanismos internos de QA em produção (inclusive `?qa=1`) | **RESOLVIDA** | `Forest3D.tsx` restrito a `import.meta.env.DEV`; `0` ocorrências de `__terravoxV2` em `dist/assets/*.js`; `qaHookAbsentInProd: true` em `rt02-browser-report.json`. |
| **NC-V3-002** | Validação integral da campanha sem teleporte, injeção de estado ou duplicação de regras | **VALIDADA EM RT02 (PLAYTHROUGH PRESENCIAL EM GPU FÍSICA PENDENTE PO)** | Regras unificadas em `src/game/progressionRules.ts` e `src/game/learningSystem.ts`; navegador real em `dist/server.cjs` concluiu 4/4 do Nível 1 + desbloqueio `Nv 2` + persistência pós-reinício (`rt02-browser-report.json`, `01-brasil-ciclo-completo-navegador.mp4`); sequencial 40/40 via funções oficiais PASS (`report-40-territorios.json`). |
| **NC-V3-003** | Distribuição definitiva do jogo e operação 100% offline | **RESOLVIDA PARA RC1 (PRODUÇÃO AGUARDA PO)** | `externalRequestsBlocked: []` em navegador real + pacote Windows autocontido com 75 GLBs e SHA-256 via `terravox-offline-preview.yml`. |
| **NC-V3-004** | Comprovação funcional da corrida (`Shift` → `Run`) e esquiva (`C/Alt/K`) | **RESOLVIDA** | `Shift + WASD` → `Run`, `C/Alt/K` → `Dodge` (`3722d76`), guia rápido corrigido em `Arena3DPreview.tsx` e comprovado no vídeo real RT02. |
| **NC-V3-005** | Contextualização centralizada das mensagens de gameplay por território ativo | **RESOLVIDA** | `src/game/territories/territoryMessages.ts` + Diário dinâmico em `GameHUD.tsx`; `0` vazamentos do Brasil nos territórios 2–40. |

## [HISTÓRICO] Bloqueios Encerrados por Precedência / Evolução

| ID | Descrição | Encerramento Histórico |
|---|---|---|
| **BLK-001** | `TerraVox-Antigravity-Kit.zip` ausente na entrega V1 | **ENCERRADO POR PRECEDÊNCIA** pelas OS-TVX-002, 003 e 004 (`ART-BIBLE-TERRAVOX.md` + `AGENTS.md`). |
| **BLK-003** | Evolução artística dos 36 territórios restantes (Fase 2) | **ENCERRADO NA FASE 2 (`5eda3b6`)** — 40/40 territórios evoluídos (Níveis 1–10 + Templo Final `#40`), 16 Guardiões PBR, 75 GLBs verificados; homologação visual final consolidada no Gate 01 (`BLK-004`). |
