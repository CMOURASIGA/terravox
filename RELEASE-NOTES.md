## Release Candidate RC1 · Reteste RT02 — TVX-FASE-003-RT02 (04/12/2026)

- **Regras de negócio unificadas (zero duplicação):** criado `src/game/progressionRules.ts` (`emptyProfile`, `normalizeProfile`, `applyTerritoryCompletion`, `unlockedLevelFor`) compartilhado entre `App.tsx` e `scripts/test-natural-campaign-40.mjs`, e adicionados `applyOfficialInteraction`/`applyOfficialShrineAnswer` em `src/game/learningSystem.ts` compartilhados entre `Forest3D.tsx` e `scripts/test-natural-campaign-40.mjs`.
- **Playthrough real pelo navegador em build de produção (`dist/server.cjs`, controles oficiais):**
  - Ciclo completo da **Floresta do Brasil** gravado em H.264 MP4 (`docs/validation/fase-003/rt02/01-brasil-ciclo-completo-navegador.mp4`, `11,9 MB`).
  - Conclusão dos **4 territórios do Nível 1** (`brasil`, `mexico`, `egito`, `japao`) e **desbloqueio efetivo do Nível 2 pela interface** (`02-nivel1-completo-nivel2-desbloqueado.jpg`).
  - **Persistência após encerramento e reinicialização completa do navegador** em processo separado (`4/40 territórios`, `Nível 2/10`, entrada em `Cordilheira dos Andes` e resposta a Marco do Saber: `03-pos-reinicio-persistencia-nivel2-andes.jpg`, `01b-santuario-marco-do-saber-modal.jpg`).
- **Guia rápido (`Arena3DPreview.tsx`)** sincronizado (`Shift` correr, `C/Alt` esquivar) e **documentos de governança** regularizados separando registros `[HISTÓRICO]` do estado atual (`BLK-002` GPU física mantido `ABERTO` / `HOM-12 BLOQUEADO`).

---

## [HISTÓRICO] Release Candidate RC1 · Reteste RT01 — TVX-FASE-003-RT01 (04/12/2026)

- **Remoção total de injeção de `localStorage` no E2E:** `verify_fase3_production_e2e.py` agora valida estritamente o fluxo natural (`zeroLocalStorageInjection: true`, `persistenceAfterReload: true`, `externalRequestsBlocked: []`).
- **Teste funcional sequencial dos 40 territórios (`scripts/test-natural-campaign-40.mjs`):** perfil novo, zero teleporte/injeção, `3.902,8 m` percorridos, `120` pistas, `40` focos, `120` santuários, `40` Guardiões purificados em `12.249` ticks de combate e `40` Portais até `#40 Templo Final do Saber` (`report-40-territorios.json`).
- **Correção real de UX (`src/game/learningSystem.ts`):** prioridade do prompt `[E]` para pistas pendentes sobre a nascente ainda não pronta.
- **Matriz revisada (`MATRIZ-HOMOLOGACAO-FASE-003.md`):** `HOM-16`, `HOM-06`, `HOM-08`, `HOM-11`, `HOM-13`, `HOM-14` reclassificados como `PARCIAL` e `HOM-12` (`BLK-002` GPU física) mantido `BLOQUEADO`, com roteiro objetivo para o PO em Windows físico.

---

## Release Candidate RC1 — TVX-FASE-003 (04/12/2026 · Branch `work/terravox-art-direction-reset`)

- **40/40 territórios evoluídos (Níveis 1 a 10 + Templo Final do Saber `#40`)** com 16 Guardiões PBR (14 clipes cada), 22 kits culturais CC0 e vegetação fotogramétrica CC0.
- **`NC-V3-001` resolvida (`3722d76`):** remoção completa de `window.__terravoxV2` e `?qa=1` do bundle de produção (`0` ocorrências em `dist/assets/*.js`).
- **`NC-V3-004` resolvida (`3722d76`):** `Shift + WASD` dedicado à corrida (`Run`); `C` / `Alt` / `K` / botão HUD para esquiva (`Dodge`).
- **`NC-V3-005` resolvida (`3722d76`):** `src/game/territories/territoryMessages.ts` + Diário dinâmico nos 40 territórios (`0` strings fixas do Brasil nos territórios 2–40).
- **`NC-V3-003` resolvida (`3722d76`):** execução 100% offline comprovada (`0` chamadas externas) + pacote Windows autocontido com 75 GLBs e SHA-256.
- **Campanha completa (`3722d76`):** recuperação anti-queda em `Forest3D.tsx` e painel integrado de **Encerramento Narrativo & Créditos Finais** ao concluir os 40 territórios.
- **Status:** **RC1 para homologação externa** (GPU física `BLK-002` + aprovação do PO obrigatórias antes de produção).

---

# RELEASE NOTES — TerraVox V3.0 (Release Candidate — OS-TVX-003)

> **Precedência documental (03/12/2026):** evidência/registro da implementação V3 em [4c58da7](https://github.com/CMOURASIGA/terravox/blob/4c58da789046b58b112fd813b6cd98b13b257251/RELEASE-NOTES.md), não aprovação estética nem método obrigatório. A única direção artística vigente é [ART-BIBLE-TERRAVOX.md](./ART-BIBLE-TERRAVOX.md). Iara e Beija-luz reprovados visualmente; demais personagens e cenários ainda não homologados. A prova única de Iara depende de autorização do PO. As não conformidades técnicas NC-V3-001/002/003 constam do backlog e continuam pendentes.

- **Versão:** `3.0.0-rc.1`
- **Branch:** `work/antigravity-terravox-production-v3` (derivada de `b642f36`)
- **Status:** **Candidata à Produção — Aguardando Homologação do Product Owner (GATES 01 a 05)**

---

## Principais Evoluções desta Versão

### 1. Refinamento Artístico em Blender 4.0.2 PBR (Referência Kena + 10 Referências PO)
- **Iara V3 (`explorer.glb`):** Proporções esguias (~1:6,8), cabelo castanho longo ondulado solto (`Iara_HairCascade`), capa verde-esmeralda com barra dourada e gola V, túnica bege, cinto largo de couro, cajado de galho vivo, unificada em 1 malha multi-material (`13` primitivas, `28` bones, `14` animações).
- **Beija-luz V3 (`spirit.glb`):** Corpo dourado cintilante, asas em camadas verde-esmeralda/dourado e longas plumas caudais turquesa (`7` primitivas, `10` bones, `6` animações).
- **Família de 6 Arquétipos de Guardiões (`public/assets/v3/guardians/`):** *Raízes*, *Pedra Solar*, *Ventos*, *Corais*, *Glacial* e *Astral* — cada qual com silhueta esculpida própria, `24` bones e `14` animações.
- **Floresta do Brasil V3 + 7 Kits Arquitetônicos 3D (`public/assets/v3/biomes/`):** Pirâmide Mesoamericana, Templo Egípcio, Pagode Japonês de Outono, Ruínas Subaquáticas de Corais, Base Lunar, Monumento Clássico e Picos Alpinos.

### 2. Expansão Integral para 10 Níveis e 40 Territórios Jogáveis em 3D
- Todos os **40 territórios canônicos** de `Floresta do Brasil` até o **`Templo Final do Saber`** são agora experiências tridimensionais oficiais completas e **100% offline**, somando **120 pistas contextuais**, **120 desafios de santuário revisados** e **200 relíquias coletáveis**.
- **4 Modos Especiais de Física:** Padrão, Subaquático (`Recifes do Pacífico`), Baixa Gravidade (`Estação Estelar`, `Base Lunar`) e Superfície Glacial (`Gelo da Antártida`, `Gelo do Alasca`).
- **Remoção do Laboratório 3D:** O botão `"Explorar laboratório 3D"` e a rota `'ARENA_3D'` foram removidos da interface pública; o tutorial rápido foi integrado diretamente na primeira entrada da Floresta do Brasil.
- **Grand Finale + Créditos:** Tela comemorativa de conclusão dos 40 territórios com créditos oficiais ao restaurar o `Templo Final do Saber`.

### 3. Otimização de Performance, Persistência v4 e Segurança
- **Redução de −83,2% em *draw calls* na Floresta do Brasil (`Equilibrado`):** `1.216 → 204 draw calls` (e `31–129` em `Econômico`), preservando 100% dos materiais PBR e sombras suaves `PCFSoftShadowMap`, combinando unificação de malhas no Blender e `THREE.InstancedMesh` para a flora CC0.
- **Zero vazamento de memória WebGL** verificado em 40 trocas consecutivas de território (`geometries: 87→66`, `textures: 59→44`).
- **Persistência Offline Schema v4** com migração automática não destrutiva (`v1/v2/v3 → v4`) e limpeza completa em `resetProfile()`.
- **Hardening de Produção:** `/favicon.ico` servido com `HTTP 200`, cabeçalhos de segurança HTTP em `server.ts`, `npm audit fix` (0 vulnerabilidades críticas/altas) e gancho de QA (`window.__terravoxV2`) bloqueado em produção sem `?qa=1`.

---

## Limitações Conhecidas e Itens Aguardando Homologação

- **Homologação do Product Owner (`GATE 01` a `GATE 05`):** Pendente de avaliação humana antes de qualquer merge ou publicação.
- **GPU Física e Windows Físico (`BLK-002`):** FPS real em placas gráficas físicas e teste presencial do `TerraVox-Windows.zip` em Windows 10/11 pendentes de execução em máquina física.
- **Upload automático de ZIPs >100 MB para GitHub Release (`BLK-005`):** Os 3 pacotes + `SHA256SUMS.txt` são gerados e validados via `npm run package:offline` (e reproduzíveis em Windows CI via `.github/workflows/terravox-offline-preview.yml`).
