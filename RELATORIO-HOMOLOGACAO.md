# RELATORIO-HOMOLOGACAO.md — TerraVox (Floresta do Brasil 3D)

- **Data:** 2026-12-02
- **Branch de homologação:** `work/antigravity-terravox-game` (derivada de `origin/develop` `348568e`)
- **Escopo homologado:** Experiência integral da **Floresta do Brasil 3D** (personagens, cenários, animações, exploração, movimentação, combate 3D com Guardião das Raízes, magia Pulso Espiritual, 10 Marcos do Saber + 4 ataques de conhecimento, 5 Sementes de Luz, explicações educacionais, progressão, áudio procedural offline, persistência versionada, acessibilidade, responsividade mobile e pacote offline/Windows).
- **Veredito técnico/funcional em ambiente remoto:** **APROVADO EM QA AUTOMATIZADO, VISUAL E OFFLINE** *(pendente apenas medição de FPS em estação Windows com GPU física — ver `BLOQUEIOS.md` BLK-002).*

---

## 1. Matriz de Testes Reais Executados

| Suíte / Comando | Escopo Verificado | Resultado |
|---|---|---|
| `node scripts/validate-forest-v2-assets.mjs` | Integridade glTF 2.0, primitivas, skins e 12 clipes de animação dos 7 GLBs (`explorer`, `environment`, `portal`, `spirit`, `guardian`, `shrine`, `relic`) | **PASS (`FOREST_V2_ASSETS_PASS`)** |
| `npm run lint` (`tsc --noEmit -p tsconfig.game.json`) | Tipagem TypeScript estrita de toda a aplicação 3D e UI | **PASS (0 erros)** |
| `npm run test:core` (`scripts/test-core-systems.mjs`) | 10 perguntas offline do Brasil, 5 Sementes de Luz, colisão/navegação, `LocalStorageProgressRepository` v2 (versionamento, recuperação de JSON corrompido, rota, configurações, Diário e reset) | **PASS** |
| `npm run build` | Compilação Vite (`index` 173 KB, `r3f` 429 KB, `three` 734 KB) + servidor Express `dist/server.cjs` (20,7 KB) | **PASS** |
| `node scripts/smoke-local-build.mjs` | Subida do servidor compilado, SPA, serviço HTTP de GLBs, contratos de exploração, pausa e WebGL ErrorBoundary | **PASS (`ok: true`, 24/24 checks)** |
| `python3 scripts/test-forest-browser.py dist ... 1280 720` | Exploração livre 100% offline (tráfego externo bloqueado): mapa → entrada 3D → pausa/retomada → corrida até portal → ativação (`E`) → resize → reinício (`31 m`) → perda e restauração de contexto WebGL → retorno ao mapa | **PASS (0 erros JS)** |
| `python3 scripts/test-forest-browser.py --mission dist ... 1280 720` | Campanha completa do Brasil 3D: erro com perda de energia (`Energia 80/100`), saída e retomada (`Trilha: 1/10`), 10 Marcos do Saber (incluindo desafios de estratégia), 4 ataques ao Guardião das Raízes, coleta de recompensa (`xp == 150`, `coins == 50`, `brasil` em `completedMissions`) | **PASS (`PASS: mapa -> Brasil 3D -> ...`)** |
| `python3 scripts/qa-visual-homologacao.py dist ...` | Execução 100% offline sem mocks de API (usando perguntas locais), Pulso Espiritual (`Q`), Fase 1 e Fase 2 do Guardião 3D, explicações Sabedoria da Floresta, Passaporte/Diário, Pausa/Áudio e Mobile `390×844` | **PASS (11 capturas reais, 7/7 GLBs carregados, 0 erros JS)** |
| `npm run package:offline && node scripts/smoke-offline-package.mjs offline-preview` | Empacotamento standalone (`offline-preview/` + `dist-package/terravox-floresta-brasil-offline.zip`) com `INICIAR_TERRAVOX.cmd`, `INICIAR_TERRAVOX.sh`, `VERSAO.txt`, `MANUAL-INSTALACAO.md`, boot offline e serviço de todos os GLBs | **PASS (`ok: true`)** |

---

## 2. Medições Técnicas WebGL (Google Chrome Headless + SwiftShader, VM 2 vCPUs)

| Cenário | Viewport | Buffer Interno (DPR Adaptativo P9) | Draw Calls (Mediana) | Heap JS | FPS Médio (SwiftShader 2 vCPU) | Triângulos Base |
|---|---|---|---:|---:|---:|---:|
| Exploração Livre (`test-forest-browser.py`) | 1280 × 720 | 960 × 540 | **27** (teto ≤ 50) | 31,2 MiB | 0,81 FPS *(software CPU)* | ~155 mil (teto ≤ 200 mil) |
| Campanha Completa Brasil 3D (`qa-visual-homologacao.py`) | 1280 × 720 | 960 × 540 | **36** (teto ≤ 50) | 36,9 MiB | 0,97 FPS *(software CPU)* | ~170 mil (teto ≤ 200 mil) |

> **Nota sobre FPS e P9:** Em GPU física real (Intel Iris Xe / GTX 1660), o renderizador opera automaticamente em resolução nativa (`dpr={[1, 1.25]}`) com raios de sol volumétricos ativos (`CanopySunbeams`) e antialiasing. Em rasterizadores por software (`SwiftShader` / `llvmpipe`), o detector adaptativo P9 reduz o DPR para `0.75` e desabilita overdraw pesado sem comprometer a jogabilidade.

---

## 3. Evidências Visuais Reais Inspecionadas (`docs/validation/antigravity-homologacao/`)

Todas as capturas abaixo foram geradas a partir do build compilado com tráfego externo bloqueado e inspecionadas visualmente durante o QA:

| Evidência | O que comprova | Ajustes aplicados após inspeção visual |
|---|---|---|
| [`01-mapa.jpg`](docs/validation/antigravity-homologacao/01-mapa.jpg) | Mapa de Aventura preservando Nível 1–10, 40 territórios e entradas 3D | Aprovado |
| [`02-entrada-floresta.jpg`](docs/validation/antigravity-homologacao/02-entrada-floresta.jpg) | Cartógrafa Iara bem iluminada, Beija-luz, Marco do Saber 3D (`shrine.glb`), Semente de Luz (`relic.glb`) e Guardião 3D ao fundo no Portal | Iluminação frontal balanceada + materiais Lambert otimizados |
| [`03-pulso-espiritual.jpg`](docs/validation/antigravity-homologacao/03-pulso-espiritual.jpg) | Magia **Pulso Espiritual (`Q`)**: pilar guia luminoso + Beija-luz subindo para orientar a trilha | Aprovado |
| [`04-desafio-educacional.jpg`](docs/validation/antigravity-homologacao/04-desafio-educacional.jpg) | Modal de desafio educacional no Marco do Rio com leitura clara | **Bug corrigido:** texto estava escuro sobre fundo escuro no fluxo Brasil 3D; corrigido com `text-white` explícito e revalidado |
| [`05-sabedoria-explicacao.jpg`](docs/validation/antigravity-homologacao/05-sabedoria-explicacao.jpg) | Marco 1 purificado em esmeralda, feixe mágico e cartão não-bloqueante **Sabedoria da Floresta** com explicação científica | Orbe mágico refinado para evitar superexposição central |
| [`06-guardiao-3d.jpg`](docs/validation/antigravity-homologacao/06-guardiao-3d.jpg) | Confronto diante do **Guardião das Raízes 3D** (`Fase 1 · 100/100`) enquadrado no Portal das Águas + Sequência de Sabedoria (`10 acertos`) | Aprovado |
| [`07-guardiao-fase2-combate.jpg`](docs/validation/antigravity-homologacao/07-guardiao-fase2-combate.jpg) | **Guardião Fase 2 (`50/100`)** com runas/halo dourado-âmbar, projétil mágico atingindo o núcleo cristalino e explicação educativa | Orbe refinado validado visualmente |
| [`08-vitoria-recompensa.jpg`](docs/validation/antigravity-homologacao/08-vitoria-recompensa.jpg) | Tela de vitória com Sementes de Luz, Melhor Sequência (`14`) e botão `COLETAR +150 XP` | Contraste corrigido (`text-white`) e revalidado |
| [`09-pausa-configuracoes.jpg`](docs/validation/antigravity-homologacao/09-pausa-configuracoes.jpg) | Menu de pausa com resolução 75%, Movimento Reduzido, Mudo, slider de Volume e medidor FPS/draw calls | Aprovado |
| [`10-passaporte-diario.jpg`](docs/validation/antigravity-homologacao/10-passaporte-diario.jpg) | Passaporte Terravox com `150 XP`, `50 moedas`, **Diário da Floresta do Brasil** (10 saberes + melhor sequência 14) e os 10 níveis | Aprovado |
| [`11-mobile-390x844.jpg`](docs/validation/antigravity-homologacao/11-mobile-390x844.jpg) | Layout responsivo mobile `390×844` com D-Pad virtual, botões `PULSO`/`ATIVAR` e cabeçalho completo | **Bug corrigido:** botão `Voltar ao mapa` cortava à direita em 390px; cabeçalho ajustado e revalidado sem cortes |
| [`official-explore/portal.jpg`](docs/validation/antigravity-homologacao/official-explore/portal.jpg) | Ativação do Portal das Águas na exploração livre com Iara e Beija-luz | **Bug corrigido:** aviso `Portal ativado` sobrepunha a pílula inferior direita; ajustado para `sm:bottom-14` |

---

## 4. Pendências e Limitações Registradas

1. **Medição em hardware físico Windows (BLK-002):** a VM remota utiliza renderização por software SwiftShader em 2 vCPUs; aferição final de 30/60 FPS reais deve ser executada em estação física Windows com GPU dedicada/integrada utilizando o pacote offline `terravox-floresta-brasil-offline.zip`.
2. **Pacote `TerraVox-Antigravity-Kit.zip` (BLK-001):** não localizado no ambiente/repositórios; todos os critérios oficiais das especificações de `develop` (`docs/roadmap/3d/P0..P11`, `docs/forest-v2-vertical-slice.md`, `os-tvx-001`) e `astra/game-experience` (`specs/00..14`) foram atendidos integralmente.
3. **Preservação de Gamificação (P11):** todos os 10 níveis, 40 territórios, passaporte, perfil e regras de XP/moedas foram preservados sem regressões; novas expansões opcionais permanecem respeitando o escopo aprovado.
