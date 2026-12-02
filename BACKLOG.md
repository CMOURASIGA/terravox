# BACKLOG — TerraVox (OS-TVX-002 — Reconstrução Artística & Jogabilidade V2)

> **Branch:** `work/antigravity-terravox-art-gameplay-v2` (derivada de `3abf58d`)
> **Última atualização:** 2026-12-02 (Marco 4 concluído tecnicamente — GATE 01, GATE 02, GATE 03 e GATE 04 entregues e marcados como `AGUARDANDO HOMOLOGAÇÃO DO PRODUCT OWNER`)

---

## Matriz de Não Conformidades da Auditoria Anterior (NC-001 a NC-010)

| ID | Severidade | Descrição Resumida | Épico Vinculado | Estado Técnico | Gate / Evidência |
|---|---|---|---|---|---|
| **NC-001** | Crítica | Guardião modular com 7 ossos (`build_brazil_props.py`) | EP-02 | RECONSTRUÍDO (`AGUARDANDO PO`) | `art/v2/build_guardian_v2.py` + `art/v2/sources/guardian_v2.blend` + `guardian.glb` (13.254 tris, **24 ossos**, **14 animações**, PBR CC0, renders em `docs/validation/os-tvx-002/renders/guardian_*.jpg`) |
| **NC-002** | Crítica | Reaproveitamento excessivo de Iara, Portal, Beija-luz e Floresta | EP-02 | RECONSTRUÍDO (`AGUARDANDO PO`) | 8 GLBs core reconstruídos em `art/v2/` (87.508 tris totais, 36 clips) + 3 assets botânicos PBR CC0 otimizados (`anthurium_botany_01.glb`, `calathea_orbifolia_01.glb`, `dead_tree_trunk.glb`) + `.blend` editáveis em `art/v2/sources/` |
| **NC-003** | Crítica | Combate baseado em questionários (`BattleScreen.tsx`) | EP-03 | RECONSTRUÍDO (`AGUARDANDO PO`) | `src/game/combatEngine.ts` + `src/game/guardianAI.ts`: combate 100% em tempo real com combo de 3 golpes, *Pulso das Águas* (`Q`), esquiva com *i-frames*, escudo de raízes, 2 fases autônomas do Guardião e purificação sem pop-up de perguntas |
| **NC-004** | Alta | Câmera fixa orientada ao portal (`Forest3D.tsx`) | EP-03 | RECONSTRUÍDO (`AGUARDANDO PO`) | `src/game/cameraController.ts`: câmera orbital livre 360° (mouse/arraste, toque, Gamepad, zoom, anti-oclusão, lock-on `Tab`, sensibilidade ajustável e redução de movimento) |
| **NC-005** | Alta | Controlador simplificado só X/Z (`Arena3DPreview.tsx`) | EP-03 | RECONSTRUÍDO (`AGUARDANDO PO`) | `src/game/characterController.ts` + `src/game/physicsSystem.ts`: aceleração, inércia, gravidade, terreno contínuo `sampleTerrainHeight`, salto (`Espaço`) com *coyote time* e *jump buffer*, esquiva direcional (`Shift`) e 14 estados de animação |
| **NC-006** | Alta | Conversão forçada para Lambert e sombras desabilitadas | EP-04 | RECONSTRUÍDO (`AGUARDANDO PO`) | `src/game/graphicsProfiles.ts` + `src/components/Forest3D.tsx`: 3 perfis gráficos (`Econômico`, `Equilibrado`, `Cinematográfico`), `MeshStandardMaterial` PBR preservado e sombras `PCFSoftShadowMap` reais ativas por padrão no `Equilibrado` (troca em tempo real sem perda de contexto WebGL) |
| **NC-007** | Alta | Homologação só percorre trilha de respostas | EP-05 | RECONSTRUÍDO (`AGUARDANDO PO`) | `scripts/test-core-systems.mjs` (7/7 PASS), `scripts/validate-forest-v2-assets.mjs` (PASS), `scripts/qa-os-tvx-002.py`, 10 renders Cycles, 11 screenshots reais, painel comparativo `comparativo-antes-depois.jpg` e vídeo real `gameplay-floresta-brasil-v2.mp4` |
| **NC-008** | Alta | HUD com aparência de painel web administrativo | EP-04 | RECONSTRUÍDO (`AGUARDANDO PO`) | `src/components/GameHUD.tsx`: HUD minimalista diegético de jogo (barras orgânicas, bússola superior, medalhões de habilidade, barra de chefe + escudo, menu sob demanda `Esc`/`J`, responsivo em 390×844) |
| **NC-009** | Média | Empacotamento dependente de Node 22 pré-instalado / inacessível | EP-05 | RECONSTRUÍDO (`BLK-005` / `AGUARDANDO PO`) | `TerraVox-Windows.zip` (`157 MB`, self-contained com Node.js v22.14.0 MIT embarcado), `TerraVox-Offline.zip` (`127 MB`) e `TerraVox-Source.zip` (`113 MB`) gerados e testados em `dist-package/`; upload em `uploads.github.com` bloqueado por `HTTP 401` do proxy OAuth (`BLK-005`), com fonte+evidências+vídeo acessíveis na branch V2 e geração determinística via `npm run package:offline` |
| **NC-010** | Média | Inconsistência documental 150 XP / 40 moedas vs saldo 50 moedas | EP-01 | RESOLVIDA (`AGUARDANDO PO`) | Confirmado em `src/App.tsx` (`emptyProfile()` inicia com `10 moedas`) + `+40 moedas` na primeira conclusão do Brasil = `50 moedas` e `150 XP`, testado em `test-core-systems.mjs` e `qa-os-tvx-002.py` |

---

## Épico EP-01 — Governança, Direção Artística e Arquitetura (GATE 01)

- **US-01.1 (P0) — Governança e preservação da entrega anterior:**
  - `T-01.1.1`: Criar branch `work/antigravity-terravox-art-gameplay-v2` a partir de `3abf58d` preservando `work/antigravity-terravox-game`. **Estado:** CONCLUÍDA.
  - `T-01.1.2`: Instalar `ffmpeg 6.1.1` e auditar capacidade real (Blender 4.0.2, Poly Haven CC0, Chrome/Playwright, hardware). **Estado:** CONCLUÍDA.
- **US-01.2 (P0) — Art Bible e Especificações V2:**
  - `T-01.2.1`: Gerar artes conceituais originais (`docs/art-bible/concepts/`) e redigir `ART-BIBLE-TERRAVOX.md`. **Estado:** CONCLUÍDA.
  - `T-01.2.2`: Redigir `SPEC-ART-DIRECTION-V2.md`, `SPEC-GAMEPLAY-V2.md`, `SPEC-COMBAT-V2.md`, `SPEC-CHARACTER-CONTROLLER-V2.md`, `SPEC-CAMERA-V2.md`, `SPEC-WORLD-DESIGN-V2.md`. **Estado:** CONCLUÍDA.
  - **Status GATE 01:** **`AGUARDANDO HOMOLOGAÇÃO DO PRODUCT OWNER`**.

## Épico EP-02 — Reconstrução Artística 3D & Pipeline PBR CC0 (GATE 02)

- **US-02.1 (P0) — Catálogo PBR CC0 auditado (Poly Haven):**
  - `T-02.1.1`: `scripts/fetch-polyhaven-cc0.mjs` + `art/v2/optimize_cc0_nature.py` + `public/assets/forest-v2/cc0/manifest.json` (7 conjuntos de texturas PBR CC0-1.0 + 3 modelos naturais otimizados). **Estado:** CONCLUÍDA.
- **US-02.2 (P0) — Reconstrução da Personagem Iara (NC-002):**
  - `T-02.2.1`: `art/v2/build_iara_v2.py` → `explorer.glb` (12.092 tris, 28 ossos, 13 materiais PBR, 14 animações) + `art/v2/sources/iara_v2.blend`, revisada visualmente em 2 ciclos Cycles (rosto, olhos 3D com pálpebras, cabelo aberto/nuca, túnica PBR, cajado). **Estado:** CONCLUÍDA.
- **US-02.3 (P0) — Reconstrução do Guardião das Raízes (NC-001):**
  - `T-02.3.1`: `art/v2/build_guardian_v2.py` → `guardian.glb` (13.254 tris, 24 ossos, 8 materiais PBR, 14 animações) + `art/v2/sources/guardian_v2.blend`, revisado visualmente em Cycles. **Estado:** CONCLUÍDA.
- **US-02.4 (P0) — Reconstrução do Beija-luz, Portal das Águas, Marcos, Nascente e Floresta (NC-002):**
  - `T-02.4.1`: `art/v2/build_spirit_v2.py` → `spirit.glb` (2.352 tris, 10 ossos, 6 animações) + `spirit_v2.blend`. **Estado:** CONCLUÍDA.
  - `T-02.4.2`: `art/v2/build_portal_props_v2.py` → `portal.glb` (8.188 tris), `shrine.glb` (914 tris), `spring.glb` (5.072 tris), `relic.glb` (620 tris) + `.blend`. **Estado:** CONCLUÍDA.
  - `T-02.4.3`: `art/v2/build_forest_v2.py` → `environment.glb` (45.016 tris, terreno multi-altura sincronizado com `sampleTerrainHeight`, montanhas 3D sem plano de fundo artificial). **Estado:** CONCLUÍDA.
  - `T-02.4.4`: 10 renders de inspeção em estúdio (`docs/validation/os-tvx-002/renders/`) + `validate-forest-v2-assets.mjs` (`FOREST_V2_ASSETS_PASS`). **Estado:** CONCLUÍDA.
  - **Status GATE 02:** **`AGUARDANDO HOMOLOGAÇÃO DO PRODUCT OWNER`**.

## Épico EP-03 — Arquitetura Modular de Gameplay, Câmera 360°, Controlador & Combate Real (GATE 03)

- **US-03.1 (P0) — Física, Terreno e Controlador do Personagem (NC-005):**
  - `T-03.1.1`: `src/game/types.ts`, `worldData.ts`, `physicsSystem.ts`, `characterController.ts`, `animationController.ts`. **Estado:** CONCLUÍDA.
- **US-03.2 (P0) — Câmera Livre 360° (NC-004):**
  - `T-03.2.1`: `src/game/cameraController.ts` (mouse, toque, Gamepad, zoom, anti-oclusão, lock-on `Tab`, sensibilidade, redução de movimento). **Estado:** CONCLUÍDA.
- **US-03.3 (P0) — Combate em Tempo Real & IA Autônoma do Guardião + Beija-luz (NC-003):**
  - `T-03.3.1`: `src/game/combatEngine.ts`, `guardianAI.ts` (2 fases distintas), `companionAI.ts`, `learningSystem.ts` (Nascente + 3 pistas + desbloqueio do *Pulso das Águas* + 3 Marcos opcionais + 5 Sementes). **Estado:** CONCLUÍDA.
  - **Status GATE 03:** **`AGUARDANDO HOMOLOGAÇÃO DO PRODUCT OWNER`**.

## Épico EP-04 — Visual PBR, Perfis Gráficos, HUD de Jogo, Áudio & Persistência V3 (GATE 02/03)

- **US-04.1 (P0) — 3 Perfis Gráficos & Renderização PBR com Sombras Reais (NC-006):**
  - `T-04.1.1`: `src/game/graphicsProfiles.ts` + reconstrução de `Forest3D.tsx`, `ForestCinematicAssets.tsx` e `ForestMagicFX.tsx` com troca dinâmica sem perda de contexto WebGL. **Estado:** CONCLUÍDA.
- **US-04.2 (P0) — HUD Minimalista de Jogo (NC-008):**
  - `T-04.2.1`: `src/components/GameHUD.tsx` (barras orgânicas, bússola, medalhões, barra do chefe + escudo, pausa/diário sob demanda, responsivo mobile 390×844). **Estado:** CONCLUÍDA.
- **US-04.3 (P1) — Áudio Sensorial & Persistência Schema v3:**
  - `T-04.3.1`: `src/lib/forestAudio.ts` (passos por superfície `dirt`/`grass`/`stone`/`water`/`wood`, combate, purificação) + `src/lib/progressRepository.ts` (Schema v3 com migração v1/v2 e recuperação de corrupção). **Estado:** CONCLUÍDA.

## Épico EP-05 — Testes, Vídeos Reais, Empacotamento Distribuível & Homologação (GATE 04)

- **US-05.1 (P0) — Suíte de Testes, Evidências & Vídeo Real (NC-007):**
  - `T-05.1.1`: `npm run lint` (0 erros), `npm run test:core` (7/7 PASS), `validate-forest-v2-assets.mjs` (PASS), `smoke-local-build.mjs` (PASS), `smoke-offline-package.mjs` (PASS). **Estado:** CONCLUÍDA.
  - `T-05.1.2`: `scripts/qa-os-tvx-002.py` + `scripts/make-before-after.py` gerando 11 screenshots reais, painel comparativo `comparativo-antes-depois.jpg` e vídeo real `gameplay-floresta-brasil-v2.mp4` (5,0 MB H.264). **Estado:** CONCLUÍDA.
- **US-05.2 (P1) — Empacotamento Acessível & Self-Contained Windows (NC-009):**
  - `T-05.2.1`: Gerados e validados `TerraVox-Windows.zip` (`157 MB`, self-contained com Node.js v22.14.0 MIT), `TerraVox-Offline.zip` (`127 MB`) e `TerraVox-Source.zip` (`113 MB`) em `dist-package/` + documentação integral atualizada (`MANUAL-INSTALACAO.md`, `RELATORIO-TECNICO.md`, `RELATORIO-HOMOLOGACAO.md`, `INVENTARIO-ASSETS.md`). **Estado:** CONCLUÍDA TECNICAMENTE (pendente validação física Windows/GPU `BLK-002` e upload de binários >100 MB em `uploads.github.com` `BLK-005`).
  - **Status GATE 04:** **`AGUARDANDO HOMOLOGAÇÃO DO PRODUCT OWNER`**.
