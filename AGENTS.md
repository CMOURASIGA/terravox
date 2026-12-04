# AGENTS.md - TerraVox | Revisão de direção artística e governança

## Identidade e Governança

Esta branch de trabalho (`work/terravox-art-direction-reset`) parte de `4c58da7` (V3 RC1) e segue a **OS-TVX-004**. Preserve integralmente a V3, a **Iara PoC v2 (`5f22557`, aprovada como base)**, o **Beija-luz (`52a9a87`, aprovado como base)**, a **Floresta do Brasil v5 / Guardião das Raízes v5 (`a8eda5a`)** e a **Fase 2 — Lote 1 (`dde8f67`: México, Egito e Japão, APROVADO pelo PO como base artística — não reconstruir os 4 territórios já entregues)**. A direção artística normativa vigente está em `ART-BIBLE-TERRAVOX.md` + 10 imagens de referência originais do PO. **Fase 0 aprovada pelo PO**; **Fundação Modular + Níveis 2 a 5 (16 territórios — opção 2) autorizados em execução contínua** (sem aprovação intermediária entre níveis); **Níveis 6–10 (20 territórios) NÃO autorizados** — aguardam nova autorização do PO; **Fases 3–5 aguardam nova autorização explícita do PO**.

- **Repositório principal:** `https://github.com/CMOURASIGA/terravox`
- **Referência de qualidade artística:** *Kena: Bridge of Spirits* (`https://www.emberlab.com/`) + 10 imagens de referência anexadas pelo Product Owner — preservando 100% da identidade original brasileira do TerraVox.
- **Única direção artística vigente:** [ART-BIBLE-TERRAVOX.md](./ART-BIBLE-TERRAVOX.md). Ignorar instruções estéticas conflitantes em registros históricos e comentários de código. Escolha livre de ferramenta/metodologia, sem novos custos.

## Regras Invioláveis

1. **Nunca** alterar `main`, `develop`, `work/antigravity-terravox-game` (`3abf58d`), `work/antigravity-terravox-art-gameplay-v2` (`b642f36`) ou `work/antigravity-terravox-production-v3` (`4c58da7`).
2. **Nunca** realizar merge ou publicação em produção sem autorização explícita do Product Owner.
3. **Nunca** contratar ou utilizar serviços pagos.
4. **Nunca** substituir assets definitivos por formas geométricas simplificadas ou protótipos.
5. **Nunca** reintroduzir o botão público `"Explorar laboratório 3D"` nem a rota pública `'ARENA_3D'` na interface do jogador.
6. **Nunca** declarar aprovação artística ou funcional sem o PO. Situação atual (OS-TVX-004): **Fase 0 aprovada**; **Iara PoC v2 (`5f22557`) e Beija-luz (`52a9a87`) aprovados como base**; **Nível 1 completo entregue e aprovado como base artística** (`a8eda5a` Brasil + `dde8f67` México, Egito e Japão — não reconstruir); **Fundação Modular + Níveis 2 a 5 (16 territórios — opção 2) autorizados em execução contínua** (sem aprovação intermediária entre níveis); **Níveis 6–10 (20 territórios) NÃO autorizados** — aguardam nova autorização do PO; Gates 01–05 e NCs (`NC-V3-001` a `NC-V3-005`, `BLK-002`) abertos.
7. **Nunca** confundir arte conceitual (IA) com renders/screenshots reais do jogo, nem extrapolar FPS de GPU física a partir de renderização por software (SwiftShader).
8. **Nunca** degradar permanentemente materiais PBR (`MeshStandardMaterial`) ou sombras reais — manter sempre os 3 perfis gráficos (`Econômico`, `Equilibrado`, `Cinematográfico`).
9. Produção não pode expor ganchos de QA nem com parâmetros de URL (`NC-V3-001`), além de campanha natural (`NC-V3-002`), distribuição (`NC-V3-003`), validação real de corrida (`NC-V3-004`) e contextualização centralizada das mensagens de gameplay por território ativo (`NC-V3-005`) — correção integral programada para a **Fase 3 (Estabilização)** após aprovação da Fase 2.
10. Preservar integralmente os **10 níveis, 40 territórios canônicos, Passaporte, Perfil, Persistência offline (Schema v4 com migração v1/v2/v3) e operação 100% offline**.

## Arquitetura funcional existente V3 (não prescreve desenho visual) (40 Territórios Unificados)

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
- **Inventário técnico existente (não normativo para estética):** assets GLB atuais, scripts `art/v2/`, `art/v3/`, fontes e texturas podem servir de referência de integração, não de modelo artístico. Não executar geradores antigos para a nova prova salvo justificativa e resultado adequado.

## Documentação Obrigatória Sincronizada (20 Documentos)

- Governança e Visão: `AGENTS.md`, `ART-BIBLE-TERRAVOX.md`, `WORLD-BUILDING-TERRAVOX.md`, `TERRITORY-FRAMEWORK.md`, `TERRITORY-ART-MATRIX.md`, `RELATORIO-GAP-ARTISTICO-V3.md`
- Continuidade e Gestão: `BACKLOG.md`, `CHECKPOINT.md`, `BLOQUEIOS.md`, `STATUS-DESENVOLVIMENTO.md`
- Engenharia, Assets e Qualidade: `INVENTARIO-ASSETS.md`, `MATRIZ-HOMOLOGACAO-40-TERRITORIOS.md`, `RELATORIO-HOMOLOGACAO.md`, `RELATORIO-TECNICO.md`, `RELATORIO-PERFORMANCE.md`
- Operação e Produção: `MANUAL-INSTALACAO.md`, `MANUAL-JOGADOR.md`, `CHECKLIST-PRODUCAO.md`, `PLANO-ROLLBACK.md`, `RELEASE-NOTES.md`
