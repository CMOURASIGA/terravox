# CHECKPOINT.md — Estado de Continuidade

- **Data/Hora (UTC):** 2026-12-02
- **Branch de trabalho:** `work/antigravity-terravox-game`
- **Base:** `origin/develop` (`348568e`)
- **Fase atual:** Marco 1 concluído (Setup, auditoria, toolchain Blender 4.0.2 + Node 22 + Playwright validados); iniciando Marco 2 (Produção de assets 3D originais em Blender CLI).

## O que já foi verificado no baseline
- Repositórios acessíveis: `CMOURASIGA/terravox` (`develop`, `astra/game-experience`), `CMOURASIGA/terravox-blender-mcp`, `CMOURASIGA/terravox-b3-3-a-ci`.
- `node scripts/validate-forest-v2-assets.mjs` → `FOREST_V2_ASSETS_PASS`
- `npm run lint` → 0 erros
- `npm run build` → `dist/` e `dist/server.cjs` compilados
- `node scripts/smoke-local-build.mjs` → `"ok": true` (24 verificações aprovadas)
- Blender 4.0.2 instalado e funcional em modo headless (`blender -b`).

## Próximo passo imediato
1. Construir `art/igarape/build_brazil_props.py` e gerar `guardian.glb`, `shrine.glb` e `relic.glb` em Blender CLI.
2. Validar integridade GLB, animações e tamanho de arquivo.
3. Prosseguir para iluminação cinematográfica, efeitos mágicos, combate 3D com Guardião, áudio procedural e persistência versionada.
