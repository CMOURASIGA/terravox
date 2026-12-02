# AGENTS.md — TerraVox (OS-TVX-002 — Reconstrução Artística e Jogabilidade V2)

## Identidade e Governança

Este arquivo orienta agentes autônomos e desenvolvedores na evolução do **TerraVox** sob a ordem de serviço prioritária **OS-TVX-002** na branch `work/antigravity-terravox-art-gameplay-v2` (derivada do commit de referência `3abf58d` da entrega anterior `work/antigravity-terravox-game`, integralmente preservada).

- **Repositório principal:** `https://github.com/CMOURASIGA/terravox`
- **Pipeline Blender:** `https://github.com/CMOURASIGA/terravox-blender-mcp`
- **Referência de qualidade artística:** *Kena: Bridge of Spirits* (`https://www.emberlab.com/`) — preservando 100% da identidade original brasileira do TerraVox.
- **Art Bible Oficial:** [`ART-BIBLE-TERRAVOX.md`](./ART-BIBLE-TERRAVOX.md)

## Regras Invioláveis

1. **Nunca** alterar `main`, `develop`, ou a branch anterior `work/antigravity-terravox-game` (`3abf58d`).
2. **Nunca** realizar merge sem autorização explícita do Product Owner.
3. **Nunca** publicar em produção nem usar serviços pagos.
4. **Nunca** substituir assets definitivos por formas geométricas simplificadas ou "bonecos modulares".
5. **Nunca** declarar aprovação artística sem homologação explícita do Product Owner — todo Gate alcançado deve ser marcado como `AGUARDANDO HOMOLOGAÇÃO DO PRODUCT OWNER`.
6. **Nunca** confundir arte conceitual (IA) com screenshots reais do gameplay.
7. **Nunca** degradar permanentemente materiais PBR (`MeshStandardMaterial`) ou sombras reais para compensar renderização por software — utilizar os 3 perfis gráficos (`Econômico`, `Equilibrado`, `Cinematográfico`).
8. Preservar os **10 níveis, 40 territórios, Passaporte, Perfil, Persistência offline e `questionSource.ts`** enquanto a Floresta do Brasil opera como experiência de referência 3D completa com combate em tempo real e aprendizagem integrada.

## Arquitetura Modular V2

- **Simulação Pura (desacoplada de React/WebGL):** `src/game/`
  - `types.ts`, `graphicsProfiles.ts`, `worldData.ts`, `physicsSystem.ts`, `characterController.ts`, `cameraController.ts`, `combatEngine.ts`, `guardianAI.ts`, `companionAI.ts`, `learningSystem.ts`, `animationController.ts`
- **Renderização 3D & Cena:** `src/components/Forest3D.tsx`, `ForestCinematicAssets.tsx`, `ForestMagicFX.tsx`, `PortalLight.tsx`, `Arena3DPreview.tsx`
- **Interface de Jogo (HUD Minimalista):** `src/components/GameHUD.tsx`
- **Áudio & Persistência:** `src/lib/forestAudio.ts`, `src/lib/progressRepository.ts` (Schema v3 com migração v1/v2)
- **Pipeline Artístico Blender 4.0.2 & CC0:** `art/v2/`, `scripts/fetch-polyhaven-cc0.mjs`, `public/assets/forest-v2/`

## Documentação Obrigatória Sincronizada

- `AGENTS.md`, `ART-BIBLE-TERRAVOX.md`, `SPEC-ART-DIRECTION-V2.md`, `SPEC-GAMEPLAY-V2.md`, `SPEC-COMBAT-V2.md`, `SPEC-CHARACTER-CONTROLLER-V2.md`, `SPEC-CAMERA-V2.md`, `SPEC-WORLD-DESIGN-V2.md`
- `BACKLOG.md`, `CHECKPOINT.md`, `BLOQUEIOS.md`, `STATUS-DESENVOLVIMENTO.md`, `RELATORIO-HOMOLOGACAO.md`, `INVENTARIO-ASSETS.md`, `RELATORIO-TECNICO.md`, `MANUAL-INSTALACAO.md`
