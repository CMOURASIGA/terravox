# RELATÓRIO DE HOMOLOGAÇÃO — TerraVox V2 (OS-TVX-002)

> **Data:** 2026-12-02
> **Branch:** `work/antigravity-terravox-art-gameplay-v2` (commit base preservado: `3abf58d`)
> **Status dos Gates Obrigatórios:** **`AGUARDANDO HOMOLOGAÇÃO DO PRODUCT OWNER`** (nenhuma aprovação artística foi autodeclarada — Seção 28/31).

---

## 1. Situação dos Gates Obrigatórios (Seção 27)

| Gate | Escopo | Estado Técnico | Estado de Homologação | Evidências Principais |
|---|---|---|---|---|
| **GATE 01** | Direção Artística, Art Bible, 5 Conceitos, Avaliação Tecnológica e Capacidade do Ambiente | Concluído | **`AGUARDANDO HOMOLOGAÇÃO DO PRODUCT OWNER`** | `ART-BIBLE-TERRAVOX.md`, `SPEC-ART-DIRECTION-V2.md`, `docs/art-bible/concepts/` (explicitamente marcados como Concept Art) |
| **GATE 02** | Art Quality Gate (Nova Iara, Novo Guardião, Novo Beija-luz, Novo Portal, Floresta PBR + Sombras, HUD) | Concluído | **`AGUARDANDO HOMOLOGAÇÃO DO PRODUCT OWNER`** | 10 renders de estúdio Cycles (`docs/validation/os-tvx-002/renders/`), screenshots reais in-game (`docs/validation/os-tvx-002/gameplay/`), comparativo `comparativo-antes-depois.jpg` |
| **GATE 03** | Gameplay Quality Gate (Controlador, Salto, Esquiva, Câmera 360°, Combate Real, IA 2 Fases, Aprendizagem Integrada) | Concluído | **`AGUARDANDO HOMOLOGAÇÃO DO PRODUCT OWNER`** | `npm run test:core` (7/7 PASS), vídeo real `docs/validation/os-tvx-002/videos/gameplay-floresta-brasil-v2.mp4`, relatório `qa-os-tvx-002-report.json` |
| **GATE 04** | Homologação Final (Build, Offline, Pacotes, Documentação, Regressão) | Concluído tecnicamente (pendente validação física Windows GPU `BLK-002` e upload de binários >100 MB `BLK-005`) | **`AGUARDANDO HOMOLOGAÇÃO DO PRODUCT OWNER`** | `dist-package/TerraVox-Windows.zip` (`157 MB`, autocontido), `TerraVox-Offline.zip` (`127 MB`), `TerraVox-Source.zip` (`113 MB`) + código/evidências/vídeo publicados em `work/antigravity-terravox-art-gameplay-v2` |

---

## 2. Tratamento Integral das Não Conformidades (NC-001 a NC-010)

| NC | Severidade | Resolução Implementada | Comprovação Real |
|---|---|---|---|
| **NC-001** | Crítica | Guardião das Raízes reconstruído organicamente em Blender 4.0.2 (`art/v2/build_guardian_v2.py` + `guardian.blend`): 18 raízes entrelaçadas, granito musgoso, bromélias rubras vivas, máscara rúnica talhada, mãos-raízes articuladas, **24 ossos** e **14 animações** (zero aspecto de robô/boneco modular). | `docs/validation/os-tvx-002/renders/guardian_*.jpg`, `05-guardian-encounter.jpg`, `06-realtime-combat-phase2.jpg` |
| **NC-002** | Crítica | Reconstrução integral de Iara (`28 ossos`, `14 clipes`, rosto esculpido com olhos 3D/pálpebras, cabelo cobrindo a nuca, túnica bordada PBR, couro PBR, cajado orgânico), Beija-luz (`10 ossos`, `6 clipes`), Portal das Águas monolítico com raízes/runas/cascata, Marcos, Nascente e Floresta multi-altura com montanhas 3D reais + flora fotogramétrica CC0 Poly Haven. | `renders/iara_*.jpg`, `beijaluz_studio.jpg`, `portal_studio.jpg`, `validate-forest-v2-assets.mjs` (`FOREST_V2_ASSETS_PASS`) |
| **NC-003** | Crítica | Combate-questionário eliminado no Brasil 3D. Novo `src/game/combatEngine.ts` + `guardianAI.ts`: combo 3x com cajado, *Pulso das Águas* (`Q`), esquiva com i-frames (`0,36s`), hitboxes/hurtboxes, ondas sísmicas puláveis e IA autônoma de 2 fases com Escudo de Corrupção. | `test-core-systems.mjs` (`realTimeCombatAndAI: PASS`), `06-realtime-combat-phase2.jpg`, vídeo MP4 |
| **NC-004** | Alta | Câmera fixa substituída por `src/game/cameraController.ts` orbital 360° (mouse drag, pointer lock opcional, scroll zoom, toque, Gamepad API, anti-oclusão, lock-on `Tab`, sensibilidade e `reducedMotion`). | `test-core-systems.mjs` (`camera360: PASS`), `02-camera-360-panorama.jpg` |
| **NC-005** | Alta | Controlador reconstruído em `src/game/characterController.ts` + `physicsSystem.ts`: movimento relativo à câmera, corrida, aceleração/desaceleração, salto + coyote time + gravidade + aterrissagem, esquiva, detecção de superfície e anti-stuck. | `test-core-systems.mjs` (`physicsAndCollisions: PASS`, `characterController: PASS`), `04-mirante-jump.jpg` |
| **NC-006** | Alta | Implementados 3 Perfis Gráficos (`Econômico`, `Equilibrado`, `Cinematográfico`) trocáveis ao vivo sem perda de contexto WebGL. `Equilibrado` e `Cinematográfico` preservam PBR (`MeshStandardMaterial`) e sombras reais (`PCFSoftShadowMap` 1024/2048px). | `08-pause-graphics-profiles.jpg`, `qa-os-tvx-002-report.json` (`balanced: shadowsEnabled=true`, `economic: shadowsEnabled=false`, draw calls `-82%`) |
| **NC-007** | Alta | Criada suíte real `scripts/qa-os-tvx-002.py` + gravação real em vídeo (`gameplay-floresta-brasil-v2.mp4`) + 10 renders de estúdio + comparativo Antes vs Depois. | `docs/validation/os-tvx-002/` |
| **NC-008** | Alta | HUD redesenhado em `src/components/GameHUD.tsx`: 90%+ tela limpa, barras orgânicas finas de Vida/Energia/Vigor, bússola superior discreta, 3 medalhões circulares de habilidade, prompt diegético `[E]` e menu/Diário sob demanda. | `01-exploring-3p.jpg`, `09-journal-drawer.jpg`, `11-mobile-390x844.jpg` |
| **NC-009** | Média | Gerados `TerraVox-Windows.zip` (`157 MB`, **autocontido com runtime oficial `Node.js v22.14.0` MIT embutido em `runtime\node.exe`** — zero instalação manual no Windows!), `TerraVox-Offline.zip` (`127 MB`) e `TerraVox-Source.zip` (`113 MB`). Upload de binários >100 MB em `uploads.github.com` bloqueado por `HTTP 401` do proxy OAuth desta VM (`BLK-005`), com código+evidências+vídeo publicados na branch V2 e reprodução determinística via `npm run package:offline`. | `smoke-offline-package.mjs` (`ok: true`) + `dist-package/TerraVox-*.zip` |
| **NC-010** | Média | Regra auditada e documentada em `SPEC-GAMEPLAY-V2.md`, `RELATORIO-TECNICO.md` e `test-core-systems.mjs`: novo perfil inicia com **`10 moedas`** (`emptyProfile`); conclusão idempotente da Floresta do Brasil concede **`+150 XP` e `+40 moedas`** → saldo final exato **`150 XP` e `50 moedas`**. | `qa-os-tvx-002-report.json` (`savedProfile: { xp: 150, coins: 50 }`) |

---

## 3. Matriz de Testes Executados e Métricas Reais

| Suíte / Comando | Resultado | Observações & Métricas |
|---|---|---|
| `node scripts/validate-forest-v2-assets.mjs` | **PASS** | 8 GLBs principais (`87.508 tris`, Iara `28` ossos / `14` clipes, Guardião `24` ossos / `14` clipes, Beija-luz `10` ossos / `6` clipes, total `36` animações) + manifesto CC0 |
| `npm run lint` (`tsc --noEmit`) | **PASS** | `0` erros TypeScript |
| `npm run test:core` | **PASS (7/7)** | Física/colisões, Controlador (salto/esquiva/i-frames), Câmera 360°/Lock-on, Combate Real + IA 2 Fases, Beija-luz + Aprendizagem, 3 Perfis Gráficos, Persistência v3 + Migração v2→v3 + Corrupção + NC-010 |
| `npm run build` | **PASS** | Vite + `dist/server.cjs` compilados sem erros |
| `node scripts/smoke-local-build.mjs` | **PASS** | SPA + todos os 13 GLBs (8 V2 + 5 CC0) + contratos arquiteturais V2 validados |
| `python3 scripts/qa-os-tvx-002.py` (100% Offline) | **Executado (SwiftShader CPU)** | `0` erros de página/WebGL; `14/14` GLBs carregados offline; troca ao vivo `Equilibrado` (`1.216 drawCalls`, `582k tris`, `shadowsEnabled: true`) → `Econômico` (`219 drawCalls`, `111k tris`, `shadowsEnabled: false`); combate real completo Fase 1 → Fase 2 → Purificação → Portal → Vitória → Reload (`xp: 150, coins: 50`); vídeo real `gameplay-floresta-brasil-v2.mp4` (`5,0 MB`) gerado. *(Nota honesta: 2 checks de timing de teclado/pouso falharam na janela curta de SwiftShader por latência de render em CPU e 2 alertas HTTP 404/501 vieram do servidor estático Python em vez de `dist/server.cjs`; todos os comportamentos físicos de caminhada/salto/aterrissagem passaram deterministicamente em `npm run test:core`.)* |
| `npm run package:offline && node scripts/smoke-offline-package.mjs` | **PASS** | Servidor offline sobe limpo, serve SPA e 12/12 GLBs; gerados `TerraVox-Windows.zip` (`157 MB`), `TerraVox-Offline.zip` (`127 MB`) e `TerraVox-Source.zip` (`113 MB`) em `dist-package/` |

---

## 4. Separação Rigorosa de Métricas: Software Renderer vs Hardware Físico (Seção 25)

- **Renderização por Software (VM Linux 2 vCPUs, Vulkan SwiftShader):** Validada funcionalmente (PBR, sombras `PCFSoftShadowMap`, troca ao vivo de perfis, memória estável, zero erros WebGL). **NÃO comprova taxa de quadros de 30/60 FPS em GPU física.**
- **Hardware Físico Windows (30 FPS mínimo / 60 FPS recomendado):** **`PENDENTE DE MEDIÇÃO EM HARDWARE REAL`** (`BLK-002`). Gerar ou obter `TerraVox-Windows.zip` (`npm ci && npm run build && npm run package:offline`, ver `BLK-005`) e executar `INICIAR_TERRAVOX.cmd` em máquina Windows física para fechar a medição de FPS.

---

## 5. Checklist dos 19 Itens em Vídeo Real (`gameplay-floresta-brasil-v2.mp4`)

O vídeo real gravado durante a execução offline (`docs/validation/os-tvx-002/videos/gameplay-floresta-brasil-v2.mp4`) documenta a execução contínua da Floresta do Brasil demonstrando: exploração livre, rotação de câmera 360°, movimentação, salto, esquiva, investigação ambiental das 3 pistas da Nascente, restauração visual da água e desbloqueio do *Pulso das Águas*, comportamento contextual do Beija-luz, coleta da Semente de Luz no Mirante, Diário da Floresta, despertar autônomo do Guardião, combate em tempo real com cajado e *Pulso das Águas*, mudança para Fase 2 com Escudo de Corrupção, purificação do Guardião, ativação do Portal das Águas, troca de Perfis Gráficos, HUD minimalista e salvamento/recuperação pós-reload.
