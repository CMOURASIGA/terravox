# SPEC-CHARACTER-CONTROLLER-V2 — Controlador de Personagem, Física e Colisões

> **Versão:** 2.0 (OS-TVX-002 — Seções 10, 16)
> **Módulos:** `src/game/characterController.ts`, `src/game/physicsSystem.ts`, `src/game/animationController.ts`

---

## 1. Desacoplamento Arquitetural (Resolução da NC-005)

Toda a simulação de movimento, gravidade, salto, esquiva, colisões e estados da Iara reside em módulos TypeScript puros (`src/game/`) sem dependência de React ou Three.js Scene Graph. Isso permite testes unitários determinísticos de física/movimento e frame-pacing estável.

## 2. Parâmetros de Movimentação Relativa à Câmera

- **Direção:** `WASD` / Setas / D-Pad / Gamepad Left Stick são projetados sobre os vetores `forward` e `right` da câmera livre no plano horizontal (`cameraYaw`).
- **Velocidades:**
  - Caminhada: `4,2 m/s`
  - Corrida (`Shift` segurado ou toggle): `7,1 m/s` (consome `9` vigor/s)
  - Aceleração no solo: `26 m/s²`; Desaceleração (atrito): `22 m/s²`
  - Controle no ar: `45%` da aceleração de solo
- **Rotação Natural:** Interpolação angular por menor arco (`turnSpeed = 11 rad/s`), evitando giros instantâneos.
- **Salto, Gravidade e Aterrissagem:**
  - Gravidade: `-22 m/s²`
  - Impulso de salto (`Espaço`): `8,4 m/s` (altura máxima `~1,6 m`, ideal para atravessar pedras, raízes e pular a Onda Sísmica do Guardião)
  - *Coyote Time:* `0,12 s` após sair de uma borda elevada
  - *Jump Buffer:* `0,12 s` antes de tocar o solo
  - *Land Recovery:* `0,14 s` com animação `Land` e som de impacto adequado à superfície
- **Esquiva (`Shift` toque rápido / `Alt` / `K` / botão direito alternado):**
  - Impulso de `10,5 m/s` por `0,32 s` na direção desejada (ou para trás se parada)
  - Janela de invulnerabilidade (`i-frames`): `0,36 s`
  - Custo: `25` vigor; Cooldown: `0,85 s`

## 3. Física, Terreno e Colisões (`physicsSystem.ts`)

- **Avaliação sobre Biblioteca Externa:** Avaliou-se `Rapier3D` (WASM) vs motor determinístico customizado em TypeScript. Para o escopo da Floresta do Brasil (terreno heightmap analítico + plataformas elevadas + obstáculos cilíndricos/esféricos + limites de clareira + hitboxes/hurtboxes de combate), um motor determinístico leve em TypeScript puro oferece **zero overhead WASM**, inicialização offline instantânea, comportamento 100% previsível em software renderers e cobertura total de testes unitários sem introduzir dependências pesadas.
- **Detecção de Terreno:** `sampleTerrainHeight(x, z)` retorna altura contínua + tipo de superfície (`dirt`, `grass`, `stone`, `water`, `wood`) para áudio de passos e física de inclinação (`maxSlope = 42°`).
- **Colisões:** Resolução iterativa (3 passos) contra cilindros de árvores/rochas/pilares/Guardião + bordas suaves do vale, com deslizamento tangencial suave (sem travar nem atravessar malhas).
- **Recuperação de Situações Inválidas (Anti-Stuck):** Se `y < terrainY - 2` ou fora do perímetro seguro (`|x| > 36` ou `z > 24` ou `z < -42`), reposiciona automaticamente no último ponto seguro registrado (`lastSafePosition`).

## 4. Máquina de Estados de Animação (`animationController.ts`)

Gerencia todos os **14 clipes obrigatórios da Iara**:
`Idle`, `IdleAlt`, `Walk`, `Run`, `Turn`, `Jump`, `Land`, `Dodge`, `Interact`, `AttackBasic`, `AttackMagic`, `Hit`, `Recover`, `Celebrate` — com `crossFadeTo(0.14s)` e `timeScale` proporcional à velocidade horizontal real (eliminando foot sliding).
