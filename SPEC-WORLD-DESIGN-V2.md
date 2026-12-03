# SPEC-WORLD-DESIGN-V2 — Level Design da Floresta do Brasil (Mata Atlântica)

> Registro histórico da V3, preservado em [4c58da7](https://github.com/CMOURASIGA/terravox/blob/4c58da789046b58b112fd813b6cd98b13b257251/SPEC-WORLD-DESIGN-V2.md). Não constitui direção artística vigente. Em caso de conflito, siga exclusivamente [ART-BIBLE-TERRAVOX.md](./ART-BIBLE-TERRAVOX.md) e [AGENTS.md](./AGENTS.md).

O percurso e os objetivos são referências funcionais; a composição e geometria da V2 não são obrigatórias. O padrão atual vale para todos os 40 territórios.

> **Versão:** 2.0 (OS-TVX-002 — Seções 13, 14, 15, 26)
> **Módulos:** `art/v2/build_forest_v2.py`, `src/game/worldData.ts`, `src/lib/forest-world-v2.json`

---

## 1. Filosofia Espacial (Fim da Trilha Linear de Questionários)

A Floresta do Brasil é um **vale vivo semi-aberto da Mata Atlântica (`72 m × 68 m` exploráveis + anel panorâmico de montanhas e dossel distante 3D)** com múltiplos níveis de altitude, clareiras interligadas, caminhos secundários, uma nascente com cachoeira, áreas secretas, ruínas antigas, arena natural do chefe e o santuário do Portal das Águas.

## 2. Zonas e Marcos Espaciais

```text
                       [Z = -32] SERRA & CACHOEIRA DISTANTE (3D REAL)
                       [Z = -26] PORTAL DAS ÁGUAS (Monólitos + Cascata)
                                           |
                       [Z = -18] ARENA CIRCULAR DO GUARDIÃO DAS RAÍZES
                                  (Clareira ampla r=11m, solo limpo,
                                   raízes periféricas e pedras de cobertura)
                                     /           \
         [X=-12, Z=-6] RUÍNAS DO SABER           [X=+13, Z=-4] MIRANTE DAS SAMAMBAIAS
         (3 Marcos Ancestrais + Pedras           (Trilha elevada + saltos em pedras +
          esculpidas + Área de descanso)          vista ampla + Semente de Luz secreta)
                                     \           /
         [X=-10, Z=+6] BOSQUE DOS JACARANDÁS     [X=+9, Z=+5] NASCENTE COMPROMETIDA
         (Caminho secundário oeste,              (Riacho + 3 Pistas Ecológicas reais +
          tronco caído, Semente de Luz)           Restauração da Água -> Pulso das Águas)
                                     \           /
                       [X=0, Z=+15] CLAREIRA DE ENTRADA (Spawn de Iara + Beija-luz)
```

## 3. Composição Visual em 3 Planos

- **Primeiro Plano:** Samambaias (`fern_02`), antúrios (`anthurium_botany_01`), calatéias (`calathea_orbifolia_01`), bromélias rubras, musgo (`moss_01`), raízes expostas (`pine_roots`) e rochas musgosas (`boulder_01`).
- **Plano Intermediário:** Árvores diversificadas — Jacarandás floridos (`jacaranda_tree`), árvores tropicais (`island_tree_01`), Jequitibás esculpidos com raízes sapopemas, riacho com água animada, ruínas megalíticas, Marcos do Saber e Arena do Guardião.
- **Plano de Fundo Real (Sem Parede Plana):** Cadeia de morros/serras 3D esculpidas em camadas ao redor do vale com copas distantes e névoa atmosférica exponencial criando perspectiva aérea natural.

## 4. Interações Ambientais e Aprendizagem Prática

| Elemento | Localização | Interação | Impacto Real no Jogo |
|---|---|---|---|
| **Pista 1 — Raízes Ciliares** | Nascente `(x=+7.2, z=+6.8)` | Investigar raízes expostas na margem | Explica proteção do solo + avança restauração da nascente (1/3) |
| **Pista 2 — Solo e Serapilheira** | Nascente `(x=+11.4, z=+4.6)` | Investigar camadas de folhas úmidas | Explica filtragem natural da água (2/3) |
| **Pista 3 — Bromélia-Tanque** | Nascente `(x=+9.8, z=+1.5)` | Investigar bromélia em rocha musgosa | Explica reserva de água na copa (3/3) |
| **Bacia da Nascente** | Nascente `(x=+9.4, z=+4.8)` | Ativar após as 3 pistas | **Restaura visual e sonoramente a água**, cura Iara e **desbloqueia o *Pulso das Águas*** + revela fraqueza do Guardião |
| **Marcos do Saber (3×)** | Ruínas do Saber (Oeste) | Interação contextual opcional (desafio ecológico/cultural) | Concede +15 Energia Máxima / entradas no Diário / XP bônus educativo |
| **Sementes de Luz (5×)** | Mirante, Bosque, Raiz Antiga, Cachoeira, Ruínas | Coleta por exploração (inclui salto no Mirante) | Ampliam dano do *Pulso das Águas* (+10% cada) e preenchem o Diário |
| **Portal das Águas** | Santuário Norte `(x=0, z=-26.5)` | Despertado após purificação do Guardião | Transforma luz/cachoeira/runas da floresta e conclui a aventura |
