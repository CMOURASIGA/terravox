# AGENTS.md — TerraVox (OS-TVX-003 — Versão 3.0 Release Candidate)

## Identidade e Governança

Este arquivo orienta agentes autônomos e desenvolvedores na manutenção e evolução do **TerraVox** sob a ordem de serviço **OS-TVX-003** na branch `work/antigravity-terravox-production-v3`, derivada integralmente do commit `b642f36` (`work/antigravity-terravox-art-gameplay-v2`), preservando também a entrega V1 (`work/antigravity-terravox-game`, commit `3abf58d`).

- **Repositório principal:** `https://github.com/CMOURASIGA/terravox`
- **Pipeline Blender:** `https://github.com/CMOURASIGA/terravox-blender-mcp`
- **Referência de qualidade artística:** *Kena: Bridge of Spirits* (`https://www.emberlab.com/`) + 10 imagens de referência anexadas pelo Product Owner — preservando 100% da identidade original brasileira do TerraVox.
- **Art Bible Oficial:** [`ART-BIBLE-TERRAVOX.md`](./ART-BIBLE-TERRAVOX.md)

## Regras Invioláveis

1. **Nunca** alterar `main`, `develop`, `work/antigravity-terravox-game` (`3abf58d`) ou `work/antigravity-terravox-art-gameplay-v2` (`b642f36`).
2. **Nunca** realizar merge ou publicação em produção sem autorização explícita do Product Owner.
3. **Nunca** contratar ou utilizar serviços pagos.
4. **Nunca** substituir assets definitivos por formas geométricas simplificadas ou protótipos.
5. **Nunca** reintroduzir o botão público `"Explorar laboratório 3D"` nem a rota pública `'ARENA_3D'` na interface do jogador.
6. **Nunca** declarar aprovação artística ou funcional sem homologação explícita do Product Owner — todos os Gates (`GATE 01` a `GATE 05`) permanecem como `AGUARDANDO HOMOLOGAÇÃO DO PRODUCT OWNER`.
7. **Nunca** confundir arte conceitual (IA) com renders/screenshots reais do jogo, nem extrapolar FPS de GPU física a partir de renderização por software (SwiftShader).
8. **Nunca** degradar permanentemente materiais PBR (`MeshStandardMaterial`) ou sombras reais — manter sempre os 3 perfis gráficos (`Econômico`, `Equilibrado`, `Cinematográfico`).
9. **Nunca** expor ganchos de debug (`window.__terravoxV2`) em produção sem `?qa=1` ou modo `DEV`.
10. Preservar integralmente os **10 níveis, 40 territórios canônicos, Passaporte, Perfil, Persistência offline (Schema v4 com migração v1/v2/v3) e operação 100% offline**.

## Arquitetura Modular V3 (40 Territórios Unificados)

- **Catálogo & Framework de Territórios:** `src/game/territories/`
  - `types.ts`: contrato `TerritoryManifest` (bioma, iluminação, terreno, física especial, kit 3D, arquétipo de Guardião, 3 pistas, 3 santuários offline, 5 relíquias, áudio, recompensas).
  - `terrainMath.ts`: amostrador determinístico compartilhado entre física e malha 3D (fórmula exata 1:1 da Floresta do Brasil + terreno paramétrico para territórios 2–40).
  - `levels1to5.ts` & `levels6to10.ts` & `catalog.ts`: catálogo completo dos 40 territórios (120 pistas, 120 desafios de santuário 100% offline, 200 relíquias, 40 Guardiões temáticos, culminando no `templodosaber`).
- **Simulação Pura (desacoplada de React/WebGL):** `src/game/`
  - `types.ts`, `graphicsProfiles.ts`, `worldData.ts` (`setActiveTerritory`), `physicsSystem.ts`, `characterController.ts` (`standard`, `underwater`, `low_gravity`, `icy`), `cameraController.ts`, `combatEngine.ts`, `guardianAI.ts`, `companionAI.ts`, `learningSystem.ts`, `animationController.ts`.
- **Renderização 3D & Cena Unificada:**
  - `src/components/Forest3D.tsx`, `ForestCinematicAssets.tsx` (`InstancedBotanicalSpecies` com `THREE.InstancedMesh`, carregamento sob demanda de arquétipos de Guardião e kits de bioma, `ParametricTerritoryTerrain`, `TerritorySignatureLandmarks`), `ForestMagicFX.tsx`, `PortalLight.tsx`, `Arena3DPreview.tsx`, `BattleScreen.tsx`.
- **Interface & Persistência:**
  - `src/App.tsx`, `src/components/MapScreen.tsx` (seletor de capítulos 1..10, contador global `X/40`), `src/components/GameHUD.tsx`, `src/components/PassportScreen.tsx`, `src/lib/forestAudio.ts`, `src/lib/progressRepository.ts` (**Schema v4**).
- **Pipeline Artístico Blender 4.0.2 & CC0:**
  - `art/v3/` (`common_v3.py`, `build_iara_v3.py`, `build_spirit_v3.py`, `build_guardians_family_v3.py`, `build_biome_kits_v3.py`, `optimize_forest_and_props_v3.py`, `render_gate01_studio_v3.py`, `art/v3/sources/*.blend`)
  - Assets finais servidos offline: `public/assets/forest-v2/` (core otimizado + CC0 Poly Haven) e `public/assets/v3/` (`guardians/*.glb`, `biomes/*.glb`).

## Documentação Obrigatória Sincronizada (20 Documentos)

- Governança e Visão: `AGENTS.md`, `ART-BIBLE-TERRAVOX.md`, `WORLD-BUILDING-TERRAVOX.md`, `TERRITORY-FRAMEWORK.md`, `TERRITORY-ART-MATRIX.md`, `RELATORIO-GAP-ARTISTICO-V3.md`
- Continuidade e Gestão: `BACKLOG.md`, `CHECKPOINT.md`, `BLOQUEIOS.md`, `STATUS-DESENVOLVIMENTO.md`
- Engenharia, Assets e Qualidade: `INVENTARIO-ASSETS.md`, `MATRIZ-HOMOLOGACAO-40-TERRITORIOS.md`, `RELATORIO-HOMOLOGACAO.md`, `RELATORIO-TECNICO.md`, `RELATORIO-PERFORMANCE.md`
- Operação e Produção: `MANUAL-INSTALACAO.md`, `MANUAL-JOGADOR.md`, `CHECKLIST-PRODUCAO.md`, `PLANO-ROLLBACK.md`, `RELEASE-NOTES.md`
