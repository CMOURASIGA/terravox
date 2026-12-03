# STATUS DE DESENVOLVIMENTO — TerraVox V3 (OS-TVX-003)

> Registro histórico da V3, preservado em [4c58da7](https://github.com/CMOURASIGA/terravox/blob/4c58da789046b58b112fd813b6cd98b13b257251/STATUS-DESENVOLVIMENTO.md). Não constitui direção artística vigente. Em caso de conflito, siga exclusivamente [ART-BIBLE-TERRAVOX.md](./ART-BIBLE-TERRAVOX.md) e [AGENTS.md](./AGENTS.md).


**Estado atual:** V3 RC1 preservada. Gate 01 reprovado para Iara e Beija-luz; demais assets aguardam avaliação. Revisão de instruções publicada, nenhuma nova execução artística. Gates 02 a 05 pendentes; NO-GO.

| Disciplina | Evolução V2 → V3 | Verificação Automatizada | Homologação PO |
|---|---|---|---|
| **Direção Artística & Blender PBR** | Iara V3, Beija-luz V3, 6 Guardiões, Floresta V3 (`380→14 prims`), 7 kits de bioma, `.blend` + 15 renders Cycles | `validate:assets` PASS · 15 renders + comparativo Referências×V3 | **REPROVADO PARCIALMENTE (GATE 01)** |
| **Fluxo Oficial (Sem Lab 3D) & Nível 1** | Botão/rota `'ARENA_3D'` removidos; tutorial integrado; Nível 1 → Nível 2 orgânico com reload | `test:core` (9/9) + QA navegador PASS (0 erros) | **AGUARDANDO PO (GATE 02)** |
| **40 Territórios (10 Níveis) & Física Especial** | 40 territórios 3D jogáveis, 120 pistas, 120 santuários offline, 200 relíquias, 4 físicos, Grand Finale + Créditos, Schema v4 | **40 / 40 territórios PASS** + 9 flagship completos + mosaico 40 telas | **AGUARDANDO PO (GATE 03)** |
| **Performance, Memória & Segurança** | Draw calls `1.216 → 204` (`Equilibrado`, **−83,2%**) e `31–129` (`Econômico`); memória plana em 40 trocas; `0 critical/high` npm; cabeçalhos HTTP; debug hook ainda habilitável na URL | **17/17 checks QA PASS** · `0 console / 0 page / 0 HTTP errors` | **AGUARDANDO PO + GPU FÍSICA (GATE 04 / BLK-002)** |
| **Empacotamento & 20 Documentos** | `TerraVox-{Windows,Offline,Source}.zip` + `SHA256SUMS.txt` + 20 documentos sincronizados + `PLANO-ROLLBACK.md` | `smoke-local-build` + `smoke-offline-package` PASS | **AGUARDANDO PO + WINDOWS FÍSICO (GATE 05 / BLK-002, BLK-005)** |
