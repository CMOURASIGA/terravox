# SPEC-ART-DIRECTION-V2 — Direção Artística, Avaliação Tecnológica e Capacidade do Ambiente

> **Status do GATE 01:** `AGUARDANDO HOMOLOGAÇÃO DO PRODUCT OWNER`
> **Referência:** OS-TVX-002 (Seções 7, 8, 21, 23, 24, 25)
> **Branch:** `work/antigravity-terravox-art-gameplay-v2` (base: `3abf58d`)

---

## 1. Avaliação da Arquitetura Tecnológica (Seção 7)

### 1.1 Diagnóstico da Stack Atual
Stack atual: **React 18 + TypeScript + Three.js + React Three Fiber (R3F) + WebGL2 + Blender 4.0.2 + GLB/glTF + Vite + Node.js**.

| Critério | Stack Atual (React + Three.js / R3F) | Godot Engine 4 (GDScript / C#) | Babylon.js (TypeScript / WebGL2-WebGPU) |
|---|---|---|---|
| **Qualidade Gráfica (PBR, Sombras, Atmosfera)** | **Alta:** Suporta `MeshStandardMaterial`/`MeshPhysicalMaterial`, normal/roughness/AO maps, `PCFSoftShadowMap`, `ACESFilmicToneMapping`, shaders customizados (água, folhagem, magia) e instancing. A baixa qualidade de `3abf58d` decorreu dos **modelos e da conversão forçada para Lambert**, não da engine. | **Muito Alta (Desktop):** Forward+/Volumetric Fog/SDFGI nativos. Em WebGL/HTML5, Godot 4 ainda sofre restrições de `SharedArrayBuffer`/COOP-COEP e peso de exportação WASM. | **Alta:** Equivalente ao Three.js em PBR e sombras, com física/inspetor embutidos, porém exigiria reescrever 100% da camada 3D já existente. |
| **Animações Esqueléticas & Blending** | **Completa:** `THREE.AnimationMixer` com `crossFadeTo`, layers, morph targets e `SkeletonUtils.clone`. | **Completa:** `AnimationTree` visual. | **Completa:** `AnimationGroup` com blending. |
| **Combate em Tempo Real, Física & IA** | **Completa:** Arquitetura modular em TypeScript puro (`src/game/`) desacoplada do React, executada em timestep fixo/clamped no loop de renderização (`useFrame`), com colisões precisas (terreno heightmap + cilindros/esferas/hitboxes/hurtboxes). | **Nativa:** `CharacterBody3D`, `NavigationAgent3D`. | **Completa:** Havok/Ammo/simulação custom. |
| **Reaproveitamento do Produto Existente** | **100%:** Preserva os 10 níveis, 40 territórios, Passaporte, Perfil, `questionSource.ts`, persistência e build web sem reconstruir do zero. | **0% (Reescrita total):** Exigiria portar UI, dados, persistência, testes e pipeline. | **~45%:** Mantém React/dados, mas descarta toda a camada R3F/Three.js. |
| **Compatibilidade Web & Offline** | **Excelente:** Roda em qualquer navegador moderno sem plugins ou COOP/COEP restritivos. | **Moderada na Web:** Exportação web mais pesada e sensível a headers HTTP. | **Excelente.** |
| **Distribuição Windows Offline** | **Viável gratuitamente:** Pacote self-contained com runtime Node.js portátil oficial (MIT) + lançador `.bat` que abre diretamente o navegador do sistema em `localhost` — zero instalação manual. | **Excelente:** Binário `.exe` nativo. | **Igual ao Three.js.** |
| **Licenciamento e Custos** | **100% Gratuito (MIT).** | **100% Gratuito (MIT).** | **100% Gratuito (Apache 2.0).** |

### 1.2 Recomendação Fundamentada
**MANTER a arquitetura React + TypeScript + Three.js + React Three Fiber + Blender 4.0.2 + GLB**, realizando uma **refatoração arquitetural profunda** para:
1. Separar integralmente a simulação de jogo (`src/game/`) da camada de renderização (`src/components/Forest3D.tsx`) e da UI (`src/components/GameHUD.tsx`).
2. Restaurar materiais PBR (`MeshStandardMaterial`) e sombras reais (`PCFSoftShadowMap`) nos perfis **Equilibrado** e **Cinematográfico**, reservando otimizações agressivas exclusivamente ao perfil **Econômico**.
3. Utilizar Blender 4.0.2 + texturas PBR CC0 + modelos naturais CC0 para resolver a verdadeira causa-raiz da reprovação anterior (modelagem, rigging, texturas e level design).

> **Governança:** Nenhuma migração de engine foi realizada (conforme regra: *"Não realize migração estrutural sem aprovação do Product Owner"*).

---

## 2. Avaliação Real da Capacidade Artística do Ambiente (Seção 8)

Auditoria técnica executada diretamente na VM remota (`Ubuntu 24.04`, `2 vCPUs Intel Xeon`, `7,8 GB RAM`, `84 GB disco livre`, sem GPU dedicada física):

| Recurso | Disponibilidade Real | Capacidade e Limitações |
|---|---|---|
| **Blender CLI 4.0.2 + Python API (`bpy`/`bmesh`)** | **Disponível (`/usr/bin/blender`)** | Modelagem paramétrica avançada, modificadores reais (`SUBSURF`, `SKIN`, `REMESH`, `DISPLACE`, `SMOOTH`, `DECIMATE`, `ARMATURE`), UV unwrapping, materiais PBR `Principled BSDF`, rigging com dezenas de ossos, weight painting suave, curvas Bézier de animação, exportação `.blend` + `.glb` e renderização Cycles/Workbench headless. |
| **Poly Haven API (Assets CC0-1.0)** | **Acessível (HTTP 200)** | Acesso gratuito e legalmente verificável (CC0-1.0, uso comercial permitido) a **texturas PBR fotogramétricas** (Diffuse + Normal + Roughness/ARM: casca, granito, solo de folhas, couro, tecido) e **modelos naturais 3D orgânicos** (samambaias, jacarandá, árvores tropicais, antúrio, calatéia, rochas, musgo, raízes, troncos). |
| **ambientCG (CC0-1.0)** | **Acessível (HTTP 200)** | Catálogo alternativo gratuito de mapas PBR CC0 caso necessário. |
| **Geração de Imagens Conceituais (`generate_image`)** | **Disponível** | Usado exclusivamente para **Concept Art da Art Bible** (explicitamente distinguido de renders/screenshots do jogo). |
| **Playwright + Google Chrome + `ffmpeg 6.1.1`** | **Disponíveis** | Testes automatizados reais, screenshots reais do jogo e gravação de vídeos reais (WebM/MP4) da jogabilidade. |
| **Hardware Gráfico da VM** | **Sem GPU física (SwiftShader CPU)** | Renderização WebGL roda via SwiftShader (software). **Não comprova FPS em GPU física**; testes de performance física Windows continuam exigindo medição em hardware real (registrado em `BLOQUEIOS.md`). |
| **Escultura Manual GUI (ZBrush / Blender Sculpt interativo)** | **Indisponível (ambiente headless)** | **Limitação real documentada:** Scripts Blender CLI + `bmesh` + modificadores (`Subsurf`/`Displace`/`Skin`/`Remesh`) + PBR CC0 atingem um salto drástico sobre `3abf58d` (personagens com anatomia orgânica, 24–28 ossos, texturas PBR reais e 14 animações), porém micro-escultura facial artística estilo filme Pixar/Ember Lab (blendshapes de micro-expressões, grooming fio-a-fio de cabelo) tem teto técnico em pipeline puramente headless. Caso o Product Owner deseje atingir o último degrau cinematográfico de rosto/cabelo após o GATE 02, recomenda-se fornecer ou aprovar um passo complementar de escultura manual em Blender GUI sobre os arquivos `.blend` fonte entregues em `art/v2/sources/`. |

---

## 3. Pipeline de Produção Artística (20 Etapas — Seção 23)

Cada ativo 3D da V2 segue o fluxo reprodutível:
1. Conceito na Art Bible → 2. Definição de silhueta e proporções → 3. Modelagem orgânica em Blender (`art/v2/`) → 4. Deformação escultural (`Subsurf`/`Skin`/`Remesh`/`Displace`) → 5. Refinamento de anatomia/detalhes → 6. Otimização de topologia → 7. UV Mapping limpo → 8. Texturização PBR CC0 + pintura procedural → 9. Materiais `Principled BSDF` (Albedo + Normal + Roughness) → 10. Rigging completo (Iara 28 ossos, Guardião 24 ossos, Beija-luz 10 ossos) → 11. Weight Painting suave por zona/distância → 12. Animações com curvas Bézier (14+14+6 clips) → 13. Otimização de vértices/texturas → 14. Perfis de detalhe (Econômico/Equilibrado/Cinematográfico) → 15. Salvamento do `.blend` fonte + exportação `.glb` → 16. Validação automatizada (`validate-forest-v2-assets.mjs`) → 17. Render de inspeção em estúdio Blender → 18. Integração no jogo → 19. Inspeção visual real in-game e correção → 20. Submissão à homologação do Product Owner.

---

## 4. Perfis Gráficos (Seção 25)

| Parâmetro | Econômico | Equilibrado (Padrão Desktop) | Cinematográfico |
|---|---|---|---|
| **DPR (Resolução)** | `0,75–1,0` (adaptativo) | `1,0–1,35` | `1,25–2,0` |
| **Materiais** | PBR simplificado / Lambert seletivo em software GPU | **PBR `MeshStandardMaterial` completo** (Normal + Roughness) | **PBR `MeshStandardMaterial` completo** + specular ambiental |
| **Sombras (`Canvas shadows`)** | Desligadas ou sombra de contato simples | **Ativas (`PCFSoftShadowMap`, 1024px)** | **Ativas (`PCFSoftShadowMap`, 2048px)** |
| **Partículas / Raios de Luz** | Reduzidas (30%) | Moderadas (70%) | Completas (100% — vagalumes, pólen, sunbeams, gotículas) |
| **Densidade de Vegetação** | Essencial (instanciada) | Rica (instanciada) | Máxima (instanciada + epífitas + flores) |
| **Detecção Automática** | Ativado por padrão apenas em software renderer (SwiftShader/llvmpipe) ou preferência salva | Padrão em GPU física dedicada/integrada | Selecionável a qualquer momento no menu Configurações |
