# RELATÓRIO DE HOMOLOGAÇÃO — TerraVox (OS-TVX-004 — Fase 2 Lote 1)

> **Precedência documental (03/12/2026 — OS-TVX-004):** atualizado na branch `work/terravox-art-direction-reset` preservando o histórico V3 (`4c58da7`). **Fase 0 aprovada pelo PO** (`#47108409327`); **Iara PoC v2 (`5f22557`)** e **Beija-luz (`52a9a87`)** aprovados como base; **Fase 1B concluída (`a8eda5a`)**; **Fase 2 — Lote 1 entregue** (**México `3a2c890`**, **Egito `0ac3bf7`**, **Japão `61dc701`**) com evidências completas em [`docs/validation/os-tvx-004-phase2/RELATORIO-HOMOLOGACAO-FASE2.md`](./docs/validation/os-tvx-004-phase2/RELATORIO-HOMOLOGACAO-FASE2.md), opção 2 autorizada (Fundação Modular + Níveis 2–5); Níveis 6–10 e Fase 3 (`NC-V3-001`..`005`) não autorizados.

> **Governança Obrigatória:** Nenhum Gate final é declarado aprovado pela equipe técnica. Todos os Gates finais permanecem formalmente como **`AGUARDANDO HOMOLOGAÇÃO DO PRODUCT OWNER`**, acompanhados exclusivamente de evidências reais.

---

## 1. Painel de Gates (V3 → OS-TVX-004 Fases 0, 1, 1B e 2 Lote 1)

| Gate | Escopo | Evidências Reais Entregues | Situação Formal |
|---|---|---|---|
| **GATE 01 — Arte, Personagens e Referências** | **Iara PoC v2 e Beija-luz aprovados base**; **Brasil v5** (Fase 1B) + **México (Ref 06), Egito (Ref 07) e Japão (Ref 08)** (Fase 2 Lote 1) entregues com cenários e Guardiões exclusivos; Fase 2 completa entregue (40/40 territórios evoluídos do Brasil ao Templo Final do Saber `#40`, `RELATORIO-CONSOLIDADO-FASE2-40-TERRITORIOS.md`); aguardando avaliação do PO antes das Fases 3–5 | [`docs/validation/os-tvx-004-phase1b/`](./docs/validation/os-tvx-004-phase1b/) + [`docs/validation/os-tvx-004-phase2/RELATORIO-HOMOLOGACAO-FASE2.md`](./docs/validation/os-tvx-004-phase2/RELATORIO-HOMOLOGACAO-FASE2.md) (pranchas, 4 vistas Cycles, vídeos MP4 e fontes `.blend`) | **LOTE 1 ENTREGUE · AGUARDANDO PO · 36 TERRITÓRIOS BLOQUEADOS** |
| **GATE 02 — Fluxo Oficial Unificado (Sem Lab 3D) e Nível 1 Completo** | Lab 3D removido; 4 territórios do Nível 1 com vídeos reais H.264 MP4 de exploração e combate (`NC-V3-002` e `NC-V3-004` abertas para Fase 3) | Vídeos MP4 em `os-tvx-004-phase1b/` e `os-tvx-004-phase2/{mexico,egito,japao}/08-video-exploracao-combate.mp4` | **AGUARDANDO HOMOLOGAÇÃO DO PRODUCT OWNER** |
| **GATE 03 — Expansão Integral dos 40 Territórios (10 Níveis)** | 40 territórios jogáveis preservados; **4/40 evoluídos** (Brasil, México, Egito, Japão); 36 restantes condicionados à aprovação do Lote 1 | [`MATRIZ-HOMOLOGACAO-40-TERRITORIOS.md`](./MATRIZ-HOMOLOGACAO-40-TERRITORIOS.md) + `RELATORIO-HOMOLOGACAO-FASE2.md` | **AGUARDANDO PO (4/40 EVOLUÍDOS · 36 PENDENTES)** |
| **GATE 04 — Performance, Estabilidade e Segurança** | `Equilibrado` (PBR + sombras reais): Brasil `182–241`, México `159–222`, Egito `173–227`, Japão `178–238` draw calls, `0/0/0` erros; `NC-V3-001` e `BLK-002` abertos | `report.json` em `os-tvx-004-phase2/{mexico,egito,japao}/` + [`RELATORIO-PERFORMANCE.md`](./RELATORIO-PERFORMANCE.md) | **AGUARDANDO PO** *(incl. GPU física `BLK-002` e `NC-V3-001`)* |
| **GATE 05 — Empacotamento e Distribuição** | **Fase 0 aprovada pelo PO**; novo pacote Windows autocontido Fase 2 Lote 1 (`windows-latest`, `runtime/node.exe`, 42 GLBs verificados); `NC-V3-003` aberta | GitHub Actions `.github/workflows/terravox-offline-preview.yml` (`TerraVox-Windows-Autocontido`, `SHA256SUMS.txt`, `MANUAL-INSTALACAO.md`) | **FASE 0 APROVADA · PACOTE LOTE 1 · AGUARDANDO TESTE PO (`BLK-002`)** |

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
