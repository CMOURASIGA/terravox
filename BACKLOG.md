# BACKLOG — TerraVox (OS-TVX-003 — Versão 3.0 Release Candidate)

Registro completo das entregas executadas na **OS-TVX-003** e dos itens pendentes exclusivamente de validação humana/hardware do Product Owner.

## Épico 1 — Análise de Referências e Direção Artística V3 (GATE 01)
- [x] Inspeção individual das 10 imagens de referência anexadas pelo Product Owner (`RELATORIO-GAP-ARTISTICO-V3.md`)
- [x] Refinamento PBR em Blender 4.0.2 de **Iara V3** (`explorer.glb` — 1 malha, 13 prims, 28 bones, 14 animações)
- [x] Refinamento PBR em Blender 4.0.2 do **Beija-luz V3** (`spirit.glb` — 1 malha, 7 prims, 10 bones, 6 animações)
- [x] Escultura da **Família de 6 Arquétipos de Guardiões** (`guardian-{roots,sunstone,wind,coral,frost,astral}.glb` — 1 malha, 4–7 prims, 24 bones, 14 animações cada)
- [x] Enriquecimento e unificação da **Floresta do Brasil V3** (`environment.glb`: `380 → 14 prims`, com arcos monumentais, raízes e cachoeiras)
- [x] Produção dos **7 Kits Arquitetônicos 3D de Bioma** (`public/assets/v3/biomes/*.glb`, 3–6 prims cada)
- [x] Geração dos 15 renders Cycles em estúdio (`docs/validation/os-tvx-003/renders/`), montagem dos 6 Guardiões (`guardian_family_sheet.jpg`) e comparativo Referências×V3 (`comparativo-referencias-v3.jpg`)
- [ ] **Aguardando PO:** Homologação artística do GATE 01

## Épico 2 — Experiência Unificada e Nível 1 Completo (GATE 02)
- [x] Remoção completa do botão `"Explorar laboratório 3D"` e da rota `'ARENA_3D'` em `MapScreen.tsx` e `App.tsx`
- [x] Tutorial rápido integrado na primeira entrada da Floresta do Brasil
- [x] Roteamento direto de todos os 40 territórios para a aventura 3D oficial (`BattleScreen.tsx` → `Arena3DPreview.tsx`)
- [x] Validação real da jornada orgânica Nível 1 (`brasil` → `mexico` → `egito` → `japao`) desbloqueando Nível 2 (`600 XP`, `170 moedas`) com persistência pós-reload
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
- [x] Proteção do gancho `window.__terravoxV2` (inexistente em produção sem `?qa=1`)
- [x] Responsividade Mobile (`390×844`) validada com screenshots reais
- [ ] **Aguardando Hardware Real (`BLK-002`):** Medição de FPS em GPU física nos 3 perfis gráficos

## Épico 5 — Empacotamento, Documentação e Prontidão de Produção (GATE 05)
- [x] Todos os 20 documentos obrigatórios sincronizados (Seção 31)
- [x] Empacotamento offline (`TerraVox-Offline.zip`, `TerraVox-Windows.zip` autocontido, `TerraVox-Source.zip`) com `SHA256SUMS.txt` e smoke test offline
- [ ] **Aguardando Windows Físico (`BLK-002`):** Teste presencial de `INICIAR_TERRAVOX.cmd` em Windows 10/11
- [ ] **Aguardando PO (`BLK-005`):** Anexar pacotes >100 MB à GitHub Release (ou executar workflow Windows CI `.github/workflows/terravox-offline-preview.yml`) e autorizar promoção após homologação
