# RELATÓRIO DE GAP ARTÍSTICO V3 — Referências Anexadas × Entrega V2

> **Ordem de Serviço:** OS-TVX-003 (Versão 3.0)
> **Branch:** `work/antigravity-terravox-production-v3` (base: `b642f36`)
> **Status:** Diagnóstico completo das 10 imagens anexadas pelo Product Owner — **todas as 10 imagens foram acessadas e inspecionadas diretamente** antes de qualquer alteração artística.
> **Nota de Integridade:** Nenhuma arte conceitual é tratada como screenshot real; todas as comparações abaixo confrontam as 10 referências anexadas com os renders/screenshots reais da V2 (`docs/validation/os-tvx-002/`).

---

## 1. Inventário das 10 Referências Visuais Anexadas

| # | Arquivo Anexado | Tema Visual Identificado | Aplicação Direta no TerraVox V3 |
|---|---|---|---|
| **Ref 01** | `Screenshot_20261202_203128_ChatGPT.jpg` | Exploradora jovem na floresta iluminada com proporções humanas esguias (~1:6,8), cabelo castanho longo ondulado solto, capa longa verde-esmeralda esvoaçante sobre túnica bege, cinto largo de couro com fivela redonda e alça transversal, braçadeiras de couro, botas marrons e cajado orgânico fino de galho vivo | **Iara V3** (`explorer.glb`) |
| **Ref 02** | `Screenshot_20261202_203134_ChatGPT.jpg` | Guardião silvestre colossal com rosto arbóreo solene, olhos âmbar incandescentes, galhada monumental de cervo em raízes retorcidas, orelhas-folhas luminosas, cristal esmeralda lapidado no peito + gema âmbar envoltos por malha entrelaçada de raízes | **Guardião das Raízes V3** (`guardian-roots.glb`) e padrão de qualidade para a família de 6 Guardiões |
| **Ref 03** | `Screenshot_20261202_203142_ChatGPT.jpg` | Beija-flor espiritual com corpo dourado cintilante, asas em camadas verde-esmeralda com pontas douradas luminosas e longa cauda plumada turquesa-esmeralda bioluminescente com centelhas | **Beija-luz V3** (`spirit.glb`) |
| **Ref 04** | `Screenshot_20261202_203155_ChatGPT.jpg` | Cânion de ruínas monumentais de pedra cinza-musgosa abraçadas por raízes gigantes, múltiplas cachoeiras em camadas caindo em rio turquesa luminoso, raios solares dourados, névoa volumétrica e flora bioluminescente nas margens | **Floresta do Brasil V3** (Santuário das Ruínas e Cachoeiras) |
| **Ref 05** | `Screenshot_20261202_204404_ChatGPT.jpg` | Paisagem tropical luminosa com penhascos verdes, arco de pedra natural com ponte, cachoeira em lagoa turquesa-esmeralda cristalina, degraus de pedra ao sol e céu azul-dourado vibrante | **Floresta do Brasil V3** (Lagoa, Arco de Pedra e iluminação solar) |
| **Ref 06** | `Screenshot_20261202_204411_ChatGPT.jpg` | Templos mesoamericanos escalonados em pedra arenosa/terracota com relevos turquesa, portal esculpido ornamental, degraus iluminados, selva nebulosa e cachoeira ao fundo | **Vale do México** (Nível 1) e arquitetura pré-colombiana (Peru) |
| **Ref 07** | `Screenshot_20261202_204417_ChatGPT.jpg` | Dunas alaranjadas/douradas com trilha de pegadas levando a templo egípcio monumental de colunas papiriformes, estátuas de arenito, grande esfinge na montanha e pôr-do-sol dourado intenso | **Areias do Egito** (Nível 1) e desertos monumentais (Marrocos/Chile) |
| **Ref 08** | `Screenshot_20261202_204424_ChatGPT.jpg` | Pagodes e templos japoneses com telhados curvos vermelho-carmim e madeira dourada entre montanhas nebulosas cobertas de bordos vermelhos e dourados de outono (*momiji*) | **Ilhas do Japão** (Nível 1) e templos asiáticos (China/Tailândia/Índia) |
| **Ref 09** | `Screenshot_20261202_204433_ChatGPT.jpg` | Recifes subaquáticos cristalinos azul-turquesa com feixes de luz solar (*god rays*), arcos de ruínas submersas cobertos de musgo marinho, corais-prato vibrantes (amarelo, azul, magenta) e águas-vivas bioluminescentes | **Recifes do Pacífico** (Nível 2) e biomas marinhos/insulares |
| **Ref 10** | `Screenshot_20261202_204442_ChatGPT.jpg` | Paisagem lunar rochosa sob céu estrelado azul-profundo com nebulosa e planeta gigante no horizonte, módulos espaciais com faróis âmbar quentes e sombras longas de exploradores | **Estação Estelar** (Nível 2) e **Base Lunar** (Nível 10) |

---

## 2. Análise Individual dos Gaps Artísticos (V2 Real × Referências Alvo)

### GAP-01 — Proporções e Silhueta da Personagem Iara
1. **Característica esperada (Ref 01):** Proporção humana estilizada esguia (~1:6,8 cabeça/corpo), cintura marcada por cinto largo de couro, capa longa verde-esmeralda aberta esvoaçante dando silhueta icônica de aventura.
2. **Característica atual (V2 `renders/iara_front.jpg`):** Proporção mais compacta/infantil (~1:5,3), cabeça relativamente grande, túnica curta sem capa longa fluida, silhueta menos elegante em câmera de exploração.
3. **Causa identificada:** `art/v2/build_iara_v2.py` manteve a altura reduzida (`1.45m`) herdada da v1 e modelou apenas um xale curto sobre os ombros.
4. **Solução proposta:** Reconstruir `art/v3/build_iara_v3.py` com estatura `1.70m`, tronco/pernas esguias proporcionais (~1:6,6), capa longa verde-esmeralda dividida em abas frontais/traseiras com capuz caído e bones dedicados para balanço, túnica creme interna com dobras, cinto largo de couro com fivela circular + alça transversal, braçadeiras e botas marrons.
5. **Ferramenta necessária:** Blender 4.0.2 headless (`bmesh` + Subsurf + weight painting + PBR CC0 tecido/couro).
6. **Viabilidade técnica:** Alta (100% executável em Blender CLI + Three.js).
7. **Evidência do resultado após correção:** `docs/validation/os-tvx-003/renders/iara_v3_*.jpg` + `docs/validation/os-tvx-003/gameplay/brasil-02-explore.jpg`.

### GAP-02 — Expressividade Facial, Olhos e Cabelo de Iara
1. **Característica esperada (Ref 01):** Rosto jovem suave com maçãs do rosto esculpidas, olhos expressivos proporcionais com sobrancelhas arqueadas, nariz delicado, lábios sutis e **cabelo castanho longo ondulado solto em mechas volumosas** caindo sobre os ombros e costas.
2. **Característica atual (V2 `renders/iara_face_close.jpg`):** Cabelo preso em trança lateral simples com capuz traseiro rente; rosto ainda com transição suave demais entre nariz/boca e olhos ligeiramente amplos.
3. **Causa identificada:** Malha cefálica de baixa densidade na região nasal/labial e mechas capilares curtas sem ondas longas sobre os ombros.
4. **Solução proposta:** Esculpir em `build_iara_v3.py` malha facial mais limpa com ponte nasal, narinas suaves, sulco labial e pálpebras superiores/cílios delicados + 18 mechas longas onduladas em curvas Bézier chanfradas cobrindo topo, laterais, ombros e costas com variação tonal castanho-dourada e brilho anisotrópico suave.
5. **Ferramenta necessária:** Blender 4.0.2 + Pillow 2K para mapa facial e mapa de fios capilares PBR.
6. **Viabilidade técnica:** Alta (com teto honesto de micro-escultura headless documentado em `BLK-003`).
7. **Evidência do resultado após correção:** `docs/validation/os-tvx-003/renders/iara_v3_face_close.jpg`, `iara_v3_hair_close.jpg`.

### GAP-03 — Vestuário, Materiais e Cajado de Iara
1. **Característica esperada (Ref 01):** Diferenciação tátil clara entre lã/algodão verde da capa, linho creme interno, couro marrom fosco com costuras/fivela metálica no cinto e braçadeiras, e cajado fino orgânico de galho retorcido natural.
2. **Característica atual (V2 `renders/iara_outfit_close.jpg`):** Materiais PBR presentes, porém cajado relativamente grosso/reto e ausência da capa longa verde-esmeralda e das braçadeiras de couro.
3. **Causa identificada:** Design anterior focado em túnica curta + cajado cilíndrico simples.
4. **Solução proposta:** Aplicar mapas CC0 de tecido e couro com roughness diferenciada (`0.84` tecido, `0.52` couro, `0.28` fivela bronze), costuras em relevo no cinto/bolsa e cajado fino retorcido em curva orgânica com pequenos nós/ramos e cristal turquesa engastado no topo.
5. **Ferramenta necessária:** Blender 4.0.2 + Poly Haven CC0 (`cotton_jersey`, `brown_leather`, `bark_brown_01`).
6. **Viabilidade técnica:** Alta.
7. **Evidência do resultado após correção:** `docs/validation/os-tvx-003/renders/iara_v3_outfit_close.jpg`.

### GAP-04 — Silhueta, Galhada, Rosto e Núcleo do Guardião das Raízes
1. **Característica esperada (Ref 02):** Entidade arbórea majestosa e expressiva com **galhada monumental de cervo em raízes retorcidas**, rosto de madeira antiga esculpido com expressão severa e **olhos âmbar incandescentes**, orelhas-folhas douradas, **cristal esmeralda lapidado central + gema âmbar inferior** presos por teia orgânica de raízes sobre musgo.
2. **Característica atual (V2 `renders/guardian_front.jpg`):** Corpo de raízes melhorou sobre a v1, mas apresentava máscara plana clara, galhada curta e ombros largos de rocha sem a imponência facial e peitoral de cristal da Ref 02.
3. **Causa identificada:** `art/v2/build_guardian_v2.py` usou placa oval rúnica para a face e galhos curtos no topo da cabeça.
4. **Solução proposta:** Reconstruir `art/v3/build_guardian_roots_v3.py` fiel à inspiração da Ref 02: rosto arbóreo tridimensional com arcada superciliar pronunciada, focinho/nariz de casca sulcada, barba de raízes, olhos âmbar emissivos profundos, galhada monumental multi-ramificada (1,6m de envergadura), orelhas pontudas com brilho âmbar, cristal esmeralda facetado + gema âmbar no tórax envoltos por malha sinuosa de raízes finas e musgo, **24 ossos + 14 animações** em malha unificada.
5. **Ferramenta necessária:** Blender 4.0.2 + Poly Haven CC0 (`bark_brown_01`, `bark_willow`, `dark_rock`).
6. **Viabilidade técnica:** Alta.
7. **Evidência do resultado após correção:** `docs/validation/os-tvx-003/renders/guardian_roots_v3_*.jpg`.

### GAP-05 — Ausência de Família Artística de Guardiões para os 40 Territórios
1. **Característica esperada (Seção 7 + Refs 06–10):** Guardiões visualmente distintos por família de bioma/civilização (sem repintar o mesmo boneco de raízes no Egito, Japão, Oceano ou Lua).
2. **Característica atual (V2):** Apenas 1 Guardião 3D (`guardian.glb` da Floresta do Brasil).
3. **Causa identificada:** OS-TVX-002 concentrou o 3D apenas na Floresta do Brasil.
4. **Solução proposta:** Criar em Blender 4.0.2 uma família de **6 arquétipos distintos de Guardiões V3** (`guardian-roots.glb`, `guardian-sunstone.glb`, `guardian-wind.glb`, `guardian-coral.glb`, `guardian-frost.glb`, `guardian-astral.glb`), cada um com silhueta, coroa/cabeça, anatomia fantástica, núcleo e materiais PBR próprios, todos com esqueleto compatível de 24 ossos / 14 animações e configurações de ataque/fase/vulnerabilidade exclusivas por território.
5. **Ferramenta necessária:** Blender 4.0.2 + pipeline modular `art/v3/build_guardians_family_v3.py`.
6. **Viabilidade técnica:** Alta.
7. **Evidência do resultado após correção:** `docs/validation/os-tvx-003/renders/guardian_family_sheet.jpg` + capturas reais dos confrontos nos territórios.

### GAP-06 — Paleta, Plumagem e Cauda do Beija-luz
1. **Característica esperada (Ref 03):** Corpo dourado cintilante quente, asas com camadas de penas verde-esmeralda e pontas douradas luminosas, e longa cauda plumada turquesa-esmeralda bioluminescente com partículas estelares.
2. **Característica atual (V2 `renders/beijaluz_studio.jpg`):** Corpo majoritariamente ciano/turquesa com asas simples e cauda em fitas lisas.
3. **Causa identificada:** `art/v2/build_spirit_v2.py` usou paleta monocromática ciano.
4. **Solução proposta:** Reconstruir `art/v3/build_spirit_v3.py` com corpo dourado PBR metálico-suave (`#e6b84c`), asas esculpidas com penas primárias douradas e coberturas verde-esmeralda cintilantes, bico fino elegante, olhos com brilho vivo e longa cauda em 7 penas plumadas turquesa-esmeralda com aura de partículas douradas em jogo.
5. **Ferramenta necessária:** Blender 4.0.2 + Three.js particle trail em `ForestMagicFX.tsx`.
6. **Viabilidade técnica:** Alta.
7. **Evidência do resultado após correção:** `docs/validation/os-tvx-003/renders/beijaluz_v3_studio.jpg`.

### GAP-07 — Iluminação, Atmosfera, Água Turquesa e Ruínas Monumentais da Floresta
1. **Característica esperada (Refs 04 e 05):** Atmosfera ensolarada quente e vibrante, céu luminoso azul-dourado, névoa atmosférica suave dando profundidade, **água turquesa-esmeralda cristalina com cachoeiras em camadas**, arcos/ruínas monumentais de pedra abraçadas por raízes, degraus banhados de sol e sombras contrastadas sem escurecer o primeiro plano.
2. **Característica atual (V2 `gameplay/01-exploring-3p.jpg`):** Solo e folhagem relativamente escuros/dessaturados sob a copa; riacho discreto; pouca monumentalidade arquitetônica nas ruínas.
3. **Causa identificada:** Intensidade baixa da luz ambiente/hemisférica combinada com albedo escuro nas texturas de solo/casca e poucos marcos verticais iluminados ao fundo.
4. **Solução proposta:** Elevar a iluminação direcional solar quente + luz hemisférica celeste + `ACESFilmicToneMapping` balanceado (`exposure 1.18`), adicionar ruínas monumentais com arcos de pedra cobertos de raízes, lagoa e múltiplas cachoeiras turquesa-esmeralda luminosas, degraus de pedra dourada e raios solares volumétricos em `art/v3/build_forest_v3.py` e `TerritoryWorld3D.tsx`.
5. **Ferramenta necessária:** Blender 4.0.2 + Three.js / React Three Fiber.
6. **Viabilidade técnica:** Alta.
7. **Evidência do resultado após correção:** `docs/validation/os-tvx-003/gameplay/brasil-01-entry.jpg`, `comparativo-v1-v2-v3.jpg`.

### GAP-08 — Identidade Visual Real dos Outros 39 Territórios (Refs 06–10)
1. **Característica esperada (Refs 06–10 + Seções 10 e 11):** Cada território com arquitetura, topografia, bioma, clima, paleta, flora/elementos 3D, física e áudio próprios (México com pirâmides mesoamericanas, Egito com dunas e templo/esfinge ao pôr-do-sol, Japão com pagodes vermelhos e bordos *momiji*, Pacífico subaquático com arcos submersos, corais e águas-vivas, Base Lunar/Estação Estelar com crateras, módulos espaciais e planeta no horizonte, etc.).
2. **Característica atual (V2):** Apenas o Brasil tinha cena 3D; os outros 39 territórios executavam tela 2D de perguntas em `BattleScreen.tsx`.
3. **Causa identificada:** Escopo da V2 restrito à Floresta do Brasil.
4. **Solução proposta:** Criar `src/game/territories/` com **40 manifestos completos** + **7 kits arquitetônicos/naturais 3D em Blender (`public/assets/v3/biomes/*.glb`)** + motor 3D unificado `TerritoryWorld3D.tsx` com terreno contínuo 3D paramétrico por bioma, céus/auroras/estrelas/água/lava/caustics próprios e física adaptada (subaquática, baixa gravidade lunar, terreno alpino, deserto, etc.).
5. **Ferramenta necessária:** Blender 4.0.2 + TypeScript/Three.js/R3F.
6. **Viabilidade técnica:** Alta (com carregamento sob demanda apenas do território ativo).
7. **Evidência do resultado após correção:** Capturas reais dos 40 territórios em `docs/validation/os-tvx-003/territories/` + `MATRIZ-HOMOLOGACAO-40-TERRITORIOS.md`.

### GAP-09 — Performance de Draw Calls (1.216 no Equilibrado V2)
1. **Característica esperada (Seção 20):** Manter PBR + sombras reais no perfil `Equilibrado` reduzindo drasticamente os `1.216 draw calls` da V2 para orçamento saudável (`< 220 draw calls` no Equilibrado).
2. **Característica atual (V2):** `environment.glb` exportava **372 meshes separados** para 11 materiais; `explorer.glb` tinha 60 meshes; `guardian.glb` 86 meshes; 23 clones de plantas CC0 sem `InstancedMesh`.
3. **Causa identificada:** Ausência de `join` por material na exportação Blender e ausência de `InstancedMesh` para flora repetida no Three.js.
4. **Solução proposta:** Unificar malhas por objeto no Blender antes da exportação GLB (`environment.glb`: 372→11 prims; `explorer.glb`: 60→13; `guardian`: 91→8; `spirit`: 35→7) e renderizar toda flora/props repetidos via `THREE.InstancedMesh` em `TerritorySceneAssets.tsx`.
5. **Ferramenta necessária:** Blender 4.0.2 (`bpy.ops.object.join`) + Three.js `InstancedMesh`.
6. **Viabilidade técnica:** Alta (redução projetada >80% nos draw calls).
7. **Evidência do resultado após correção:** `RELATORIO-PERFORMANCE.md` (comparativo V2 × V3 nas mesmas condições).

### GAP-10 — Interface Completa do Produto e Remoção do Laboratório 3D
1. **Característica esperada (Seções 13 e 18):** Fluxo único oficial do jogo sem botão `"Explorar laboratório 3D"`; Login, Mapa de Aventura, Tela de Carregamento com curiosidade do território, HUD minimalista V3, Passaporte, Pausa, Vitória, Derrota e Tela Final do Templo do Saber com identidade artística coesa de aventura.
2. **Característica atual (V2):** `MapScreen.tsx` ainda exibia o banner `"Explorar laboratório 3D"` e visual azul-painel genérico; territórios 2–40 abriam o quiz 2D antigo.
3. **Causa identificada:** Integração parcial mantida durante a transição da V2.
4. **Solução proposta:** Remover completamente `ARENA_3D` / `"Explorar laboratório 3D"` da interface pública; reformular `LoginScreen`, `MapScreen`, `LoadingScreen`, `PassportScreen`, `GameHUD` e `CampaignFinaleScreen` com estética coesa de aventura, seletor de capítulos desbloqueados e tutorial integrado.
5. **Ferramenta necessária:** React 19 + Tailwind CSS + Lucide.
6. **Viabilidade técnica:** Alta.
7. **Evidência do resultado após correção:** `docs/validation/os-tvx-003/ui/*.jpg` + QA automatizado verificando ausência total do botão de laboratório.
