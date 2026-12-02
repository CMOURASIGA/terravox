# BACKLOG.md — TerraVox (Floresta do Brasil 3D)

Última atualização: 2026-12-02 | Branch: `work/antigravity-terravox-game`

## Legenda
- `[x]` Concluído e validado
- `[/]` Em validação final

## Épico 1 — Setup, Governança e Diagnóstico
- [x] Confirmar acesso aos repositórios `CMOURASIGA/terravox` (`develop`, `astra/game-experience`) e `CMOURASIGA/terravox-blender-mcp`
- [x] Criar branch de trabalho `work/antigravity-terravox-game` a partir de `origin/develop`
- [x] Configurar dependências Node.js 22 (`npm ci`), Blender CLI (`4.0.2`), Python Pillow/NumPy e Playwright/Chrome
- [x] Validar baseline (`validate-forest-v2-assets.mjs`, `npm run lint`, `npm run build`, `smoke-local-build.mjs`)
- [x] Criar e manter arquivos de continuidade (`AGENTS.md`, `BACKLOG.md`, `CHECKPOINT.md`, `BLOQUEIOS.md`, `STATUS-DESENVOLVIMENTO.md`, `RELATORIO-HOMOLOGACAO.md`, `INVENTARIO-ASSETS.md`)

## Épico 2 — Produção de Assets 3D Originais (Blender CLI — Qualidade Kena)
- [x] Produzir `public/assets/forest-v2/guardian.glb` — Guardião das Raízes 3D esculpido em Blender com armadura (7 ossos) e 4 animações (`Idle`, `Telegraph`, `Hit`, `Purify`)
- [x] Produzir `public/assets/forest-v2/shrine.glb` — Marco do Saber 3D (totem de pedra com musgo, runas douradas e cristal flutuante animado) substituindo o marcador geométrico provisório
- [x] Produzir `public/assets/forest-v2/relic.glb` — Semente de Luz 3D (colecionável orgânico bioluminescente da Mata Atlântica)
- [x] Atualizar `scripts/validate-forest-v2-assets.mjs` para validar todos os 7 GLBs e 12 clipes obrigatórios

## Épico 3 — Direção de Arte, Iluminação, Atmosfera e Magia 3D
- [x] Aprimorar iluminação cinematográfica em `Forest3D.tsx` (`ACESFilmicToneMapping`, balanço de luz/sombra legível no rosto e manto de Iara, qualidade adaptativa P9 para GPU software/baixa)
- [x] Adicionar raios de sol volumétricos (`CanopySunbeams`) e partículas de vaga-lumes/pólen dourado (`AtlanticFireflies`, 1 draw call)
- [x] Implementar comportamento expressivo do Beija-luz (halo espiritual, guia para o marco ativo ao pulsar, mergulho ofensivo em ataques de conhecimento)
- [x] Implementar **Pulso Espiritual (`Q`)** — onda mágica bioluminescente no terreno + pilar guia + detecção ampliada de Sementes de Luz
- [x] Integrar `guardian.glb`, `shrine.glb` (marcos ativos e purificados em esmeralda) e `relic.glb` (5 Sementes de Luz com lore da Mata Atlântica) na cena 3D

## Épico 4 — Combate Educacional 3D, Missões e Game Feel
- [x] Integrar confronto 3D ao vivo contra o Guardião das Raízes (barra de vida do Guardião, Fase 1 / Fase 2, telegraphs, ataque mágico, contra-ataque, recuo, tremor controlado e purificação)
- [x] Exibir explicações educacionais ("Sabedoria da Floresta") e sequência de acertos após respostas sem bloquear fluxo de acessibilidade/testes
- [x] Corrigir contraste WCAG dos modais de desafio e vitória na trilha 3D do Brasil (`text-white` explícito)
- [x] Garantir carregamento offline imediato das 10 perguntas da trilha do Brasil preservando integração com banco/API quando disponível
- [x] Preservar 100% da gamificação original (10 níveis, 40 territórios, XP, moedas, passaporte e recompensa idempotente sem duplicidade)

## Épico 5 — Áudio Procedural Offline & Acessibilidade
- [x] Criar motor de áudio Web Audio API (`src/lib/forestAudio.ts`) 100% offline: paisagem sonora da Mata Atlântica, pulso do Guardião, passos sincronizados, Pulso Espiritual, magia, impactos, portal e vitória
- [x] Controles de mute (`M`), volume e movimento reduzido (`reducedMotion`) no HUD e menu de pausa, respeitando autoplay do navegador
- [x] Aprimorar controles touch/mobile (D-Pad + botões `PULSO` e `ATIVAR` + cabeçalho responsivo 390×844 sem cortes)

## Épico 6 — Persistência Versionada e Diário de Descobertas
- [x] Implementar `src/lib/progressRepository.ts` (`ProgressRepository` + `LocalStorageProgressRepository` v2) com recuperação de JSON corrompido, configurações e Diário da Floresta
- [x] Integrar Diário da Floresta no HUD 3D (`J`) e no `PassportScreen.tsx` + opção de reset com confirmação
- [x] Criar e executar suíte de testes unitários (`scripts/test-core-systems.mjs` / `npm run test:core`)

## Épico 7 — QA Automatizado, Evidências Visuais e Pacote Offline/Windows
- [x] Executar suíte completa: validação GLB (`7/7`), `npm run lint`, `npm run test:core`, `npm run build`, `smoke-local-build.mjs` (`24/24`), `test-forest-browser.py` (livre e `--mission`), `qa-visual-homologacao.py` (100% offline, 11 capturas reais)
- [x] Validar capturas visuais finais pós-polimento (contraste dos modais, orbe mágico refinado, cabeçalho mobile 390px, selo do portal) e reempacotar pacote offline/Windows final
- [x] Produzir `MANUAL-INSTALACAO.md`, `RELATORIO-TECNICO.md` e `INVENTARIO-ASSETS.md`
- [x] Finalizar `RELATORIO-HOMOLOGACAO.md`, `CHECKPOINT.md` e sincronizar commit final no GitHub (`work/antigravity-terravox-game`)
