# AUDITORIA-FASE-003 — Diagnóstico de Linha de Base (TVX-FASE-003)

**Data:** 04/12/2026  
**Repositório:** `CMOURASIGA/terravox`  
**Branch de trabalho:** `work/terravox-art-direction-reset`  
**Commit de referência inicial:** `5eda3b6`  
**Situação:** Fase 3 autorizada para desenvolvimento e homologação · **Produção NÃO autorizada (NO-GO)**.

---

## 1. Linha de Base Verificada

- **Commit HEAD verificado:** `5eda3b6` (*Fase 2 completa — 40/40 territórios evoluídos, 16 Guardiões PBR, 75 GLBs embarcados*).
- **Branches protegidas intactas:** `main` (`a87b0a2`), `work/antigravity-terravox-game` (`3abf58d`), `work/antigravity-terravox-art-gameplay-v2` (`b642f36`), `work/antigravity-terravox-production-v3` (`4c58da7`).
- **Pacote Windows anterior validado (Workflow `#47385814099`):** concluído em `windows-latest` (`2m57s`), artefatos `TerraVox-Windows-Autocontido` (`199,8 MB`, `runtime/node.exe` embarcado, 75 GLBs verificados via `smoke-offline-package.mjs`) e `TerraVox-Offline-e-Source` (`524,5 MB`).
- **Auditoria de dependências externas offline:** `index.html`, `src/` e `server.ts` possuem **0 dependências de CDN, fontes externas ou APIs remotas** em runtime — 100% dos assets (JS, CSS, GLB, texturas e áudio procedural WebAudio) são servidos localmente.

---

## 2. Diagnóstico das 5 Não Conformidades (`NC-V3-001` a `NC-V3-005`) + `BLK-002`

| ID | Problema Identificado | Causa Raiz no Código (`5eda3b6`) | Arquivos Envolvidos | Plano de Correção (Etapa 3.2) |
|---|---|---|---|---|
| **NC-V3-001** | Exposição de ganchos de QA (`window.__terravoxV2`) em produção via `?qa=1` | `Forest3D.tsx:476` avalia `isDev \|\| window.location.search.includes('qa=1')`, mantendo a ponte de QA no bundle de produção | `src/components/Forest3D.tsx` | Restringir estritamente a `Boolean(import.meta.env.DEV)` para eliminação em tempo de build (`dead-code elimination`) no bundle de produção; comprovar 0 ocorrências em `dist/assets/*.js` e `undefined` em runtime com `?qa=1`. |
| **NC-V3-002** | Ausência de validação natural da campanha sem teleporte/injeção | Scripts anteriores da Fase 2 usavam `window.__terravoxV2.teleportPlayer` e seed em `localStorage` | `src/App.tsx`, `src/components/MapScreen.tsx`, `src/components/BattleScreen.tsx`, `src/components/Forest3D.tsx`, `src/components/PassportScreen.tsx` | Executar teste E2E real sem `?qa=1` e sem teleporte: tela inicial → login → mapa → entrada no Brasil → movimentação real (`WASD`/`Shift`/`Espaço`/`C`) → pausa/perfis → persistência após recarga + validação da trilha completa de desbloqueio até o `#40` Templo Final do Saber e encerramento narrativo/créditos. |
| **NC-V3-003** | Endurecimento da distribuição definitiva (Web + Windows offline) | Necessidade de comprovação objetiva de execução 100% offline com rede bloqueada e sincronismo de SHA-256 no mesmo commit da RC1 | `server.ts`, `scripts/build-offline-package.mjs`, `scripts/smoke-offline-package.mjs`, `.github/workflows/terravox-offline-preview.yml` | Comprovar `0` requisições externas bloqueadas em Playwright offline, validar inicialização/persistência/encerramento e emitir RC1 com SHA-256 do mesmo commit. |
| **NC-V3-004** | Corrida (`Shift` → `Run`) sequestrada pela esquiva | `Forest3D.tsx:400` dispara `pendingRef.current.dodge = true` no `keydown` de `shift`, impedindo o estado imediato `Run` ao segurar `Shift + WASD` | `src/components/Forest3D.tsx`, `src/game/characterController.ts`, `src/components/GameHUD.tsx` | Dedicar `Shift + WASD` exclusivamente à corrida (`Run`) e manter `C` / `Alt` / `K` / botão HUD / Gamepad B para esquiva (`Dodge`); validar `actionState === 'Run'` em `test-core-systems.mjs` e em execução real no navegador. |
| **NC-V3-005** | Mensagens de gameplay e Diário hardcoded para o Brasil nos territórios 2–40 | Strings fixas (`"Guardião das Raízes"`, `"Pulso das Águas"`, `"Portal das Águas"`, `"Floresta do Brasil"`) em `Forest3D.tsx` (L681–723) e `GameHUD.tsx` (L202, 270, 362, 368, 390, 407) | `src/components/Forest3D.tsx`, `src/components/GameHUD.tsx`, novo `src/game/territories/territoryMessages.ts` | Centralizar toda a copy de gameplay, combate, purificação, portal e Diário em `territoryMessages.ts` alimentado pelo `TerritoryManifest` ativo; comprovar textos contextualizados em territórios distintos (ex.: Japão, Índia, Estação Estelar, Templo Final do Saber). |
| **BLK-002** | Limitação de ambiente (SwiftShader vs GPU física) | VM Linux headless não possui GPU física Windows/Mac; FPS em SwiftShader não representa desempenho real | Ambiente de homologação externa | Registrar explicitamente esta limitação, coletar métricas objetivas de draw calls/triângulos/memória/tempo de carga e fornecer roteiro de validação externa em GPU física. |

---

## 3. Inventário dos 40 Territórios e Status Funcional (`5eda3b6`)

- **Catálogo unificado:** `src/game/territories/levels1to5.ts` (20 territórios, Níveis 1–5) + `src/game/territories/levels6to10.ts` (20 territórios, Níveis 6–10, culminando em `templodosaber` `#40`).
- **Conteúdo educacional offline:** 120 pistas ecológicas/culturais (3/território), 120 desafios de santuário com alternativas e explicação pedagógica (3/território), 200 relíquias (5/território), 40 habilidades elementais e 4 modos físicos (`standard`, `underwater`, `low_gravity`, `icy`).
- **Assets 3D integrados:** 16 esculturas de Guardiões PBR (14 clipes cada), 22 kits/biomas culturais PBR CC0, vegetação fotogramétrica CC0 instanciada (`InstancedMultiMeshSpecies`), Iara PoC v2 (`explorer.glb`, 14 clipes) e Beija-luz (`spirit.glb`, 6 clipes).
- **Gaps funcionais detectados na auditoria (a tratar nas Etapas 3.2–3.4):**
  1. `NC-V3-001` (gancho `?qa=1` ainda alcançável em build de produção).
  2. `NC-V3-004` (`Shift` acionando `Dodge` em vez de `Run`).
  3. `NC-V3-005` (mensagens do Brasil vazando em territórios 2–40).
  4. **Encerramento da campanha (`#40 Templo Final do Saber`):** o `MapScreen.tsx` já exibe o banner de conclusão dos 40 territórios, mas o `PassportScreen.tsx` / conclusão do `#40` deve exibir também um painel dedicado de **Encerramento Narrativo & Créditos Finais** ao concluir os 40 territórios (sem criar fluxo paralelo).
  5. **Segurança anti-queda (Etapa 3.4):** adicionar recuperação automática caso o jogador por qualquer motivo ultrapasse limites inválidos de altura (`y < -6`), reposicionando suavemente no solo válido mais próximo.

---

## 4. Plano de Execução Sequencial (Etapas 3.2 a 3.10)

1. **Etapa 3.2:** Corrigir `NC-V3-001`, `NC-V3-004` e `NC-V3-005` com commits rastreáveis + relatório de evidências antes/depois.
2. **Etapas 3.3 & 3.4:** Consolidar fluxo natural da campanha (incluindo encerramento narrativo e créditos ao concluir os 40 territórios no fluxo oficial), recuperação anti-queda, testes unitários ampliados e E2E real sem `?qa=1`.
3. **Etapas 3.5, 3.6, 3.7 & 3.8:** Auditoria educacional automatizada dos 40 territórios (120 pistas + 120 santuários + fontes), coleta de métricas reais de desempenho/memória/carga, validação estrita offline (`0` chamadas externas) e inventário de licenças.
4. **Etapas 3.9 & 3.10 (RC1):** Criar `MATRIZ-HOMOLOGACAO-FASE-003.md` (HOM-01 a HOM-18 + matriz individual dos 40 territórios), sincronizar governança, gerar pacote Windows RC1 em `windows-latest` com SHA-256 do mesmo commit e **parar aguardando homologação do PO**.
