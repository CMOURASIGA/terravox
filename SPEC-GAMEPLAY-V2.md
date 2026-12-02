# SPEC-GAMEPLAY-V2 — Loop de Aventura, Exploração e Aprendizagem Integrada

> **Versão:** 2.0 (OS-TVX-002 — Seções 4, 15, 19, 26)
> **Região de Referência:** Floresta do Brasil (Mata Atlântica)
> **Duração-alvo da Aventura:** 5 a 10 minutos de gameplay fluido (a ser cronometrada em execução real).

---

## 1. Macro-Loop da Aventura (Floresta do Brasil)

Em vez de uma trilha linear com 10 questionários bloqueantes, a Floresta do Brasil é estruturada como uma **aventura contínua em mundo semi-aberto** com 5 atos conectados:

1. **Ato I — Entrada na Mata & Encontro com o Beija-luz:**
   - Iara entra na clareira inicial da Mata Atlântica com câmera livre 360°, salto, corrida e esquiva.
   - O Beija-luz reage à proximidade, sobrevoa uma **Nascente Comprometida** à direita do caminho principal e sinaliza o desequilíbrio ecológico.
2. **Ato II — Investigação Ambiental da Nascente (Aprendizagem Prática):**
   - O jogador explora livremente o entorno da nascente e investiga **3 Pistas Ecológicas reais** no ambiente (sem interromper o jogo com formulários):
     1. **Raízes da Mata Ciliar:** Como as raízes seguram o solo e evitam o assoreamento do riacho.
     2. **Solo e Serapilheira:** Como folhas e matéria orgânica filtram a água da chuva como uma esponja viva.
     3. **Bromélia-Tanque:** Como a flora epífita retém micro-ecossistemas de água doce na copa.
   - Ao integrar as 3 descobertas na bacia da nascente, Iara **restaura o fluxo cristalino da água** (transformação visual e sonora em tempo real!) e **desbloqueia a habilidade mágica *Pulso das Águas* (`Q` / botão direito)**, além de descobrir que a energia das raízes corrompidas do Guardião é vulnerável à purificação pela água.
3. **Ato III — Exploração Não-Linear (Caminhos Secundários, Mirante e Ruínas do Saber):**
   - O jogador pode explorar livremente:
     - **Mirante das Samambaias** (caminho elevado com salto sobre pedras e vista panorâmica da floresta/cachoeira + Semente de Luz secreta).
     - **Ruínas do Saber** (3 Marcos do Saber ancestrais integrados ao ambiente com desafios contextuais opcionais de conhecimento cultural/ambiental que concedem bônus de Energia Máxima, entradas no Diário da Floresta e dicas táticas — **nunca obrigatórios para destravar o combate**).
     - **5 Sementes de Luz** (relíquias orgânicas escondidas em recantos da mata que alimentam o Diário da Floresta e ampliam o poder do *Pulso das Águas*).
4. **Ato IV — Confronto em Tempo Real com o Guardião das Raízes:**
   - Ao alcançar a Arena Circular das Raízes, o Guardião desperta autonomamente.
   - Combate 100% em tempo real (detalhado em `SPEC-COMBAT-V2.md`): ataques com cajado, esquiva com i-frames, posicionamento livre, *Pulso das Águas* para quebrar o escudo de corrupção na Fase 2 e abrir janelas de vulnerabilidade.
5. **Ato V — Purificação, Ativação do Portal das Águas e Recompensa:**
   - Derrotar/purificar o Guardião desencadeia sua animação de Purificação, restaura a luz esmeralda da floresta e desperta o **Portal das Águas** com transformação visual e sonora perceptível.
   - Atravessar ou ativar o Portal conclui a aventura, concede a recompensa idempotente (**+150 XP e +40 moedas**; somadas às **10 moedas iniciais** de um novo perfil = **150 XP e 50 moedas**, esclarecendo definitivamente a NC-010) e persiste todo o progresso offline no Schema v3.

---

## 2. Regras de Recompensa e Progressão (Resolução da NC-010)

| Evento | XP | Moedas | Regra de Idempotência |
|---|---:|---:|---|
| **Novo Perfil Criado (`emptyProfile`)** | `0` | `10` | Saldo inicial oficial do explorador ao iniciar a jornada no TerraVox. |
| **Conclusão da Floresta do Brasil** | `+150` | `+40` | Aplicada uma única vez na primeira conclusão (`completedMissions` não inclui `'brasil'`). |
| **Saldo Final (Novo Perfil → Conclusão Brasil)** | **`150`** | **`50`** | `0 + 150 = 150 XP`; `10 + 40 = 50 moedas`. |

---

## 3. Preservação do Produto Existente

- Mantém integralmente os **10 níveis**, **40 territórios** no `MapScreen.tsx`, **Passaporte do Explorador** (`PassportScreen.tsx`), **Perfil customizável**, e o pipeline `src/lib/questionSource.ts` (usado nos Marcos do Saber opcionais e nos demais territórios).
- O botão de entrar no território **Brasil** lança diretamente a nova experiência 3D completa de aventura e combate em tempo real.
