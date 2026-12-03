# CHECKLIST DE PRODUÇÃO — TerraVox V3 (OS-TVX-003 Release Candidate)

> **Precedência documental (03/12/2026 — OS-TVX-004):** sincronizado na branch `work/terravox-art-direction-reset` preservando o histórico V3 (`4c58da7`). **Iara PoC v2 aprovada como base pelo PO**; **Fase 0** (artefatos Windows autocontidos no GitHub Actions `#47108409327`) e **Fase 1** (Beija-luz, Guardião das Raízes e Floresta do Brasil) concluídas e aguardando homologação do PO. **NO-GO para produção** até conclusão das Fases 2 a 5 e aprovação explícita do PO.

Lista de verificação pré-publicação com separação rigorosa entre **itens verificados automaticamente** e **itens pendentes de fases futuras / hardware físico / aprovação humana do Product Owner**.

---

## 1. Governança e Controle de Versão

- [x] Branch isolada `work/terravox-art-direction-reset` preservando integralmente `main` (`a87b0a2`), `develop` (`348568e`), V1 (`3abf58d`), V2 (`b642f36`) e V3 (`4c58da7`)
- [x] Nenhum serviço pago contratado ou configurado
- [x] Nenhuma publicação ou merge em produção executados sem autorização
- [ ] **Pendente PO:** Autorização formal do Product Owner para avançar às Fases 2–5 e, somente ao final, para merge/promoção

## 2. Qualidade Artística e Experiência Unificada (OS-TVX-004)

- [x] **Iara PoC v2 (`5f22557`):** aprovada pelo PO como base artística (preservada sem reconstrução)
- [x] **Fase 1 concluída (`docs/validation/os-tvx-004-phase1/`):** novo Beija-luz (`spirit.glb`), novo Guardião das Raízes (`guardian.glb` / `guardian-roots.glb`) e nova Floresta do Brasil (`environment.glb` + árvores/palmeiras instanciadas + cachoeiras animadas + cúpula celeste) com renders Cycles, capturas WebGL2, comparativos Antes×Depois e vídeo H.264 MP4
- [x] Remoção integral do botão `"Explorar laboratório 3D"` e da rota `'ARENA_3D'` preservada
- [x] Todos os 40 territórios (10 níveis) entram diretamente na experiência oficial 3D
- [ ] **Pendente PO (Ponto de Controle Fase 1):** Aprovação do conjunto artístico integrado antes da Fase 2 (expansão aos demais Guardiões e aos outros 39 territórios)

## 3. Funcionalidade, Conteúdo Offline e Persistência

- [x] `npm run lint` (`tsc --noEmit`) — 0 erros
- [x] `npm run test:core` — 9/9 suítes aprovadas (40 territórios, 120 pistas, 120 santuários offline, 200 relíquias, 4 modos físicos, Schema v4)
- [x] `npm run validate:assets` — 8 GLBs core + esqueletos e 36 animações válidos (`explorer.glb` 14, `guardian.glb` 14, `spirit.glb` 6)
- [x] `node scripts/smoke-local-build.mjs` — SPA, `/favicon.ico`, todos os GLBs e invariantes verificados
- [x] Captura integrada WebGL2 offline Fase 1 (`Equilibrado`, PBR + sombras reais) — **0 erros console/página/HTTP**
- [ ] **Pendente Fase 3/4:** `NC-V3-002` (homologação natural completa dos 40 territórios sem teleporte) e `NC-V3-004` (validação real da corrida `Run` com `Shift`)

## 4. Performance, Segurança e Operação

- [x] Fase 1 Floresta do Brasil (`Equilibrado` PBR + sombras reais): `184` draw calls na Arena e `249` na Clareira com 26 árvores + 14 palmeiras + 12 rochas + 30 plantas via `THREE.InstancedMesh`
- [x] **Fase 0 — Distribuição Windows Autocontida (`NC-V3-003` avançada):** `.github/workflows/terravox-offline-preview.yml` executado com sucesso em `windows-latest` (`#47108409327`), validando extração + boot pelo `runtime/node.exe` embarcado e publicando os artefatos baixáveis `TerraVox-Windows-Autocontido` (`183 MB`) e `TerraVox-Offline-e-Source` (`360 MB`) com `SHA256SUMS.txt`
- [x] Cabeçalhos de segurança HTTP ativos em `server.ts` e `0` vulnerabilidades críticas/altas
- [ ] **Pendente Fase 3:** `NC-V3-001` (isolamento total do gancho de QA no build público inclusive com `?qa=1`) e otimização/compressão de GLBs
- [ ] **Pendente Hardware Real (`BLK-002`):** Medição de FPS em GPU física nos 3 perfis gráficos e teste presencial de duplo clique em `INICIAR_TERRAVOX.cmd` em Windows 10/11
