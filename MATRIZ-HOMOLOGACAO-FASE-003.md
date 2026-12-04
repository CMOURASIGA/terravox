# MATRIZ-HOMOLOGACAO-FASE-003 — Release Candidate RC1 · Reteste RT02 (TVX-FASE-003-RT02)

**Data:** 04/12/2026  
**Repositório:** `CMOURASIGA/terravox`  
**Branch:** `work/terravox-art-direction-reset`  
**Parecer técnico atual:** **NO-GO para produção** até conclusão da homologação externa pelo PO em Windows físico com GPU real (`BLK-002` / `HOM-12`) e aceite formal dos Gates 01–05. Nenhum caso `BLOQUEADO`, `PARCIAL` ou `NÃO EXECUTADO` é contabilizado como aprovado para produção.

---

## 1. Rastreabilidade Consolidada das 5 Não Conformidades (`NC-V3-001` a `NC-V3-005`) + `BLK-002`

| ID | Problema Original | Causa Raiz | Solução Implementada | Evidência Objetiva (Sem Injeção/Teleporte/Duplicação) | Situação Atual (RT02) |
|---|---|---|---|---|---|
| **NC-V3-001** | Gancho `?qa=1` / `window.__terravoxV2` acessível em produção | `Forest3D.tsx` aceitava `?qa=1` em prod | Restrito a `import.meta.env.DEV` com eliminação em tempo de build (`3722d76`) | `0` ocorrências em `dist/assets/*.js` + `qaHookAbsentInProd: true` (`docs/validation/fase-003/rt02/rt02-browser-report.json`) | **RESOLVIDA (RC1/RT02)** |
| **NC-V3-002** | Ausência de comprovação natural da campanha (RT02 apontou mutação direta de `learning`/`profile` e duplicação da regra de desbloqueio em `test-natural-campaign-40.mjs`) | Regras de progressão e interação estavam inline em `App.tsx`/`Forest3D.tsx` e duplicadas no teste | 1) Criado `src/game/progressionRules.ts` (`emptyProfile`, `normalizeProfile`, `applyTerritoryCompletion`, `unlockedLevelFor`) consumido diretamente por `App.tsx` e `test-natural-campaign-40.mjs`. 2) Criados `applyOfficialInteraction` e `applyOfficialShrineAnswer` em `src/game/learningSystem.ts` consumidos diretamente por `Forest3D.tsx` e `test-natural-campaign-40.mjs`. 3) Executado playthrough **real pelo navegador em produção (`dist/server.cjs`)** exclusivamente por controles oficiais (`art/phase2/verify_rt02_real_browser_level1.py`): ciclo completo da Floresta do Brasil gravado em vídeo H.264 MP4 (`11,9 MB`), conclusão dos 4 territórios do Nível 1 (`brasil`, `mexico`, `egito`, `japao`), desbloqueio efetivo de `Nv 2` pela UI, encerramento e reinicialização completa do navegador em processo OS separado comprovando persistência (`4/40`, `Nível 2/10`), entrada em `Cordilheira dos Andes` e resposta a Marco do Saber. | `docs/validation/fase-003/rt02/rt02-browser-report.json`, `01-brasil-ciclo-completo-navegador.mp4`, `02-nivel1-completo-nivel2-desbloqueado.jpg`, `03-pos-reinicio-persistencia-nivel2-andes.jpg`, `01b-santuario-marco-do-saber-modal.jpg`, `docs/validation/fase-003/campanha-natural-40/report-40-territorios.json` | **VALIDADA EM RT02 (NAVEGADOR NÍVEL 1 + DESBLOQUEIO NÍVEL 2 + PERSISTÊNCIA + 40/40 FUNÇÕES OFICIAIS COMPARTILHADAS · PLAYTHROUGH PRESENCIAL EM GPU FÍSICA PENDENTE PO)** |
| **NC-V3-003** | Distribuição offline definitiva (Web + Windows) | Faltava prova estrita offline e pacote sincronizado com SHA-256 | Comprovado `externalRequestsBlocked: []` (`0` chamadas externas) + pacote Windows autocontido RT02 com 75 GLBs e `SHA256SUMS.txt` | `docs/validation/fase-003/rt02/rt02-browser-report.json` + Actions Run RT02 (`windows-latest`) | **RESOLVIDA PARA RC1 (PUBLICAÇÃO AGUARDANDO GO DO PO)** |
| **NC-V3-004** | Corrida (`Shift` → `Run`) sequestrada pela esquiva | `Forest3D.tsx` disparava `dodge = true` no `shift` | `Shift + WASD` dedicado à corrida (`Run`); `C` / `Alt` / `K` / botão HUD para esquiva (`3722d76`), guia rápido corrigido em `Arena3DPreview.tsx` | Vídeo H.264 real RT02 + `sawRunState: true` nos 40 territórios (`report-40-territorios.json`) | **RESOLVIDA (RC1/RT02)** |
| **NC-V3-005** | Mensagens do Brasil hardcoded nos territórios 2–40 | Strings fixas em `Forest3D.tsx` e `GameHUD.tsx` | Copy centralizada em `territoryMessages.ts` + Diário dinâmico nos 40 territórios (`3722d76`) | `ncV3005Clean40: true` (`0` vazamentos nos 39 territórios não-Brasil) + navegador real RT02 (`Vale do México`, `Areias do Egito`, `Ilhas do Japão`, `Cordilheira dos Andes`) | **RESOLVIDA (RC1/RT02)** |
| **BLK-002** | Desempenho em GPU física Windows/Mac não mensurável na VM | VM Linux headless executa WebGL2 por software (SwiftShader) | Mantido aberto; roteiro objetivo de validação em Windows físico (Seção 4) | `e2e-report.json` (FPS SwiftShader não utilizado como critério de aprovação) | **ABERTO (HOMOLOGAÇÃO EXTERNA EM GPU FÍSICA)** |

---

## 2. Matriz de Homologação por Grupo (`HOM-01` a `HOM-18` — Revisada RT02)

> **Critério de rigor RT02:** distingue explicitamente **Teste Unitário (`test:core`)**, **Teste Funcional Sequencial 40/40 via Funções Oficiais Compartilhadas (`test-natural-campaign-40.mjs`)**, **Playthrough Real no Navegador em Produção (`verify_rt02_real_browser_level1.py`)** e **Homologação Externa em Windows/GPU Física**.

| ID | Grupo / Escopo | Tipo de Verificação Executada | Resultado Obtido | Evidência | Situação (RT02) |
|---|---|---|---|---|---|
| **HOM-01** | Inicialização | Navegador Real (`dist/server.cjs`) | Carregamento inicial `976,1 ms`, `0` console/page errors, `qaHookAbsentInProd: true` | `rt02-browser-report.json`, `e2e-report.json` | **APROVADO** |
| **HOM-02** | Interface e controles | Navegador Real + Unitário (`test:core`) | HUD minimalista, `Shift Correr · C/Alt Esquivar`, guia rápido sincronizado (`Arena3DPreview.tsx`), Pausa (`Esc`), Diário (`J`), sem Lab 3D público | `01-brasil-ciclo-completo-navegador.mp4`, `01a-brasil-restaurar-nascente.jpg` | **APROVADO** |
| **HOM-03** | Movimentação e câmera | Navegador Real (4 territórios) + Sequencial 40/40 + Unitário | Movimentação real por `WASD` + `Shift` no navegador (4 territórios L1 + Andes) + `3.902,8 m` sem teleporte nos 40 territórios | `01-brasil-ciclo-completo-navegador.mp4`, `report-40-territorios.json` | **APROVADO** |
| **HOM-04** | Personagens e animações | Validador GLB (`validate:assets`) + 40 capturas WebGL2 | Iara (14 clipes), Beija-luz (6), 16 Guardiões (14 clipes cada), `0` erros | `prancha-guardioes-40-territorios.jpg` | **APROVADO** |
| **HOM-05** | Interações | **Navegador Real** (`[E]` pistas, nascente/foco, santuário, portal) + **Sequencial 40/40 via `applyOfficialInteraction`/`applyOfficialShrineAnswer`** | Mesmas funções oficiais na aplicação e testes; pistas, foco, Marco do Saber (`shrineAnsweredInBrowser: true`), combate e portal validados no navegador real | `rt02-browser-report.json`, `01b-santuario-marco-do-saber-modal.jpg`, `01a-brasil-restaurar-nascente.jpg` | **APROVADO** |
| **HOM-06** | Missões e objetivos | **Navegador Real (Nível 1 completo 4/4)** + **Sequencial 40/40 via funções oficiais** | Ciclo completo de `Floresta do Brasil` (vídeo H.264), `Vale do México`, `Areias do Egito` e `Ilhas do Japão` concluídos no navegador por controles oficiais + 40/40 sequencial PASS | `01-brasil-ciclo-completo-navegador.mp4`, `01c-brasil-combate-guardiao.jpg`, `01d-brasil-portal-vitoria.jpg`, `rt02-browser-report.json`, `report-40-territorios.json` | **APROVADO (NAVEGADOR NÍVEL 1 + 40/40 FUNÇÕES OFICIAIS · PLAYTHROUGH PRESENCIAL PO PENDENTE)** |
| **HOM-07** | Conteúdo educacional | Auditoria automatizada + Navegador Real (Marco do Saber) + Sequencial 40/40 | 40 territórios · 120 pistas · 120 santuários com resposta válida e explicação · 200 relíquias | `01b-santuario-marco-do-saber-modal.jpg`, `report-40-territorios.json` | **APROVADO** |
| **HOM-08** | Progressão e desbloqueio | **Navegador Real (4/4 Nível 1 → desbloqueio `Nv 2` na UI)** + **Sequencial 40/40 via `progressionRules.ts`** | `level2UnlockedBeforeL1: false` → `level2UnlockedAfterL1: true` (`4/40 territórios`, `600 XP`, `170 moedas`, `Nv 2` habilitado) + Nível 1→10 com idempotência em `progressionRules.ts` | `02-nivel1-completo-nivel2-desbloqueado.jpg`, `rt02-browser-report.json`, `report-40-territorios.json` | **APROVADO (NAVEGADOR N1→N2 + 40/40 FUNÇÕES OFICIAIS)** |
| **HOM-09** | Transição entre territórios | Navegador Real (Brasil → México → Egito → Japão → Andes) + 40 capturas WebGL2 | 40/40 territórios renderizados com `0/0/0` erros; transição real Nível 1 → Nível 2 (`Cordilheira dos Andes`) comprovada | `03-pos-reinicio-persistencia-nivel2-andes.jpg`, `mosaico-40-territorios-completo.jpg` | **APROVADO** |
| **HOM-10** | Salvamento e recuperação | **Navegador Real com encerramento completo e reinicialização em processo OS separado** + Unitário | Após encerrar e relançar Chromium, `ExploradorRT02`, `4/40 territórios`, `Nível 2/10` e `Nv 2` desbloqueado persistiram integralmente (sem qualquer injeção) | `03-pos-reinicio-persistencia-nivel2-andes.jpg`, `rt02-browser-report.json` | **APROVADO (NAVEGADOR OFFLINE · WINDOWS FÍSICO PENDENTE PO)** |
| **HOM-11** | Qualidade artística | Inspeção visual real WebGL2 dos 40 territórios e 16 Guardiões | Mosaico 40/40 e prancha 16 Guardiões validados tecnicamente; homologação visual final do PO pendente | `mosaico-40-territorios-completo.jpg` | **PARCIAL (TÉCNICO OK · HOMOLOGAÇÃO PO PENDENTE)** |
| **HOM-12** | Desempenho (GPU física) | Telemetria de carga/RAM apenas (`976 ms` SPA, `1.901 ms` território, `129,2 MB` JS Heap); **FPS real não mensurável em SwiftShader** | **NÃO aprovado por SwiftShader** — bloqueado aguardando execução do roteiro (Seção 4) em Windows com GPU física | `e2e-report.json`, Seção 4 abaixo | **BLOQUEADO (`BLK-002`)** |
| **HOM-13** | Compatibilidade WebGL2 | Navegador Real Chrome WebGL2 | `0/0/0` erros em Chrome; Edge presencial pendente PO | `rt02-browser-report.json` | **PARCIAL (CHROME OK · EDGE EXTERNO PENDENTE)** |
| **HOM-14** | Execução Windows | CI `windows-latest` (`runtime/node.exe` embarcado + 75 GLBs) | Boot, SPA e 75 GLBs PASS em `windows-latest`; execução presencial no desktop do PO pendente | Actions Run RT02 | **PARCIAL (CI WINDOWS OK · DESKTOP PRESENCIAL PENDENTE)** |
| **HOM-15** | Execução offline | Navegador Real com rede externa 100% bloqueada | `externalRequestsBlocked: []` (`0` chamadas externas durante todo o Nível 1 + Nível 2) | `rt02-browser-report.json` | **APROVADO** |
| **HOM-16** | Conclusão da campanha | **Sequencial 40/40 via funções oficiais compartilhadas** (`progressionRules.ts` + `learningSystem.ts`) + **Navegador Real Nível 1→2** | 40/40 concluídos via funções oficiais da aplicação (`campaignConcluded: true`, `9.770 XP`, `2.575 moedas`, idempotência validada); conclusão presencial dos 40 territórios em GPU física pendente PO | `report-40-territorios.json`, `rt02-browser-report.json` | **PARCIAL (40/40 FUNÇÕES OFICIAIS + N1→N2 NAVEGADOR OK · PLAYTHROUGH COMPLETO PRESENCIAL PENDENTE PO)** |
| **HOM-17** | Regressão | `lint`, `test:core` (9/9), `build`, `test-natural-campaign-40`, `verify_rt02_real_browser_level1` | 100% PASS (`0` falhas, `0` erros console/página) | Logs RT02 | **APROVADO** |
| **HOM-18** | Integridade dos recursos e licenças | Auditoria de assets (Poly Haven CC0-1.0, MakeHuman MPFB2, autorais) | `0` ativos pagos ou proprietários | `INVENTARIO-ASSETS.md` | **APROVADO** |

---

## 3. Evidências RT02 (Navegador Real + Campanha Sequencial 40/40 Compartilhada)

- **Navegador real em produção (`dist/server.cjs`, controles oficiais):**
  - Vídeo H.264 MP4 do ciclo completo da Floresta do Brasil: [`docs/validation/fase-003/rt02/01-brasil-ciclo-completo-navegador.mp4`](./docs/validation/fase-003/rt02/01-brasil-ciclo-completo-navegador.mp4) (`11,9 MB`).
  - Capturas de marcos e persistência: `01a-brasil-restaurar-nascente.jpg`, `01b-santuario-marco-do-saber-modal.jpg`, `01c-brasil-combate-guardiao.jpg`, `01d-brasil-portal-vitoria.jpg`, `01e-mapa-pos-brasil-1de40.jpg`, `02-nivel1-completo-nivel2-desbloqueado.jpg` e `03-pos-reinicio-persistencia-nivel2-andes.jpg`.
  - Relatório JSON completo: [`docs/validation/fase-003/rt02/rt02-browser-report.json`](./docs/validation/fase-003/rt02/rt02-browser-report.json).
- **Campanha sequencial 40/40 via funções oficiais compartilhadas (`src/game/progressionRules.ts` + `src/game/learningSystem.ts`):**
  - [`docs/validation/fase-003/campanha-natural-40/report-40-territorios.json`](./docs/validation/fase-003/campanha-natural-40/report-40-territorios.json) (40 registros individuais de `#01 brasil` a `#40 templodosaber`, `3.902,8 m`, `12.249` ticks de combate, `9.770 XP`, `2.575 moedas`, nível `1 → 10`).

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
