# Relatório Consolidado de Homologação — OS-TVX-004 | Fase 2 (Lote 1: México, Egito e Japão)

- **Repositório:** `https://github.com/CMOURASIGA/terravox`
- **Branch de trabalho:** `work/terravox-art-direction-reset`
- **Base anterior preservada:** Fase 1B concluída (`a8eda5a`, Actions `#47122205347`), Iara PoC v2 (`5f22557`, aprovada como base), Beija-luz (`52a9a87`, aprovado como base), V3 RC1 (`4c58da7`).
- **Commits dos territórios na Fase 2 — Lote 1:**
  - Regularização documental prévia: `631ebf1`
  - Território 1 — **Vale do México (`mexico`)**: `3a2c890`
  - Território 2 — **Areias do Egito (`egito`)**: `0ac3bf7`
  - Território 3 — **Ilhas do Japão (`japao`)**: `61dc701`
- **Situação Formal:** **ENTREGUE PARA HOMOLOGAÇÃO DO PRODUCT OWNER (NÃO APROVADO AUTOMATICAMENTE · NO-GO PARA PRODUÇÃO)**. Demais 36 territórios permanecem intocados aguardando autorização explícita do PO.

---

## 1. Resumo Executivo por Território (Identidade Exclusiva — Zero Recolor)

| Território | Referência PO | Cenário Exclusivo (`Phase2Environments.tsx`) | Guardião Exclusivo (53 ossos / 14 clipes) | Draw Calls (`Equilibrado`) | Triângulos (`Equilibrado`) | Erros (`Console/Page/HTTP`) | Vídeo MP4 (H.264) |
|---|---|---|---|---:|---:|---:|---|
| **1. Vale do México (`mexico`)** | **Ref 06** (`204411`) | Pirâmide El Castillo, Santuário Terracota/Jade, estelas, Cenote GLSL, Agave + palmeiras/mata CC0, terreno 1:1 `mexico_terrain.glb` (`986 KB`) | **Guardião do Sol** (`guardian-sunstone.glb`, `2.40 MB`) — divindade maia de arenito, coroa solar dourada, plumas de Quetzal esmeralda, coração solar | `159–222` (`shadows: true`) | `521.910–550.774` | **`0 / 0 / 0`** | `mexico/08-video-exploracao-combate.mp4` (`5.18 MB`, `141 s`) |
| **2. Areias do Egito (`egito`)** | **Ref 07** (`204417`) | Avenida de colunas de Karnak com capitéis de lótus, pilones com lápis-lazúli, **busto colossal da Esfinge**, pirâmides, Oásis do Nilo GLSL, tamareiras + rochas desérticas CC0, dunas 1:1 `egypt_terrain.glb` (`859 KB`) | **Esfinge Guardiã** (`guardian-sphinx.glb`, `2.50 MB`) — asset 100% independente via `guardian.modelUrl`, Nemes ouro/lápis, Uraeus, Disco Solar + Hathor, **asas douradas de Hórus**, Usekh, Shendyt e coração turquesa | `173–227` (`shadows: true`) | `430.891–443.113` | **`0 / 0 / 0`** | `egito/08-video-exploracao-combate.mp4` (`2.40 MB`, `65.6 s`) |
| **3. Ilhas do Japão (`japao`)** | **Ref 08** (`204424`) | Pagode vermelhão de 4 andares (Goju-no-to) + pináculo dourado, 2 pavilhões de encosta sobre muros de pedra japonesa, avenida de **Portões Torii**, lanternas Tōrō, ponte zen, lago zen GLSL, bosques de **Momiji carmim & ouro** + cedros Sugi, terreno 1:1 `japan_terrain.glb` (`878 KB`) | **Guardião dos Ventos** (`guardian-wind.glb`, `2.37 MB`) — espírito Kami-Samurai de cedro hinoki e porcelana Noh, elmo **Kabuto** + chifres **Kuwagata**, **Halo Dourado de Fujin** com 5 medalhões, armadura lacada *Sode*/*Kusazuri* e fitas *Hagoromo* | `178–238` (`shadows: true`) | `398.659–424.393` | **`0 / 0 / 0`** | `japao/08-video-exploracao-combate.mp4` (`2.65 MB`, `78.8 s`) |

---

## 2. Evidências Reais Publicadas no Repositório (`docs/validation/os-tvx-004-phase2/`)

Cada território (`mexico/`, `egito/`, `japao/`) contém integralmente:
- `01-cenario-panoramica.jpg`, `02-cenario-terceira-pessoa.jpg`, `03-marco-arquitetonico.jpg` (capturas reais in-game em WebGL2 PBR + sombras reais).
- `04-guardiao-combate.jpg` e `05-guardiao-encontro-close.jpg` (encontro e combate em tempo real com Iara + Beija-luz).
- `guardian/01..04-*.jpg` (4 vistas Cycles Studio: frente, 3/4, perfil e corpo inteiro).
- `06-comparativo-cenario.jpg` (prancha **Referência PO × V3 Anterior × Fase 2**) e `07-comparativo-guardiao.jpg` (prancha **Guardião V3 × Guardião Fase 2**).
- `08-video-exploracao-combate.mp4` + `08-video-strip.jpg` (vídeo real H.264 de exploração, caminhada, marco arquitetônico e combate).
- `RELATORIO-{MEXICO,EGITO,JAPAO}.md` (inventário completo de assets/licenças CC0-1.0 e resultados técnicos) + `report.json`.

---

## 3. Regressão Técnica Consolidada & Licenciamento

- **`npm run validate:assets`:** `FOREST_V2_ASSETS_PASS` (8 GLBs centrais preservados 100% intactos: Iara `10.6 MB`, Beija-luz `7.77 MB`, Guardião das Raízes v5 `2.73 MB`, Floresta do Brasil v5 `2.35 MB`).
- **`npm run lint` (`tsc --noEmit`):** **PASS** (`0` erros).
- **`npm run test:core`:** **9/9 PASS** (física, colisões, controlador, câmera 360°, combate/IA, companion/aprendizagem, 3 perfis gráficos, persistência Schema v4, catálogo de 40 territórios e ausência do Lab 3D público).
- **`npm run build` + `node scripts/smoke-local-build.mjs`:** **PASS**.
- **`scripts/smoke-offline-package.mjs`:** expandido para verificar **42 GLBs** (V2 + V3 + Fase 1B + 10 novos GLBs da Fase 2) no pacote Windows autocontido via GitHub Actions (`windows-latest`).
- **Licenciamento:** **100% gratuito e comercialmente compatível** — exclusivamente modelos autorais TerraVox, base anatômica MakeHuman/MPFB2 (`CC0-1.0`) e materiais/malhas fotogramétricas Poly Haven (`CC0-1.0`). Zero serviços pagos.

---

## 4. Limitações Conhecidas e Não Conformidades Mantidas Abertas

1. **`BLK-002` (Hardware físico Windows / GPU dedicada):** a validação local na VM ocorreu em SwiftShader headless; FPS real em GPU física e teste presencial em Windows 10/11 permanecem abertos e **não foram extrapolados** a partir de SwiftShader.
2. **`NC-V3-001` (Isolamento de QA em produção):** mantida aberta para resolução dedicada na Fase 3 (Estabilização).
3. **`NC-V3-002` (Campanha natural sem teleporte):** mantida aberta para comprovação na Fase 3/4.
4. **`NC-V3-003` (Distribuição definitiva de produção):** mantida aberta; o pacote Windows autocontido via GitHub Actions atende homologação offline.
5. **`NC-V3-004` (Corrida `Shift` → `Run`):** mantida aberta para correção e evidência dedicada na Fase 3.
6. **Demais 36 territórios:** preservados integralmente na base V3 sem alteração, aguardando aprovação formal deste Lote 1 pelo Product Owner.
