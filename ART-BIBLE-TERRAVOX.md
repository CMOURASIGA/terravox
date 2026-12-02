# ART BIBLE — TERRAVOX (V2.0)

> **Status do GATE 01 (Direção Artística):** `AGUARDANDO HOMOLOGAÇÃO DO PRODUCT OWNER`
> **Versão:** 2.0 (OS-TVX-002)
> **Referência de Qualidade Artística:** *Kena: Bridge of Spirits* (Ember Lab — `https://www.emberlab.com/`) — utilizada exclusivamente como padrão de direção artística, acabamento PBR estilizado, iluminação atmosférica e narrativa ambiental, preservando **100% de identidade original brasileira do TerraVox**.
> **Aviso sobre Imagens:** Todas as imagens referenciadas em `docs/art-bible/concepts/` são **ARTES CONCEITUAIS** de direção visual. Elas **NÃO** representam screenshots do jogo renderizado em tempo real (as evidências reais de render e gameplay são registradas separadamente em `docs/validation/os-tvx-002/`).

---

## 1. Conceito Artístico e Personalidade Visual

**TerraVox** é um jogo de aventura 3D de ação, exploração e descoberta onde a aprendizagem nasce do contato vivo com ecossistemas e patrimônios culturais do mundo. A primeira região de referência é a **Floresta do Brasil (Mata Atlântica)**.

- **Personalidade Visual:** *Realismo Estilizado Orgânico* — superfícies táteis com materiais PBR críveis (madeira lascada, granito musgoso, linho tramado, couro desgastado), silhuetas expressivas e limpas, cores ricas e quentes equilibradas por sombras esmeralda profundas e luz solar filtrada pelo dossel.
- **Público-Alvo:** Adolescentes (12+) e adultos. Evitar estritamente estética infantil simplificada, proporções "chibi" exageradas ou aspecto de brinquedo plástico/geométrico.
- **Pilares Visuais:**
  1. **Natureza Viva e Assimétrica:** Nenhuma árvore, pedra, raiz ou ruína deve parecer repetida mecanicamente. Curvas orgânicas, erosão e sobreposição de vida (musgo sobre pedra, bromélias sobre troncos).
  2. **Legibilidade na Ação:** O jogador sempre lê em <0,3s o caminho navegável, o objeto interativo, a postura de ataque do Guardião e os efeitos mágicos sem depender de setas de sistema administrativo.
  3. **Magia como Fenômeno Natural:** Energia espiritual de água e floresta (turquesa, esmeralda e âmbar solar), sutil e orgânica — nunca neon industrial ou emissão estourada que oculte a modelagem.

---

## 2. Linguagem de Formas e Silhuetas

- **Formas Primárias:**
  - **Iara (Heroína):** Silhueta ágil e acolhedora, baseada em curvas suaves com ângulos práticos de equipamento (túnica assimétrica, trança lateral com movimento, alça diagonal da bolsa de cartógrafa, cajado orgânico sinuoso mais alto que o ombro).
  - **Guardião das Raízes (Chefe Ancestral):** Silhueta monumental em triângulo invertido assimétrico — ombros largos de granito musgoso e vegetação epífita, tronco entrelaçado de raízes vazadas ao redor de um núcleo energético, braços longos assimétricos terminando em garras de madeira viva, pernas-raízes ancoradas no solo.
  - **Beija-luz (Companheiro Espiritual):** Gota aerodinâmica elegante com crista de penas luminosas e cauda dupla longa em fitas translúcidas que desenham a trajetória do voo no ar.
  - **Portal das Águas (Arquitetura Ancestral):** Dois monólitos assimétricos de pedra talhada inclinados em arco aberto, abraçados por raízes vivas e atravessados por uma cortina de água — quebrando completamente a forma circular modular repetitiva da entrega anterior.

---

## 3. Proporções dos Personagens

| Personagem | Altura (m) | Proporção Cabeça:Corpo | Silhueta-Chave | Observações |
|---|---:|---|---|---|
| **Iara** | `1,68 m` | `1 : 5,8` (estilizada jovem-adulta) | Trança lateral, túnica esmeralda, bolsa diagonal, cajado de `1,85 m` | Anatomia contínua, mãos com 5 dedos, ombros e cintura definidos, botas firmes |
| **Guardião das Raízes** | `3,85 m` | `1 : 6,5` (massivo/ombros `2,7 m`) | Ombros rochosos assimétricos, bromélias vivas, máscara de madeira rúnica | Centro de massa baixo e imponente; 2,3× a altura de Iara |
| **Beija-luz** | `0,38 m` (envergadura `0,56 m`) | Cabeça expressiva com olhos luminosos | Bico fino curvado, asas em leque, cauda de fitas de `0,65 m` | Sempre legível a média distância sem virar esfera de luz |

---

## 4. Paleta de Cores Oficial (Floresta do Brasil)

| Função | Hex Principal | Hex Secundário | Uso |
|---|---|---|---|
| **Dossel & Mata Atlântica** | `#234B36` (Verde Mata) | `#3D6E47` (Folha Iluminada) | Folhagens, samambaias, musgo |
| **Terra Úmida & Troncos** | `#4E3B2B` (Casca Escura) | `#7D6145` (Trilha Batida) | Solo da trilha, troncos, raízes |
| **Granito & Ruínas** | `#4A5550` (Pedra Sombreada) | `#6E786E` (Granito Erodido) | Rochas, Portal, Marcos do Saber |
| **Flora Focal (Acento)** | `#8A56AC` (Jacarandá) | `#C84638` (Bromélia Rubra) | Pontos de interesse e contraste quente |
| **Vestuário Iara** | `#1E6B63` (Linho Esmeralda) | `#6E432C` (Couro Curtido) | Identidade da heroína legível contra a mata |
| **Magia da Água (Iara/Beija-luz)** | `#38E8D8` (Turquesa Nascente) | `#99FFF4` (Brilho Espiritual) | Pulso das Águas, runas purificadas, Beija-luz |
| **Corrupção / Fase 2 Guardião** | `#D95B26` (Âmbar Brasa) | `#8F1D2C` (Cerne Tensionado) | Telégrafo de ataque, corrupção das raízes |
| **Luz Solar (Key Light)** | `#FFE4B5` (Sol Dourado) | `#7EA9C4` (Céu / Fill Frio) | Contraste quente/frio estilo *Kena* |

---

## 5. Materiais, Texturas e Padrão PBR

Todos os ativos nos perfis **Equilibrado** e **Cinematográfico** utilizam `MeshStandardMaterial` com PBR completo (Albedo/BaseColor, Normal Map, Roughness Map e Ambient Occlusion quando aplicável). O perfil **Econômico** reduz resolução/sombras e simplifica shaders apenas onde necessário, sem nunca degradar permanentemente os arquivos-fonte ou os perfis superiores.

- **Pele (Iara):** Roughness `0,52–0,62`, leve subtom quente nas maçãs do rosto e orelhas, zero brilho plástico.
- **Tecido de Linho (Túnica):** Roughness `0,84–0,92`, micro-relevo de trama PBR (`cotton_jersey` CC0 tintado) com barra bordada em padrão geométrico brasileiro original.
- **Couro (Botas, Cinto, Bolsa, Braçadeiras):** Roughness `0,55–0,70`, textura PBR `brown_leather` CC0 com normal map e desgaste nas dobras.
- **Madeira / Casca (Cajado, Guardião, Árvores):** Roughness `0,78–0,94`, textura PBR `bark_brown_01` / `bark_willow` CC0 com fissuras pronunciadas no normal map.
- **Granito & Musgo (Portal, Rochas, Ombros do Guardião):** Roughness `0,75–0,90`, texturas PBR `dark_rock` e `aerial_grass_rock` CC0 com variação de umidade perto da água (`roughness 0,25` nas bordas molhadas).
- **Metal (Bússola, Fivelas, Fecho da Trança):** Latão envelhecido (`metalness 0,82`, `roughness 0,32`).
- **Água (Nascente, Riacho, Cachoeira, Portal):** Superfície translúcida esmeralda-turquesa com ondulação animada, espuma nas quedas e baixa rugosidade (`roughness 0,08`).

---

## 6. Vegetação, Arquitetura, Iluminação e Atmosfera

- **Vegetação em 4 Estratos:**
  1. *Emergente / Dossel:* Jequitibás monumentais com raízes sapopemas e Jacarandás floridos (lilás-violeta), criando arco natural sobre clareiras.
  2. *Sub-bosque Médio:* Árvores jovens tropicais, embaúbas, cipós suspensos.
  3. *Arbustivo / Epífito:* Samambaias (`fern_02`), antúrios (`anthurium_botany_01`), calatéias (`calathea_orbifolia_01`), bromélias rubras sobre rochas e troncos.
  4. *Rasteiro:* Tapetes de musgo (`moss_01`), raízes expostas (`pine_roots`), folhas caídas no solo (`brown_mud_leaves_01`).
- **Arquitetura Ancestral:** Ruínas megalíticas pré-coloniais estilizadas — blocos assimétricos de granito talhado, degraus parcialmente engolidos por raízes, bacias de água esculpidas e glifos geométricos originais inspirados em fluxos de rio e espirais botânicas.
- **Iluminação e Atmosfera:**
  - Sol direcional quente (`#FFE0A8`, ângulo lateral 38° para gerar sombras longas e volume nos rostos e rochas).
  - Luz hemisférica (`#A8D5E8` céu / `#2D4532` rebote úmido do solo).
  - Rim light suave nas silhuetas dos personagens para separá-los do fundo escuro da mata.
  - Neblina atmosférica exponencial sutil (`#8CB6A6` / `#3C6658` conforme a zona) criando profundidade real entre primeiro plano, plano médio e serras distantes 3D (proibido usar parede plana como substituto de horizonte).
  - Raios crepusculares volumétricos suaves (god rays) e vagalumes/esporos discretos.

---

## 7. Linguagem Visual da Magia

- **Pulso das Águas (Iara + Beija-luz):** Onda concêntrica translúcida turquesa com filamentos de gotículas e runa espiral no chão; ao atingir corrupção ou mecanismos naturais, converte tons escuros/âmbar em luz esmeralda viva.
- **Ataque Básico (Cajado):** Arco de luz fluida seguindo a ponta do cajado (trilha rápida em crescente turquesa-branco, <0,25s).
- **Magia do Guardião:**
  - *Fase 1 (Equilíbrio Tensionado):* Fendas turquesa-douradas pulsantes, ondas de raízes brotando do solo com poeira e folhas.
  - *Fase 2 (Corrupção Desperta):* Veios âmbar-brasa e escudo entrelaçado de corrupção que somente o *Pulso das Águas* (aprendido na Nascente) consegue estilhaçar.

---

## 8. Direção de Animação e Direção Sonora

- **Animação:** Curvas orgânicas com antecipação, peso e follow-through. Transições com `crossFade` (0,12s–0,24s), velocidade do ciclo sincronizada ao deslocamento real no solo (zero foot sliding), sobreposição de movimento secundário (trança e capa de Iara; fitas da cauda do Beija-luz; cipós do Guardião).
- **Áudio:** Paisagem sonora 100% offline e reativa — vento nas copas, fluxo espacializado da nascente/cachoeira, pássaros da Mata Atlântica (bem-te-vi/sabiá sintetizados organicamente), passos diferenciados por superfície (terra, grama, pedra, água rasa), madeira/energia no cajado, percussão ancestral grave no confronto com o Guardião e harpa/flauta pentatônica suave nas descobertas.

---

## 9. Interface, Tipografia e Iconografia

- **Filosofia:** 90%+ da tela livre para o mundo 3D. Aparência de jogo de aventura AAA/indie de alto acabamento — **zero cartões administrativos, zero bordas grossas de dashboard web**.
- **HUD Ativo:**
  - *Topo esquerdo:* Barra esguia orgânica de Vida (esmeralda) + segmentos de Energia Espiritual (turquesa) + barra fina de Vigor/Esquiva com ornamento botânico sutil.
  - *Topo centro:* Bússola horizontal translúcida discreta indicando pontos cardeais e ícone do objetivo atual.
  - *Canto inferior esquerdo:* 3 medalhões circulares compactos (Ataque Cajado, Pulso das Águas, Esquiva) com preenchimento radial de cooldown.
  - *Contextual/Diegético:* Anel discreto `[E]` quando próximo a elemento interativo; barra cinematográfica do Guardião no topo/base somente durante o confronto.
  - *Sob demanda (`Esc` / `Tab` / `J`):* Diário da Floresta, Mapa, Passaporte, Configurações e Perfis Gráficos.
- **Tipografia:** Sans-serif geométrica limpa para HUD (`Inter`/`Plus Jakarta Sans`/system UI) combinada com títulos serifados/orgânicos elegantes nos nomes de regiões e chefes.

---

## 10. Identidade dos Territórios Futuros e Guardiões

Esta Art Bible estabelece a regra estrutural para os 40 territórios (10 níveis): cada território preserva o núcleo **Iara + Beija-luz + Portal + Guardião Elemental + Aprendizagem Prática**, variando paleta, bioma, arquitetura e silhueta do Guardião (ex.: Brasil = Mata Atlântica / Guardião das Raízes; México = Floresta de Pedra / Guardião Solar; Egito = Oásis e Dunas / Guardião das Areias; Japão = Bosque de Bambu / Guardião das Brumas). Nenhum território adicional será produzido em escala antes da aprovação do **GATE 02/04** da Floresta do Brasil.

---

## 11. Referências Visuais Conceituais (ARTE CONCEITUAL — NÃO É SCREENSHOT DO JOGO)

| Componente | Arquivo Conceitual | Foco de Direção |
|---|---|---|
| **Iara (Frente, 3/4, Costas)** | `docs/art-bible/concepts/concept-iara.jpg` | Anatomia estilizada, túnica esmeralda bordada, couro, bolsa de cartógrafa, cajado orgânico |
| **Guardião das Raízes** | `docs/art-bible/concepts/concept-guardian.jpg` | Raízes entrelaçadas, granito musgoso, bromélias vivas, máscara rúnica, núcleo no peito |
| **Floresta do Brasil (Mood)** | `docs/art-bible/concepts/concept-forest.jpg` | Jacarandás, jequitibás, cachoeira, ruínas, iluminação volumétrica, profundidade em camadas |
| **Beija-luz & Portal das Águas** | `docs/art-bible/concepts/concept-beijaluz-portal.jpg` | Plumagem e cauda em fitas; monólitos assimétricos erodidos com raízes e cascata |
| **HUD Minimalista de Aventura** | `docs/art-bible/concepts/concept-hud.jpg` | 90% tela limpa, barras orgânicas, bússola superior, medalhões de habilidade |

---

## 12. Exemplos de Resultados Inadequados (O Que Fica Explicitamente Proibido)

Com base na auditoria da entrega anterior (`3abf58d`), os seguintes padrões são **reprovados automaticamente**:

1. **Personagem modular / "boneco de cápsulas":** Guardião montado por esferas, tubos soltos e anéis flutuantes (NC-001 — `3abf58d`).
2. **Rosto projetado em ovo geométrico / mãos sem articulação:** Iara v1 com 8 ossos, dedos em bolinhas desconectadas e sem cotovelos/pulsos/joelhos completos (NC-002 — `3abf58d`).
3. **Portal em anel de blocos idênticos:** 21 cilindros repetidos em círculo sem erosão, raízes ou arquitetura orgânica (NC-002 — `3abf58d`).
4. **Floresta plana com cilindros retos e parede de fundo fake:** Terreno sem desníveis jogáveis e imagem plana substituindo profundidade 3D.
5. **Degradação permanente para `MeshLambertMaterial` sem sombras:** Sacrificar PBR e sombras reais em todos os perfis gráficos (NC-006).
6. **HUD administrativo com cartões pesados:** Múltiplos botões, badges e barras cobrindo a cena 3D (NC-008).
7. **Combate-questionário estático:** Reduzir o confronto a clicar em alternativas enquanto o chefe fica parado aguardando (NC-003).
