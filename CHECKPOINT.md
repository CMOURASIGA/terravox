# CHECKPOINT — TerraVox (OS-TVX-004 — Fase 3 RC1 Entregue — NCs Críticas Resolvidas · Aguardando Homologação Externa PO)

> Registro histórico da V3 preservado em [4c58da7](https://github.com/CMOURASIGA/terravox/blob/4c58da789046b58b112fd813b6cd98b13b257251/CHECKPOINT.md). Em caso de conflito estético, prevalecem exclusivamente [ART-BIBLE-TERRAVOX.md](./ART-BIBLE-TERRAVOX.md), as 10 referências originais do PO e [AGENTS.md](./AGENTS.md).

## Estado Atual Consolidado (03/12/2026)

- **Branch ativa:** `work/terravox-art-direction-reset`
- **Commit consolidado do Lote 1 aprovado como base:** `dde8f67` · **Pacote Windows Autocontido:** Actions Run `#47158904033` (`183,8 MB`, 42 GLBs verificados com `runtime/node.exe` embarcado)
- **Nível 1 (4/40 territórios) — APROVADO COMO BASE ARTÍSTICA PELO PO (não reconstruir):**
  - Brasil (`a8eda5a`), México (`3a2c890`), Egito (`0ac3bf7`) e Japão (`61dc701`)
- **Marco autorizado em execução (opção 2):** **Fundação Modular + Níveis 2 a 5 (16 territórios)**, execução contínua sem aprovação intermediária, commit/push ao fim da Fundação e de cada nível, evidências enxutas (3 capturas + telemetria por território, 1 prancha por nível). **Parada obrigatória ao concluir o Nível 5** com mosaico dos 20 territórios, evidências dos novos Guardiões, relatório de testes, preview Vercel, pacote Windows e estimativa dos Níveis 6–10. **Níveis 6–10 e Fases 3–5 não autorizados.**
- **Status global de produção:** **NO-GO para produção** até homologação formal do PO nos Gates 01–05 e encerramento verificável das não conformidades técnicas (`NC-V3-001` a `NC-V3-005` e `BLK-002`).

## Marcos Concluídos e Preservados

- **Fase 3 — Reteste RT01 (CONCLUÍDO — 04/12/2026 — TVX-FASE-003-RT01):** **Status consolidado RT01 (04/12/2026 — TVX-FASE-003-RT01):** `NC-V3-001`, `NC-V3-003` (RC1), `NC-V3-004` e `NC-V3-005` **RESOLVIDAS**; `NC-V3-002` **PARCIAL** (40/40 sequencial funcional sem teleporte/injeção em `scripts/test-natural-campaign-40.mjs` + E2E real sem injeção em `verify_fase3_production_e2e.py` PASS; playthrough manual completo em GPU física pendente PO); `BLK-002` **ABERTO** (`HOM-12` BLOQUEADO — GPU física Windows/Mac, roteiro em `MATRIZ-HOMOLOGACAO-FASE-003.md`). **Parecer atual: NO-GO para produção.**
- **[HISTÓRICO] Fase 3 — RC1 (04/12/2026 — auditada em TVX-FASE-003-RT01):** — 04/12/2026 — PARADA AGUARDANDO HOMOLOGAÇÃO EXTERNA PO):** `NC-V3-001` (gancho QA removido do bundle de produção), `NC-V3-004` (`Shift`→`Run`, `C/Alt/K`→`Dodge`), `NC-V3-005` (`territoryMessages.ts` + Diário dinâmico nos 40 territórios) e `NC-V3-003` (`0` chamadas externas offline) resolvidas (`3722d76`); recuperação anti-queda + painel de encerramento narrativo/créditos 40/40; matriz completa em `MATRIZ-HOMOLOGACAO-FASE-003.md` (`HOM-01`..`HOM-18` + 40 territórios). **NO-GO para produção** até homologação externa em GPU física (`BLK-002`) e autorização do PO.
- **Fase 3 — Etapa 3.1 (CONCLUÍDA — 04/12/2026):** Auditoria da linha de base (`5eda3b6`) concluída em `AUDITORIA-FASE-003.md` (diagnóstico das 5 NCs, 40 territórios, pacote Windows `#47385814099` e 0 dependências externas offline).
- **Nível 10 + Entrega Consolidada da Fase 2 (CONCLUÍDA — 04/12/2026 — PARADA OBRIGATÓRIA AGUARDANDO PO):** Gelo do Alasca, Vulcões do Havaí, Base Lunar e **Templo Final do Saber (`#40` — Arconte Supremo do Saber)** (`0/0/0` erros WebGL2); refinamento artístico direcionado (`l25_pine_tree`/`l25_snow_pine` fotogramétricos CC0 + clearance de spawn); **40/40 territórios evoluídos** (`mosaico-40-territorios-completo.jpg`, `prancha-guardioes-40-territorios.jpg`, `RELATORIO-CONSOLIDADO-FASE2-40-TERRITORIOS.md` com estimativa das Fases 3–5).
- **Nível 9 (CONCLUÍDO — 4/4 territórios, `0/0/0` erros WebGL2):** Alpes da Suíça (Castelo Alpino + Coníferas Nevadas CC0), Canais da Holanda (Moinhos + Tulipas + Fênix), Caravelas de Portugal (Torre de Belém + Caravela + Tartaruga Atlântica) e Pampas da Argentina (Fera-Baobá Solar; clearance de câmera corrigido em `Phase2WorldEnvironment.tsx`) — `docs/validation/os-tvx-004-phase2/nivel-09/prancha-nivel-09.jpg`.
- **Nível 8 (CONCLUÍDO — 4/4 territórios, `0/0/0` erros WebGL2):** Tecnologia da Coreia do Sul (Astrolábio Cibernético), Rios do Vietnã (Dragão Esmeralda), Castelos da Escócia (Fortaleza Medieval + Pedras Celtas) e Deserto do Chile (Observatório Atacama Sob Estrelas) — `docs/validation/os-tvx-004-phase2/nivel-08/prancha-nivel-08.jpg`.
- **Nível 7 (CONCLUÍDO — 4/4 territórios, `0/0/0` erros WebGL2):** Ilhas Galápagos (Tartaruga-Ilha), Gelo da Antártida (Estação Polar + Arco Glacial), Vulcões da Islândia (Basalto + Titã de Magma) e Encruzilhada da Turquia (Arcadas do Bósforo + Fênix Solar) — `docs/validation/os-tvx-004-phase2/nivel-07/prancha-nivel-07.jpg`.
- **Nível 6 (CONCLUÍDO — 4/4 territórios, `0/0/0` erros WebGL2):** Inovação dos EUA (Arconte Cibernético), Museus da França (Fênix Dourada), Ilhas da Nova Zelândia (Tartaruga-Ilha + coníferas fotogramétricas CC0) e Arquipélago da Indonésia (Titã de Magma + colunas de basalto) — `docs/validation/os-tvx-004-phase2/nivel-06/prancha-nivel-06.jpg`.
- **Nível 5 + Entrega Consolidada Opção 2 (CONCLUÍDA — 04/12/2026 — PARADA AGUARDANDO PO):** Trilhas do Peru, Savana do Quênia, Fiordes da Noruega e Templos da Tailândia (`0/0/0` erros WebGL2); **20/40 territórios evoluídos** (`mosaico-20-territorios-niveis-1a5.jpg`, `prancha-novos-guardioes-niveis-2a5.jpg`, `RELATORIO-NIVEIS-2A5.md` com estimativa dos Níveis 6–10).
- **Nível 4 (CONCLUÍDO — 4/4 territórios, `0/0/0` erros WebGL2):** Florestas do Canadá (Colosso Glacial / Aurora), Estepes da Rússia (Sentinela da Estepe), Ateliês da Itália (Autômato Clássico / Toscana) e Desertos de Marrocos (Kasbah / Titã de Arenito) — `docs/validation/os-tvx-004-phase2/nivel-04/prancha-nivel-04.jpg`.
- **Nível 3 (CONCLUÍDO — 4/4 territórios, `0/0/0` erros WebGL2):** Templos da Índia (Naga de 3 Cabeças), Muralhas da China (Dragão de Jade), Ruínas da Grécia (Autômato Clássico) e Outback da Austrália (Titã de Arenito) — `docs/validation/os-tvx-004-phase2/nivel-03/prancha-nivel-03.jpg`.
- **Nível 2 (CONCLUÍDO — 4/4 territórios, `0/0/0` erros WebGL2):** Cordilheira dos Andes (Colosso Glacial), Recifes do Pacífico (Titã dos Corais), Savanas da África (Fera-Baobá Solar) e Estação Estelar (Astrolábio Celeste) — `docs/validation/os-tvx-004-phase2/nivel-02/prancha-nivel-02.jpg`.
- **Fundação Modular (CONCLUÍDA):** 8 novos Guardiões PBR não humanoides/temáticos (`frost`, `monolith`, `coral`, `astral`, `lion`, `dragon`, `naga`, `citadel` — contrato de 14 clipes), 11 kits arquitetônicos PBR CC0 + 9 props botânicos/rochosos sob demanda, renderizador modular `Phase2WorldEnvironment.tsx` + `phase2Recipes.ts` para os 16 territórios dos Níveis 2–5 (`lint`, `test:core` 9/9 e `build` PASS).

1. **V3 RC1 (`4c58da7`):** Motor unificado dos 40 territórios (10 níveis), 4 modos físicos, Schema v4, remoção do Lab 3D e operação 100% offline.
2. **Iara PoC v2 (`5f22557`):** Aprovada pelo PO como base artística — preservada integralmente.
3. **OS-TVX-004 Fase 0 (`71903d2` / Actions `#47108409327`):** Empacotamento Windows autocontido aprovado pelo PO.
4. **OS-TVX-004 Fase 1 (`52a9a87`):** Beija-luz (`spirit.glb`) aprovado pelo PO como base artística — preservado integralmente.
5. **OS-TVX-004 Fase 1B (`a8eda5a` / Actions `#47122205347`):** Guardião das Raízes v5 e Floresta do Brasil v5 — preservados integralmente.
6. **OS-TVX-004 Fase 2 — Lote 1 (`dde8f67` / Actions `#47158904033`):** México, Egito e Japão **aprovados pelo PO como base artística** — preservados integralmente (não reconstruir).

## Pendências Técnicas Mantidas Abertas (Fase 3 — Estabilização)

- `NC-V3-001`: Isolamento completo dos ganchos internos de QA em produção (inclusive via query string).
- `NC-V3-002`: Validação integral da campanha sem injeção de estado ou teleporte.
- `NC-V3-003`: Definição/execução da distribuição definitiva de produção.
- `NC-V3-004`: Comprovação funcional da corrida (`Shift` → `Run`) em vídeo e telemetria.
- `NC-V3-005`: **Contextualização centralizada das mensagens de gameplay por território ativo** (`Forest3D.tsx` e `GameHUD.tsx`: nome do Guardião, habilidade elemental, objetivos, instruções, combate, purificação, conclusão, conteúdo educacional e recompensas).
- `BLK-002`: Validação de desempenho (FPS real) e teste presencial em GPU física / Windows real.

## Entregas Anteriores Protegidas (Intocadas)

- `main`: `a87b0a2`
- `develop`: `348568e`
- `work/antigravity-terravox-game`: `3abf58d`
- `work/antigravity-terravox-art-gameplay-v2`: `b642f36`
- `work/antigravity-terravox-production-v3`: `4c58da7`
