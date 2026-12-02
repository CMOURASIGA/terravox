# AGENTS.md — TerraVox (Floresta do Brasil 3D)

## Identidade e Responsabilidade

Este arquivo orienta agentes autônomos e desenvolvedores na continuidade do projeto **TerraVox** (branch `work/antigravity-terravox-game`, derivada de `develop`).

- **Repositório principal:** `https://github.com/CMOURASIGA/terravox`
- **Pipeline Blender:** `https://github.com/CMOURASIGA/terravox-blender-mcp` (e scripts locais em `art/igarape/` + `blender-mcp/`)
- **Referência de qualidade artística:** *Kena: Bridge of Spirits* — preservando integralmente a identidade original do TerraVox (Cartógrafa Iara, Beija-luz, Mata Atlântica, Guardião das Raízes, Marcos do Saber, Portal das Águas).

## Regras Invioláveis

1. **Nunca** alterar a branch `main` nem realizar merge na `develop`.
2. **Nunca** publicar em produção nem usar serviços pagos.
3. **Nunca** reconstruir o projeto do zero; preservar os 10 níveis, 40 territórios, passaporte, perfil e pipeline de perguntas (`src/lib/questionSource.ts`).
4. **Nunca** substituir assets 3D definitivos por elementos geométricos provisórios.
5. **Nunca** declarar funcionalidades aprovadas sem testes reais executados e evidenciados.
6. Manter compatibilidade com os scripts de gate existentes:
   - `node scripts/validate-forest-v2-assets.mjs`
   - `npm run lint`
   - `npm run build`
   - `node scripts/smoke-local-build.mjs`
   - `node scripts/smoke-offline-package.mjs`
   - `python3 scripts/test-forest-browser.py` (modo livre e `--mission`)

## Arquitetura do Vertical Slice 3D (Floresta do Brasil)

- **Entrada e Fluxo:** `src/App.tsx`, `src/components/MapScreen.tsx`, `src/components/PassportScreen.tsx`
- **Persistência Versionada:** `src/lib/progressRepository.ts`
- **Áudio Procedural Offline (Web Audio API):** `src/lib/forestAudio.ts`
- **Campanha e Combate Educacional:** `src/components/BattleScreen.tsx`, `src/lib/brazilTrailQuestions.ts`, `src/lib/questionSource.ts`
- **Controlador 3D, HUD, Magia e Pausa:** `src/components/Arena3DPreview.tsx`
- **Cena 3D, Iluminação, Atmosfera e Câmera:** `src/components/Forest3D.tsx`, `src/components/ForestCinematicAssets.tsx`, `src/components/ForestMagicFX.tsx`, `src/components/PortalLight.tsx`
- **Pipeline 3D Blender:** `art/igarape/build.py`, `art/igarape/build_brazil_props.py`, `art/igarape/soil.py`
- **Assets GLB/Texturas:** `public/assets/forest-v2/`

## Arquivos de Continuidade Obrigatórios

Manter sempre sincronizados a cada marco:
- `AGENTS.md`
- `BACKLOG.md`
- `CHECKPOINT.md`
- `BLOQUEIOS.md`
- `STATUS-DESENVOLVIMENTO.md`
- `RELATORIO-HOMOLOGACAO.md`
- `INVENTARIO-ASSETS.md`
