# ART-BIBLE-TERRAVOX.md — Direção Artística Oficial V3 (OS-TVX-003)

## 1. Visão Artística e Referências Oficiais

A direção artística do **TerraVox V3** alia a referência de qualidade estilizada e cinematográfica de *Kena: Bridge of Spirits* à identidade brasileira e intercultural do TerraVox, ancorada nas **10 imagens de referência fornecidas pelo Product Owner** (analisadas integralmente em [`RELATORIO-GAP-ARTISTICO-V3.md`](./RELATORIO-GAP-ARTISTICO-V3.md)):

- **Estilo:** Estilizado pictórico de alta fidelidade com proporções heroicas naturais, superfícies PBR (`MeshStandardMaterial` com albedo, roughness e normal maps fotogramétricos CC0), iluminação solar expressiva, leitura limpa de silhueta em câmera de terceira pessoa e elementos bioluminescentes que guiam o olhar do jogador.
- **Princípio de Coesão Global:** Todos os **40 territórios (10 níveis)** compartilham o mesmo padrão de acabamento PBR, contraste atmosférico, escala de câmera e legibilidade de combate estabelecidos na **Floresta do Brasil**, variando paleta de cores, arquitetura 3D, vegetação, iluminação, partículas e arquétipo do Guardião conforme a identidade cultural e ambiental de cada destino.

## 2. Protagonista — Iara V3 (`public/assets/forest-v2/explorer.glb`)

- **Referência principal:** Ref 01 (`Screenshot_20261202_203128_ChatGPT.jpg`).
- **Proporções:** Anatomia estilizada jovem esguia (~1:6,8 cabeças), silhueta elegante e leitura imediata de costas, perfil e frente.
- **Cabeça e Expressividade:** Crânio arredondado contínuo, rosto estilizado quente com olhos expressivos em camadas (esclera, íris âmbar-dourada, pupila e brilho especular), sobrancelhas suaves e boca esculpida.
- **Cabelo:** Cascata longa ondulada de cabelo castanho-quente (`Iara_HairCascade`), acompanhada por mechas laterais fluidas emoldurando o rosto — eliminando os cachos tubulares rígidos da V2.
- **Vestimenta:** Capa longa verde-esmeralda esvoaçante com gola em V rebaixada e forro dourado, túnica interna creme/bege, cinto largo de couro com fivela redonda metálica e alça transversal sobre o peito, braçadeiras de couro e botas altas de exploração.
- **Cajado Vivo:** Galho orgânico esguio com nós sutis e cristal turquesa/âmbar bioluminescente no topo que reage aos golpes e ao despertar das habilidades elementais.
- **Rigging & Otimização:** **1 malha unificada multi-material (13 primitivas)**, esqueleto completo com **28 bones** e **14 clipes de animação** (`Idle`, `IdleBreathe`, `Walk`, `Run`, `Jump`, `Fall`, `Land`, `Dodge`, `StaffAttack1`, `StaffAttack2`, `MagicPulse`, `Interact`, `Hit`, `Victory`).

## 3. Companheiro Espiritual — Beija-luz V3 (`public/assets/forest-v2/spirit.glb`)

- **Referência principal:** Ref 03 (`Screenshot_20261202_203142_ChatGPT.jpg`).
- **Design:** Corpo aerodinâmico em gota dourada cintilante, bico fino delicado, asas translúcidas em camadas verde-esmeralda com pontas douradas luminosas e longas plumas caudais turquesa-esmeralda bioluminescentes.
- **Papel Visual:** Guia espacial diegético (órbita suave ao lado da Iara, avança para pistas e santuários próximos, pulsa com luz ciano-esmeralda durante descobertas e combate).
- **Otimização:** **1 malha unificada (7 primitivas)**, **10 bones** e **6 clipes de animação**.

## 4. Família de 6 Arquétipos de Guardiões V3 (`public/assets/v3/guardians/`)

Cada Guardião possui escultura orgânica própria, **24 bones**, **14 clipes de animação** e **1 malha unificada multi-material (4 a 7 primitivas)**, com pélvis esculpida, saias/placas de quadril e articulações orgânicas contínuas:

1. **Guardião das Raízes (`guardian-roots.glb` — Ref 02):** Galhada monumental de cervo em raízes entrelaçadas, rosto arbóreo solene, olhos âmbar incandescentes, orelhas-folhas luminosas, cristal esmeralda lapidado + gema âmbar no peito. (Brasil, Canadá, Nova Zelândia, Indonésia, Vietnã, Galápagos, etc.)
2. **Guardião da Pedra Solar (`guardian-sunstone.glb` — Refs 06/07):** Monólito esculpido em arenito dourado-quente com relevos solares e núcleo incandescente frontal. (México, Egito, Peru, Marrocos, Austrália, Turquia, Chile, Savanas)
3. **Guardião dos Ventos (`guardian-wind.glb` — Ref 08):** Silhueta ágil de madeira laqueada carmim, placas de bronze e asas rúnicas flutuantes. (Japão, China, Tailândia, Índia, Coreia do Sul, França, Itália, Grécia, Escócia, Portugal)
4. **Guardião dos Corais (`guardian-coral.glb` — Ref 09):** Estrutura de recife turquesa com placas de coral magenta/dourado e núcleo bioluminescente marinho. (Recifes do Pacífico, Holanda, Havaí)
5. **Guardião Glacial (`guardian-frost.glb`):** Colosso de gelo translúcido azul-safira com cristas cristalinas e aura boreal. (Andes, Antártida, Islândia, Noruega, Rússia, Suíça, Alasca)
6. **Guardião Astral (`guardian-astral.glb` — Ref 10):** Entidade cósmica de obsidiana estelar, anéis orbitais dourados e núcleo nebular ciano-violeta. (Estação Estelar, EUA, Base Lunar, Templo Final do Saber)

## 5. Kits Arquitetônicos 3D de Bioma V3 (`public/assets/v3/biomes/`)

Além da **Floresta do Brasil V3** (`environment.glb` unificada de 380 para 14 primitivas, enriquecida com arcos monumentais de pedra, raízes gigantes, degraus iluminados e cachoeiras turquesa conforme Refs 04 e 05), foram produzidos **7 kits arquitetônicos PBR** em Blender 4.0.2 (3 a 6 primitivas cada):

- `mexico_pyramid.glb` (Ref 06): pirâmide escalonada mesoamericana com portal esculpido e relevos turquesa.
- `egypt_temple.glb` (Ref 07): templo de colunas papiriformes, obeliscos e esfinge monumental.
- `japan_pagoda.glb` (Ref 08): pagode curvo carmim, portal *torii* e lanternas de pedra entre bordos de outono.
- `ocean_ruins.glb` (Ref 09): arcos submersos musgosos, corais-prato vibrantes e anêmonas luminosas.
- `lunar_outpost.glb` (Ref 10): módulos lunares com faróis âmbar quentes, antenas parabólicas e planeta Terra gigante no céu estrelado.
- `classical_monument.glb`: colunata clássica, arcos de mármore/pedra antiga e obeliscos culturais (Grécia, Itália, França, Escócia, Portugal, EUA, Templo Final do Saber).
- `alpine_peak.glb`: cumes cristalinos, pontes de pedra alpina e santuários de montanha (Andes, Antártida, Islândia, Noruega, Suíça, Alasca).

## 6. Padrão PBR, Iluminação e Perfis Gráficos

- **Materiais PBR preservados em todos os perfis:** `MeshStandardMaterial` com texturas reais CC0 (`Poly Haven`), nunca substituídos por flat shading.
- **Vegetação instanciada (`THREE.InstancedMesh`):** Espécies botânicas CC0 (`fern_02`, `anthurium_botany_01`, `calathea_orbifolia_01`) agrupadas em **3 draw calls totais** na cena da floresta.
- **3 Perfis Gráficos oficiais:**
  - `Econômico`: ideal para GPUs integradas e renderização por software (DPR 1.0, sombras desativadas, PBR preservado).
  - `Equilibrado` (padrão recomendado): sombras reais `PCFSoftShadowMap` 1024×1024, DPR até 1.5, partículas e iluminação volumétrica.
  - `Cinematográfico`: sombras `PCFSoftShadowMap` 2048×2048, DPR até 2.0, alcance de luz e névoa estendidos.
