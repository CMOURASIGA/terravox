# STATUS-DESENVOLVIMENTO.md — TerraVox (Floresta do Brasil 3D)

Última atualização: 2026-12-02 | Branch: `work/antigravity-terravox-game`

## Resumo Executivo

Desenvolvimento autônomo em andamento para entregar a experiência completa e jogável da **Floresta do Brasil 3D** com padrão artístico inspirado em *Kena: Bridge of Spirits* (preservando a identidade autoral do TerraVox).

| Pilar | Estado Baseline (`develop`) | Estado Atual | Próxima Ação |
|---|---|---|---|
| Repositórios & Toolchain | Cloned (`main`) | `work/antigravity-terravox-game` ativa; Node 22, Blender 4.0.2, Playwright/Chrome prontos | Concluído |
| Assets 3D Principais | `explorer`, `environment`, `portal`, `spirit` | Validados; falta Guardião 3D, Marco 3D e Relíquias 3D | Gerar via Blender CLI |
| Iluminação & Atmosfera | Iluminação plana, sem raios de sol/partículas na cena cinemática | Em preparação | Upgrade PBR/ACES/God-rays/Fireflies |
| Combate & Magia 3D | Modal 2D sem Guardião 3D, sem VFX, sem Pulso Espiritual | Em preparação | Implementar Guardião 3D, Magia, VFX e Pulso (`Q`) |
| Educação & Explicações | 10 perguntas offline, mas explicação descartada na batalha | Em preparação | Exibir explicações + Diário de Descobertas |
| Áudio | Ausente | Em preparação | Motor procedural Web Audio API offline |
| Persistência | `localStorage` direto sem versionamento | Em preparação | `LocalStorageProgressRepository` versionado |
| QA & Empacotamento | Smoke baseline passando | Em preparação | E2E completo + evidências visuais + pacote Windows/Offline |
