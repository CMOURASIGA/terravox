# MATRIZ-HOMOLOGACAO-FASE-003 — Release Candidate RC1 (TVX-FASE-003)

**Data:** 04/12/2026  
**Repositório:** `CMOURASIGA/terravox`  
**Branch:** `work/terravox-art-direction-reset`  
**Commit de referência técnica:** `3722d76` (RC1)  
**Parecer técnico atual:** **NO-GO para produção** até validação presencial externa em GPU física Windows/Mac (`BLK-002`) e homologação formal do Product Owner (nenhum caso `BLOQUEADO` ou `NÃO EXECUTADO` foi contabilizado como aprovado).

---

## 1. Rastreabilidade das 5 Não Conformidades (`NC-V3-001` a `NC-V3-005`)

| ID | Problema Original | Causa Raiz | Arquivos Alterados | Solução Implementada | Commit | Evidência Antes → Depois | Status |
|---|---|---|---|---|---|---|---|
| **NC-V3-001** | Gancho `?qa=1` / `window.__terravoxV2` acessível em produção | `Forest3D.tsx:476` aceitava `window.location.search.includes('qa=1')` em prod | `src/components/Forest3D.tsx` | Restrito a `import.meta.env.DEV` com eliminação em tempo de build (`dead-code elimination`) | `3722d76` | Antes: `__terravoxV2` ativo em prod com `?qa=1` → Depois: `0` ocorrências em `dist/assets/*.js` e `ncV3001QaHookPresentInProd: false` (`docs/validation/fase-003/e2e-report.json`) | **RESOLVIDA (RC1)** |
| **NC-V3-002** | Campanha natural sem teleporte/injeção não validada | Scripts anteriores usavam `teleportPlayer` | `src/App.tsx`, `src/components/MapScreen.tsx`, `art/phase2/verify_fase3_production_e2e.py` | Validado fluxo natural (Login → Mapa → Brasil → WASD/Shift/Espaço/C/J/Esc → Recarga/Persistência) + encerramento 40/40; jogatina manual completa dos 40 territórios depende de homologação externa | `3722d76` | `docs/validation/fase-003/01-fluxo-natural-brasil-diario.jpg`, `02-encerramento-40-territorios-creditos.jpg`, `e2e-report.json` | **PARCIAL (FLUXO AUTOMATIZADO OK · CAMPANHA MANUAL COMPLETA PENDENTE PO)** |
| **NC-V3-003** | Distribuição offline definitiva (Web + Windows) | Faltava prova de `0` chamadas externas em runtime e RC1 sincronizada | `scripts/smoke-offline-package.mjs`, `art/phase2/verify_fase3_production_e2e.py`, `.github/workflows/terravox-offline-preview.yml` | Comprovado `externalRequestsBlocked: []` (`0` chamadas externas) + pacote Windows autocontido RC1 com 75 GLBs e SHA-256 no mesmo commit | `3722d76` + RC1 | `docs/validation/fase-003/e2e-report.json` + Actions Run RC1 (`windows-latest`) | **RESOLVIDA (RC1 · PUBLICAÇÃO AGUARDANDO PO)** |
| **NC-V3-004** | Corrida (`Shift` → `Run`) sequestrada pela esquiva | `Forest3D.tsx:400` disparava `dodge = true` ao pressionar `shift` | `src/components/Forest3D.tsx`, `src/components/GameHUD.tsx` | `Shift + WASD` dedicado à corrida (`Run`); `C` / `Alt` / `K` / botão HUD / Gamepad B para esquiva (`Dodge`) | `3722d76` | Antes: `Shift` entrava em `Dodge` → Depois: `ncV3004Run: true` em `characterController` + HUD `Shift Correr · C/Alt Esquivar` (`01-fluxo-natural-brasil-diario.jpg`) | **RESOLVIDA (RC1)** |
| **NC-V3-005** | Mensagens do Brasil hardcoded nos territórios 2–40 | Strings fixas em `Forest3D.tsx` e `GameHUD.tsx` + Diário estático | `src/game/territories/territoryMessages.ts`, `src/components/Forest3D.tsx`, `src/components/GameHUD.tsx` | Copy centralizada em `getTerritoryGameplayCopy(manifest)` + `getActiveEcologyClues()`/`getActiveWorldRelics()` no Diário | `3722d76` | Antes: banner `"Guardião das Raízes"` vazava nos Níveis 2–10 → Depois: `ncV3005Clean40: true` (`0` vazamentos nos 39 territórios não-Brasil) + `01-fluxo-natural-brasil-diario.jpg` | **RESOLVIDA (RC1)** |

---

## 2. Matriz de Homologação por Grupo (`HOM-01` a `HOM-18`)

| ID | Grupo / Escopo | Pré-condição | Procedimento | Resultado Esperado | Resultado Obtido | Evidência | Commit | Situação |
|---|---|---|---|---|---|---|---|---|
| **HOM-01** | Inicialização | Servidor `dist/server.cjs` ativo | Abrir `/` no navegador | Tela inicial carrega sem erros | Carregou em `2.887,9 ms`, `0/0/0` erros | `docs/validation/fase-003/e2e-report.json` | `3722d76` | **APROVADO** |
| **HOM-02** | Interface e controles | Jogador no território | Abrir guia rápido, HUD, Diário (`J`), Pausa (`Esc`) | Controles claros, sem Lab 3D público | HUD minimalista, `Shift Correr · C/Alt Esquivar`, Diário e Pausa OK | `01-fluxo-natural-brasil-diario.jpg`, `test:core` 9/9 | `3722d76` | **APROVADO** |
| **HOM-03** | Movimentação e câmera | Jogador no Brasil | `WASD`, `Shift+W`, `Espaço`, `C`, rotação 360°, anti-queda | Resposta estável, colisão e recuperação anti-queda | `ncV3004Run: true`, anti-queda em `Forest3D.tsx`, `physicsAndCollisions`/`camera360` PASS | `test:core`, `e2e-report.json` | `3722d76` | **APROVADO** |
| **HOM-04** | Personagens e animações | Core GLBs + 16 Guardiões | Validar rigs/clipes (`validate:assets`) + 40 capturas | Iara (14 clipes), Beija-luz (6), 16 Guardiões (14 clipes cada) | `FOREST_V2_ASSETS_PASS` + 16 Guardiões renderizados em WebGL2 | `prancha-guardioes-40-territorios.jpg` | `5eda3b6` | **APROVADO** |
| **HOM-05** | Interações | Jogador próximo a pistas/santuários | Testar prompts `[E]`, combate melee/magia e Diário | Interação contextual sem textos hardcoded | `companionAndLearning` PASS + `journalHasContext: true` + `ncV3005Clean40: true` | `e2e-report.json`, `test:core` | `3722d76` | **APROVADO** |
| **HOM-06** | Missões e objetivos | 40 territórios carregados | Validar pistas, foco, santuários, guardião e portal | Ciclo completo funcional por território | `fortyTerritoriesCatalogAndPhysics` PASS (40/40) | `test:core` | `3722d76` | **APROVADO** |
| **HOM-07** | Conteúdo educacional | Catálogo offline completo | Auditar 120 pistas, 120 santuários e 200 relíquias | Todas as questões com resposta válida e explicação | `territories: 40, clues: 120, shrines: 120, relics: 200` (`ok: true`) | Log de auditoria Etapa 3.6 | `3722d76` | **APROVADO** |
| **HOM-08** | Progressão e desbloqueio | Perfil Schema v4 | Validar desbloqueio de níveis 1..10 e sem duplicidade | Nível N+1 libera ao concluir 4 territórios do Nível N | `persistenceAndRewards` PASS | `test:core` | `3722d76` | **APROVADO** |
| **HOM-09** | Transição entre territórios | Mapa de capítulos 1..10 | Alternar territórios nos Níveis 1..10 | Carregamento sob demanda sem erros | 40/40 territórios carregados com `0/0/0` erros | `nivel-02`..`nivel-10/report.json` | `5eda3b6` | **APROVADO** |
| **HOM-10** | Salvamento e recuperação | Sessão ativa no navegador | Recarregar página (`page.reload`) | Perfil `Jogador_RC1` e progresso recuperados | `persistenceAfterReload: true` | `e2e-report.json` | `3722d76` | **APROVADO** |
| **HOM-11** | Qualidade artística | 40 territórios evoluídos | Inspeção visual das 10 pranchas e mosaico 40 territórios | Identidade própria, PBR, coníferas CC0, 16 Guardiões | Mosaico 40/40 e prancha 16 Guardiões validados; aguardando homologação visual do PO | `mosaico-40-territorios-completo.jpg` | `5eda3b6` | **APROVADO (TÉCNICO · AGUARDANDO PO)** |
| **HOM-12** | Desempenho (GPU física) | Equipamento Windows/Mac com GPU | Medir FPS médio, mínimo e 1% low em GPU física | Meta 60 FPS / mínimo 30 FPS em GPU real | Ambiente VM usa SwiftShader (software): carga inicial `2,89s`, território `2,02s`, JS Heap `129,8 MB`; **FPS real em GPU física não mensurável nesta VM (`BLK-002`)** | `e2e-report.json`, roteiro abaixo | `3722d76` | **BLOQUEADO (`BLK-002` — GPU FÍSICA EXTERNA)** |
| **HOM-13** | Compatibilidade WebGL2 | Chrome/Edge WebGL2 | Executar build de produção em Chrome headless WebGL2 | `0` erros WebGL/console/HTTP | `0/0/0` erros em Chrome WebGL2 (Edge presencial pendente homologação externa) | `e2e-report.json` | `3722d76` | **APROVADO (CHROME · EDGE EXTERNO PENDENTE)** |
| **HOM-14** | Execução Windows | Pacote `TerraVox-Windows.zip` | Extrair e executar `runtime/node.exe` em `windows-latest` | Boot local, SPA e 75 GLBs servidos com HTTP 200 | CI `windows-latest` PASS (`smoke-offline-package.mjs` 75 GLBs); teste desktop presencial com usuário pendente | Actions Run RC1 | RC1 | **APROVADO (CI WINDOWS · DESKTOP EXTERNO PENDENTE)** |
| **HOM-15** | Execução offline | Rede externa 100% bloqueada | Executar fluxo completo abortando qualquer URL externa | `0` chamadas externas bloqueadas | `externalRequestsBlocked: []` (`0` chamadas externas) | `e2e-report.json` | `3722d76` | **APROVADO** |
| **HOM-16** | Conclusão da campanha | 40/40 missões concluídas | Abrir Mapa após `#40 Templo Final do Saber` | Exibir banner 40/40, encerramento narrativo e créditos finais | `endingCreditsVisible: true` (`Encerramento da Campanha e Créditos Finais`) | `02-encerramento-40-territorios-creditos.jpg` | `3722d76` | **APROVADO** |
| **HOM-17** | Regressão | Suite completa | `validate:assets`, `lint`, `test:core`, `build`, `smoke-local-build` | 100% PASS sem regressões | Todos os 5 comandos PASS (`9/9` testes core) | Logs CI/local | `3722d76` | **APROVADO** |
| **HOM-18** | Integridade dos recursos e licenças | Inventário de assets | Auditar licenças de todos os modelos e texturas | 100% gratuitos (CC0-1.0 Poly Haven, MakeHuman MPFB2, autorais) | `0` assets pagos ou proprietários | `INVENTARIO-ASSETS.md` | `3722d76` | **APROVADO** |

---

## 3. Matriz Individual dos 40 Territórios (Status Técnico RC1)

Todos os **40 territórios** foram validados em WebGL2 (`0/0/0` erros de console/página/HTTP), com conteúdo educacional offline íntegro (3 pistas + 3 santuários + 5 relíquias cada) e mensagens contextualizadas (`ncV3005Clean40: true`):

| Nível | # | ID | Território | Guardião PBR | Kit / Bioma | Evidência Real In-Game | Status Técnico |
|---|---|---|---|---|---|---|---|
| 1 | 01 | `brasil` | Floresta do Brasil | Guardião das Raízes | `environment.glb` (Base v5) | `os-tvx-004-phase1b/` | **APROVADO (BASE PO)** |
| 1 | 02 | `mexico` | Vale do México | Colosso Solar | `mexico_pyramid.glb` | `os-tvx-004-phase2/mexico/` | **APROVADO (BASE PO)** |
| 1 | 03 | `egito` | Areias do Egito | Esfinge Guardiã | `egypt_temple.glb` | `os-tvx-004-phase2/egito/` | **APROVADO (BASE PO)** |
| 1 | 04 | `japao` | Ilhas do Japão | Guardião dos Ventos | `japan_pagoda.glb` | `os-tvx-004-phase2/japao/` | **APROVADO (BASE PO)** |
| 2 | 05 | `andes` | Cordilheira dos Andes | Colosso Glacial | `alpine_peak.glb` + pinheiros CC0 | `nivel-02/prancha-nivel-02.jpg` | **APROVADO (TÉCNICO)** |
| 2 | 06 | `oceano` | Recifes do Pacífico | Titã dos Corais | `ocean_ruins.glb` (`underwater`) | `nivel-02/prancha-nivel-02.jpg` | **APROVADO (TÉCNICO)** |
| 2 | 07 | `savana` | Savanas da África | Fera-Baobá Solar | `savanna_monolith.glb` | `nivel-02/prancha-nivel-02.jpg` | **APROVADO (TÉCNICO)** |
| 2 | 08 | `espaco` | Estação Estelar | Astrolábio Celeste | `lunar_outpost.glb` (`low_gravity`) | `nivel-02/prancha-nivel-02.jpg` | **APROVADO (TÉCNICO)** |
| 3 | 09 | `india` | Templos da Índia | Naga de 3 Cabeças | `india_lotus_temple.glb` | `nivel-03/prancha-nivel-03.jpg` | **APROVADO (TÉCNICO)** |
| 3 | 10 | `china` | Muralhas da China | Dragão de Jade | `china_great_wall.glb` | `nivel-03/prancha-nivel-03.jpg` | **APROVADO (TÉCNICO)** |
| 3 | 11 | `grecia` | Ruínas da Grécia | Autômato Clássico | `classical_monument.glb` | `nivel-03/prancha-nivel-03.jpg` | **APROVADO (TÉCNICO)** |
| 3 | 12 | `australia` | Outback da Austrália | Titã de Arenito | `savanna_monolith.glb` | `nivel-03/prancha-nivel-03.jpg` | **APROVADO (TÉCNICO)** |
| 4 | 13 | `canada` | Florestas do Canadá | Colosso Glacial | `alpine_peak.glb` (`icy` + Aurora) | `nivel-04/prancha-nivel-04.jpg` | **APROVADO (TÉCNICO)** |
| 4 | 14 | `russia` | Estepes da Rússia | Colosso Glacial | `nordic_fjord_hall.glb` (`icy`) | `nivel-04/prancha-nivel-04.jpg` | **APROVADO (TÉCNICO)** |
| 4 | 15 | `italia` | Ateliês da Itália | Autômato Clássico | `classical_monument.glb` | `nivel-04/prancha-nivel-04.jpg` | **APROVADO (TÉCNICO)** |
| 4 | 16 | `marrocos` | Desertos de Marrocos | Titã de Arenito | `morocco_kasbah.glb` | `nivel-04/prancha-nivel-04.jpg` | **APROVADO (TÉCNICO)** |
| 5 | 17 | `peru` | Trilhas do Peru | Colosso Solar | `peru_machu_terrace.glb` | `nivel-05/prancha-nivel-05.jpg` | **APROVADO (TÉCNICO)** |
| 5 | 18 | `quenia` | Savana do Quênia | Fera-Baobá Solar | `savanna_monolith.glb` | `nivel-05/prancha-nivel-05.jpg` | **APROVADO (TÉCNICO)** |
| 5 | 19 | `noruega` | Fiordes da Noruega | Dragão Nórdico | `nordic_fjord_hall.glb` (`icy` + Aurora) | `nivel-05/prancha-nivel-05.jpg` | **APROVADO (TÉCNICO)** |
| 5 | 20 | `tailandia` | Templos da Tailândia | Naga Real | `thailand_wat_temple.glb` | `nivel-05/prancha-nivel-05.jpg` | **APROVADO (TÉCNICO)** |
| 6 | 21 | `eua` | Inovação dos EUA | Arconte Cibernético | `usa_innovation_plaza.glb` | `nivel-06/prancha-nivel-06.jpg` | **APROVADO (TÉCNICO)** |
| 6 | 22 | `franca` | Museus da França | Fênix Dourada | `france_louvre_chateau.glb` | `nivel-06/prancha-nivel-06.jpg` | **APROVADO (TÉCNICO)** |
| 6 | 23 | `novazelandia` | Ilhas da Nova Zelândia | Tartaruga-Ilha | `portugal_caravel_harbor.glb` | `nivel-06/prancha-nivel-06.jpg` | **APROVADO (TÉCNICO)** |
| 6 | 24 | `indonesia` | Arquipélago da Indonésia | Titã de Magma | `volcano_caldera_shrine.glb` | `nivel-06/prancha-nivel-06.jpg` | **APROVADO (TÉCNICO)** |
| 7 | 25 | `galapagos` | Ilhas Galápagos | Tartaruga-Ilha | `portugal_caravel_harbor.glb` | `nivel-07/prancha-nivel-07.jpg` | **APROVADO (TÉCNICO)** |
| 7 | 26 | `antartida` | Gelo da Antártida | Colosso Glacial | `antarctica_ice_station.glb` (`icy`) | `nivel-07/prancha-nivel-07.jpg` | **APROVADO (TÉCNICO)** |
| 7 | 27 | `islandia` | Vulcões da Islândia | Titã de Magma | `volcano_caldera_shrine.glb` | `nivel-07/prancha-nivel-07.jpg` | **APROVADO (TÉCNICO)** |
| 7 | 28 | `turquia` | Encruzilhada da Turquia | Fênix Solar | `france_louvre_chateau.glb` | `nivel-07/prancha-nivel-07.jpg` | **APROVADO (TÉCNICO)** |
| 8 | 29 | `coreia` | Tecnologia da Coreia do Sul | Astrolábio Cibernético | `usa_innovation_plaza.glb` | `nivel-08/prancha-nivel-08.jpg` | **APROVADO (TÉCNICO)** |
| 8 | 30 | `vietna` | Rios do Vietnã | Dragão Esmeralda | `thailand_wat_temple.glb` | `nivel-08/prancha-nivel-08.jpg` | **APROVADO (TÉCNICO)** |
| 8 | 31 | `escocia` | Castelos da Escócia | Autômato Clássico | `scottish_highland_castle.glb` | `nivel-08/prancha-nivel-08.jpg` | **APROVADO (TÉCNICO)** |
| 8 | 32 | `chile` | Deserto do Chile | Astrolábio Solar | `lunar_outpost.glb` | `nivel-08/prancha-nivel-08.jpg` | **APROVADO (TÉCNICO)** |
| 9 | 33 | `suica` | Alpes da Suíça | Colosso Glacial | `scottish_highland_castle.glb` (`icy`) | `nivel-09/prancha-nivel-09.jpg` | **APROVADO (TÉCNICO)** |
| 9 | 34 | `holanda` | Canais da Holanda | Fênix Celeste | `dutch_windmill_canal.glb` | `nivel-09/prancha-nivel-09.jpg` | **APROVADO (TÉCNICO)** |
| 9 | 35 | `portugal` | Caravelas de Portugal | Tartaruga Atlântica | `portugal_caravel_harbor.glb` | `nivel-09/prancha-nivel-09.jpg` | **APROVADO (TÉCNICO)** |
| 9 | 36 | `argentina` | Pampas da Argentina | Fera-Baobá Solar | `peru_machu_terrace.glb` | `nivel-09/prancha-nivel-09.jpg` | **APROVADO (TÉCNICO)** |
| 10 | 37 | `alasca` | Gelo do Alasca | Colosso Aurora | `antarctica_ice_station.glb` (`icy` + Aurora) | `nivel-10/prancha-nivel-10.jpg` | **APROVADO (TÉCNICO)** |
| 10 | 38 | `havai` | Vulcões do Havaí | Titã de Magma | `volcano_caldera_shrine.glb` | `nivel-10/prancha-nivel-10.jpg` | **APROVADO (TÉCNICO)** |
| 10 | 39 | `estacaolunar` | Base Lunar | Astrolábio Lunar | `lunar_outpost.glb` (`low_gravity`) | `nivel-10/prancha-nivel-10.jpg` | **APROVADO (TÉCNICO)** |
| 10 | 40 | `templodosaber` | **Templo Final do Saber** | **Arconte Supremo do Saber** | `final_temple_of_knowledge.glb` | `nivel-10/prancha-nivel-10.jpg` | **APROVADO (TÉCNICO)** |

---

## 4. Roteiro de Validação Externa em GPU Física (Para Encerramento de `BLK-002` e Parecer GO)

1. Baixar e extrair `TerraVox-Windows-Autocontido` (do workflow RC1) em máquina Windows com GPU dedicada ou integrada.
2. Desconectar a internet (Wi-Fi/Ethernet desligados) e executar `INICIAR_TERRAVOX.cmd`.
3. Abrir em **Chrome** e **Edge**, jogar o fluxo natural (`WASD`, `Shift` correr, `C/Alt` esquivar, `Espaço` saltar, `E` interagir, `J` Diário, `Esc` Pausa/Perfis), ativar métricas de desempenho no menu e registrar FPS médio/mínimo nos perfis `Econômico`, `Equilibrado` e `Cinematográfico`.
4. Fechar e reabrir o jogo confirmando persistência local offline, e emitir o parecer formal **GO / NO-GO** para publicação em produção.
