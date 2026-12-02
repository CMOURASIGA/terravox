# BACKLOG.md — TerraVox (Floresta do Brasil 3D)

Última atualização: 2026-12-02 | Branch: `work/antigravity-terravox-game`

## Legenda
- `[x]` Concluído e validado
- `[/]` Em andamento
- `[ ]` Pendente

## Épico 1 — Setup, Governança e Diagnóstico
- [x] Confirmar acesso aos repositórios `CMOURASIGA/terravox` (`develop`, `astra/game-experience`) e `CMOURASIGA/terravox-blender-mcp`
- [x] Criar branch de trabalho `work/antigravity-terravox-game` a partir de `origin/develop`
- [x] Configurar dependências Node.js 22 (`npm ci`), Blender CLI (`4.0.2`), Python Pillow/NumPy e Playwright/Chrome
- [x] Validar baseline (`validate-forest-v2-assets.mjs`, `npm run lint`, `npm run build`, `smoke-local-build.mjs`)
- [x] Criar e manter arquivos de continuidade (`AGENTS.md`, `BACKLOG.md`, `CHECKPOINT.md`, `BLOQUEIOS.md`, `STATUS-DESENVOLVIMENTO.md`, `RELATORIO-HOMOLOGACAO.md`, `INVENTARIO-ASSETS.md`)

## Épico 2 — Produção de Assets 3D Originais (Blender CLI — Qualidade Kena)
- [/] Produzir `public/assets/forest-v2/guardian.glb` — Guardião das Raízes 3D esculpido em Blender com armadura e animações (`Idle`, `Telegraph`, `Hit`, `Purify`)
- [/] Produzir `public/assets/forest-v2/shrine.glb` — Marco do Saber 3D (totem de pedra com musgo, runas douradas e cristal flutuante animado) substituindo o marcador geométrico provisório
- [/] Produzir `public/assets/forest-v2/relic.glb` — Semente de Luz 3D (colecionável orgânico bioluminescente da Mata Atlântica)
- [ ] Atualizar `scripts/validate-forest-v2-assets.mjs` para validar todos os GLBs e clipes obrigatórios

## Épico 3 — Direção de Arte, Iluminação, Atmosfera e Magia 3D
- [ ] Aprimorar iluminação cinematográfica em `Forest3D.tsx` (ACESFilmic tone mapping, key/fill/rim para rosto e manto de Iara, coerência de luz/sombra)
- [ ] Adicionar raios de sol volumétricos (god-rays) na copa e partículas de vaga-lumes/pólen dourado (baixo custo de draw calls)
- [ ] Implementar rastro luminoso e comportamento expressivo do Beija-luz (guia para o marco ativo, mergulho em ataques de conhecimento, reação ao Pulso Espiritual)
- [ ] Implementar **Pulso Espiritual (`Q`)** — onda mágica bioluminescente no terreno que ilumina a trilha e destaca marcos/relíquias próximas
- [ ] Integrar `guardian.glb`, `shrine.glb` (marcos concluídos/ativos/futuros) e `relic.glb` (5 Sementes de Luz com lore da Mata Atlântica) na cena 3D

## Épico 4 — Combate Educacional 3D, Missões e Game Feel
- [ ] Integrar confronto 3D ao vivo contra o Guardião das Raízes (barra de vida do Guardião, Fase 1 / Fase 2, telegraphs, raio mágico de conhecimento, contra-ataque, recuo, números de dano e purificação final)
- [ ] Exibir explicações educacionais ("Sabedoria da Floresta") e combo streak após respostas sem quebrar fluxo de acessibilidade/testes
- [ ] Garantir carregamento instantâneo offline das 10 perguntas da trilha do Brasil preservando integração com banco/API quando disponível
- [ ] Preservar 100% da gamificação original (10 níveis, 40 territórios, XP, moedas, passaporte e replay sem duplicidade)

## Épico 5 — Áudio Procedural Offline & Acessibilidade
- [ ] Criar motor de áudio Web Audio API (`src/lib/forestAudio.ts`) 100% offline: paisagem sonora da Mata Atlântica, tema do Guardião, passos sincronizados, Pulso Espiritual, magia, impactos, portal e vitória
- [ ] Controles de mute, volume e movimento reduzido (`reducedMotion`) no HUD e menu de pausa, respeitando autoplay do navegador
- [ ] Aprimorar controles touch/mobile (D-Pad + botões de Pulso Espiritual e Interagir)

## Épico 6 — Persistência Versionada e Diário de Descobertas
- [ ] Implementar `src/lib/progressRepository.ts` (`ProgressRepository` + `LocalStorageProgressRepository`) com versionamento de schema, recuperação de dados corrompidos, configurações e Diário da Floresta
- [ ] Integrar Diário de Descobertas no HUD 3D e no `PassportScreen.tsx` + opção de reset com confirmação

## Épico 7 — QA Automatizado, Evidências Visuais e Pacote Offline/Windows
- [ ] Executar suíte completa: validação GLB, `npm run lint`, `npm run build`, `smoke-local-build.mjs`, `test-forest-browser.py` (livre e `--mission`)
- [ ] Capturar e inspecionar visualmente evidências reais (entrada, pulso mágico, marco, desafio, Guardião 3D, combate, vitória, mobile, mapa, passaporte)
- [ ] Gerar e validar pacote offline jogável (Web + Windows `.cmd` + `.sh` + ZIP)
- [ ] Publicar `MANUAL-INSTALACAO.md`, `RELATORIO-TECNICO.md`, `RELATORIO-HOMOLOGACAO.md` e `INVENTARIO-ASSETS.md` finais e sincronizar commits no GitHub
