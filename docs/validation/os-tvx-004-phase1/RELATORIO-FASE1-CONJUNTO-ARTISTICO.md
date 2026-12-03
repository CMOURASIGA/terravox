# Relatório Consolidado — OS-TVX-004 Fases 0 e 1 (Disponibilização + Conjunto Artístico Integrado)

- **Branch de trabalho:** `work/terravox-art-direction-reset`
- **Preservação integral:** Iara PoC v2 (`5f22557`) preservada 100% inalterada como base artística aprovada pelo PO; motor funcional V3 (`4c58da7`) e branches protegidas (`main`, `develop`, V1, V2, V3) preservados intactos.
- **Status formal:** **Fases 0 e 1 concluídas e validadas tecnicamente — execução artística pausada aguardando aprovação expressa do Product Owner** antes de avançar para a Fase 2 (expansão aos demais Guardiões e aos outros 39 territórios) e Fase 3 (resolução das 4 NCs).

---

## 1. Fase 0 — Disponibilização Imediata da Versão Jogável (Iara PoC v2 + 40 Territórios)

- **Infraestrutura utilizada:** GitHub Actions gratuito em runner real **`windows-latest`** (sem merge em `develop` ou `main`, sem serviços pagos, sem deploy em produção).
- **Workflow atualizado e executado:** [`.github/workflows/terravox-offline-preview.yml`](../../../.github/workflows/terravox-offline-preview.yml) + [`scripts/build-offline-package.mjs`](../../../scripts/build-offline-package.mjs) (empacotamento multiplataforma Linux/Windows).
- **Execução verificada (100% verde em `2m25s`):**
  - **URL oficial no GitHub Actions:** `https://github.com/CMOURASIGA/terravox/actions/runs/47108409327`
  - **Commit empacotado:** `71903d2` (contendo integralmente a Iara PoC v2 `5f22557` + 40 territórios V3)
  - **Validação em Windows real (`windows-latest`):** extração do `TerraVox-Windows.zip` em pasta limpa e inicialização real do servidor offline **usando o binário embarcado `runtime/node.exe` (Node.js v22.14.0 LTS MIT — zero instalação manual do Node.js)** com `smoke-offline-package.mjs` servindo SPA + 24 GLBs com HTTP 200!
- **Artefatos diretamente baixáveis pelo PO (retenção 30 dias):**
  1. **`TerraVox-Windows-Autocontido`** (`183 MB`, ID `15720159503`): contém `TerraVox-Windows.zip`, `SHA256SUMS.txt`, `VERSAO.txt` e `MANUAL-INSTALACAO.md`. Basta extrair e dar duplo clique em `INICIAR_TERRAVOX.cmd`.
  2. **`TerraVox-Offline-e-Source`** (`360 MB`, ID `15721032922`): contém `TerraVox-Offline.zip`, `TerraVox-Source.zip`, `SHA256SUMS.txt` e `VERSAO.txt`.

---

## 2. Fase 1 — Validação do Conjunto Artístico Integrado (Iara + Beija-luz + Guardião das Raízes + Floresta do Brasil)

### 2.1 Beija-luz Reconstruído (`public/assets/forest-v2/spirit.glb` — Alvo: Ref 03)
- **Abordagem artística:** ruptura completa com o modelo V3 (brinquedo plástico com asas em lâmina). Corpo de beija-flor esculpido com Catmull-Clark Subsurf, bico fino levemente arqueado para baixo, olhos brilhantes com brilho especular e pálpebras douradas, pezinhos recolhidos, **50 penas individuais curvas em 3 camadas anatômicas (25 por asa)** com transição esmeralda → ouro translúcido e nervura central, **11 plumas caudais longas turquesa com poeira estelar dourada** e 2 filamentos mágicos delicados.
- **Métricas reais:** `7.767,1 KB` | `18.606` tris | `14` bones | `9` materiais PBR | `10` texturas | **`6` animações preservadas** (`Hover`, `Dart`, `Alert`, `Guide`, `Celebrate`, `MagicAssist`).
- **Fonte editável:** `art/phase1/sources/beijaluz_v4.blend` (`art/phase1/build_beijaluz.py`).
- **Evidências:** `docs/validation/os-tvx-004-phase1/beijaluz/01..06` (4 vistas Cycles + in-game close + comparativo Ref 03 × V3 × Fase 1).

### 2.2 Guardião das Raízes Reconstruído (`public/assets/forest-v2/guardian.glb` e `public/assets/v3/guardians/guardian-roots.glb` — Alvo: Ref 02)
- **Abordagem artística:** espírito ancestral monumental (`~3,85 m`) construído com raízes nodosas entrelaçadas e Subsurf suave sobre texturas PBR fotogramétricas CC0 (`bark_willow` Poly Haven aprimorada) e musgo aveludado, galhada ramificada de cervo-árvore, rosto esculpido com sobrancelhas nodosas, olhos âmbar incandescentes (`Guardian_EyesMask`), orelhas pontudas com brilho âmbar interno, coroa de musgo com gema esmeralda na testa, **coração de cristal esmeralda lapidado (`Guardian_HeartCrystal`) + gema âmbar secundária no plexo solar** e mãos com garras de 4 dedos.
- **Métricas reais:** `2.279,4 KB` (**−64%** em relação aos `6,31 MB` da V3!) | `27.280` tris | `24` bones | `5` materiais PBR | `6` texturas | **`14` animações preservadas** (`Rest`, `Awaken`, `Alert`, `Move`, `Windup`, `AttackMelee`, `AttackMagic`, `AttackAoE`, `Defend`, `Hit`, `Recover`, `PhaseChange`, `Purify`, `Defeat`).
- **Fonte editável:** `art/phase1/sources/guardian_roots_v4.blend` (`art/phase1/build_guardian_roots.py`).
- **Evidências:** `docs/validation/os-tvx-004-phase1/guardian/01..06` (4 vistas Cycles + combate real na Arena + comparativo Ref 02 × V3 × Fase 1).

### 2.3 Floresta do Brasil Evoluída (`public/assets/forest-v2/environment.glb` + instâncias PBR — Alvo: Refs 04 & 05)
- **Terreno orgânico contínuo 1:1 com a física (`sampleBrazilExactHeight`):** mapa PBR 2048×2048 sem bordas retangulares duras, unindo prado ensolarado da Mata Atlântica, trilha orgânica de terra ocre com pedras musgosas, leito de pedregulhos do riacho e encostas naturais.
- **Falésias, ruínas e cachoeiras:** falésias rochosas em terraços com prateleiras de musgo, ponte ancestral sobre a garganta da cascata, colunata oeste envolvida por raízes, escadarias de pedra, cidadela distante ao norte, **4 cachoeiras animadas em camadas** com textura espumante (`brazil_waterfall_rgba.png`) e lagoa/riacho turquesa cristalino.
- **Vegetação exuberante via `THREE.InstancedMesh`:** 26 árvores monumentais brasileiras com raízes sapopemas, cipós e copa pictórica (`brazil_canopy_tree.glb`, `753 KB`), 14 palmeiras tropicais arqueadas (`brazil_palm.glb`, `489 KB`), 12 rochas musgosas fotogramétricas CC0 (`boulder_01.glb`) e 30 plantas CC0 (`fern_02`, `anthurium`, `calathea`).
- **Atmosfera ensolarada (Ref 05):** cúpula celeste em gradiente azul-dourado (`BrazilSkyDome`) + iluminação solar quente (`#fff0c4`) e névoa aérea suave exclusivamente para `brasil` nesta fase.
- **Métricas reais:** `environment.glb` `4.356,0 KB` (**−53%** vs `9,20 MB` da V3) | `16.310` tris | Em `Equilibrado` (PBR + sombras reais): **`184` draw calls na Arena** e **`249` draw calls na Clareira** (`shadowsEnabled: true`, `0` erros console/página/HTTP).
- **Evidências integradas:** `docs/validation/os-tvx-004-phase1/integrated/01..06` (panorâmica, 3ª pessoa com Iara + Beija-luz, ponte/cachoeiras/lagoa, combate real contra o Guardião, comparativo Antes × Depois, vídeo H.264 MP4 `06-phase1-integrated-showcase.mp4` de `1,29 MB` / `64,68 s` e prancha de quadros-chave).

---

## 3. Matriz de Estado Transparente (Seção 16 da OS-TVX-004)

| Item / Entrega | Implementado | Testado Automat. | Validado Visualmente | Aprovado pelo PO | Pendente Hardware Físico | Bloqueado |
|---|:---:|:---:|:---:|:---:|:---:|:---:|
| **Iara PoC v2 (`explorer.glb`)** | Sim (preservada) | PASS | Sim | **Aprovada c/ ressalvas** | FPS GPU física | Não |
| **Fase 0 — Pacote Windows Autocontido (`run #47108409327`)** | Sim | PASS (`windows-latest` + `runtime/node.exe`) | N/A | Aguardando teste PO | Duplo clique presencial Windows 10/11 | Não |
| **Fase 1 — Novo Beija-luz (`spirit.glb`)** | Sim | PASS (`validate:assets` 6 clipes) | Sim (Cycles + WebGL2) | **Aguardando PO** | FPS GPU física | Não |
| **Fase 1 — Novo Guardião das Raízes (`guardian.glb`)** | Sim | PASS (`validate:assets` 14 clipes) | Sim (Cycles + WebGL2) | **Aguardando PO** | FPS GPU física | Não |
| **Fase 1 — Floresta do Brasil + Conjunto Integrado** | Sim | PASS (`lint`, `test:core` 9/9, `build`, `smoke`, WebGL2 0 erros) | Sim (4 capturas + vídeo MP4) | **Aguardando PO** | FPS GPU física | Não |
| **Fase 2 — Demais Guardiões & 39 Territórios** | Não iniciada | — | — | Aguardando liberação Fase 1 | — | Aguardando PO |
| **Fase 3 — NCs (`NC-V3-001`..`004`) e Otimização** | `NC-V3-003` (workflow Windows) avançada na Fase 0; demais na Fase 3 | — | — | Aguardando Fase 3 | — | Aguardando PO |

---

## 4. Proveniência e Licenciamento (100% Gratuito / Offline)

- **Base Iara PoC v2 (preservada):** MakeHuman / MPFB2 (**CC0 1.0 Universal**) + cabelo, traje, cajado e texturas autorais TerraVox.
- **Beija-luz Fase 1:** 100% autoral TerraVox (Blender 4.0.2 + texturas PBR pintadas localmente em `art/phase1/generate_phase1_textures.py`).
- **Guardião das Raízes Fase 1:** geometria/escultura autoral TerraVox + base de casca fotogramétrica `bark_willow` Poly Haven (**CC0 1.0 Universal**).
- **Floresta do Brasil Fase 1:** terreno, falésias, ruínas, árvores monumentais e palmeiras autorais TerraVox + flora/rochas fotogramétricas Poly Haven (`fern_02`, `anthurium_botany_01`, `calathea_orbifolia_01`, `boulder_01`, `pine_roots`, `dead_tree_trunk` — todas **CC0 1.0 Universal**).
- *Nenhum serviço pago foi contratado; nenhum asset proprietário de terceiros foi copiado.*

---

## 5. Limitações Honestas Registradas para Decisão do PO

1. **Micro-detalhe facial do Guardião das Raízes:** a silhueta, galhada, orelhas luminosas, cristais esmeralda/âmbar e presença em arena evoluíram fortemente sobre a V3, mas o contraste esculpido de nariz/boca/sobrancelhas em close-up ainda pode ganhar mais nitidez e galhos de ombro mais curvos numa rodada de polimento caso o PO solicite.
2. **Textura das falésias externas na Floresta do Brasil:** as grandes falésias perimetrais compartilham o material de cantaria musgosa (`brazil_stone`) com as ruínas ancestrais; separar uma textura dedicada de rocha estratificada natural para as falésias elevará ainda mais o realismo orgânico na Fase 2/polimento.
3. **Peso de `spirit.glb` (`7,77 MB`) e `explorer.glb` (`10,35 MB`):** ambos incluem mapas PNG 1024–2048 px sem compressão Draco/KTX2 (`libextern_draco.so` ausente no Blender da VM); serão compactados na Fase 3 (otimização) sem perda visual.
4. **Renderização SwiftShader:** todas as capturas e o vídeo MP4 foram gravados em Chromium headless via Vulkan SwiftShader (CPU), validando geometria, PBR, sombras e jogabilidade com 0 erros, mas **não medem FPS de GPU física** (`BLK-002`).
5. **Escopo estrito cumprido:** a execução foi **interrompida ao fim da Fase 1**, aguardando aprovação explícita do Product Owner antes de expandir para os demais Guardiões e os outros 39 territórios (Fase 2).
