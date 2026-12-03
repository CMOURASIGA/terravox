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
