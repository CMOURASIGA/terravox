# Relatório Técnico, Artístico e Funcional — Fase 2 | Território 3: Ilhas do Japão (`japao`)

- **Branch:** `work/terravox-art-direction-reset`
- **Referência artística normativa:** `ART-BIBLE-TERRAVOX.md` + **Ref 08** (`Screenshot_20261202_204424_ChatGPT.jpg`)
- **Status:** Implementado, integrado e validado tecnicamente em WebGL2 — **aguardando avaliação formal do Product Owner** (não aprovado automaticamente).

## 1. Identidade Cultural, Ambiental e Arquitetônica (100% Exclusiva — Zero Recolor)

- **Terreno Fotogramétrico CC0 (`public/assets/v3/biomes/japan_terrain.glb`, `878.0 KB`):** malha contínua `84×84` com paridade determinística 1:1 com `sampleTerritoryHeight(japao)` (sem desvios de colisão/solo), texturizada com lajes tradicionais de pedra japonesa (`japanese_stone_wall` CC0), margens musgosas do Jardim Zen (`mossy_rock` CC0) e tapete carmim-âmbar de folhas caídas de outono (Momiji).
- **Conjunto Arquitetônico de Momiji (`public/assets/v3/biomes/japan_pagoda.glb`, `854.0 KB`):**
  - **Grande Pagode de 4 andares (Goju-no-to)** atrás do Portal dos Ventos, com fundação em pedra japonesa (`japanese_stone_wall` CC0), paredes em cedro hinoki (`japanese_cedar_planks` CC0), janelas *shoji* com brilho âmbar quente, telhados curvos vermelhões de beirais erguidos e pináculo dourado (*sorin*).
  - **Dois Pavilhões de Templo de Encosta (Ref 08)** nos mirantes leste e oeste sobre bases de pedra *ishigaki*.
  - **Avenida de Portões Torii Vermelhões** com bases de basalto escuro e placas douradas enquadrando a entrada processional, acompanhados por **Lanternas de Pedra Tōrō** luminosas e **Ponte Zen Arqueada Vermelha** junto à Fonte do Jardim Zen (`10.5, 4.5`).
- **Vegetação Japonesa de Outono (Ref 08):** três espécies exclusivas em malha otimizada com casca real Poly Haven CC0 (`japanese_cedar_bark`) instanciadas via `THREE.InstancedMesh` — **Bordos Japoneses Momiji Carmim (`japan_maple_crimson.glb`, `432.6 KB`)**, **Bordos Outono Dourado-Âmbar (`japan_maple_gold.glb`, `440.8 KB`)** e **Cedros Sugi de Montanha (`japan_cedar.glb`, `377.9 KB`)**.
- **Iluminação e Atmosfera (Ref 08):** cúpula celeste matinal de outono em névoa pérola-rosa (`AtmosphericSkyDome`), montanhas nevoentas em camadas (`LayeredMountainHorizon`) e espelho d'água GLSL sereno para a Fonte do Jardim Zen (`CrystalWaterPool`).

## 2. Guardião Exclusivo — Guardião dos Ventos (`public/assets/v3/guardians/guardian-wind.glb`)

- **Asset dedicado e exclusivo (`2.37 MB`, 53 ossos `game_engine`, 14 clipes de animação):** 100% distinto do Guardião das Raízes (Brasil), Guardião do Sol (México) e Esfinge Guardiã (Egito).
- **Escultura e Identidade Visual:** base anatômica contínua MPFB2 CC0-1.0 (`3.48 m`, postura marcial), corpo espiritual em cedro hinoki escuro (`japanese_cedar_bark` CC0) e rosto ancestral em porcelana Noh com marcas carmim, **elmo samurai Kabuto** com protetor cervical *Shikoro* e **chifres crescentes dourados Kuwagata**, **Halo Dourado dos Ventos (Fujin/Raijin)** com 5 medalhões *taiko* atrás dos ombros, ombreiras sólidas curvas *Sode*, saiote samurai *Kusazuri* em 6 painéis sobrepostos em laca carmim trançada em ouro, faixa *Obi* dourada, fitas de seda escarlate *Hagoromo*, coração espiritual carmim-rosa (`Guardian_HeartCrystal`), *Kote* e *Suneate* rigidamente acoplados aos ossos.
- **Preservação Integral:** Iara (`explorer.glb` PoC v2), Beija-luz (`spirit.glb`), Guardião das Raízes v5 (`guardian.glb`) e Floresta do Brasil v5 (`environment.glb`) intactos.

## 3. Inventário de Assets, Fontes e Licenças

| Asset | Caminho | Fonte / Licença | Tamanho |
|---|---|---|---|
| Guardião dos Ventos | `public/assets/v3/guardians/guardian-wind.glb` | Base anatômica MPFB2 (`CC0-1.0`) + Poly Haven `japanese_cedar_bark` (`CC0-1.0`) + armadura samurai original TerraVox | `2.37 MB` |
| Terreno Ilhas do Japão | `public/assets/v3/biomes/japan_terrain.glb` | Poly Haven `japanese_stone_wall` + `mossy_rock` + `brown_mud_leaves_01` (`CC0-1.0`) + malha original 1:1 | `878.0 KB` |
| Pagode, Pavilhões, Torii & Ponte Zen | `public/assets/v3/biomes/japan_pagoda.glb` | Poly Haven `japanese_stone_wall` + `japanese_cedar_planks` (`CC0-1.0`) + arquitetura original | `854.0 KB` |
| Bordo Momiji Carmim | `public/assets/v3/biomes/japan_maple_crimson.glb` | Poly Haven `japanese_cedar_bark` (`CC0-1.0`) + modelagem botânica original | `432.6 KB` |
| Bordo Momiji Ouro-Âmbar | `public/assets/v3/biomes/japan_maple_gold.glb` | Poly Haven `japanese_cedar_bark` (`CC0-1.0`) + modelagem botânica original | `440.8 KB` |
| Cedro Sugi de Montanha | `public/assets/v3/biomes/japan_cedar.glb` | Poly Haven `japanese_cedar_bark` (`CC0-1.0`) + modelagem botânica original | `377.9 KB` |

## 4. Evidências Reais Capturadas (`docs/validation/os-tvx-004-phase2/japao/`)

- `01-cenario-panoramica.jpg` — vista panorâmica real in-game (avenida de Portões Torii, lanternas Tōrō, ponte zen, bordos carmim Momiji, cedros e pagode)
- `02-cenario-terceira-pessoa.jpg` — câmera 3ª pessoa integrada com Iara + Beija-luz
- `03-marco-arquitetonico.jpg` — lanternas Tōrō, ponte zen, Fonte do Jardim Zen e pista interativa
- `04-guardiao-combate.jpg` — combate em tempo real contra o Guardião dos Ventos (arco de golpe + barra de vida + sombras reais)
- `05-guardiao-encontro-close.jpg` — encontro aproximado com o Guardião dos Ventos diante do Portal dos Ventos
- `06-comparativo-cenario.jpg` — prancha comparativa **Ref 08 × V3 Anterior × Fase 2**
- `07-comparativo-guardiao.jpg` — prancha comparativa **Guardião V3 Anterior × Guardião dos Ventos Fase 2 (4 vistas Cycles + in-game)**
- `08-video-exploracao-combate.mp4` (`2.65 MB`, `78.84 s`, H.264) + `08-video-strip.jpg` — gravação real de exploração, caminhada, marco arquitetônico e combate
- `guardian/01-japan-wind-front.jpg`, `02-japan-wind-3q.jpg`, `03-japan-wind-profile.jpg`, `04-japan-wind-fullbody.jpg` — 4 vistas Cycles Studio

## 5. Resultados Técnicos e Limitações Conhecidas

- **Lint + Testes Core (`npm run lint && npm run test:core`):** `9/9 PASS`, zero regressões.
- **WebGL2 Offline (Perfil `Equilibrado`, SwiftShader headless):**
  - Avenida dos Torii / Clareira: `238` draw calls, `424.393` triângulos, `shadowsEnabled: true`.
  - Arena do Guardião dos Ventos: `178` draw calls, `398.659` triângulos, `shadowsEnabled: true`.
  - Erros de console / página / HTTP: **`0 / 0 / 0`**.
- **Limitações conhecidas:** medição real de FPS em GPU física Windows permanece aberta (`BLK-002`, não extrapolado a partir de SwiftShader); `NC-V3-001` a `NC-V3-004` permanecem abertas para a Fase 3 (Estabilização).
