# RELATÓRIO TÉCNICO — TerraVox V2 (OS-TVX-002)

> **Versão:** 2.0 (OS-TVX-002)
> **Data:** 2026-12-02
> **Branch:** `work/antigravity-terravox-art-gameplay-v2` (base preservada: `3abf58d`)
> **Status dos Gates Artísticos/Funcionais:** `AGUARDANDO HOMOLOGAÇÃO DO PRODUCT OWNER`

---

## 1. Sumário Executivo da Reconstrução

Em resposta direta às **10 Não Conformidades (NC-001 a NC-010)** da auditoria anterior (`3abf58d`), o TerraVox passou por uma reconstrução estrutural, artística e de jogabilidade completa para a região de referência **Floresta do Brasil**, preservando integralmente os 10 níveis, 40 territórios, Passaporte, Perfil, `questionSource.ts` e funcionamento 100% offline.

## 2. Arquitetura Modular de Simulação (Resolução de NC-003, NC-004, NC-005 e Seção 30)

Toda a lógica de jogo foi desacoplada dos componentes React e do Scene Graph Three.js em módulos TypeScript puros e testáveis (`src/game/`):

| Módulo | Responsabilidade | Principais Recursos |
|---|---|---|
| `src/game/worldData.ts` | Layout semi-aberto e terreno analítico | `sampleTerrainHeight(x,z)` sincronizada 1:1 com Blender (`build_forest_v2.py`), `sampleSurfaceType`, 6 zonas (Clareira, Nascente Comprometida, Bosque dos Jacarandás, Mirante das Samambaias, Ruínas do Saber, Arena do Guardião, Santuário do Portal), 3 pistas ecológicas, 3 Marcos, 5 Sementes de Luz. |
| `src/game/physicsSystem.ts` | Física determinística e colisões | Resolução iterativa em 3 passagens contra cilindros de obstáculos e limites do vale, cálculo de inclinação, recuperação automática anti-stuck (`recoverInvalidPosition`). |
| `src/game/characterController.ts` | Controlador da Iara | Movimento relativo à câmera (`cameraYaw`), caminhada (`4,35 m/s`), corrida (`7,25 m/s`), aceleração/desaceleração suaves, rotação por menor arco, **salto** com gravidade (`-22,5 m/s²`), *coyote time* (`0,12s`), *jump buffer* (`0,12s`), **esquiva** com **invulnerabilidade (`0,36s` i-frames)** e consumo/regeneração de vigor, passos sincronizados à distância real no solo (zero foot sliding). |
| `src/game/cameraController.ts` | Câmera livre 360° em 3ª pessoa | Rotação horizontal 360° irrestrita + pitch limitado `[-0,20, +0,90]`, mouse drag + pointer lock opcional + scroll zoom + toque + **Gamepad API**, ray-march de anti-oclusão contra solo/troncos, recentragem (`R`), **Lock-On opcional no Guardião (`Tab`)**, sensibilidade configurável e `reducedMotion`. |
| `src/game/combatEngine.ts` | Motor de combate 3D em tempo real | Combo de 3 golpes com cajado (setor hitbox frontal), habilidade mágica *Pulso das Águas* (`Q`/Clique Dir.), detecção de impacto hitbox/hurtbox, i-frames com recompensa de Esquiva Perfeita, ondas sísmicas puláveis, hitstop sutil e recuperação limpa após derrota. |
| `src/game/guardianAI.ts` | IA autônoma de 2 Fases do Guardião | Máquina de estados (`Rest`, `Awaken`, `Alert`, `Move`, `Windup`, `AttackMelee`, `AttackMagic`, `AttackAoE`, `Defend`, `Hit`, `Recover`, `PhaseChange`, `Purify`). **Fase 2 (≤50% HP)** altera de fato o comportamento: +35% velocidade, telégrafos mais rápidos, leque de 3 projéteis, **Onda Sísmica AoE pulável** e **Escudo de Corrupção** quebrável pelo *Pulso das Águas*! |
| `src/game/companionAI.ts` | IA contextual do Beija-luz | Modos `Hover`, `Guide` (orbita pistas/POIs próximos), `Alert` (avisa telégrafos e escudo), `Dart`, `MagicAssist` (mergulha com Iara no Pulso das Águas) e `Celebrate`. |
| `src/game/learningSystem.ts` | Aprendizagem integrada à jogabilidade | Investigar 3 pistas ambientais → restaurar a Nascente → **desbloquear o Pulso das Águas** + revelar vulnerabilidade do Guardião; 3 Marcos do Saber opcionais ampliam Vida/Energia máxima; 5 Sementes de Luz ampliam dano mágico (+10% cada). |
| `src/game/graphicsProfiles.ts` | 3 Perfis Gráficos (NC-006) | `Econômico` (sem sombras, fallback leve), `Equilibrado` (**PBR `MeshStandardMaterial` preservado + `PCFSoftShadowMap 1024px`**), `Cinematográfico` (**PBR completo + `PCFSoftShadowMap 2048px` + sunbeams + 100% flora/partículas**). |
| `src/game/animationController.ts` | Máquina de animações | `crossFadeTo` suave com política automática de loop/clamp para os **36 clipes** (14 Iara + 14 Guardião + 6 Beija-luz + Shrine/Relic). |

## 3. Reconstrução Artística 3D & Pipeline PBR CC0 (Resolução de NC-001 e NC-002)

- **Pipeline Blender 4.0.2 (`art/v2/`):** Todos os 8 GLBs principais foram reconstruídos com scripts reprodutíveis e arquivos-fonte `.blend` em `art/v2/sources/`, integrando **7 conjuntos de texturas PBR 1K CC0-1.0** (Diffuse + Normal GL + Roughness) e **modelos naturais fotogramétricos CC0-1.0** do Poly Haven (`anthurium_botany_01`, `calathea_orbifolia_01`, `dead_tree_trunk`, `fern_02`, `pine_roots`).
- **Orçamento poligonal da cena base:** `87.508 triângulos` (8 GLBs principais), mantendo teto leve para 60 FPS em hardware desktop dedicado.
- **Limitação transparente (`BLK-003`):** Conforme `SPEC-ART-DIRECTION-V2.md`, a modelagem via Blender CLI headless + PBR CC0 eliminou integralmente o aspecto de "boneco modular/robô" da entrega anterior e entregou rigging de 28/24/10 ossos com 36 animações, mas micro-escultura facial artística feita à mão em GUI (ZBrush/Blender Sculpt) continua disponível como etapa opcional sobre os `.blend` fonte após o GATE 02.

## 4. Persistência Schema v3 e Regra de Recompensas (Resolução de NC-010)

- `src/lib/progressRepository.ts` evoluiu para `PROGRESS_SCHEMA_VERSION = 3`, com migração automática de v2 → v3 (`lowQuality` → `graphicsProfile`), persistência do estado completo da aventura Brasil (`discoveredClues`, `springRestored`, `completedShrines`, `discoveredRelics`, `guardianPurified`, `portalAwakened`) e recuperação silenciosa de JSON corrompido.
- **Resolução definitiva da NC-010:** Todo novo perfil inicia com `coins = 10` (`emptyProfile()` em `src/App.tsx`). A conclusão idempotente da Floresta do Brasil concede **`+150 XP` e `+40 moedas`** uma única vez, resultando em saldo final exato de **`150 XP` e `50 moedas`**.

## 5. Empacotamento e Distribuição Offline (Resolução de NC-009)

- `scripts/build-offline-package.mjs` produz os 3 pacotes oficiais:
  1. `TerraVox-Windows.zip` — **autocontido com runtime oficial portátil `Node.js v22.14.0` (MIT) embutido em `runtime\node.exe`** (zero instalação manual no Windows!).
  2. `TerraVox-Offline.zip` — pacote multiplataforma (Windows/Linux/macOS).
  3. `TerraVox-Source.zip` — snapshot completo do código-fonte.
- Os pacotes são publicados como anexos de **Release de Homologação (Prerelease)** no GitHub para download direto pelo Product Owner (sem publicar em produção nem alterar `main`/`develop`).
