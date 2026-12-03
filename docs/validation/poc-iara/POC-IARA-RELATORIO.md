# Prova de Conceito Artística — Personagem Iara

- **Branch de trabalho:** `work/terravox-art-direction-reset`
- **Referência normativa:** `ART-BIBLE-TERRAVOX.md` + Imagem de Referência 01 (Product Owner)
- **Status:** **Aguardando avaliação e aprovação explícita do Product Owner** (nenhum outro personagem, criatura ou cenário foi alterado).
- **Engenharia V3:** 100% preservada (`npm run validate:assets`, `npm run lint`, `npm run test:core`, `npm run build`, `node scripts/smoke-local-build.mjs` aprovados sem regressões).

---

## 1. Mudança de Metodologia (Rompimento com o Pipeline Procedural V2/V3)

Em vez de construir o rosto e o corpo da Iara por scripts geométricos primitivos em `bmesh` (causa raiz da reprovação visual na V3), esta Prova de Conceito adota **escultura anatômica real sob licença CC0 1.0 Universal**:

1. **Base humana esculpida CC0 1.0 (`makehumancommunity/mpfb2`):** malha anatômica real (`base.obj` + 24 *morph targets* CC0 selecionados para proporção jovem aventureira de `1,66 m`), com pálpebras reais, órbita ocular, nariz com narinas, lábios com volume tridimensional, orelhas, mãos e 10 dedos.
2. **Olhos High-Poly CC0 (`makehumancommunity/makehuman`):** globos oculares internos (`high-poly.obj` encaixados via pesos baricêntricos exatos de `high-poly.mhclo`), removendo as cascas externas de córnea que geravam artefato opaco em WebGL2, com textura `brown_eye.png` (CC0) ajustada para castanho-âmbar quente.
3. **Cílios 3D e Pele PBR 2048×2048:** cílios 3D extraídos das bordas reais das pálpebras (`helper-l/r-eyelashes-*`) e mapa de pele PBR 2048×2048 alinhado 1:1 às máscaras UV anatômicas do MakeHuman (`mpfb_face.jpg`, `mpfb_eyelids.jpg`, `mpfb_lips.jpg`, `mpfb_ears.jpg`, `mpfb_fingernails.jpg`), incluindo rubor suave, delineado natural das pálpebras e sobrancelhas arqueadas com micro-fios pintadas diretamente sobre o arco superciliar (zero *clipping*).
4. **Cabelo Longo Ondulado em Hair Cards Multi-Camada:** ~164 faixas curvas subdivididas e suavizadas (`Iara_HairCards`) projetadas sobre a curvatura real do crânio, com textura RGBA 1024×1024 de fios individuais, normal map e roughness suave (zero cabelo em blocos ou tubos rígidos).
5. **Traje Completo da Referência 01 e Cajado Vivo:**
   - Túnica interna creme de linho unificada (corpete, ombros e mangas 3/4) + saia interna creme.
   - Sobretúnica verde-esmeralda com decote em V, saia fenda frontal drapeada com acabamento dourado duplo na barra, capa longa e capuz dobrado nos ombros.
   - Cinto largo de couro com fivela redonda de bronze, ponta solta, alça transversal, braçadeiras e botas altas esculpidas (com ocultação das faces internas da perna/pé cobertas pela bota para evitar vazamento de pele em animação).
   - Cajado orgânico de galho retorcido vivo com forquilha natural no topo.
6. **Rig e Animações Compatíveis 100% com o Motor V3:** armadura CC0 `game_engine` (`53` bones, incluindo dedos) com pesos pintados oficiais transferidos e todos os **14 clipes obrigatórios** do TerraVox (`Idle`, `IdleAlt`, `Walk`, `Run`, `Turn`, `Jump`, `Land`, `Dodge`, `Interact`, `AttackBasic`, `AttackMagic`, `Hit`, `Recover`, `Celebrate`).

---

## 2. Proveniência e Licenciamento (100% Gratuito / CC0 1.0)

| Fonte | Repositório / Origem | Licença | Uso nesta PoC |
|---|---|---|---|
| Base humana, *morph targets*, máscaras UV, rig e pesos `game_engine` | `https://github.com/makehumancommunity/mpfb2` (`src/mpfb/data/`) | **CC0 1.0 Universal** (`LICENSE.ASSETS.md`) | Corpo, rosto esculpido, proporções e rig 53 bones |
| Olhos High-Poly e textura base `brown_eye.png` | `https://github.com/makehumancommunity/makehuman` (`makehuman/data/eyes/`) | **CC0 1.0 Universal** (`LICENSE.ASSETS.md`) | Globos oculares de alta resolução |
| Texturas PBR de pele, fios de cabelo, linho creme, tecido esmeralda, couro e casca | Geradas localmente via `art/poc-iara/generate_textures.py` | **Próprio / Projeto TerraVox** | Mapas Albedo/RGBA, Normal e Roughness |

*Nenhum serviço pago foi contratado ou utilizado.*

---

## 3. Arquivos Produzidos e Métricas Reais do Asset

- **Asset jogável integrado ao TerraVox:** `public/assets/forest-v2/explorer.glb` (`13.858,4 KB` | `68.500` triângulos | `53` bones | `11` materiais PBR | `19` texturas | `14` clipes de animação).
- **Fonte 3D editável:** `art/poc-iara/iara_poc.blend` (com texturas empacotadas).
- **Pipeline reproduzível da PoC:**
  - `art/poc-iara/generate_textures.py`
  - `art/poc-iara/build_iara_poc.py`
  - `art/poc-iara/capture_ingame_poc.py`
- **Evidências visuais reais (mesmo asset 3D):**
  1. Frente (rosto): `docs/validation/poc-iara/01-iara-poc-front-face.jpg`
  2. Perspectiva 3/4: `docs/validation/poc-iara/02-iara-poc-3q-perspective.jpg`
  3. Perfil: `docs/validation/poc-iara/03-iara-poc-profile.jpg`
  4. Corpo inteiro: `docs/validation/poc-iara/04-iara-poc-fullbody.jpg`
  5. Captura real dentro do jogo (3ª pessoa — Floresta do Brasil, `Equilibrado`, PBR + sombras): `docs/validation/poc-iara/05-iara-poc-ingame.jpg`
  6. Captura real dentro do jogo (ângulo frontal aproximado em WebGL2): `docs/validation/poc-iara/06-iara-poc-ingame-front.jpg`
  7. Prancha comparativa (Ref 01 × 5 vistas reais): `docs/validation/poc-iara/iara-poc-sheet.jpg`
- **Relatório técnico de captura WebGL2 offline:** `docs/validation/poc-iara/ingame-capture-report.json` (`0` erros de console, `0` erros de página, `0` erros HTTP, `shadowsEnabled: true`, `108` draw calls na cena da Floresta do Brasil em `Equilibrado` sob SwiftShader).

---

## 4. Avaliação Honesta e Limitações Conhecidas (Transparência para Decisão do PO)

Para apoiar uma decisão objetiva sem mascarar defeitos:

1. **Avanço estrutural comprovado:** o rosto agora possui anatomia real coerente em frente, 3/4 e perfil (pálpebras reais, olhos integrados, nariz com narinas, lábios volumosos, proporção facial natural e mãos com 10 dedos), superando definitivamente a geometria facetada/bloco da V3.
2. **Pontos de acabamento que ainda podem ser refinados caso esta direção seja aprovada:**
   - **Cabelo e transição lateral:** embora feito em *hair cards* com alfa e sem blocos rígidos, em ângulos laterais próximos ainda se percebe alguma separação linear entre camadas de faixas; após aprovação de direção, pode receber *normal transfer* radial e mais variedade de mechas onduladas soltas sobre os ombros.
   - **Acabamento do traje (decote V, alça transversal e cinto):** o recorte do decote V do corpete verde ainda é derivado da topologia do tronco (com leve irregularidade de borda em close-up) e a alça transversal ainda apresenta um pequeno mergulho na parte superior do peito; além disso, a capa e a saia verde mantêm pregas limpas, mas sem detalhes esculpidos de costura/dobra de tecido de alta frequência (como bordados, dobras de manga bufante e amarrações das botas presentes na Ref 01).
   - **Tamanho do GLB (`13,8 MB`):** inclui mapas 2048×2048 sem compressão Draco/KTX2 (`libextern_draco.so` não está presente no pacote Blender da VM); em produção final, a compressão de texturas/Draco (via `gltf-transform` ou redução seletiva de mapas de roughness/normal para 512 px) reduz o arquivo para `~3–5 MB` mantendo fidelidade visual.
   - **Limitação de ambiente:** a captura in-game foi realizada em Chromium headless com SwiftShader (renderização por software), portanto serve para validação visual e funcional — não para medição de FPS de GPU física.

---

## 5. Próximo Passo Condicionado ao PO

A execução está **encerrada neste ponto**, aguardando avaliação e decisão explícita do Product Owner sobre esta Prova de Conceito da Iara antes de qualquer refinamento adicional ou produção de outros personagens/cenários.
