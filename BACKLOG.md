# BACKLOG — TerraVox (OS-TVX-003 — Versão 3.0 Release Candidate)

Registro histórico da implementação V3 e pendências reais após revisão do PO. A direção artística vigente está em ART-BIBLE-TERRAVOX.md.

## Épico 1 - Direção artística revisada (GATE 01)
- [x] V3 publicada como evidência histórica, sem aceite visual (`4c58da7`).
- [x] Iara PoC v1 (`e10cc4a`): mudança de metodologia para base anatômica esculpida CC0-1.0 aprovada pelo PO; aparência blocada da V3 superada.
- [x] Iara PoC v2 (refinamento exclusivo autorizado): refinamento facial/expressivo, olhos naturais, cabelo estilizado em camadas sem abertura superior, traje artesanal ajustado e cajado vivo Água-da-Mata integrados em `public/assets/forest-v2/explorer.glb` com pacote completo de evidências em `docs/validation/poc-iara-v2/`.
- [ ] **Aguardando PO:** Homologação artística final da Iara PoC v2 (`docs/validation/poc-iara-v2/`).
- [ ] Beija-luz: reprovação visual na V3; aguardar homologação da Iara e autorização explícita do PO antes de iniciar.
- [ ] Guardiões e 40 territórios: avaliação artística pendente; não iniciar produção em lote antes do PO.
- [ ] Gate 01: nova homologação visual.

## Épico 2 — Experiência Unificada e Nível 1 Completo (GATE 02)
- [x] Remoção completa do botão `"Explorar laboratório 3D"` e da rota `'ARENA_3D'` em `MapScreen.tsx` e `App.tsx`
- [x] Tutorial rápido integrado na primeira entrada da Floresta do Brasil
- [x] Roteamento direto de todos os 40 territórios para a aventura 3D oficial (`BattleScreen.tsx` → `Arena3DPreview.tsx`)
- [x] Evidência de progressão Nível 1 para Nível 2 reportada em QA com recursos internos.
- [ ] NC-V3-002: campanha integral e 40 jornadas com controles naturais, sem teleporte ou estado injetado.
- [x] Gravação de vídeo real MP4 H.264 (`docs/validation/os-tvx-003/videos/gameplay-terravox-v3.mp4`) e comparativo V1×V2×V3 (`comparativo-v1-v2-v3.jpg`)
- [ ] **Aguardando PO:** Homologação funcional do GATE 02

## Épico 3 — Expansão Integral para 10 Níveis e 40 Territórios (GATE 03)
- [x] Framework unificado `src/game/territories/` (`types.ts`, `terrainMath.ts`, `levels1to5.ts`, `levels6to10.ts`, `catalog.ts`)
- [x] 40 territórios canônicos, 120 pistas, 120 desafios de santuário 100% offline, 200 relíquias e 40 Guardiões temáticos
- [x] 4 modos físicos reais (`standard`, `underwater`, `low_gravity`, `icy`) validados em testes unitários e navegador
- [x] Tela de Conclusão Final + Créditos no `Templo Final do Saber` (`templodosaber`)
- [x] Persistência **Schema v4** com migração automática `v1/v2/v3 → v4` e limpeza total em `resetProfile()`
- [x] Verificação real em navegador dos **40 / 40 territórios** com 40 screenshots + mosaico (`mosaico-40-territorios.jpg`) e `MATRIZ-HOMOLOGACAO-40-TERRITORIOS.md`
- [ ] **Aguardando PO:** Homologação dos 40 territórios (GATE 03)

## Épico 4 — Otimização de Performance, Qualidade e Segurança (GATE 04)
- [x] Unificação de malhas + `THREE.InstancedMesh` para flora CC0: redução real de **`1.216 → 204 draw calls` (−83,2%)** em `Equilibrado` e **`31–129`** em `Econômico`
- [x] Estabilidade de memória WebGL verificada em 40 trocas consecutivas (`geometries: 87→66`, `textures: 59→44`)
- [x] Correção definitiva de `/favicon.ico` (`HTTP 200`) e cabeçalhos de segurança HTTP em `server.ts`
- [x] `npm audit fix` zerando vulnerabilidades críticas e altas (`0 critical`, `0 high`)
- [ ] NC-V3-001: isolamento completo do QA no build público, inclusive com parâmetros de URL.
- [x] Responsividade Mobile (`390×844`) validada com screenshots reais
- [ ] **Aguardando Hardware Real (`BLK-002`):** Medição de FPS em GPU física nos 3 perfis gráficos

## Épico 5 — Empacotamento, Documentação e Prontidão de Produção (GATE 05)
- [x] Todos os 20 documentos obrigatórios sincronizados (Seção 31)
- [x] Empacotamento offline (`TerraVox-Offline.zip`, `TerraVox-Windows.zip` autocontido, `TerraVox-Source.zip`) com `SHA256SUMS.txt` e smoke test offline
- [ ] **Aguardando Windows Físico (`BLK-002`):** Teste presencial de `INICIAR_TERRAVOX.cmd` em Windows 10/11
- [ ] **Aguardando PO (`BLK-005`):** Anexar pacotes >100 MB à GitHub Release (ou executar workflow Windows CI `.github/workflows/terravox-offline-preview.yml`) e autorizar promoção após homologação
