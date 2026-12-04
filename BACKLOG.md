# BACKLOG — TerraVox (TVX-FASE-003-RT02 — Integração da Campanha Validada · Aguardando PO)

> Direção artística normativa vigente: [ART-BIBLE-TERRAVOX.md](./ART-BIBLE-TERRAVOX.md) + 10 referências originais do PO + [AGENTS.md](./AGENTS.md). Histórico V3 preservado em `4c58da7`.

## Épico 1 — Direção Artística Integral (OS-TVX-004 — GATE 01)

- [x] **[HISTÓRICO]** V3 publicada como referência histórica (`4c58da7`), Iara PoC v2 (`5f22557`), Fase 0 (`71903d2`), Beija-luz (`52a9a87`), Fase 1B Brasil v5 (`a8eda5a`) e Fase 2 Lote 1 (`dde8f67`: México, Egito e Japão — aprovados como base pelo PO, não reconstruir).
- [x] **[HISTÓRICO]** Fundação Modular aprovada pelo PO + Níveis 2–5 (`364fe7f`, 16 territórios) + Níveis 6–10 (`5eda3b6`, 20 territórios até `#40 Templo Final do Saber`) — **40/40 territórios evoluídos**, 16 Guardiões PBR, 75 GLBs verificados.
- [ ] **Gate 01:** Homologação visual global pelo Product Owner.

## Épico 2 — Experiência Unificada, Regras Compartilhadas e Campanha Natural (GATE 02)

- [x] Remoção definitiva do botão `"Explorar laboratório 3D"` e da rota `'ARENA_3D'` em `MapScreen.tsx` e `App.tsx`.
- [x] **Regras de negócio unificadas (RT02):** `src/game/progressionRules.ts` (`emptyProfile`, `normalizeProfile`, `applyTerritoryCompletion`, `unlockedLevelFor`) compartilhado entre `App.tsx` e `test-natural-campaign-40.mjs`; `applyOfficialInteraction`/`applyOfficialShrineAnswer` em `src/game/learningSystem.ts` compartilhados entre `Forest3D.tsx` e `test-natural-campaign-40.mjs`.
- [x] **Ciclo completo no navegador em produção (`dist/server.cjs`, RT02):** `Floresta do Brasil` gravada em H.264 MP4 (`docs/validation/fase-003/rt02/01-brasil-ciclo-completo-navegador.mp4`), conclusão dos 4 territórios do Nível 1 (`brasil`, `mexico`, `egito`, `japao`), desbloqueio efetivo de `Nv 2` pela UI (`02-nivel1-completo-nivel2-desbloqueado.jpg`), resposta a Marco do Saber (`01b-santuario-marco-do-saber-modal.jpg`) e persistência após encerramento e reinicialização do navegador (`03-pos-reinicio-persistencia-nivel2-andes.jpg`).
- [x] **NC-V3-004 (RESOLVIDA — `3722d76` + RT02):** `Shift + WASD` dedicado à corrida (`Run`), `C/Alt/K` para esquiva (`Dodge`), guia rápido sincronizado em `Arena3DPreview.tsx` e comprovado em vídeo real.
- [x] **NC-V3-005 (RESOLVIDA — `3722d76`):** `territoryMessages.ts` + Diário dinâmico nos 40 territórios (`0` strings fixas do Brasil nos territórios 2–40).
- [ ] **NC-V3-002 (VALIDADA EM RT02 — AGUARDANDO PLAYTHROUGH PRESENCIAL PO):** Fluxo real no navegador (Nível 1 completo + desbloqueio Nível 2 + persistência pós-reinício) e sequencial 40/40 via funções oficiais compartilhadas PASS; resta homologação presencial pelo PO em GPU física.
- [ ] **Gate 02:** Homologação funcional pelo Product Owner.

## Épico 3 — 10 Níveis e 40 Territórios (GATE 03)

- [x] Framework unificado `src/game/territories/` com 40 territórios canônicos, 120 pistas, 120 desafios offline, 200 relíquias, 4 modos físicos e persistência **Schema v4**.
- [x] **40/40 territórios evoluídos** e validados no teste sequencial 40/40 usando exclusivamente as funções oficiais da aplicação (`scripts/test-natural-campaign-40.mjs`, `report-40-territorios.json`).
- [ ] **Gate 03:** Homologação de conteúdo e progressão pelo Product Owner.

## Épico 4 — Performance, Qualidade e Segurança (GATE 04)

- [x] **NC-V3-001 (RESOLVIDA — `3722d76` + RT02):** `window.__terravoxV2` removido do bundle de produção via `import.meta.env.DEV` (`0` ocorrências em `dist/assets/*.js`, `qaHookAbsentInProd: true` confirmado no navegador).
- [x] `THREE.InstancedMesh`, cabeçalhos HTTP de segurança, `/favicon.ico` (`HTTP 200`), 3 perfis gráficos PBR preservados e `0/0/0` erros WebGL2.
- [ ] **BLK-002 (ABERTO — HARDWARE FÍSICO):** Medição real de FPS em GPU física nos 3 perfis gráficos (`Econômico`, `Equilibrado`, `Cinematográfico`) — `HOM-12 BLOQUEADO`.

## Épico 5 — Empacotamento, Documentação e Distribuição (GATE 05)

- [x] **NC-V3-003 (RESOLVIDA PARA RC1):** Execução 100% offline (`externalRequestsBlocked: []`) + workflow Windows autocontido `.github/workflows/terravox-offline-preview.yml` (`windows-latest`, `runtime/node.exe`, `SHA256SUMS.txt`, 75 GLBs verificados).
- [ ] **NC-V3-003 (PRODUÇÃO) & BLK-002:** Teste presencial em Windows 10/11 físico e autorização formal de publicação pelo PO.
