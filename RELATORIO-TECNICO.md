# RELATÓRIO TÉCNICO — TerraVox V3 (OS-TVX-003 Release Candidate)

> **Precedência documental (03/12/2026):** evidência/registro da implementação V3 em [4c58da7](https://github.com/CMOURASIGA/terravox/blob/4c58da789046b58b112fd813b6cd98b13b257251/RELATORIO-TECNICO.md), não aprovação estética nem método obrigatório. A única direção artística vigente é [ART-BIBLE-TERRAVOX.md](./ART-BIBLE-TERRAVOX.md). Iara e Beija-luz reprovados visualmente; demais personagens e cenários ainda não homologados. A prova única de Iara depende de autorização do PO. As não conformidades técnicas NC-V3-001/002/003 constam do backlog e continuam pendentes.

## 1. Identificação da Entrega

- **Ordem de Serviço:** OS-TVX-003 (Versão 3.0 — Refinamento artístico, implementação integral dos 40 territórios e preparação para produção)
- **Branch de trabalho isolada:** `work/antigravity-terravox-production-v3`
- **Commit de origem (V2 preservado):** `b642f36` (`work/antigravity-terravox-art-gameplay-v2`)
- **Commit histórico (V1 preservado):** `3abf58d` (`work/antigravity-terravox-game`)
- **Branches protegidas e intactas:** `main`, `develop`, `work/antigravity-terravox-game`, `work/antigravity-terravox-art-gameplay-v2`

---

## 2. Arquitetura Unificada para 40 Territórios (10 Níveis)

A V3 consolidou o motor modular introduzido na V2 em uma arquitetura orientada por manifestos determinísticos (`src/game/territories/`), eliminando duplicação de código e retirando integralmente o antigo protótipo público `"Explorar laboratório 3D"` / rota `'ARENA_3D'` da interface do jogador.

### 2.1. Camada de Dados e Catálogo (`src/game/territories/`)

- **`types.ts`:** Contrato `TerritoryManifest` especificando ID canônico, nível (`1..10`), título regional, bioma, paleta de iluminação/névoa/céu, estilo de água/lava/gelo, parâmetros de terreno, modo de física (`standard`, `underwater`, `low_gravity`, `icy`), kit arquitetônico 3D (`forest_brazil` + 7 kits PBR), arquétipo de Guardião (6 modelos 3D), 3 pistas contextuais, 3 santuários educacionais 100% offline, 5 relíquias coletáveis, tema sonoro e recompensas.
- **`levels1to5.ts` & `levels6to10.ts` & `catalog.ts`:** Fonte única da verdade consumida por `MapScreen.tsx`, `BattleScreen.tsx`, `Arena3DPreview.tsx`, `Forest3D.tsx`, `worldData.ts` e testes automatizados. Contém exatamente os **40 territórios canônicos** (`120` pistas, `120` desafios revisados de 4 alternativas 100% offline, `200` relíquias, `40` Guardiões temáticos), culminando no **Templo Final do Saber (`templodosaber`)** com tela épica de conclusão e créditos.
- **`terrainMath.ts`:** Amostrador determinístico compartilhado 1:1 entre a malha visual 3D (`ParametricTerritoryTerrain` / `environment.glb`) e a física (`physicsSystem.ts`), preservando exatamente a fórmula matemática e colisores da Floresta do Brasil e gerando relevo coerente para os territórios 2–40.

### 2.2. Simulação Pura e Física Especial (`src/game/`)

- **`worldData.ts`:** Introduz `setActiveTerritory(territoryId)` e getters dinâmicos mantendo exportações retrocompatíveis da Floresta do Brasil.
- **`characterController.ts`:** Implementa 4 modos físicos reais e verificados por testes unitários:
  - `standard`: gravidade terrestre (`-22.5 m/s²`), salto responsivo, corrida e esquiva com *i-frames*.
  - `low_gravity` (`espaco`, `estacaolunar`): gravidade lunar reduzida com saltos >1,4× mais altos e longa sustentação aérea.
  - `underwater` (`oceano`): flutuabilidade limitando velocidade terminal de descida (`vy >= -4.0 m/s`).
  - `icy` (`antartida`, `alasca`): menor atrito de solo gerando inércia de deslize real após soltar direção.
- **`guardianAI.ts`, `combatEngine.ts`, `cameraController.ts`, `companionAI.ts`, `learningSystem.ts`:** Totalmente parametrizados pelo manifesto ativo (HP/velocidade/foco de ataque do Guardião, nome da habilidade elemental, pistas, santuários e portal).

### 2.3. Renderização 3D e Otimização (`src/components/`)

- **`ForestCinematicAssets.tsx`:**
  - `InstancedBotanicalSpecies`: renderiza toda a flora fotogramétrica CC0 com `THREE.InstancedMesh` (3 *draw calls* totais).
  - `BiomeKit3D` e `GuardianBossV2`: carregamento sob demanda dos 7 kits arquitetônicos em `public/assets/v3/biomes/` e dos 6 arquétipos de Guardião em `public/assets/v3/guardians/`.
  - `ParametricTerritoryTerrain`: malha de terreno em 1 *draw call* com *vertex colors* (solo, trilha, picos) e descarte explícito de geometria (`dispose()`) ao desmontar.
  - `TerritorySignatureLandmarks`: planeta Terra gigante no horizonte lunar/espacial (Ref 10), Aurora Boreal animada, espelhos d'água turquesa/lava/gelo.
- **`Forest3D.tsx`:** Aplica iluminação/céu/névoa do manifesto e restringe o gancho interno `window.__terravoxV2` estritamente a `DEV || ?qa=1` (nunca exposto ao jogador em produção).
- **`Arena3DPreview.tsx`, `BattleScreen.tsx`, `MapScreen.tsx`, `GameHUD.tsx`, `App.tsx`, `PassportScreen.tsx`:** Fluxo unificado em 3D para todos os 40 territórios; seletor de capítulos `Nv 1..Nv 10`, contador global `X/40`, guia rápido integrado na primeira entrada do Brasil, modal de santuário 100% offline, cabeçalho de pausa dinâmico e tela de Grand Finale + Créditos no `templodosaber`.

### 2.4. Persistência Offline Schema v4 (`src/lib/progressRepository.ts`)

- Elevado para **`PROGRESS_SCHEMA_VERSION = 4`**, adicionando `loadTerritoryAdventure`, `saveTerritoryAdventure` e `clearTerritoryAdventure` no namespace `terravox.territory.v4.<jogador>.<territorio>`.
- Migração automática não destrutiva `v1/v2/v3 → v4` preservando perfis existentes, configurações (`lowQuality → economic`) e progresso da Floresta do Brasil.
- `resetProfile()` limpa todas as chaves v4 do jogador sem afetar outros perfis.

---

## 3. Segurança, Servidor de Produção e Compatibilidade

- **Servidor real (`server.ts` → `dist/server.cjs`):**
  - Responde `/favicon.ico` com `terravox-icon.svg` (`HTTP 200`, fallback `204`) — **0 alertas 404/501**.
  - Suporta variável `PORT` configurável e `Cache-Control: public, max-age=604800` para `.glb`.
  - Cabeçalhos de segurança HTTP adicionados: `X-Content-Type-Options: nosniff`, `Referrer-Policy: same-origin`, `X-Frame-Options: SAMEORIGIN` e remoção de `X-Powered-By`.
- **Auditoria de Dependências (`npm audit --omit=dev`):**
  - Executado `npm audit fix`: eliminadas **todas as 2 vulnerabilidades críticas** (`cross-spawn`, `proxy-addr`) e **todas as 4 vulnerabilidades altas** (`body-parser`, `nanoid`, `source-map-js`, `vite` atualizado para `6.4.6`).
  - Remanescentes em `express 4.x`: apenas **2 moderadas transitivas** em `qs` (`qs.stringify` não exposto a entradas não confiáveis na SPA offline).
- **Segredos e Ganchos de Debug:**
  - Varredura `rg` em `src/`, `server.ts` e `public/`: **0 segredos, chaves ou tokens expostos**.
  - Verificação automatizada em navegador real sem `?qa=1`: `window.__terravoxV2 === undefined` (**PASS**).
- **Compatibilidade Vercel / Offline:** `vercel.json` preservado intacto (sem publicação automática em produção). Build Vite + `dist/server.cjs` verificado e empacotado para Windows e Linux/macOS offline com `SHA256SUMS.txt`.

---

## 4. Resultados dos Testes Automatizados Executados

| Suíte / Comando | Escopo | Resultado |
|---|---|---|
| `npm run lint` | TypeScript estrito (`tsconfig.game.json`) | **PASS (0 erros)** |
| `npm run validate:assets` | 8 GLBs core (`78.496` tris, `36` animações, esqueletos válidos) | **PASS** |
| `npm run test:core` | 9 suítes unitárias/simulação (incl. catálogo 40 territórios, 4 modos físicos, sem Lab 3D e Schema v4) | **PASS (9/9)** |
| `npm run build` | Build produção Vite 6.4.6 + `esbuild` `dist/server.cjs` | **PASS** |
| `npm run test:smoke` | Servidor real `dist/server.cjs`, SPA, `/favicon.ico` (200), 26 GLBs V2+V3 e invariantes | **PASS (29 checks)** |
| `scripts/qa-os-tvx-003.py` | Playwright 100% offline contra `node dist/server.cjs`: vídeo MP4, Nível 1→2, 9 jornadas completas, **40/40 territórios**, memória, mobile `390×844`, segurança produção | **PASS (17/17 checks, 0 console/page/HTTP errors)** |
| `scripts/smoke-offline-package.mjs` | Boot e verificação dos 24 GLBs + favicon no pacote offline extraído | **PASS** |
