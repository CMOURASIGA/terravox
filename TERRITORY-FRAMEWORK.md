# TERRITORY FRAMEWORK — Arquitetura Modular dos 40 Territórios (OS-TVX-003)

> **Contrato funcional, não direção artística.** Campos e mapeamentos de kits/arquétipos atuais são inventário da V3 e podem ser adaptados após homologação artística. Não determinam ferramenta, geometria ou estilo. Consulte [ART-BIBLE-TERRAVOX.md](./ART-BIBLE-TERRAVOX.md).

> **Branch:** `work/antigravity-terravox-production-v3`
> **Objetivo:** Separar integralmente o motor compartilhado de aventura 3D dos dados, biomas, assets, física, missões, Guardiões, conteúdo educacional e áudio de cada um dos 40 territórios (10 níveis).

---

## 1. Separação de Camadas

```text
src/game/
├── types.ts                      # Tipos base de simulação, HUD e perfis gráficos
├── graphicsProfiles.ts           # 3 perfis gráficos (Econômico / Equilibrado / Cinematográfico)
├── physicsSystem.ts              # Física paramétrica (terrestre, subaquática, baixa gravidade lunar/orbital, gelo)
├── characterController.ts        # Controlador de Iara (salto, esquiva, nado/flutuação, gravidade por território)
├── cameraController.ts           # Câmera orbital livre 360°, lock-on, anti-oclusão, Gamepad/toque
├── combatEngine.ts               # Combate real (combo 3x, habilidade elemental desbloqueada, i-frames, escudo)
├── guardianAI.ts                 # IA autônoma parametrizada por arquétipo, nível (1–10), ataques e 2 fases
├── companionAI.ts                # Beija-luz contextual adaptado ao bioma e objetivo do território
├── learningSystem.ts             # Motor genérico de 3 pistas ambientais + restauração + 3 Marcos + 5 Relíquias
├── animationController.ts        # Cross-fade suave entre 14 clipes de Iara / Guardião e 6 do Beija-luz
├── worldData.ts                  # Adapter retrocompatível (delega ao manifesto do território ativo)
└── territories/
    ├── types.ts                  # Contrato TerritoryManifest completo
    ├── terrainMath.ts            # sampleTerritoryHeight / getTerritorySurface / getTerritoryColliders determinísticos
    ├── levels1to5.ts             # Manifestos completos dos Territórios 01–20 (Níveis 1–5)
    ├── levels6to10.ts            # Manifestos completos dos Territórios 21–40 (Níveis 6–10)
    └── catalog.ts                # Registro oficial dos 40 territórios + helpers de busca e validação
```

## 2. Contrato `TerritoryManifest`

Cada um dos 40 territórios possui um manifesto próprio contendo:
- **Identidade:** `id`, `level` (1–10), `order` (1–40), `name`, `subtitle`, `regionTitle`, `portalName`, `emoji`, `loadingFact` (curiosidade cultural/científica para a tela de carregamento), `narrativeIntro`, `narrativeVictory`.
- **Bioma & Atmosfera:** `biome` (`rainforest` | `mesoamerican` | `desert` | `autumn_temple` | `alpine` | `underwater` | `savanna` | `orbital` | `sacred_temple` | `ancient_citadel` | `boreal` | `volcanic` | `polar` | `coastal` | `futuristic` | `lunar` | `final_sanctum`), `skyColor`, `fogColor`, `fogDensity`, `sunColor`, `sunIntensity`, `sunPosition`, `hemiSky`, `hemiGround`, `accentColor`, `waterStyle` (`turquoise` | `deep_ocean` | `lava` | `ice` | `none` | `starfield`), `skyEffect` (`sunbeams` | `aurora` | `stars` | `caustics` | `embers` | `petals` | `sand_motes` | `snow`).
- **Topografia & Física:** `terrainProfile` (parâmetros determinísticos de elevação, dunas/crateras/terraços/lagoa/arena usados 1:1 pela física e pela malha 3D), `physicsMode` (`standard` | `underwater` | `low_gravity` | `icy`), `gravity`, `moveSpeedScale`, `jumpImpulseScale`, `groundSurface`.
- **Assets 3D Sob Demanda:** `environmentGlb` (quando dedicado, ex.: Brasil `environment.glb`, ou terreno PBR paramétrico + kit arquitetônico `architectureGlb` + `floraPreset`), `guardianArchetype` (`roots` | `sunstone` | `wind` | `coral` | `frost` | `astral`), `guardianTint`, `guardianScale`.
- **Investigação Ambiental & Habilidade:** `focusSite` (ponto central a restaurar — ex.: Nascente, Relógio Solar, Oásis, Jardim Zen, Recife, Reator Orbital), `clues` (3 pistas contextuais reais do território), `abilityName` (ex.: *Pulso das Águas*, *Raio Solar*, *Sopro do Vento*, *Onda de Coral*, *Impulso Estelar*), `abilityColor`.
- **Marcos do Saber (100% Offline):** `shrines` (3 Marcos temáticos com pergunta revisada, 4 alternativas distintas, resposta correta e explicação educativa real — zero dependência de internet ou API).
- **Relíquias & Guardião:** `relics` (5 Relíquias culturais/naturais próprias), `guardian` (`name`, `title`, `maxHp`, `speedScale`, `attackPattern`, `phase2Trigger`, `vulnerabilityHint`, `colorPrimary`, `colorPhase2`).
- **Recompensas & Áudio:** `rewards` (`xp`, `coins` — preservando Brasil `150 XP / 40 moedas` e escalonando até o Templo Final do Saber), `audioTheme` (`forest` | `desert` | `oriental` | `ocean` | `ice` | `volcanic` | `space` | `citadel`).

## 3. Carregamento Sob Demanda e Liberação de Memória

- Apenas o kit arquitetônico e o Guardião do território atualmente ativo são carregados pelo `TerritoryWorld3D.tsx`.
- Ao sair de um território ou trocar para outro, geometrias/materiais procedurais locais são liberados via `dispose()` no cleanup de `useEffect`, evitando vazamento de memória em campanhas longas entre os 40 territórios.
- A persistência `Schema v4` (`src/lib/progressRepository.ts`) guarda o estado por `territoryId` (`terravox.territory.v4.<player>.<territoryId>`) e migra automaticamente dados legados de V1, V2 e V3 (`terravox.brazil-adventure.v3.*`) sem apagar progresso.
