# Relatório Técnico — TerraVox (Floresta do Brasil 3D)

- **Branch de desenvolvimento:** `work/antigravity-terravox-game` (derivada de `origin/develop`)
- **Referência artística:** *Kena: Bridge of Spirits* — preservando a identidade autoral do TerraVox
- **Stack:** React 19, TypeScript 5.8, Vite 6, Three.js 0.185, React Three Fiber 9, Drei 10, Tailwind CSS 4, Express 4, Blender CLI 4.0.2, Web Audio API

---

## 1. Arquitetura Técnica Implementada

### 1.1 Pipeline 3D e Assets Autorais (`art/igarape/` → `public/assets/forest-v2/`)
Mantivemos intactos os quatro contratos GLB originais (`explorer.glb`, `environment.glb`, `portal.glb`, `spirit.glb`) e expandimos o pipeline Blender headless com `art/igarape/build_brazil_props.py` para eliminar elementos geométricos provisórios e introduzir o chefe e elementos narrativos em 3D:
- **`guardian.glb` (~377 KB):** *Guardião das Raízes* — escultura original em pedra musgosa, raízes sapopemas, coração cristalino emissivo, halo rúnico e galhada florida de ipê-rosa; armadura de 7 ossos (`Root`, `Torso`, `Head`, `Core`, `Halo`, `ArmL`, `ArmR`) com 4 clipes de animação (`Idle`, `Telegraph`, `Hit`, `Purify`).
- **`shrine.glb` (~62 KB):** *Marco do Saber* — pedestal octogonal com raízes e musgo, incrustações douradas e cristal flutuante animado (`Idle`), substituindo definitivamente o anel + octaedro geométrico provisório da base.
- **`relic.glb` (~12 KB):** *Semente de Luz* — cálice orgânico de bromélia com gota cristalina bioluminescente animada (`Idle`) para exploração lateral e colecionismo educativo.
- **Validação automática (`scripts/validate-forest-v2-assets.mjs`):** gate estendido para validar cabeçalho glTF 2.0, primitivas válidas, skins e todos os clipes de animação dos 7 GLBs ativos.

### 1.2 Renderização, Iluminação e Atmosfera (`Forest3D.tsx`, `ForestCinematicAssets.tsx`, `ForestMagicFX.tsx`)
- **Tone Mapping Cinematográfico:** `ACESFilmicToneMapping` com exposição calibrada (`1.06`) e balanço de luz hemisférica + sol direcional quente + preenchimento frontal suave para legibilidade do rosto e manto bordado da Cartógrafa Iara.
- **Atmosfera de Baixo Custo:**
  - `CanopySunbeams`: raios de sol volumétricos inclinados com shader aditivo suave (desabilitados automaticamente no perfil econômico `low`).
  - `AtlanticFireflies`: 110 vaga-lumes turquesa e pólen dourado renderizados em **1 única chamada de desenho** via `THREE.Points` + shader customizado, respeitando `lowQuality` (48 partículas) e `reducedMotion`.
- **Companheiro Espiritual (`Beija-luz`):** iluminação local quente-turquesa acoplada ao pássaro (iluminando Iara ao lado), voo dinâmico em direção ao marco ativo durante o **Pulso Espiritual (`Q`)** e mergulho ofensivo sincronizado aos ataques de conhecimento.

### 1.3 Magia, Combate 3D e Educação Integrada (`BattleScreen.tsx`, `Arena3DPreview.tsx`, `ForestMagicFX.tsx`)
- **Pulso Espiritual (`Q` / botão `Pulso`):** onda bioluminescente expansiva no terreno (shader radial de 24 m) + pilar luminoso temporário no objetivo atual + detecção ampliada de Sementes de Luz (`4,5 m`).
- **Combate Educacional em Tempo Real:**
  - 10 Marcos do Saber distribuídos ao longo da trilha (`z = 4.6` até `-17.0`), alternando entre pergunta rápida, investigação de pista, montagem de estratégia (`OBSERVAR → PENSAR → PROTEGER`) e escolha de recurso; marcos concluídos permanecem purificados em esmeralda ao longo do trajeto.
  - Confronto final em 3D diante do **Guardião das Raízes** (`z = -22.4`) enquadrado pelo **Portal das Águas** (`z = -24.0`), com câmera adaptativa de arena, barra de vida do Guardião, transição visual e narrativa para **Fase 2** (≤50% HP), projétil/onda mágica de conhecimento, recuo/telegraph do Guardião, tremor de câmera controlado (respeitando `reducedMotion`) e purificação final.
  - **Sabedoria da Floresta:** explicações científicas retornadas por `checkAnswer` são apresentadas em cartão não-bloqueante imediatamente após cada resposta e persistidas no **Diário da Floresta**.
  - **Recompensa Idempotente:** controle via referência `rewardClaimed` + deduplicação por `completedMissions` em `App.tsx`, garantindo concessão única de `+150 XP` e `+40 moedas`.

### 1.4 Áudio Procedural Offline (`src/lib/forestAudio.ts`)
- Motor sintetizado 100% em **Web Audio API** (zero arquivos externos ou requisições de rede):
  - Paisagem sonora da Mata Atlântica (vento filtrado nas copas, pad harmônico pentatônico, cantos ocasionais de aves) que transita para pulso rítmico grave durante o confronto com o Guardião.
  - Efeitos sincronizados: passos (cadência de caminhada vs. corrida), Pulso Espiritual, feixe mágico e impacto de conhecimento, contra-ataque do Guardião, coleta de Semente de Luz e despertar do Portal.
  - Desbloqueio seguro na primeira interação do usuário (compatível com políticas de autoplay) + controles de volume e mudo (`M`) persistidos.

### 1.5 Persistência Versionada e Diário (`src/lib/progressRepository.ts`)
- Interface `ProgressRepository` com implementação `LocalStorageProgressRepository` (schema v2) mantendo retrocompatibilidade integral com `terravox.last-player`, `terravox.profile.*` e `terravox.route.*`.
- Recuperação segura contra JSON corrompido, persistência de configurações (`audioMuted`, `masterVolume`, `lowQuality`, `reducedMotion`, `showMetrics`), **Diário da Floresta** (5 Sementes de Luz + saberes aprendidos + melhor sequência) e reinício de progresso com confirmação explícita no Passaporte.

### 1.6 Otimização de Bundle e Empacotamento Offline (`vite.config.ts`, `scripts/build-offline-package.mjs`)
- Separação de chunks de produção (`index` ~173 KB, `r3f` ~429 KB, `three` ~734 KB, `server.cjs` ~21 KB).
- Script `npm run package:offline` produz `offline-preview/` e `dist-package/terravox-floresta-brasil-offline.zip` com `INICIAR_TERRAVOX.cmd` (Windows), `INICIAR_TERRAVOX.sh` (Linux/macOS), `VERSAO.txt`, `MANUAL-INSTALACAO.md`, `dist/` e `node_modules` de produção 100% offline.
