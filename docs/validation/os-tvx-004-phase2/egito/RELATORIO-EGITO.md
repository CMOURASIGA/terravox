# Relatório Técnico, Artístico e Funcional — Fase 2 | Território 2: Areias do Egito (`egito`)

- **Branch:** `work/terravox-art-direction-reset`
- **Referência artística normativa:** `ART-BIBLE-TERRAVOX.md` + **Ref 07** (`Screenshot_20261202_204417_ChatGPT.jpg`)
- **Status:** Implementado, integrado e validado tecnicamente em WebGL2 — **aguardando avaliação formal do Product Owner** (não aprovado automaticamente).

## 1. Identidade Cultural, Ambiental e Arquitetônica (100% Exclusiva — Zero Recolor)

- **Terreno Fotogramétrico CC0 (`public/assets/v3/biomes/egypt_terrain.glb`, `858.7 KB`):** malha contínua `84×84` com paridade determinística 1:1 com `sampleTerritoryHeight(egito)` (sem desvios de colisão/solo), texturizada com dunas douradas onduladas pelo vento (`coast_sand_01`), lajes de arenito monumental na avenida processional (`large_sandstone_blocks_01`) e margem fértil do Oásis do Nilo (`10.5, 4.5`).
- **Conjunto Arquitetônico de Karnak e Esfinge (`public/assets/v3/biomes/egypt_temple.glb`, `858.1 KB`):** avenida processional flanqueada por colunas de arenito com capitéis de lótus e arquitraves, pilones gêmeos com incrustações em lápis-lazúli, **busto colossal faraônico/esfinge** erguendo-se atrás do templo em referência direta à Ref 07, estátuas guardiãs sentadas, obeliscos com piramídions dourados e pirâmides distantes no horizonte.
- **Vegetação & Rochas do Deserto:** tamareiras egípcias curvas (`egypt_palm.glb`, `34.2 KB`), juncos ribeirinhos no Oásis do Nilo e formações rochosas desérticas fotogramétricas CC0 (`cc0_desert_rock.glb`, `493 KB` — `coast_land_rocks_02`).
- **Iluminação e Atmosfera (Ref 07):** cúpula celeste em gradiente crepuscular dourado-âmbar com disco solar baixo (`AtmosphericSkyDome`), cordilheira desértica em duas camadas (`LayeredMountainHorizon`) e espelho d'água GLSL cristalino para o Oásis do Nilo (`CrystalWaterPool`).

## 2. Guardião Exclusivo — Esfinge Guardiã (`public/assets/v3/guardians/guardian-sphinx.glb`)

- **Asset dedicado e independente (`2.50 MB`, 53 ossos `game_engine`, 14 clipes de animação):** carregado via `guardian.modelUrl` próprio no manifesto de `egito` — **zero reaproveitamento ou recolor** do Guardião do Sol (México) ou Guardião das Raízes (Brasil).
- **Escultura e Identidade Visual:** base anatômica contínua MPFB2 CC0-1.0 (`3.52 m`), pele em arenito dourado/bronze com hieróglifos gravados (`old_sandstone_02` CC0) e delineado kohl egípcio, **Nemes faraônico listrado em lápis-lazúli e ouro polido**, cobra **Uraeus** dourada, **Disco Solar com chifres de Hathor**, barba cerimonial, **asas douradas abertas de Hórus**, colar peitoral **Usekh**, coração escaravelho turquesa emissivo (`Guardian_HeartCrystal`), saiote real **Shendyt** com cinturão e avental dourado, braceletes dourados e grevas de lápis-lazúli com frisos de ouro.
- **Preservação Integral:** Iara (`explorer.glb` PoC v2), Beija-luz (`spirit.glb`), Guardião das Raízes v5 (`guardian.glb`) e Floresta do Brasil v5 (`environment.glb`) intactos.

## 3. Inventário de Assets, Fontes e Licenças

| Asset | Caminho | Fonte / Licença | Tamanho |
|---|---|---|---|
| Esfinge Guardiã | `public/assets/v3/guardians/guardian-sphinx.glb` | Base anatômica MPFB2 (`CC0-1.0`) + Poly Haven `old_sandstone_02` (`CC0-1.0`) + regalia original TerraVox | `2.50 MB` |
| Terreno Areias do Egito | `public/assets/v3/biomes/egypt_terrain.glb` | Poly Haven `coast_sand_01` + `large_sandstone_blocks_01` (`CC0-1.0`) + malha original 1:1 | `858.7 KB` |
| Templo de Karnak & Esfinge | `public/assets/v3/biomes/egypt_temple.glb` | Poly Haven `large_sandstone_blocks_01` + `old_sandstone_02` (`CC0-1.0`) + modelagem original | `858.1 KB` |
| Tamareira do Nilo | `public/assets/v3/biomes/egypt_palm.glb` | Modelagem original TerraVox (`CC0` / proprietário do projeto) | `34.2 KB` |
| Rochas Desérticas CC0 | `public/assets/v3/biomes/cc0_desert_rock.glb` | Poly Haven `coast_land_rocks_02` (`CC0-1.0`, otimizado para `3.200 tris`) | `493 KB` |

## 4. Evidências Reais Capturadas (`docs/validation/os-tvx-004-phase2/egito/`)

- `01-cenario-panoramica.jpg` — vista panorâmica real in-game (avenida de colunas de Karnak, busto colossal da Esfinge, tamareiras, Oásis e dunas)
- `02-cenario-terceira-pessoa.jpg` — câmera 3ª pessoa integrada com Iara + Beija-luz
- `03-marco-arquitetonico.jpg` — marco arquitetônico, Oásis do Nilo (GLSL) e pista ecológica interativa
- `04-guardiao-combate.jpg` — combate em tempo real com a Esfinge Guardiã (barra de vida + ação corpo a corpo + sombras reais)
- `05-guardiao-encontro-close.jpg` — encontro aproximado com a Esfinge Guardiã diante do Portal do Nilo
- `06-comparativo-cenario.jpg` — prancha comparativa **Ref 07 × V3 Anterior × Fase 2**
- `07-comparativo-guardiao.jpg` — prancha comparativa **Guardião V3 Anterior × Esfinge Guardiã Fase 2 (4 vistas Cycles + in-game)**
- `08-video-exploracao-combate.mp4` (`2.40 MB`, `65.64 s`, H.264) + `08-video-strip.jpg` — gravação real de exploração, caminhada, marco arquitetônico e combate
- `guardian/01-egypt-sphinx-front.jpg`, `02-egypt-sphinx-3q.jpg`, `03-egypt-sphinx-profile.jpg`, `04-egypt-sphinx-fullbody.jpg` — 4 vistas Cycles Studio

## 5. Resultados Técnicos e Limitações Conhecidas

- **Lint + Testes Core (`npm run lint && npm run test:core`):** `9/9 PASS`, zero regressões.
- **WebGL2 Offline (Perfil `Equilibrado`, SwiftShader headless):**
  - Clareira / Colunata: `227` draw calls, `443.113` triângulos, `shadowsEnabled: true`.
  - Arena da Esfinge: `173` draw calls, `430.891` triângulos, `shadowsEnabled: true`.
  - Erros de console / página / HTTP: **`0 / 0 / 0`**.
- **Limitações conhecidas:** métricas de FPS real em GPU física permanecem pendentes de medição em hardware Windows físico (`BLK-002`, não extrapolado a partir de SwiftShader); não conformidades de estabilização `NC-V3-001` a `NC-V3-004` permanecem abertas para a Fase 3.
