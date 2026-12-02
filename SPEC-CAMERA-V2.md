# SPEC-CAMERA-V2 — Câmera Livre em Terceira Pessoa (360°)

> **Versão:** 2.0 (OS-TVX-002 — Seção 17)
> **Módulo:** `src/game/cameraController.ts`

---

## 1. Resolução da NC-004

Substitui integralmente a câmera fixa orientada ao portal por uma **câmera orbital livre de aventura em terceira pessoa (360°)** com amortecimento suave, colisão contra terreno e obstáculos, zoom ajustável e foco opcional em combate.

## 2. Controles Suportados

- **Mouse:**
  - *Arrastar com botão direito ou esquerdo* sobre o canvas gira livremente a câmera em 360° (yaw) e verticalmente (pitch).
  - *Pointer Lock opcional* (clique no ícone de câmera ou clique do meio) para controle estilo PC AAA sem precisar segurar botão; `Esc` libera instantaneamente.
  - *Scroll do mouse:* ajusta a distância (`3,2 m` a `8,5 m`, padrão `5,4 m`).
- **Teclado (acessibilidade sem mouse):** `Q`/`E` livres para gameplay; teclas `[` / `]` ou `PageUp`/`PageDown` ou `Home` (recentralizar atrás de Iara).
- **Toque (Mobile/Tablet):** Arrastar na metade direita da tela controla yaw/pitch; pinça ajusta distância.
- **Gamepad API:** Analógico direito (`axes[2], axes[3]`) com deadzone `0,14` rotaciona a câmera; `R3` ativa/desativa Lock-On.

## 3. Limites, Amortecimento e Anti-Oclusão

- **Yaw:** Livre 360° contínuo (`-∞` a `+∞`).
- **Pitch:** Limitado a `[-0,22 rad (-12°), +0,92 rad (+53°)]` para nunca atravessar o solo nem inverter no zênite.
- **Amortecimento:** Interpolação exponencial independente de framerate (`1 - Math.exp(-lambda * dt)`), com suavização de posição (`lambda = 9,5`) e de alvo (`lambda = 12`).
- **Tratamento de Obstáculos e Oclusão:**
  - Ray-marching leve (8 amostras) entre o pivô da Iara (`y + 1,45 m`) e a posição desejada da câmera contra o terreno (`sampleTerrainHeight + 0,45 m`) e obstáculos sólidos próximos; se houver oclusão, a câmera aproxima-se suavemente e retorna ao afastar-se.
- **Enquadramentos Contextuais:**
  - *Exploração:* Distância padrão `5,4 m`, leve offset lateral de ombro (`+0,35 m`) para boa leitura da floresta à frente.
  - *Combate / Lock-On (`Tab` / `F`):* Quando focado no Guardião, calcula o ponto médio ponderado (65% Iara / 35% Guardião), ajusta `yaw` suavemente para enquadrar ambos e aumenta levemente a distância para `6,6 m`.
  - *Recentragem (`R` / `Home`):* Alinha suavemente a câmera atrás das costas de Iara.
- **Acessibilidade:** Controle deslizante de sensibilidade (`0,4×` a `2,2×`) e opção `Redução de Movimento` (desliga camera shake de impacto e reduz amplitude de bob/zoom dinâmico).
