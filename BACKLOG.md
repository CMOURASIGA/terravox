# BACKLOG — TerraVox (OS-TVX-002 — Reconstrução Artística & Jogabilidade V2)

> **Branch:** `work/antigravity-terravox-art-gameplay-v2` (derivada de `3abf58d`)
> **Última atualização:** 2026-12-02 (Marco 1 — GATE 01 concluído tecnicamente, aguardando PO)

---

## Matriz de Não Conformidades da Auditoria Anterior (NC-001 a NC-010)

| ID | Severidade | Descrição Resumida | Épico Vinculado | Estado | Evidência / Resolução |
|---|---|---|---|---|---|
| **NC-001** | Crítica | Guardião modular com 7 ossos (`build_brazil_props.py`) | EP-02 | EM EXECUÇÃO | Reconstrução orgânica em `art/v2/build_guardian_v2.py` (24 ossos, 14 clips, PBR CC0) |
| **NC-002** | Crítica | Reaproveitamento excessivo de Iara, Portal, Beija-luz e Floresta | EP-02 | EM EXECUÇÃO | Reconstrução integral em `art/v2/` + assets naturais PBR CC0 Poly Haven |
| **NC-003** | Crítica | Combate baseado em questionários (`BattleScreen.tsx`) | EP-03 | PLANEJADO | Novo `src/game/combatEngine.ts` + `guardianAI.ts` 100% em tempo real |
| **NC-004** | Alta | Câmera fixa orientada ao portal (`Forest3D.tsx`) | EP-03 | PLANEJADO | Nova `src/game/cameraController.ts` orbital 360° (mouse/toque/gamepad/lock-on) |
| **NC-005** | Alta | Controlador simplificado só X/Z (`Arena3DPreview.tsx`) | EP-03 | PLANEJADO | Novo `src/game/characterController.ts` + `physicsSystem.ts` (salto, esquiva, gravidade, terreno) |
| **NC-006** | Alta | Conversão forçada para Lambert e sombras desabilitadas | EP-04 | PLANEJADO | 3 perfis gráficos (`Econômico`, `Equilibrado`, `Cinematográfico`) com PBR e sombras reais |
| **NC-007** | Alta | Homologação só percorre trilha de respostas | EP-05 | PLANEJADO | Nova suíte `qa-os-tvx-002.py` + vídeos reais (19 itens) + renders de inspeção |
| **NC-008** | Alta | HUD com aparência de painel web administrativo | EP-04 | PLANEJADO | Novo `src/components/GameHUD.tsx` minimalista diegético (90%+ tela limpa) |
| **NC-009** | Média | Empacotamento dependente de Node 22 pré-instalado / inacessível | EP-05 | PLANEJADO | `TerraVox-Windows.zip` com runtime Node portátil MIT + `TerraVox-Offline.zip` + `TerraVox-Source.zip` |
| **NC-010** | Média | Inconsistência documental 150 XP / 40 moedas vs saldo 50 moedas | EP-01 | RESOLVIDA (DOC) | Confirmado: novo perfil inicia com `10 moedas` (`emptyProfile`) + `+40 moedas` de recompensa = `50 moedas` (`SPEC-GAMEPLAY-V2.md`) |

---

## Épico EP-01 — Governança, Direção Artística e Arquitetura (GATE 01)

- **US-01.1 (P0) — Governança e preservação da entrega anterior:**
  - `T-01.1.1`: Criar branch `work/antigravity-terravox-art-gameplay-v2` a partir de `3abf58d` preservando `work/antigravity-terravox-game`. **Estado:** CONCLUÍDA.
  - `T-01.1.2`: Instalar `ffmpeg` e auditar capacidade real (Blender 4.0.2, Poly Haven CC0, Chrome/Playwright, hardware). **Estado:** CONCLUÍDA.
- **US-01.2 (P0) — Art Bible e Especificações V2:**
  - `T-01.2.1`: Gerar artes conceituais originais (`docs/art-bible/concepts/`) e redigir `ART-BIBLE-TERRAVOX.md`. **Estado:** CONCLUÍDA (`AGUARDANDO HOMOLOGAÇÃO DO PRODUCT OWNER`).
  - `T-01.2.2`: Redigir `SPEC-ART-DIRECTION-V2.md` (avaliação tecnológica Three.js vs Godot vs Babylon + capacidade artística), `SPEC-GAMEPLAY-V2.md`, `SPEC-COMBAT-V2.md`, `SPEC-CHARACTER-CONTROLLER-V2.md`, `SPEC-CAMERA-V2.md`, `SPEC-WORLD-DESIGN-V2.md`. **Estado:** CONCLUÍDA.
  - **Critério de Aceite GATE 01:** Todos os documentos e referências conceituais versionados; status `AGUARDANDO HOMOLOGAÇÃO DO PRODUCT OWNER`.

## Épico EP-02 — Reconstrução Artística 3D & Pipeline PBR CC0 (GATE 02)

- **US-02.1 (P0) — Catálogo PBR CC0 auditado (Poly Haven):**
  - `T-02.1.1`: Criar `scripts/fetch-polyhaven-cc0.mjs` baixando texturas PBR (casca, granito, solo, couro, tecido) e modelos naturais CC0 (`jacaranda_tree`, `island_tree_01`, `anthurium_botany_01`, `calathea_orbifolia_01`, `dead_tree_trunk`) com manifesto legal completo. **Estado:** PRÓXIMA ATIVIDADE.
- **US-02.2 (P0) — Reconstrução da Personagem Iara (NC-002):**
  - `T-02.2.1`: Criar `art/v2/build_iara_v2.py` (anatomia orgânica estilizada, rosto esculpido com olhos 3D, trança, túnica PBR, bolsa/bússola/botas, cajado orgânico, 28 ossos, 14 animações obrigatórias, `.blend` fonte + `explorer.glb`). **Estado:** PENDENTE.
- **US-02.3 (P0) — Reconstrução do Guardião das Raízes (NC-001):**
  - `T-02.3.1`: Criar `art/v2/build_guardian_v2.py` (raízes entrelaçadas orgânicas, ombros de granito musgoso com bromélias/samambaias, máscara rúnica esculpida, 24 ossos, 14 animações obrigatórias, `.blend` fonte + `guardian.glb`). **Estado:** PENDENTE.
- **US-02.4 (P0) — Reconstrução do Beija-luz, Portal das Águas, Marcos, Nascente e Floresta (NC-002):**
  - `T-02.4.1`: Criar `art/v2/build_spirit_v2.py` (10 ossos, 6 animações, cauda em fitas) → `spirit.glb`. **Estado:** PENDENTE.
  - `T-02.4.2`: Criar `art/v2/build_portal_props_v2.py` (Portal monolítico erodido com raízes/cascata, Marcos do Saber ancestrais, Nascente Comprometida, Sementes de Luz). **Estado:** PENDENTE.
  - `T-02.4.3`: Criar `art/v2/build_forest_v2.py` (terreno multi-altura, riacho/cachoeira, caminhos secundários, Mirante, Ruínas, Arena circular, horizonte 3D real sem parede plana). **Estado:** PENDENTE.
  - `T-02.4.4`: Renderizar galeria de inspeção de estúdio (`docs/validation/os-tvx-002/renders/`) e validar todos os assets. **Estado:** PENDENTE.

## Épico EP-03 — Arquitetura Modular de Gameplay, Câmera 360°, Controlador & Combate Real (GATE 03)

- **US-03.1 (P0) — Física, Terreno e Controlador do Personagem (NC-005):**
  - `T-03.1.1`: Implementar `src/game/types.ts`, `worldData.ts`, `physicsSystem.ts`, `characterController.ts`, `animationController.ts`. **Estado:** PENDENTE.
- **US-03.2 (P0) — Câmera Livre 360° (NC-004):**
  - `T-03.2.1`: Implementar `src/game/cameraController.ts` (mouse, toque, Gamepad, zoom, anti-oclusão, lock-on, sensibilidade, redução de movimento). **Estado:** PENDENTE.
- **US-03.3 (P0) — Combate em Tempo Real & IA Autônoma do Guardião + Beija-luz (NC-003):**
  - `T-03.3.1`: Implementar `src/game/combatEngine.ts`, `guardianAI.ts` (2 fases distintas), `companionAI.ts`, `learningSystem.ts` (Nascente + 3 pistas + desbloqueio do *Pulso das Águas* + 3 Marcos opcionais + 5 Sementes). **Estado:** PENDENTE.

## Épico EP-04 — Visual PBR, Perfis Gráficos, HUD de Jogo, Áudio & Persistência V3 (GATE 02/03)

- **US-04.1 (P0) — 3 Perfis Gráficos & Renderização PBR com Sombras Reais (NC-006):**
  - `T-04.1.1`: Implementar `src/game/graphicsProfiles.ts` e reconstruir `Forest3D.tsx`, `ForestCinematicAssets.tsx`, `ForestMagicFX.tsx` com PBR preservado e sombras reais no Equilibrado/Cinematográfico. **Estado:** PENDENTE.
- **US-04.2 (P0) — HUD Minimalista de Jogo (NC-008):**
  - `T-04.2.1`: Implementar `src/components/GameHUD.tsx` (barras orgânicas, bússola, medalhões de habilidade, barra do chefe, menu sob demanda `Esc`/`J`). **Estado:** PENDENTE.
- **US-04.3 (P1) — Áudio Sensorial & Persistência Schema v3:**
  - `T-04.3.1`: Evoluir `src/lib/forestAudio.ts` (passos por superfície, combate, água espacial, fases do Guardião) e `src/lib/progressRepository.ts` (v3 com migração v1/v2 e recuperação de corrupção). **Estado:** PENDENTE.

## Épico EP-05 — Testes, Vídeos Reais, Empacotamento Distribuível & Homologação (GATE 04)

- **US-05.1 (P0) — Suíte de Testes & Vídeos Reais (NC-007):**
  - `T-05.1.1`: Expandir `scripts/test-core-systems.mjs`, `smoke-local-build.mjs`, `validate-forest-v2-assets.mjs`. **Estado:** PENDENTE.
  - `T-05.1.2`: Criar `scripts/qa-os-tvx-002.py` gerando screenshots reais (incluindo comparativo Antes vs Depois) e gravações reais em vídeo (`.webm`/`.mp4`) cobrindo os 19 itens da seção 29. **Estado:** PENDENTE.
- **US-05.2 (P1) — Empacotamento Acessível & Self-Contained Windows (NC-009):**
  - `T-05.2.1`: Gerar `TerraVox-Source.zip`, `TerraVox-Offline.zip` e `TerraVox-Windows.zip` (com runtime Node portátil MIT incorporado) e disponibilizar artefatos acessíveis para download + documentação final. **Estado:** PENDENTE.
