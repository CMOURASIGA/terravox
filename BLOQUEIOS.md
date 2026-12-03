# BLOQUEIOS — TerraVox (OS-TVX-004 — Fase 2)

> **Precedência documental (03/12/2026 — OS-TVX-004):** sincronizado na branch `work/terravox-art-direction-reset` a partir do commit `a8eda5a` (Fase 1B concluída, Actions `#47122205347`). Fase 0 aprovada pelo PO; Iara PoC v2 e Beija-luz aprovados como base; **Fase 2 — Lote 1 (México, Egito e Japão) autorizada pelo PO**.

Registro transparente dos bloqueios reais, não conformidades técnicas abertas e mitigações gratuitas aplicadas.

| ID | Severidade | Descrição | Causa Raiz | Impacto | Mitigação Aplicada / Plano | Estado |
|---|---|---|---|---|---|---|
| **BLK-001** | Baixa (histórico) | `TerraVox-Antigravity-Kit.zip` ausente na entrega V1 | Arquivo não anexado na VM inicial | Substituído formalmente pela precedência das OS-TVX-002, 003 e 004 | Requisitos vigentes consolidados em `ART-BIBLE-TERRAVOX.md` e `AGENTS.md`. | ENCERRADO POR PRECEDÊNCIA |
| **BLK-002** | Média | Ausência de GPU física dedicada e Windows físico na VM remota | VM Linux Ubuntu 24.04 headless (WebGL via Vulkan SwiftShader em CPU) | 1) FPS medido em SwiftShader **não comprova** FPS real em GPU física; 2) Teste presencial em Windows 10/11 depende de máquina física do PO | 1) Orçamento controlado de triângulos, `THREE.InstancedMesh` e 3 perfis gráficos PBR preservados; 2) Workflow `windows-latest` valida inicialização real com `runtime/node.exe` embarcado e publica artefato baixável para validação presencial do PO. | ABERTO (HARDWARE FÍSICO) |
| **BLK-003** | Alta (Gate 01) | Evolução artística dos territórios restantes além da Floresta do Brasil | V3 utilizava geometria procedural simplificada nos 39 territórios restantes | Bloqueia aprovação artística global (Gate 01) | **Fase 1B concluída (`a8eda5a`)** (Guardião v5 + Floresta do Brasil v5). **Fase 2 — Lote 1 em execução sequencial** (México → Egito → Japão), com assets e Guardiões exclusivos (CC0-1.0 / autorais). Demais 36 territórios aguardam nova autorização após homologação do Lote 1. | EM ANDAMENTO (FASE 2 — LOTE 1) |
| **BLK-004** | Baixa | Homologação formal do Product Owner nos Gates 01–05 | Governança obrigatória | Nenhum merge em `develop`/`main` ou publicação em produção pode ocorrer sem aceite expresso | Parada formal obrigatória ao término do Lote 1 (México, Egito e Japão). | ABERTO (GOVERNANÇA) |
| **BLK-005** | Baixa (mitigado) | Upload direto de binários `>100 MB` via API `uploads.github.com` a partir da VM | Proxy OAuth desta VM retorna `401` em `uploads.github.com` | Impede anexo direto de ZIPs `>100 MB` em GitHub Releases a partir da VM | Mitigado 100% gratuitamente via GitHub Actions `.github/workflows/terravox-offline-preview.yml` (`windows-latest`), validado nos runs `#47108409327` e `#47122205347`. | MITIGADO (VIA GITHUB ACTIONS) |

## Não Conformidades Técnicas Monitoradas (Abertas)

| NC | Descrição | Situação na Fase 2 |
|---|---|---|
| **NC-V3-001** | Isolamento completo dos mecanismos internos de QA em produção (inclusive `?qa=1`) | **ABERTA** — preservada para resolução dedicada na Fase 3 (não bloqueia captura interna da Fase 2). |
| **NC-V3-002** | Validação da campanha completa sem teleporte ou injeção de estado | **ABERTA** — programada para comprovação na Fase 3/4. |
| **NC-V3-003** | Distribuição definitiva do jogo em produção | **ABERTA** — pacote Windows autocontido via Actions atende validação; distribuição definitiva depende da homologação final. |
| **NC-V3-004** | Comprovação funcional da corrida (`Shift` → `Run`) em vídeo e telemetria | **ABERTA** — programada para correção e comprovação na Fase 3. |
