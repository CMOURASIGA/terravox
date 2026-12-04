> **Status consolidado RT01 (04/12/2026 — TVX-FASE-003-RT01):** `NC-V3-001`, `NC-V3-003` (RC1), `NC-V3-004` e `NC-V3-005` **RESOLVIDAS**; `NC-V3-002` **PARCIAL** (40/40 sequencial funcional sem teleporte/injeção em `scripts/test-natural-campaign-40.mjs` + E2E real sem injeção em `verify_fase3_production_e2e.py` PASS; playthrough manual completo em GPU física pendente PO); `BLK-002` **ABERTO** (`HOM-12` BLOQUEADO — GPU física Windows/Mac, roteiro em `MATRIZ-HOMOLOGACAO-FASE-003.md`). **Parecer atual: NO-GO para produção.**

# BLOQUEIOS — TerraVox (OS-TVX-004 — Fase 2 Lote 1 Entregue)

> **Precedência documental (03/12/2026 — OS-TVX-004):** sincronizado na branch `work/terravox-art-direction-reset` após a **aprovação pelo PO da Fase 2 — Lote 1** (`dde8f67` / Actions `#47158904033`: México, Egito e Japão) como base artística e autorização vigente da **opção 2: Fundação Modular + Níveis 2–5 (16 territórios)**; Níveis 6–10 não autorizados. Nova não conformidade **`NC-V3-005`** registrada para a Fase 3.

Registro transparente dos bloqueios reais, não conformidades técnicas abertas e mitigações gratuitas aplicadas.

| ID | Severidade | Descrição | Causa Raiz | Impacto | Mitigação Aplicada / Plano | Estado |
|---|---|---|---|---|---|---|
| **BLK-001** | Baixa (histórico) | `TerraVox-Antigravity-Kit.zip` ausente na entrega V1 | Arquivo não anexado na VM inicial | Substituído formalmente pela precedência das OS-TVX-002, 003 e 004 | Requisitos vigentes consolidados em `ART-BIBLE-TERRAVOX.md` e `AGENTS.md`. | ENCERRADO POR PRECEDÊNCIA |
| **BLK-002** | Média | Ausência de GPU física dedicada e Windows físico na VM remota | VM Linux Ubuntu 24.04 headless (WebGL via Vulkan SwiftShader em CPU) | 1) FPS medido em SwiftShader **não comprova** FPS real em GPU física; 2) Teste presencial em Windows 10/11 depende de máquina física do PO | 1) Orçamento controlado (`159–238` draw calls em `Equilibrado`), `THREE.InstancedMesh` e 3 perfis gráficos PBR preservados; 2) Workflow `windows-latest` (`#47158904033`) valida 42 GLBs com `runtime/node.exe` embarcado e publica pacote baixável para teste presencial do PO. | ABERTO (HARDWARE FÍSICO) |
| **BLK-003** | Alta (Gate 01) | Evolução artística dos 36 territórios restantes | V3 utilizava geometria procedural simplificada nos territórios restantes | Bloqueia aprovação artística global (Gate 01) | **Nível 1 completo aprovado como base** (Brasil `a8eda5a` + México/Egito/Japão `dde8f67`). **Opção 2 autorizada: Fundação Modular + Níveis 2–5 (16 territórios)** com reaproveitamento modular e economia de créditos; **Níveis 6–10 (20) não autorizados**. | FASE 3 RC1 ENTREGUE (NC-V3-001/003/004/005 RESOLVIDAS · BLK-002 GPU FÍSICA PENDENTE HOMOLOGAÇÃO PO) |
| **BLK-004** | Baixa | Homologação formal do Product Owner nos Gates 01–05 | Governança obrigatória | Nenhum merge em `develop`/`main` ou publicação em produção pode ocorrer sem aceite expresso | Parada formal ao concluir os 40 territórios (mosaico + pacote Windows) antes das Fases 3–5. | ABERTO (GOVERNANÇA) |
| **BLK-005** | Baixa (mitigado) | Upload direto de binários `>100 MB` via API `uploads.github.com` a partir da VM | Proxy OAuth desta VM retorna `401` em `uploads.github.com` | Impede anexo direto de ZIPs `>100 MB` em GitHub Releases a partir da VM | Mitigado 100% gratuitamente via GitHub Actions `.github/workflows/terravox-offline-preview.yml` (`windows-latest`), validado nos runs `#47108409327`, `#47122205347` e `#47158904033`. | MITIGADO (VIA GITHUB ACTIONS) |

## Não Conformidades Técnicas Monitoradas (Abertas — Fase 3)

| NC | Descrição | Situação Atual |
|---|---|---|
| **NC-V3-001** | Isolamento completo dos mecanismos internos de QA em produção (inclusive `?qa=1`) | **ABERTA** — programada para resolução dedicada na Fase 3 (Estabilização). |
| **NC-V3-002** | Validação da campanha completa sem teleporte ou injeção de estado | **ABERTA** — programada para comprovação na Fase 3/4. |
| **NC-V3-003** | Distribuição definitiva do jogo em produção | **ABERTA** — pacote Windows autocontido via Actions atende validação; distribuição definitiva depende da homologação final. |
| **NC-V3-004** | Comprovação funcional da corrida (`Shift` → `Run`) em vídeo e telemetria | **ABERTA** — programada para correção e comprovação na Fase 3. |
| **NC-V3-005** | **Contextualização centralizada das mensagens de gameplay por território ativo** (`Forest3D.tsx` L681/682/691/722 e `GameHUD.tsx` L202/270/362/368/390/407 ainda exibem strings fixas do Brasil como `"Guardião das Raízes Desperto"`, `"Pulso das Águas"` e `"Floresta do Brasil"` — corrigir nome do Guardião, habilidade elemental, objetivos, instruções, combate, purificação, conclusão, diário e recompensas usando o manifesto ativo) | **ABERTA (REGISTRADA EM 03/12/2026)** — incluída formalmente na **Fase 3 (Estabilização)** junto às NCs `001`–`004`. |
