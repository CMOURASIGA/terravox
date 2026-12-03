# RELATÓRIO DE HOMOLOGAÇÃO — TerraVox V3 (OS-TVX-003 Release Candidate)

> **Precedência documental (03/12/2026):** evidência/registro da implementação V3 em [4c58da7](https://github.com/CMOURASIGA/terravox/blob/4c58da789046b58b112fd813b6cd98b13b257251/RELATORIO-HOMOLOGACAO.md), não aprovação estética nem método obrigatório. A única direção artística vigente é [ART-BIBLE-TERRAVOX.md](./ART-BIBLE-TERRAVOX.md). Iara e Beija-luz reprovados visualmente; demais personagens e cenários ainda não homologados. A prova única de Iara depende de autorização do PO. As não conformidades técnicas NC-V3-001/002/003 constam do backlog e continuam pendentes.

> **Governança Obrigatória (Seção 30 da OS-TVX-003):** Nenhum Gate abaixo é declarado aprovado pela equipe técnica. Todos os 5 Gates permanecem formalmente como **`AGUARDANDO HOMOLOGAÇÃO DO PRODUCT OWNER`**, acompanhados exclusivamente de evidências reais (renders Cycles, screenshots de navegador, vídeo MP4, telemetria WebGL e relatórios automatizados).

---

## 1. Painel de Gates (OS-TVX-003)

| Gate | Escopo | Evidências Reais Entregues | Situação Formal |
|---|---|---|---|
| **GATE 01 — Arte, Personagens e Referências** | Iara V3, Beija-luz V3, Família de 6 Guardiões, Floresta do Brasil V3 e 7 kits de bioma em Blender 4.0.2 PBR | 15 renders Cycles em [`docs/validation/os-tvx-003/renders/`](./docs/validation/os-tvx-003/renders/), montagem [`guardian_family_sheet.jpg`](./docs/validation/os-tvx-003/renders/guardian_family_sheet.jpg), comparativo [`comparativo-referencias-v3.jpg`](./docs/validation/os-tvx-003/comparativo-referencias-v3.jpg), [`RELATORIO-GAP-ARTISTICO-V3.md`](./RELATORIO-GAP-ARTISTICO-V3.md) e fontes `.blend` em `art/v3/sources/` | **REPROVADO PARCIALMENTE: Iara e Beija-luz; demais assets pendentes** |
| **GATE 02 — Fluxo Oficial Unificado (Sem Lab 3D) e Nível 1 Completo** | Remoção do botão `"Explorar laboratório 3D"` e rota `'ARENA_3D'`, jornada orgânica Brasil → México → Egito → Japão desbloqueando Nível 2 com persistência | [`ui/01-login.jpg`](./docs/validation/os-tvx-003/ui/01-login.jpg), [`ui/02-map-level1.jpg`](./docs/validation/os-tvx-003/ui/02-map-level1.jpg), galerias completas `gameplay/{brasil,mexico,egito,japao}/`, vídeo [`gameplay-terravox-v3.mp4`](./docs/validation/os-tvx-003/videos/gameplay-terravox-v3.mp4), [`comparativo-v1-v2-v3.jpg`](./docs/validation/os-tvx-003/comparativo-v1-v2-v3.jpg) | **AGUARDANDO HOMOLOGAÇÃO DO PRODUCT OWNER** |
| **GATE 03 — Expansão Integral dos 40 Territórios (10 Níveis)** | Todos os 40 territórios jogáveis em 3D, 4 modos físicos, 120 pistas, 120 santuários offline, 200 relíquias, Schema v4 e Grand Finale com Créditos | [`MATRIZ-HOMOLOGACAO-40-TERRITORIOS.md`](./MATRIZ-HOMOLOGACAO-40-TERRITORIOS.md), [`mosaico-40-territorios.jpg`](./docs/validation/os-tvx-003/mosaico-40-territorios.jpg), 40 screenshots em `docs/validation/os-tvx-003/territories/`, `gameplay/{oceano,espaco,antartida,estacaolunar,templodosaber}/` | **AGUARDANDO HOMOLOGAÇÃO DO PRODUCT OWNER** |
| **GATE 04 — Performance, Estabilidade e Segurança** | Otimização massiva de *draw calls* (`1.216 → 204` Equilibrado / `31–129` Econômico), estabilidade de memória em 40 trocas, 0 erros console/page/HTTP, 0 vulnerabilidades críticas/altas, mobile `390×844` | [`RELATORIO-PERFORMANCE.md`](./RELATORIO-PERFORMANCE.md), [`qa-os-tvx-003-report.json`](./docs/validation/os-tvx-003/qa-os-tvx-003-report.json), [`ui/03-mobile-map.jpg`](./docs/validation/os-tvx-003/ui/03-mobile-map.jpg), [`ui/04-mobile-brasil.jpg`](./docs/validation/os-tvx-003/ui/04-mobile-brasil.jpg) | **AGUARDANDO HOMOLOGAÇÃO DO PRODUCT OWNER** *(incl. pendente GPU física `BLK-002`)* |
| **GATE 05 — Empacotamento, Documentação e Prontidão de Produção** | 3 pacotes ZIP com `SHA256SUMS.txt`, 20 documentos sincronizados, plano de rollback e checklist de produção | `dist-package/TerraVox-{Windows,Offline,Source}.zip`, `dist-package/SHA256SUMS.txt`, [`CHECKLIST-PRODUCAO.md`](./CHECKLIST-PRODUCAO.md), [`PLANO-ROLLBACK.md`](./PLANO-ROLLBACK.md), [`RELEASE-NOTES.md`](./RELEASE-NOTES.md) | **AGUARDANDO HOMOLOGAÇÃO DO PRODUCT OWNER** *(incl. pendente teste físico Windows `BLK-002` e upload >100 MB `BLK-005`)* |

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
