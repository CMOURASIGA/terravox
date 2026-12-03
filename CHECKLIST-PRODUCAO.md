# CHECKLIST DE PRODUÇÃO — TerraVox V3 (OS-TVX-003 Release Candidate)

> **Precedência documental (03/12/2026):** evidência/registro da implementação V3 em [4c58da7](https://github.com/CMOURASIGA/terravox/blob/4c58da789046b58b112fd813b6cd98b13b257251/CHECKLIST-PRODUCAO.md), não aprovação estética nem método obrigatório. A única direção artística vigente é [ART-BIBLE-TERRAVOX.md](./ART-BIBLE-TERRAVOX.md). Iara e Beija-luz reprovados visualmente; demais personagens e cenários ainda não homologados. A prova única de Iara depende de autorização do PO. As não conformidades técnicas NC-V3-001/002/003 constam do backlog e continuam pendentes.

Lista de verificação pré-publicação com separação rigorosa entre **itens verificados automaticamente** e **itens pendentes de hardware físico / aprovação humana do Product Owner**.

---

## 1. Governança e Controle de Versão

- [x] Branch isolada `work/antigravity-terravox-production-v3` derivada do commit `b642f36`
- [x] `main`, `develop`, `work/antigravity-terravox-game` (`3abf58d`) e `work/antigravity-terravox-art-gameplay-v2` (`b642f36`) preservadas 100% intactas
- [x] Nenhum serviço pago contratado ou configurado
- [x] Nenhuma publicação ou merge em produção executados sem autorização
- [ ] **Pendente PO:** Autorização formal do Product Owner para merge/promoção após homologação dos 5 Gates

## 2. Qualidade Artística e Experiência Unificada

- [x] Análise documentada das 10 imagens de referência em [`RELATORIO-GAP-ARTISTICO-V3.md`](./RELATORIO-GAP-ARTISTICO-V3.md)
- [x] Refinamento PBR em Blender 4.0.2 de Iara V3, Beija-luz V3, 6 arquétipos de Guardião, Floresta do Brasil V3 e 7 kits arquitetônicos de bioma + fontes `.blend` em `art/v3/sources/`
- [x] Remoção integral do botão `"Explorar laboratório 3D"` e da rota `'ARENA_3D'`
- [x] Todos os 40 territórios (10 níveis) entram diretamente na experiência oficial 3D
- [x] Painéis comparativos reais gerados (`comparativo-v1-v2-v3.jpg`, `comparativo-referencias-v3.jpg`, `guardian_family_sheet.jpg`, `mosaico-40-territorios.jpg`) e vídeo MP4 H.264 (`gameplay-terravox-v3.mp4`)
- [ ] Gate 01: reprovação visual de Iara e Beija-luz; avaliação dos demais assets e nova homologação após prova autorizada.

## 3. Funcionalidade, Conteúdo Offline e Persistência

- [x] `npm run lint` (`tsc --noEmit`) — 0 erros
- [x] `npm run test:core` — 9/9 suítes aprovadas (40 territórios, 120 pistas, 120 santuários offline, 200 relíquias, 4 modos físicos, Schema v4)
- [x] `npm run validate:assets` — 8 GLBs core + esqueletos e animações válidos
- [x] `npm run test:smoke` — SPA, `/favicon.ico` (200), 26 GLBs V2+V3 e invariantes verificados
- [x] QA real em navegador (`qa-os-tvx-003.py`) — 17/17 checks aprovados, **40/40 territórios**, **0 erros console/page/HTTP**
- [x] Persistência Schema v4 com migração automática `v1/v2/v3 → v4` e `resetProfile()` limpo

## 4. Performance, Segurança e Operação

- [x] Redução de *draw calls* na Floresta do Brasil (`Equilibrado`): `1.216 → 204` (**−83,2%**) mantendo PBR + sombras reais
- [x] Estabilidade de memória WebGL comprovada em 40 trocas consecutivas (`geometries: 87→66`, `textures: 59→44`)
- [x] `npm audit fix` executado: **0 vulnerabilidades críticas, 0 altas** (apenas 2 moderadas transitivas em `qs`/Express 4)
- [x] Cabeçalhos de segurança HTTP ativos em `server.ts` (`nosniff`, `Referrer-Policy`, `X-Frame-Options`, `x-powered-by` desabilitado)
- [x] Varredura de segredos em `src/`, `server.ts` e `public/`: **0 ocorrências**
- [ ] NC-V3-001: remover gancho de QA de produção inclusive com parâmetro de URL.
- [x] [`PLANO-ROLLBACK.md`](./PLANO-ROLLBACK.md), [`MANUAL-INSTALACAO.md`](./MANUAL-INSTALACAO.md), [`MANUAL-JOGADOR.md`](./MANUAL-JOGADOR.md) e [`RELEASE-NOTES.md`](./RELEASE-NOTES.md) publicados
- [ ] **Pendente Hardware Real (`BLK-002`):** Medição de FPS em GPU física (integrada e dedicada) nos 3 perfis gráficos
- [ ] **Pendente Windows Físico (`BLK-002`):** Teste presencial de extração + duplo clique em `INICIAR_TERRAVOX.cmd` do `TerraVox-Windows.zip` em Windows 10/11
- [ ] **Pendente Distribuição (`BLK-005`):** Anexar os 3 ZIPs (`>100 MB`) + `SHA256SUMS.txt` à GitHub Release (ou gerar artefato Windows via GitHub Actions `.github/workflows/terravox-offline-preview.yml`)
