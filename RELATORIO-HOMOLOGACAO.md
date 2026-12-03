# RELATÓRIO DE HOMOLOGAÇÃO — TerraVox V3 (OS-TVX-003 Release Candidate)

> **Precedência documental (03/12/2026 — OS-TVX-004):** atualizado na branch `work/terravox-art-direction-reset` preservando o histórico V3 (`4c58da7`). **Iara PoC v2 aprovada como base pelo PO** (com ressalvas de polimento); **Fase 0** (pacote Windows autocontido via GitHub Actions `#47108409327`) e **Fase 1** (novo Beija-luz, novo Guardião das Raízes e nova Floresta do Brasil integrados em `docs/validation/os-tvx-004-phase1/`) concluídas e aguardando homologação do PO antes da Fase 2 e Fase 3 (`NC-V3-001`..`004`).

> **Governança Obrigatória:** Nenhum Gate final é declarado aprovado pela equipe técnica. Todos os Gates finais permanecem formalmente como **`AGUARDANDO HOMOLOGAÇÃO DO PRODUCT OWNER`**, acompanhados exclusivamente de evidências reais.

---

## 1. Painel de Gates (V3 → OS-TVX-004 Fases 0 e 1)

| Gate | Escopo | Evidências Reais Entregues | Situação Formal |
|---|---|---|---|
| **GATE 01 — Arte, Personagens e Referências (OS-TVX-004 Fase 1)** | **Iara PoC v2 aprovada base**; reconstrução integrada de **Beija-luz**, **Guardião das Raízes** e **Floresta do Brasil**; expansão aos 39 territórios restantes aguarda Fase 2 | [`docs/validation/poc-iara-v2/`](./docs/validation/poc-iara-v2/), [`docs/validation/os-tvx-004-phase1/RELATORIO-FASE1-CONJUNTO-ARTISTICO.md`](./docs/validation/os-tvx-004-phase1/RELATORIO-FASE1-CONJUNTO-ARTISTICO.md), comparativos `beijaluz/06`, `guardian/06`, `integrated/05`, vídeo MP4 `integrated/06` e fontes `.blend` em `art/phase1/sources/` | **IARA APROVADA BASE · FASE 1 AGUARDANDO PO · DEMAIS FASE 2** |
| **GATE 02 — Fluxo Oficial Unificado (Sem Lab 3D) e Nível 1 Completo** | Remoção do botão `"Explorar laboratório 3D"` e rota `'ARENA_3D'`, jornada orgânica Nível 1 (`NC-V3-002` e `NC-V3-004` planejadas na Fase 3/4) | [`docs/validation/os-tvx-004-phase1/integrated/06-phase1-integrated-showcase.mp4`](./docs/validation/os-tvx-004-phase1/integrated/06-phase1-integrated-showcase.mp4) + evidências históricas V3 | **AGUARDANDO HOMOLOGAÇÃO DO PRODUCT OWNER** |
| **GATE 03 — Expansão Integral dos 40 Territórios (10 Níveis)** | Todos os 40 territórios jogáveis preservados; `brasil` reconstruído na Fase 1; 39 territórios restantes condicionados à Fase 2 | [`MATRIZ-HOMOLOGACAO-40-TERRITORIOS.md`](./MATRIZ-HOMOLOGACAO-40-TERRITORIOS.md) + evidências Fase 1 + mosaico histórico V3 | **AGUARDANDO HOMOLOGAÇÃO DO PRODUCT OWNER (FASE 2 PENDENTE)** |
| **GATE 04 — Performance, Estabilidade e Segurança** | Fase 1: `184` draw calls (Arena) / `249` (Clareira) em `Equilibrado` (`shadowsEnabled: true`, `0/0/0` erros); `NC-V3-001` e otimização GLB planejadas na Fase 3 | [`phase1-ingame-report.json`](./docs/validation/os-tvx-004-phase1/integrated/phase1-ingame-report.json) + [`RELATORIO-PERFORMANCE.md`](./RELATORIO-PERFORMANCE.md) | **AGUARDANDO HOMOLOGAÇÃO DO PRODUCT OWNER** *(incl. pendente GPU física `BLK-002`)* |
| **GATE 05 — Empacotamento e Distribuição (OS-TVX-004 Fase 0)** | Workflow `.github/workflows/terravox-offline-preview.yml` atualizado, testado em `windows-latest` com `runtime/node.exe` embarcado (`run #47108409327`) e artefatos baixáveis publicados | GitHub Actions `#47108409327`: `TerraVox-Windows-Autocontido` (`183 MB`), `TerraVox-Offline-e-Source` (`360 MB`), `SHA256SUMS.txt`, `MANUAL-INSTALACAO.md` | **FASE 0 PUBLICADA · AGUARDANDO TESTE PO EM WINDOWS (`BLK-002`)** |

---

## 2. Resultado Consolidado da Bateria Automatizada Real (`qa-os-tvx-003-report.json`)

Executada em Chromium headless 100% offline contra o **servidor real de produção (`node dist/server.cjs`)**:

| Verificação | Resultado | Detalhe Medido |
|---|---|---|
| Remoção do botão `"Explorar laboratório 3D"` | **PASS** | Ausente da DOM e do código-fonte (`MapScreen.tsx` / `App.tsx`) |
| Servidor de produção + `/favicon.ico` | **PASS** | `HTTP 200` (zero alertas 404/501) |
| Erros de console / página / HTTP >= 400 | **PASS** | **0 consoleErrors · 0 pageErrors · 0 httpErrors** |
| Vídeo real de gameplay MP4 H.264 | **PASS** | `docs/validation/os-tvx-003/videos/gameplay-terravox-v3.mp4` (`6,42 MB`) |
| Otimização de *draw calls* vs V2 (`1.216`) | **PASS** | **204 draw calls** em `Equilibrado` (**−83,2%**); **31–129** em `Econômico` |
| PBR + Sombras reais em `Equilibrado` | **PASS** | `shadowsEnabled: true`, `PCFSoftShadowMap` ativo |
| Câmera livre 360° | **PASS** | Rotação completa verificada |
| Movimento teclado (`W`), salto (`Espaço`), aterrissagem e esquiva | **PASS** | `keyboardWalkRun`, `keyboardJump`, `keyboardLand`, `dodge` todos `true` |
| Progressão orgânica Nível 1 → Nível 2 + reload | **PASS** | `level: 2`, `xp: 600`, `coins: 170`, 4 missões salvas após `page.reload()` |
| 9 Jornadas Flagship Completas (6 Guardiões, 7 Kits, 4 Físicas, Grand Finale) | **PASS** | **9 / 9 PASS** (`brasil`, `mexico`, `egito`, `japao`, `oceano`, `espaco`, `antartida`, `estacaolunar`, `templodosaber`) |
| Verificação real dos 40 Territórios (Níveis 1..10) | **PASS** | **40 / 40 PASS** com 40 screenshots reais e memória plana (`geometries: 87→66`, `textures: 59→44`) |
| Responsividade Mobile (`390×844`) | **PASS** | Mapa e cena 3D com controles táteis validados |
| Proteção de debug em produção (sem `?qa=1`) | **PASS** | `window.__terravoxV2` inexistente em produção |

---

## 3. Pendências Transparentes Antes da Publicação em Produção

1. **Avaliação artística e funcional do Product Owner** nos **5 Gates** (incluindo comparativos V1×V2×V3 e Referências×V3).
2. **Teste presencial em hardware físico com GPU real e Windows 10/11** (`BLK-002`) para medição de FPS real nos 3 perfis gráficos e validação de duplo clique em `INICIAR_TERRAVOX.cmd`.
3. **Publicação dos 3 pacotes ZIP (>100 MB) na Release do GitHub** (`BLK-005`, bloqueado pelo proxy OAuth `uploads.github.com` nesta VM — mitigável via execução do workflow existente `.github/workflows/terravox-offline-preview.yml` no GitHub Actions ou upload com PAT do PO).
4. **Autorização expressa do Product Owner** antes de qualquer merge para `develop`/`main` ou deploy em produção.
