# SPEC-COMBAT-V2 — Motor de Combate em Tempo Real e IA Autônoma do Guardião

> **Versão:** 2.0 (OS-TVX-002 — Seções 11, 18)
> **Módulos:** `src/game/combatEngine.ts`, `src/game/guardianAI.ts`, `src/game/companionAI.ts`

---

## 1. Princípio Fundamental (Resolução da NC-003)

O combate do TerraVox é **100% em tempo real no espaço 3D**. O jogador se movimenta, gira a câmera, salta, esquiva, ataca com o cajado, conjura o *Pulso das Águas* e lê os telégrafos corporais do Guardião. **Nenhuma ação de combate depende de responder questionários.**

---

## 2. Kit de Combate da Iara

| Ação | Controle | Custo / Cooldown | Alcance / Hitbox | Efeito |
|---|---|---|---|---|
| **Ataque Básico (Combo 3 golpes)** | `Clique Esq.` / `J` / `Espaço (combate)` / Botão HUD | `0` energia / janela `0,42s` por golpe | Arco frontal `2,6 m` (`110°`) | Golpes 1–2: `12` dano; Golpe 3 (finalizador): `20` dano + recarrega `+14` Energia Espiritual |
| **Pulso das Águas (Magia)** | `Q` / `Clique Dir.` / Botão HUD | `35` energia / cooldown `3,2s` | Raio `5,8 m` (onda expansiva + projétil do Beija-luz) | `24` dano, **estilhaça o Escudo de Corrupção** do Guardião, aplica estado `Vulnerável` (`+50%` dano por `3,5s`) |
| **Esquiva (Dash / Roll)** | `Shift` / `Alt` / `K` / Botão HUD | `25` vigor / cooldown `0,85s` | Impulso `3,4 m` na direção do movimento | **Invulnerabilidade (i-frames) durante `0,36s`**; esquiva perfeita concede `+15` energia |
| **Foco no Alvo (Lock-On)** | `Tab` / `F` | Livre | Até `24 m` | Orienta suavemente a câmera mantendo Iara e o Guardião enquadrados |

- **Vida da Iara:** `100 HP` (regeneração parcial fora de combate ou ao visitar a Nascente restaurada).
- **Energia Espiritual:** `0–100` (regenera passivamente `4/s` + golpes de cajado + esquiva perfeita).
- **Vigor (Stamina):** `0–100` (usado em corrida e esquiva; regenera rapidamente `28/s` após `0,5s`).
- **Derrota & Retomada:** Se HP chegar a `0`, Iara recua para a entrada da arena com vida cheia e o combate reinicia limpo, sem perda de descobertas ou relíquias.

---

## 3. IA Autônoma do Guardião das Raízes (`guardianAI.ts`)

O Guardião possui `240 HP` divididos em **2 Fases distintas** com mudança real de comportamento (não apenas troca de cor):

### Máquina de Estados
`DORMANT` → `AWAKENING` → `IDLE_STALK` → `APPROACH` → (`WINDUP_MELEE` → `ATTACK_MELEE` | `WINDUP_MAGIC` → `ATTACK_MAGIC` | `WINDUP_AOE` → `ATTACK_AOE` | `DEFEND_SHIELD`) → `RECOVER` / `VULNERABLE` → `PHASE_CHANGE` (50% HP) → `PURIFY` / `DEFEATED`.

### Comportamento por Fase
- **Fase 1 — Guardião Ancestral (`100% → 50% HP`):**
  - Desperta quando Iara cruza o limiar da arena (`distância < 15 m`).
  - Avalia distância em tempo real:
    - `< 3,8 m`: prepara **Golpe de Raízes (Melee)** com telégrafo claro de `0,85s` (ergue o braço massivo com brilho âmbar) e golpe em arco frontal (`18` dano).
    - `3,8 m – 13 m`: avança pesadamente ou dispara **Lança de Esporos/Raízes (Magic)** (`14` dano, projétil esquivável).
  - Após cada ataque pesado, entra em `RECOVER` (`1,1s`), criando janela clara para o combo de Iara.
- **Transição de Fase (`≤ 50% HP`):**
  - Executa animação `PhaseChange` (invulnerável por `1,8s`), ergue raízes ao redor da arena, muda a energia do núcleo para âmbar-brasa e ativa o **Escudo de Corrupção**.
- **Fase 2 — Fúria das Raízes Corrompidas (`50% → 0% HP`):**
  - **Mudança real de padrão:**
    - Velocidade de deslocamento `+35%` e telégrafos mais curtos (`0,65s`).
    - Novo ataque **Onda Sísmica em Área (AoE)**: bate ambos os punhos no solo gerando anel expansivo visível de raízes/energia (`22` dano; evitável com **Salto** ou **Esquiva**!).
    - Invoca periodicamente **Escudo de Corrupção** (`DEFEND_SHIELD`, reduz dano físico em `75%`). O Beija-luz alerta o jogador — usar o **Pulso das Águas** (aprendido na Nascente!) estilhaça o escudo instantaneamente e deixa o Guardião `VULNERABLE` por `3,8s`!
    - Caso o jogador ainda não tenha restaurado a Nascente, ainda é possível quebrar o escudo com 3 golpes pesados do combo de cajado (mais desafiador, recompensando quem aprendeu no mundo sem travar o jogador).

---

## 4. Detecção de Impacto (Hitboxes & Hurtboxes)
- Simulação pura em `combatEngine.ts` (zero dependência de DOM/React):
  - **Hurtbox da Iara:** cilindro `(r = 0,45 m, h = 1,68 m)`, desativada durante `dodgeIFrames > 0`.
  - **Hurtbox do Guardião:** cilindro `(r = 1,45 m, h = 3,8 m)`.
  - **Hitboxes de Ataque:** testes de setor circular (melee), anel radial com altura (AoE — pulável!) e esfera móvel (projéteis mágicos).
  - **Feedback de Impacto:** hitstop sutil (`45 ms`), câmera shake leve (respeitando `reducedMotion`), som de impacto, flash no material e partículas de energia/folhas.
