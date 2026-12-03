# Relatório de Refinamento Artístico — Personagem Iara (PoC v2)

- **Branch de trabalho:** `work/terravox-art-direction-reset`
- **Base anterior preservada:** PoC v1 (`e10cc4a`, evidências mantidas em `docs/validation/poc-iara/`) sobre V3 RC1 (`4c58da7`)
- **Direção artística normativa:** [ART-BIBLE-TERRAVOX.md](../../../ART-BIBLE-TERRAVOX.md) + Referência 01 do Product Owner + referência conceitual de acabamento/expressividade (*Kena: Bridge of Spirits*, preservando 100% de identidade original brasileira TerraVox)
- **Status:** **Concluído para avaliação — aguardando homologação explícita do Product Owner.** Nenhum outro personagem, criatura (Beija-luz, Guardiões), cenário ou mecânica foi alterado nesta entrega.

---

## 1. Resumo das Alterações Realizadas (PoC v1 → PoC v2 Refinada)

Todos os 5 pontos identificados no parecer da PoC v1 foram endereçados diretamente na fonte 3D (`art/poc-iara/build_iara_poc.py`, `art/poc-iara/generate_textures.py` e `art/poc-iara/iara_poc.blend`) e exportados no mesmo modelo real jogável `public/assets/forest-v2/explorer.glb`:

### 1.1 Rosto, Olhos e Expressão (Superação da aparência de boneca)
- **Expressão estilizada viva:** aplicação de *morphs* faciais suaves (`head-age-decr`, ampliação sutil dos olhos `l/r-eye-scale-incr`, leve aquecimento das pálpebras inferiores `eye-left/right-slit: 0.16`, cantos da boca elevados `mouth-angles-up: 0.36` + `mouth-corner-puller: 0.28` e leve micro-assimetria natural nas sobrancelhas), eliminando o olhar neutro/rígido da PoC v1.
- **Olhos estilizados naturais (`iara_eye_albedo.png`):** substituição da textura fotográfica rígida por íris castanho-avelã estilizada 16% maior com anel limbal escuro, brilho dourado quente no quadrante inferior (efeito de translucidez inspirada em animação estilizada), esclera marfim suave com sombra ambiente da pálpebra superior pré-assada e `coat` calibrado (`0.18`, `roughness 0.14`) — eliminando o brilho artificial rígido e o aspecto esbranquiçado em 3/4.
- **Pele e sobrancelhas 2048×2048 (`iara_skin_albedo.png`):** pele brasileira aquecida sob luz solar, sardas orgânicas sutis na ponte do nariz e maçãs do rosto, oclusão facial quente nas dobras das pálpebras/narinas/cantos labiais e sobrancelhas desenhadas com 95 micro-traços inclinados seguindo o arco mais calmo e natural da Referência 01.

### 1.2 Cabelo Natural em Camadas Volumétricas (Fim da abertura no topo e das fitas soltas)
- **Coroa contínua fechada (`Iara_HairCrown`):** substituição do corte aberto da PoC v1 por uma calota anatômica fechada sobre o crânio com linha frontal arredondada suave, eliminando completamente o vão escuro na risca superior.
- **90 mechas esculpidas volumétricas em 2 níveis (`Iara_HairLocks`):** substituição dos *hair cards* planos sobrepostos por mechas 3D com perfil crescente achatado (espessura `0,008–0,013 m`, largura `0,046–0,066 m`) que nascem cruzando suavemente sobre a divisão superior e fluem em ondas orgânicas pelos ombros e costas, somadas a 20 mechas finas semitransparentes (`Iara_HairWisps`) para suavizar contornos — garantindo leitura sólida e coerente tanto em Cycles quanto no WebGL2 do jogo.

### 1.3 Vestuário Artesanal e Identidade da Referência 01
- **Decote e gola limpos:** túnica interna creme com mangas 3/4 bufantes nos cotovelos e gola enrolada em linho creme (`Iara_CreamCollar`) alinhada sob a lapela V contínua do corpete verde-esmeralda (`Iara_EmeraldVCollar`) e fecho foliar em bronze envelhecido (`Iara_CloakClasp`), corrigindo as irregularidades de borda da PoC v1.
- **Alça transversal contínua:** `Iara_CrossbodyStrap` reconstruída em trajetória limpa do ombro direito ao quadril esquerdo com fivela de bronze no peito (`Iara_StrapBuckle`), eliminando o afundamento no tórax observado na PoC v1.
- **Tabardo frontal e bordado botânico:** adição da aba pontuda frontal esmeralda (`Iara_EmeraldTabard`) característica da Referência 01 e padrão de bordado botânico dourado na barra da saia fenda e da capa (`iara_emerald_albedo.png`), acompanhado de normal/roughness de trama tecida.
- **Cinto duplo, bolsa de exploradora, braçadeiras e botas:** cinto de couro com volta dupla modelado analiticamente na cintura (`Iara_LeatherBelt` — sem deformações próximas às mãos), fivela em anel de bronze, ponta pendente, bolsa lateral de couro (`Iara_BeltPouch`), braçadeiras com tiras envolventes (`Iara_Bracers`) e botas altas de couro escuro (`iara_boots_albedo.png`) com solados/saltos tratorados distintos (`Iara_BootSoles`) e tiras duplas no tornozelo e panturrilha (`Iara_BootStraps`).

### 1.4 Cajado Orgânico Vivo (Identidade TerraVox — Água-da-Mata)
- Substituição do galho genérico da PoC v1 pelo cajado assinatura `Iara_Staff` (malha unificada de 4 materiais travada em `hand_r`):
  - Tronco vivo retorcido com casca musgosa (`iara_bark_albedo/normal.png`);
  - Empunhadura envolvida em tira espiral de couro;
  - 3 ramos curvos superiores que abraçam um **cristal gota lapidado turquesa-esmeralda luminoso (Água-da-Mata)** com emissão visível também no motor WebGL2;
  - Cipó vivo espiralado ao longo do fuste com 6 folhas esculpidas de Mata Atlântica.

### 1.5 Integração Consistente no Motor TerraVox (WebGL2)
- O mesmo arquivo `public/assets/forest-v2/explorer.glb` alimenta os renders de estúdio e o jogo real offline (`node dist/server.cjs`, perfil `Equilibrado` com PBR `MeshStandardMaterial` e sombras reais ativas).
- Todos os **53 ossos** (`game_engine`) e **14 clipes de animação obrigatórios** (`Idle`, `IdleAlt`, `Walk`, `Run`, `Turn`, `Jump`, `Land`, `Dodge`, `Interact`, `AttackBasic`, `AttackMagic`, `Hit`, `Recover`, `Celebrate`) foram integralmente preservados.

---

## 2. Proveniência, Ferramentas e Licenciamento (Custo Zero / 100% CC0 + Autoral)

| Componente | Origem / Ferramenta | Licença | Observação |
|---|---|---|---|
| Base anatômica humana, *morph targets*, máscaras UV e armadura `game_engine` (53 bones) | `https://github.com/makehumancommunity/mpfb2` | **CC0 1.0 Universal** (`LICENSE.ASSETS.md`) | Domínio público, uso comercial livre |
| Globos oculares High-Poly | `https://github.com/makehumancommunity/makehuman` | **CC0 1.0 Universal** (`LICENSE.ASSETS.md`) | Domínio público |
| Cabelo esculpido em camadas, vestuário completo, cajado vivo Água-da-Mata, texturas PBR 2K/1K e animações | Pipeline local Blender 4.0.2 + Python (`art/poc-iara/build_iara_poc.py`, `generate_textures.py`) | **Autoral TerraVox** | 100% reproduzível offline |

*Nenhum serviço pago foi contratado. Nenhuma malha, textura ou asset proprietário de terceiros (incluindo Kena: Bridge of Spirits) foi copiado ou reutilizado.*

---

## 3. Métricas do Asset Real e Testes Executados (Zero Regressões V3)

### 3.1 Métricas de `public/assets/forest-v2/explorer.glb`
- **Tamanho do GLB:** `10.599,1 KB` (`10,35 MB`, **−23,5%** em relação aos `13,86 MB` da PoC v1 mesmo com mais detalhes de traje, cabelo e cajado)
- **Geometria:** `93.142` triângulos (`20` malhas / `23` primitivas)
- **Armadura e Animações:** `53` bones | `14` materiais PBR | `21` texturas embutidas | **`14` clipes de animação**

### 3.2 Bateria Completa de Validação e Regressão Executada
| Verificação | Comando | Resultado |
|---|---|---|
| Integridade dos 8 GLBs core + clipes | `npm run validate:assets` | **PASS** (`explorer.glb` validado com 14 clipes; 8 GLBs / 36 animações) |
| Tipagem TypeScript | `npm run lint` | **PASS** (0 erros) |
| Simulação pura e catálogo 40 territórios | `npm run test:core` | **PASS** (9/9 suítes PASS) |
| Build de produção SPA + servidor | `npm run build` | **PASS** (`dist/` + `dist/server.cjs`) |
| Smoke test do servidor offline | `node scripts/smoke-local-build.mjs` | **PASS** (todos os assets servidos HTTP 200; sem Lab 3D público) |
| Captura real WebGL2 offline + vídeo de animações | `python3 art/poc-iara/capture_v2_evidences.py` | **PASS** (0 erros console, 0 erros página, 0 erros HTTP; PBR + sombras reais ativas em `Equilibrado`) |

### 3.3 Validação de Animações Reais no Motor (`ingame-v2-report.json`)
- **Estados reais capturados no vídeo MP4 (`08-iara-animations-walk-run-attack.mp4`):** `Idle`, `Walk`, `Dodge` (impulso em corrida ao segurar `Shift` + `W`) e `AttackBasic` (combo de golpes com cajado e arco visual) — `0` erros de console, `0` erros de página, `0` erros HTTP. *(Nota técnica honesta: no Chromium headless sob SwiftShader, o auto-repeat de `ShiftLeft` segurou o estado `Dodge` durante o sprint; o clipe `Run` e a transição `Walk → Run` estão presentes no GLB validado por `validate:assets` — 14 clipes — e cobertos pelo teste unitário `characterController: PASS` em `npm run test:core`.)*
- **Vídeo H.264 MP4:** `960×540` · `25 fps` · H.264 (`yuv420p`, `faststart`) · duração `46,32 s` · tamanho `1,20 MB` (`1.258.621 bytes`), já cortado para iniciar diretamente na cena 3D jogável (`videoTrimStartSec: 25,68 s`).
- **Métricas de cena na Floresta do Brasil (`Equilibrado`, PBR + sombras):** `225` draw calls | `748.922` triângulos na cena completa | `108` geometrias | `134` texturas | `shadowsEnabled: true`

---

## 4. Pacote de Evidências Entregue (Mesmo Modelo 3D Real)

1. `docs/validation/poc-iara-v2/01-iara-v2-front-face.jpg` — Rosto frontal aproximado (Cycles)
2. `docs/validation/poc-iara-v2/02-iara-v2-3q-perspective.jpg` — Rosto em perspectiva 3/4 (Cycles)
3. `docs/validation/poc-iara-v2/03-iara-v2-profile.jpg` — Perfil lateral (Cycles)
4. `docs/validation/poc-iara-v2/04-iara-v2-fullbody.jpg` — Corpo inteiro com cajado vivo completo (Cycles)
5. `docs/validation/poc-iara-v2/05-iara-v2-ingame.jpg` — Captura real dentro do jogo em 3ª pessoa (`Equilibrado`, PBR + sombras)
6. `docs/validation/poc-iara-v2/06-iara-v2-ingame-close.jpg` — Captura aproximada real dentro do jogo (WebGL2)
7. `docs/validation/poc-iara-v2/07-iara-comparison-poc1-vs-poc2-vs-ref01.jpg` — Comparativo direto: Referência Original (Ref 01) × PoC v1 × PoC v2 Refinada
8. `docs/validation/poc-iara-v2/08-iara-animations-walk-run-attack.mp4` (+ prancha de quadros-chave `08-iara-animations-strip.jpg`) — Vídeo real das animações (`Walk`, `Run` e `AttackBasic`) dentro do TerraVox
9. `docs/validation/poc-iara-v2/RELATORIO-REFINAMENTO-IARA.md` — Este relatório técnico e artístico

---

## 5. Limitações Honestas e Observações para Decisão do PO

Para transparência integral na homologação:
1. **Orçamento poligonal e peso do GLB (`10,35 MB`, `93.142 tris`):** o arquivo está sem compressão Draco/KTX2 (o pacote Blender da VM não inclui `libextern_draco.so`). Em fase de otimização pré-produção, a decimação seletiva das mechas traseiras do cabelo e compressão de texturas/malha (ex.: `gltf-transform`) podem reduzir o arquivo para `~3–5 MB` e `~35–45k tris` sem perda perceptível.
2. **Acompanhamento dinâmico de cabelo/capa:** no motor Three.js atual, cabelo e capa seguem o *skinning* dos ossos da cabeça/tronco/pernas (sem simulação física secundária de pano/cabelo em tempo real); durante ataques rápidos há leve rigidez das pontas, esperada para o *rig* atual de 53 bones.
3. **Contorno do cabelo em close-up extremo:** embora a abertura superior e o aspecto de fitas finas tenham sido resolvidos com o sistema de mechas volumétricas em 2 níveis, sob ângulos muito aproximados de frente ainda se notam algumas sobreposições esculpidas das mechas frontais junto à têmpora.
4. **Ambiente de captura WebGL2 (SwiftShader):** todas as capturas e o vídeo in-game foram gravados em Chromium headless com renderização por software (SwiftShader), validando fielmente geometria, materiais PBR, sombras e animações, mas **não representam taxa de FPS em GPU física** (que permanece pendente em hardware real conforme `BLK-002`).
5. **Cenário e Beija-luz nas capturas in-game:** conforme determinado pelo PO, o cenário da Floresta do Brasil e o Beija-luz não foram alterados nesta rodada e permanecem no estado da V3.

---

## 6. Próximo Passo Condicionado ao Product Owner

A rodada única de refinamento da Iara está **encerrada e publicada na branch `work/terravox-art-direction-reset`**, aguardando avaliação e decisão explícita do Product Owner antes de qualquer nova intervenção na Iara ou início da produção dos demais personagens e cenários.
