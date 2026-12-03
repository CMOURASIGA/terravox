# Relatório Técnico, Funcional e de Assets — Fase 2 | Território 1: Vale do México (`mexico`)

- **Território:** Vale do México — Templos do Sol (`mexico`, Nível 1 · Ordem 2 · Planalto Mesoamericano)
- **Referência original do PO:** Ref 06 (`Screenshot_20261202_204411_ChatGPT.jpg`)
- **Branch / Status:** `work/terravox-art-direction-reset` · Validação interna técnica e artística **APROVADA** (aguardando homologação formal do PO)

## 1. Identidade Artística e Evolução (V3 → Fase 2)

- **Cenário (`MexicoValleyEnvironment`):** Substituição integral do plano verde/areia vertex-colored e blocos pretos da V3 por terreno contínuo 84×84 sincronizado 1:1 com `sampleTerritoryHeight(mexico)` (`mexico_terrain.glb`, `986 KB`), splat PBR fotogramétrico CC0 (`cobblestone_02` + `aerial_grass_rock` + `mossy_sandstone` + `brown_mud_leaves_01`), Grande Pirâmide Escalonada de Teotihuacán/El Castillo em arenito musgoso e frisos de terracota com glifos turquesa, Santuário Leste em terracota/jade (Ref 06), Templo Oeste, 8 estelas maias, Altar do Calendário Solar com cenote GLSL animado, agaves mesoamericanos (`mexico_agave.glb`), cúpula celeste turquesa-dourada e cordilheiras Sierra Madre em 2 camadas atmosféricas.
- **Guardião do Sol (`guardian-sunstone.glb`, `2,40 MB`):** Escultura anatômica contínua exclusiva (sem recolor nem blocos geométricos da V3) sobre base MPFB2 CC0-1.0 (`53 ossos`, `14 clipes`), pele em arenito mesoamericano com glifos jade, coroa-resplendor solar dourada com plumas curvas de Quetzal, ombreiras escalonadas de terracota, peitoral circular do Calendário Solar e Coração Solar Âmbar facetado (`Guardian_HeartCrystal`) + olhos incandescentes (`Guardian_EyesMask`).

## 2. Inventário de Assets e Licenças (100% Comercialmente Compatível / Gratuito)

| Asset / Recurso | Arquivo / Origem | Tamanho | Licença |
|---|---|---|---|
| Guardião do Sol v5 (3D + 53 ossos + 14 clipes) | `public/assets/v3/guardians/guardian-sunstone.glb` (base MPFB2 + escultura original) | 2,40 MB | CC0-1.0 + Autoral Original |
| Terreno Fotogramétrico do México | `public/assets/v3/biomes/mexico_terrain.glb` | 986 KB | CC0-1.0 + Autoral Original |
| Arquitetura Pirâmide, Santuário Terracota e Estelas | `public/assets/v3/biomes/mexico_pyramid.glb` | 1,15 MB | CC0-1.0 + Autoral Original |
| Agave Mesoamericano (instanciado) | `public/assets/v3/biomes/mexico_agave.glb` | 40 KB | Autoral Original |
| Texturas PBR `mossy_sandstone`, `red_sandstone_tiles`, `cobblestone_02`, `aerial_grass_rock`, `brown_mud_leaves_01` | Poly Haven (embutidas nos GLBs) | 1K PBR | CC0-1.0 |
| Flora e Falésias CC0 reaproveitadas tecnicamente | `cc0_cliff_01/02`, `cc0_island_tree`, `cc0_moss_rock`, `cc0_shrub`, `palm`, `fern_02` | Compartilhados | CC0-1.0 + Autoral Original |

## 3. Validação Técnica e Funcional (WebGL2 — Perfil `Equilibrado`)

- **Draw Calls / Triângulos:** Clareira `222` draw calls (`550.774` tris); Arena `160` draw calls (`522.288` tris); `shadowsEnabled: true`.
- **Erros em execução offline (`node dist/server.cjs`):** `0` erros de console · `0` erros de página · `0` erros HTTP.
- **Integridade de gameplay:** Colisões, terreno 1:1, Iara PoC v2, Beija-luz, 3 pistas ecológicas, 3 santuários offline, 5 relíquias, Portal do Sol e combate real contra o Guardião do Sol verificados sem regressão (`lint` PASS, `test:core` 9/9 PASS).
- **Evidências:** `01-cenario-panoramica.jpg`, `02-cenario-terceira-pessoa.jpg`, `03-marco-arquitetonico.jpg`, `04-guardiao-combate.jpg`, `05-guardiao-encontro-close.jpg`, `06-comparativo-cenario.jpg`, `07-comparativo-guardiao.jpg`, `08-video-exploracao-combate.mp4` + `08-video-strip.jpg`, `guardian/01..04`, `report.json`.

## 4. Limitações e Pendências Conhecidas

- Captura realizada em renderização por software (Vulkan SwiftShader em CPU); medição de FPS real em GPU física permanece aberta (`BLK-002`).
- Não conformidades globais (`NC-V3-001` a `NC-V3-004`) permanecem abertas conforme governança da OS-TVX-004.
