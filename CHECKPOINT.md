# CHECKPOINT — TerraVox (OS-TVX-002)

- **Data/Hora:** 2026-12-02 (UTC-8)
- **Branch Ativa:** `work/antigravity-terravox-art-gameplay-v2`
- **Commit Base Preservado:** `3abf58d` (`work/antigravity-terravox-game` integralmente preservada; `main` e `develop` intocadas)
- **Marco Atual:** **MARCO 4 CONCLUÍDO TECNICAMENTE** — Todas as entregas de OS-TVX-002 (Floresta do Brasil V2) concluídas e submetidas para homologação do Product Owner.

## Estado dos Gates Obrigatórios

| Gate | Descrição | Estado Atual |
|---|---|---|
| **GATE 01** | Direção Artística, Art Bible, Conceitos, Avaliação Tecnológica e de Capacidade | **`AGUARDANDO HOMOLOGAÇÃO DO PRODUCT OWNER`** |
| **GATE 02** | Art Quality Gate (Nova Iara, Guardião, Beija-luz, Portal, Floresta, PBR, Sombras, HUD) | **`AGUARDANDO HOMOLOGAÇÃO DO PRODUCT OWNER`** |
| **GATE 03** | Gameplay Quality Gate (Controlador, Câmera 360°, Combate Real, IA, Aprendizagem) | **`AGUARDANDO HOMOLOGAÇÃO DO PRODUCT OWNER`** |
| **GATE 04** | Homologação Final (Testes, Vídeos Reais, Empacotamento Distribuível, Offline) | **`AGUARDANDO HOMOLOGAÇÃO DO PRODUCT OWNER`** |

## Linha do Tempo de Commits na Branch V2

1. `299f5b9` — **GATE 01:** Art Bible (`ART-BIBLE-TERRAVOX.md`), 5 artes conceituais em `docs/art-bible/concepts/`, 6 especificações V2 (`SPEC-*-V2.md`) e governança (`AGENTS.md`, `BLOQUEIOS.md`).
2. `cccb564` — **GATE 02:** Pipeline Poly Haven CC0 (`fetch-polyhaven-cc0.mjs`, `optimize_cc0_nature.py`), 8 GLBs core reconstruídos em Blender 4.0.2 (`art/v2/`, 87.508 tris, 36 animações), `.blend` editáveis em `art/v2/sources/` e `INVENTARIO-ASSETS.md`.
3. `871849c` — **GATE 03:** Arquitetura modular desacoplada (`src/game/*`), câmera 360°, controlador com salto/esquiva/terreno, combate em tempo real + IA do Guardião em 2 fases, aprendizagem contextual da Nascente, 3 perfis gráficos com PBR/sombras reais, `GameHUD.tsx`, áudio por superfície, Schema v3 e empacotador self-contained.
4. `256a8f6` — Correções finais de QA (troca ao vivo de perfil gráfico sem perda de contexto WebGL, `key` dinâmico nos vaga-lumes, layout mobile da bússola, remoção de `__pycache__`).
5. `f1f8b31` — Evidências reais de GATE 04: 10 renders Cycles, 11 screenshots reais, painel comparativo `comparativo-antes-depois.jpg`, vídeo real `gameplay-floresta-brasil-v2.mp4` (`5,0 MB`), scripts de QA e documentação sincronizada.

## Verificações Executadas Neste Checkpoint

- `npm run lint` (`tsc --noEmit -p tsconfig.game.json`): **PASS (0 erros)**
- `npm run test:core` (`scripts/test-core-systems.mjs`): **PASS (7/7 suítes)**
- `node scripts/validate-forest-v2-assets.mjs`: **PASS (8 GLBs core | 87.508 tris | 36 animações)**
- `npm run build` (`vite build` + `esbuild server.ts`): **PASS**
- `node scripts/smoke-local-build.mjs`: **PASS (13/13 GLBs core+CC0 servidos + bundles validados)**
- `npm run package:offline` + `node scripts/smoke-offline-package.mjs offline-preview`: **PASS (3 ZIPs gerados e testados offline)**
- `scripts/qa-os-tvx-002.py` (Chromium + Playwright): **0 erros de página, 0 erros WebGL, 14/14 GLBs carregados offline, combate completo em tempo real até purificação (Fase 1 + Escudo + Fase 2 + Portal + Persistência 150 XP / 50 moedas), 11 screenshots reais + vídeo MP4 real (`5,0 MB`)**

## Artefatos de Homologação e Limitações Documentadas

- **Evidências visuais reais (no repositório GitHub):** `docs/validation/os-tvx-002/renders/` (10 renders Cycles), `docs/validation/os-tvx-002/gameplay/` (11 screenshots reais), `docs/validation/os-tvx-002/comparativo-antes-depois.jpg` e `docs/validation/os-tvx-002/videos/gameplay-floresta-brasil-v2.mp4`.
- **Download direto do código-fonte + assets + evidências:** `https://github.com/CMOURASIGA/terravox/archive/refs/heads/work/antigravity-terravox-art-gameplay-v2.zip`
- **Pacotes distribuíveis gerados e validados localmente (`dist-package/`):** `TerraVox-Windows.zip` (`157 MB`, self-contained com Node.js v22.14.0 MIT), `TerraVox-Offline.zip` (`127 MB`) e `TerraVox-Source.zip` (`113 MB`), reproduzíveis em ~15s via `npm ci && npm run build && npm run package:offline`.
- **Pendências/Bloqueios transparentes (`BLOQUEIOS.md`):**
  - `BLK-002`: Execução física em máquina Windows real com GPU dedicada (esta VM usa 2 vCPUs + Vulkan SwiftShader; FPS de hardware físico não foi fabricado).
  - `BLK-003`: Teto natural de escultura headless via Blender CLI em comparação a escultura manual em tablet gráfico (`.blend` editáveis entregues em `art/v2/sources/`).
  - `BLK-004`: Aprovação formal do Product Owner nos 4 Gates antes de qualquer replicação para os demais territórios ou merge.
  - `BLK-005`: Upload de binários >100 MB para `uploads.github.com` retornou `HTTP 401: Bad credentials` no proxy OAuth desta VM; pacotes ficam prontos em `dist-package/` e reproduzíveis via `npm run package:offline`.

## Próxima Ação
Aguardar revisão e decisão do Product Owner sobre os Gates 01–04. Não realizar merge nem alterar `main`, `develop` ou `work/antigravity-terravox-game`.
