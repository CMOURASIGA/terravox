# STATUS-DESENVOLVIMENTO.md — TerraVox (Floresta do Brasil 3D)

Última atualização: 2026-12-02 | Branch: `work/antigravity-terravox-game`

## Resumo Executivo

Todas as funcionalidades técnicas, artísticas, educacionais, sonoras e de persistência da experiência completa **Floresta do Brasil 3D** foram implementadas, otimizadas e testadas em execução real offline.

| Pilar | Estado Baseline (`develop`) | Estado Atual (`work/antigravity-terravox-game`) | Verificação |
|---|---|---|---|
| Assets 3D Autorais (Blender CLI) | 4 GLBs (`explorer`, `environment`, `portal`, `spirit`); checkpoint era primitiva Three.js; sem chefe 3D | **7 GLBs autorais** (`+ guardian.glb`, `shrine.glb`, `relic.glb`), 154.694 triângulos base, 12 animações, zero primitivas provisórias | `FOREST_V2_ASSETS_PASS` |
| Iluminação & Atmosfera (Ref. Kena) | Luz plana, rosto escuro em sombra, sem atmosfera na cena cinemática | `ACESFilmicToneMapping`, rosto/manto legíveis, `CanopySunbeams`, `AtlanticFireflies`, qualidade adaptativa P9 | Evidências visuais reais aprovadas |
| Magia & Exploração | Apenas andar e ativar portal | **Pulso Espiritual (`Q`)** com onda radial + pilar guia + 5 **Sementes de Luz** colecionáveis com lore da Mata Atlântica | Testado E2E offline |
| Combate 3D & Guardião | Modal 2D sem chefe 3D, sem VFX e sem explicação | **Guardião das Raízes 3D** diante do Portal (Fase 1 e Fase 2, barra de vida, `Idle/Telegraph/Hit/Purify`), orbe/onda mágica, tremor controlado, cartão **Sabedoria da Floresta** | Testado E2E offline (10 marcos + 4 ataques) |
| Áudio Procedural Offline | Ausente | Motor Web Audio API 100% offline (`forestAudio.ts`): vento, pad da mata, aves, pulso do Guardião, passos, magia, portal e vitória + mute/volume persistidos | Integrado e validado |
| Persistência & Gamificação | `localStorage` direto sem versionamento | `LocalStorageProgressRepository` v2 com recuperação de corrupção, configurações, **Diário da Floresta**, reset confirmado, 10 níveis e 40 territórios preservados | `test:core` + E2E PASS |
| Responsividade & Acessibilidade | Cabeçalho e modais sem contraste explícito no Brasil 3D | Contraste WCAG corrigido (`text-white`), `reducedMotion`, D-Pad + `PULSO`/`ATIVAR` mobile, layout 390×844 ajustado | Inspecionado em desktop e 390×844 |
| Pacote Offline / Windows | Somente workflow CI | `npm run package:offline` gera `offline-preview/` + `dist-package/terravox-floresta-brasil-offline.zip` com `INICIAR_TERRAVOX.cmd` e `.sh` | `smoke-offline-package.mjs` PASS |
