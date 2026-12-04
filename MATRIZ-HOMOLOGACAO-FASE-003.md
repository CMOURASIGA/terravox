# MATRIZ-HOMOLOGACAO-FASE-003 — Release Candidate RC1 · Reteste RT01 (TVX-FASE-003-RT01)

**Data:** 04/12/2026  
**Repositório:** `CMOURASIGA/terravox`  
**Branch:** `work/terravox-art-direction-reset`  
**Parecer técnico atual:** **NO-GO para produção** até conclusão da homologação externa pelo PO em Windows físico com GPU real (`BLK-002`) e playthrough presencial (`NC-V3-002`). Nenhum caso `BLOQUEADO`, `PARCIAL` ou `NÃO EXECUTADO` é contabilizado como aprovado para produção.

---

## 1. Rastreabilidade Consolidada das 5 Não Conformidades (`NC-V3-001` a `NC-V3-005`) + `BLK-002`

| ID | Problema Original | Causa Raiz | Solução Implementada | Evidência Objetiva (Sem Injeção/Teleporte) | Situação Atual (RT01) |
|---|---|---|---|---|---|
| **NC-V3-001** | Gancho `?qa=1` / `window.__terravoxV2` acessível em produção | `Forest3D.tsx` aceitava `?qa=1` em prod | Restrito a `import.meta.env.DEV` com eliminação em tempo de build (`3722d76`) | `0` ocorrências em `dist/assets/*.js` + `ncV3001QaHookPresentInProd: false` (`docs/validation/fase-003/e2e-report.json`) | **RESOLVIDA (RC1)** |
| **NC-V3-002** | Ausência de comprovação natural da campanha dos 40 territórios (reteste RT01 apontou injeção `completedMissions = all40` no E2E anterior) | `verify_fase3_production_e2e.py` injetava `all40` no `localStorage` | 1) Removida integralmente qualquer injeção de `localStorage` de `verify_fase3_production_e2e.py` (`zeroLocalStorageInjection: true`). 2) Criado teste funcional sequencial real dos 40 territórios (`scripts/test-natural-campaign-40.mjs`): perfil novo, zero teleporte, zero injeção, `3.902,8 m` percorridos, `120` pistas, `40` focos, `120` santuários, `40` Guardiões purificados em `12.249` ticks de combate, `40` Portais e desbloqueio Nível 1 → 10 `#40`. 3) Corrigida prioridade do prompt de pista sobre a nascente não pronta (`src/game/learningSystem.ts`). | `docs/validation/fase-003/campanha-natural-40/report-40-territorios.json` (40 registros individuais) + `docs/validation/fase-003/e2e-report.json` (`zeroLocalStorageInjection: true`) | **PARCIAL (40/40 FUNCIONAL SEQUENCIAL + E2E NATURAL NO NAVEGADOR OK · PLAYTHROUGH MANUAL COMPLETO EM GPU FÍSICA PENDENTE PO)** |
| **NC-V3-003** | Distribuição offline definitiva (Web + Windows) | Faltava prova estrita offline e pacote RC1 sincronizado com SHA-256 | Comprovado `externalRequestsBlocked: []` (`0` chamadas externas) + pacote Windows autocontido RC1-RT01 com 75 GLBs e `SHA256SUMS.txt` | `docs/validation/fase-003/e2e-report.json` + Actions Run RC1-RT01 (`windows-latest`) | **RESOLVIDA PARA RC1 (PUBLICAÇÃO AGUARDANDO GO DO PO)** |
| **NC-V3-004** | Corrida (`Shift` → `Run`) sequestrada pela esquiva | `Forest3D.tsx` disparava `dodge = true` no `shift` | `Shift + WASD` dedicado à corrida (`Run`); `C` / `Alt` / `K` / botão HUD / Gamepad B para esquiva (`3722d76`) | `sawRunState: true` em todos os 40 territórios (`report-40-territorios.json`) + `01-fluxo-natural-brasil-diario.jpg` | **RESOLVIDA (RC1)** |
| **NC-V3-005** | Mensagens do Brasil hardcoded nos territórios 2–40 | Strings fixas em `Forest3D.tsx` e `GameHUD.tsx` | Copy centralizada em `territoryMessages.ts` + Diário dinâmico nos 40 territórios (`3722d76`) | `ncV3005Clean40: true` (`0` vazamentos nos 39 territórios não-Brasil) + `01-fluxo-natural-brasil-diario.jpg` | **RESOLVIDA (RC1)** |
| **BLK-002** | Desempenho em GPU física Windows/Mac não mensurável na VM | VM Linux headless executa WebGL2 por software (SwiftShader) | Mantido aberto; preparado roteiro objetivo de validação em Windows físico (Seção 4) | `e2e-report.json` (tempos de carga e RAM JS Heap apenas; FPS SwiftShader não usado como aprovação) | **ABERTO (HOMOLOGAÇÃO EXTERNA EM GPU FÍSICA)** |

---

## 2. Matriz de Homologação por Grupo (`HOM-01` a `HOM-18` — Revisada RT01)

> **Critério de rigor RT01:** distingue explicitamente **Teste Unitário (`test:core`)**, **Teste Funcional Sequencial 40/40 (`test-natural-campaign-40.mjs`)**, **Teste E2E Real no Navegador de Produção (`verify_fase3_production_e2e.py`)** e **Homologação Externa em Windows/GPU Física**.

| ID | Grupo / Escopo | Tipo de Verificação Executada | Resultado Obtido | Evidência | Situação (RT01) |
|---|---|---|---|---|---|
| **HOM-01** | Inicialização | E2E Real no Navegador (produção `dist/server.cjs`) | Carregamento inicial `976,1 ms`, `0/0/0` erros | `docs/validation/fase-003/e2e-report.json` | **APROVADO** |
| **HOM-02** | Interface e controles | E2E Real no Navegador + Unitário (`test:core`) | HUD minimalista, `Shift Correr · C/Alt Esquivar`, Diário (`J`), Pausa (`Esc`), sem Lab 3D público | `01-fluxo-natural-brasil-diario.jpg` | **APROVADO** |
| **HOM-03** | Movimentação e câmera | Funcional Sequencial 40/40 + E2E Real + Unitário | `3.902,8 m` percorridos sem teleporte, `Shift`→`Run` comprovado, anti-queda em `Forest3D.tsx` | `report-40-territorios.json`, `e2e-report.json` | **APROVADO** |
| **HOM-04** | Personagens e animações | Validador GLB (`validate:assets`) + 40 capturas WebGL2 | Iara (14 clipes), Beija-luz (6), 16 Guardiões (14 clipes cada), `0` erros | `prancha-guardioes-40-territorios.jpg` | **APROVADO** |
| **HOM-05** | Interações | **Funcional Sequencial 40/40** (120 pistas + 40 focos + 120 santuários + 40 portais via `findNearestInteractivePrompt`) + **E2E Real** (Diário contextualizado) + **Unitário** | Prompt prioritário corrigido (`learningSystem.ts`); 320 interações oficiais executadas em simulação + Diário real no navegador | `report-40-territorios.json`, `01-fluxo-natural-brasil-diario.jpg` | **APROVADO (FUNCIONAL 40/40 + E2E NAVEGADOR)** |
| **HOM-06** | Missões e objetivos | **Funcional Sequencial 40/40** (ciclo completo por território: 3 pistas → foco → 3 santuários → Guardião → Portal) + **Unitário** | 40/40 territórios concluídos sequencialmente em simulação funcional (`12.249` ticks de combate real); ciclo completo no navegador em GPU física pendente PO | `report-40-territorios.json` | **PARCIAL (FUNCIONAL 40/40 OK · CICLO COMPLETO NO NAVEGADOR PENDENTE PO)** |
| **HOM-07** | Conteúdo educacional | Auditoria automatizada do catálogo + Funcional 40/40 | 40 territórios · 120 pistas · 120 santuários com resposta válida e explicação · 200 relíquias | `report-40-territorios.json`, `test:core` | **APROVADO** |
| **HOM-08** | Progressão e desbloqueio | **Funcional Sequencial 40/40** (perfil novo Nível 1 → 10 sem injeção, travando acesso a nível superior antes de concluir 4 territórios) + **Unitário** | Desbloqueio progressivo real Nível 1→10 comprovado sem duplicidade (`9.770 XP`, `2.565 moedas`); validação interativa no navegador pendente PO | `report-40-territorios.json`, `test:core` | **PARCIAL (FUNCIONAL 40/40 + UNITÁRIO OK · VALIDAÇÃO MANUAL NO NAVEGADOR PENDENTE PO)** |
| **HOM-09** | Transição entre territórios | WebGL2 real nos 40 territórios (pranchas Níveis 1–10) | 40/40 territórios renderizados com `0/0/0` erros | `mosaico-40-territorios-completo.jpg` | **APROVADO** |
| **HOM-10** | Salvamento e recuperação | **E2E Real no Navegador** (sem injeção: login `Jogador_RC1` → Brasil → `page.reload()` → recuperação natural) + **Unitário** | `persistenceAfterReload: true`, `zeroLocalStorageInjection: true` | `02-persistencia-natural-pos-recarga.jpg`, `e2e-report.json` | **APROVADO (NAVEGADOR OFFLINE · WINDOWS FÍSICO PENDENTE PO)** |
| **HOM-11** | Qualidade artística | Inspeção visual real WebGL2 dos 40 territórios e 16 Guardiões | Mosaico 40/40 e prancha 16 Guardiões validados tecnicamente; homologação visual final do PO pendente | `mosaico-40-territorios-completo.jpg` | **PARCIAL (TÉCNICO OK · HOMOLOGAÇÃO PO PENDENTE)** |
| **HOM-12** | Desempenho (GPU física) | Telemetria de carga/RAM apenas (`976 ms` SPA, `1.901 ms` território, `129,2 MB` JS Heap); **FPS real não mensurável em SwiftShader** | **NÃO aprovado por SwiftShader** — bloqueado aguardando execução do roteiro (Seção 4) em Windows com GPU física | `e2e-report.json`, Seção 4 abaixo | **BLOQUEADO (`BLK-002`)** |
| **HOM-13** | Compatibilidade WebGL2 | E2E Real Chrome WebGL2 | `0/0/0` erros em Chrome; Edge presencial pendente PO | `e2e-report.json` | **PARCIAL (CHROME OK · EDGE EXTERNO PENDENTE)** |
| **HOM-14** | Execução Windows | CI `windows-latest` (`runtime/node.exe` embarcado + 75 GLBs) | Boot, SPA e 75 GLBs PASS em `windows-latest`; execução presencial no desktop do PO pendente | Actions Run RC1-RT01 | **PARCIAL (CI WINDOWS OK · DESKTOP PRESENCIAL PENDENTE)** |
| **HOM-15** | Execução offline | E2E Real com rede externa 100% bloqueada | `externalRequestsBlocked: []` (`0` chamadas externas) | `e2e-report.json` | **APROVADO** |
| **HOM-16** | Conclusão da campanha | **Funcional Sequencial 40/40** (perfil novo até `#40 Templo Final do Saber`, sem injeção) — injeção `all40` removida do E2E | 40/40 concluídos em simulação funcional (`campaignConcluded: true`); **reclassificado como PARCIAL** até comprovação manual presencial da conclusão no navegador/Windows | `report-40-territorios.json` | **PARCIAL (FUNCIONAL 40/40 OK · CONCLUSÃO PRESENCIAL NO NAVEGADOR PENDENTE PO)** |
| **HOM-17** | Regressão | `validate:assets`, `lint`, `test:core`, `build`, `smoke-local-build`, `test-natural-campaign-40`, `verify_fase3_production_e2e` | 100% PASS (`0` falhas) | Logs RC1-RT01 | **APROVADO** |
| **HOM-18** | Integridade dos recursos e licenças | Auditoria de assets (Poly Haven CC0-1.0, MakeHuman MPFB2, autorais) | `0` ativos pagos ou proprietários | `INVENTARIO-ASSETS.md` | **APROVADO** |

---

## 3. Evidência Individualizada dos 40 Territórios (Campanha Sequencial Natural)

A evidência individualizada completa (distância percorrida, pistas `3/3`, foco restaurado, santuários `3/3`, ticks de combate, golpes corpo-a-corpo/magia, Guardião purificado, Portal ativado e desbloqueio de nível) dos **40 territórios** está registrada em:
- [`docs/validation/fase-003/campanha-natural-40/report-40-territorios.json`](./docs/validation/fase-003/campanha-natural-40/report-40-territorios.json) (40 registros sequenciais de `#01 brasil` a `#40 templodosaber`, `3.902,8 m` percorridos, `12.249` ticks de combate, `9.770 XP`, `2.565 moedas`, nível `1 → 10`).
- Evidências visuais WebGL2 dos 40 territórios: [`mosaico-40-territorios-completo.jpg`](./docs/validation/os-tvx-004-phase2/mosaico-40-territorios-completo.jpg) e pranchas `nivel-02` a `nivel-10`.

---

## 4. Roteiro Objetivo de Homologação Externa pelo PO (Windows Físico + GPU Real — `BLK-002`)

**Pré-requisitos:** Computador Windows 10/11 com GPU dedicada ou integrada (registrar modelo de CPU, GPU, RAM e navegador utilizado — Chrome e/ou Edge).

1. **Integridade e Instalação Offline:**
   - Baixar o artefato `TerraVox-Windows-Autocontido` do workflow RC1-RT01 e conferir o hash no arquivo `SHA256SUMS.txt` (`certutil -hashfile TerraVox-Windows.zip SHA256`).
   - Extrair em uma pasta local (ex.: `C:\TerraVox-RC1`).
   - **Desconectar completamente a internet** (desligar Wi-Fi e desconectar cabo de rede).
   - Executar `INICIAR_TERRAVOX.cmd` com duplo clique (não requer Node.js instalado). Confirmar que o navegador abre automaticamente em `http://127.0.0.1:3000`.
2. **Validação de Controles, Jogabilidade e Perfis Gráficos (`HOM-02`, `HOM-03`, `HOM-12`):**
   - Criar um perfil novo e iniciar **Floresta do Brasil**.
   - Testar movimentação (`WASD`), corrida (`Shift + WASD`), esquiva (`C` ou `Alt`), salto (`Espaço`), câmera 360° (arrastar mouse), interação (`E`), Diário de Campo (`J`) e combate (`Clique Esq./F` + `Q/Clique Dir.`).
   - Pressionar `Esc` (Pausa), ativar **Métricas de Desempenho** e medir **FPS médio, mínimo e estabilidade** durante 2 minutos em cada perfil:
     - **Econômico** (meta: ≥ 60 FPS)
     - **Equilibrado** (meta: ≥ 30–60 FPS com PBR + sombras reais)
     - **Cinematográfico** (meta: ≥ 30–60 FPS com sombras máximas e vegetação completa)
   - Verificar ausência de travamentos, quedas de cena, objetos flutuantes ou erros no DevTools (`F12 → Console` e `Network` — confirmar `0` requisições externas).
3. **Validação de Conclusão, Desbloqueio e Persistência (`HOM-06`, `HOM-08`, `HOM-10`, `HOM-14`, `HOM-15`):**
   - Concluir a **Floresta do Brasil** (3 pistas → Nascente → Santuários → Guardião das Raízes → Portal das Águas → `"Concluir e Voltar ao Mapa"`).
   - Confirmar atualização para `1/40 territórios` no Mapa e registro no Passaporte.
   - Fechar completamente o navegador e o terminal do jogo, reabrir `INICIAR_TERRAVOX.cmd` (ainda offline) e confirmar recuperação integral do perfil e progresso.
   - Repetir teste rápido em **Microsoft Edge** para validar compatibilidade cruzada WebGL2.
4. **Registro do Parecer:** Preencher os valores reais de FPS e equipamento coletados para encerramento de `BLK-002` e emissão do parecer formal **GO / NO-GO** para a Fase 4.
