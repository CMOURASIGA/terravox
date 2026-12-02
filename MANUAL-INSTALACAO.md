# MANUAL DE INSTALAÇÃO E UTILIZAÇÃO — TerraVox V2 (Floresta do Brasil 3D)

> **Versão:** 2.0 (OS-TVX-002)
> **Branch:** `work/antigravity-terravox-art-gameplay-v2`
> **Modo de Operação:** **100% Offline** (não requer internet, APIs externas, Supabase, Vercel nem login remoto).

---

## 1. Instalação Rápida no Windows (Sem Instalar Node.js — Autocontido)

O pacote **`TerraVox-Windows.zip`** incorpora o runtime oficial portátil do Node.js v22 LTS (licença MIT em `runtime/node.exe`), eliminando completamente a necessidade de instalar dependências manuais no computador do jogador (NC-009).

1. Obtenha `TerraVox-Windows.zip` (gerado em `dist-package/` via `npm ci && npm run build && npm run package:offline` a partir da branch `work/antigravity-terravox-art-gameplay-v2`, ou baixado do pacote de homologação disponibilizado pelo Product Owner — ver `BLK-005` em `BLOQUEIOS.md`).
2. Extraia o conteúdo em uma pasta local (ex.: `C:\TerraVox`).
3. Dê **duplo clique em `INICIAR_TERRAVOX.cmd`**.
4. O servidor local offline será iniciado automaticamente e seu navegador abrirá em `http://localhost:3000`.
5. Mantenha a janela do terminal aberta enquanto joga; pressione `Ctrl+C` ou feche a janela para encerrar.

> **Nota sobre validação física Windows:** O pacote foi construído e testado em servidor local Linux (verificando SPA + todos os 12 GLBs) e inclui o binário oficial Windows x64 `node.exe`. A validação física de desempenho (FPS em GPU dedicada Windows) permanece registrada como pendente de teste em hardware físico do Product Owner (`BLK-002`).

---

## 2. Instalação em Linux / macOS (ou Pacote Multiplataforma)

Usando **`TerraVox-Offline.zip`** (requer Node.js 22+ instalado):
```bash
unzip TerraVox-Offline.zip -d terravox-offline
cd terravox-offline
./INICIAR_TERRAVOX.sh
```
Depois abra `http://localhost:3000` em um navegador moderno com WebGL2 (Chrome, Edge, Firefox ou Safari).

---

## 3. Execução a Partir do Código-Fonte (`TerraVox-Source.zip` ou Git)

```bash
git clone https://github.com/CMOURASIGA/terravox.git
cd terravox
git checkout work/antigravity-terravox-art-gameplay-v2
npm ci
npm run build
npm start
```

### Reprodução dos Assets 3D no Blender (Opcional — já vêm pré-compilados)
Requer Blender 4.0+ e Python 3 com `Pillow`:
```bash
node scripts/fetch-polyhaven-cc0.mjs
blender -b -P art/v2/optimize_cc0_nature.py
blender -b -P art/v2/build_iara_v2.py
blender -b -P art/v2/build_guardian_v2.py
blender -b -P art/v2/build_spirit_v2.py
blender -b -P art/v2/build_portal_props_v2.py
blender -b -P art/v2/build_forest_v2.py
node scripts/validate-forest-v2-assets.mjs
```

---

## 4. Controles e Mecânicas do Jogo

| Ação | Teclado & Mouse | Gamepad | Toque (Mobile) |
|---|---|---|---|
| **Mover (relativo à câmera)** | `W A S D` ou Setas | Analógico Esquerdo | Botão `AVANÇAR` |
| **Correr** | Segurar `Shift` enquanto anda | — | — |
| **Câmera Livre 360°** | **Arrastar o mouse** (ou `[` / `]`) | Analógico Direito | Arrastar na tela |
| **Zoom da Câmera** | Roda do mouse (Scroll) | — | — |
| **Recentragem / Foco no Chefe** | `R` / `Home` (Recentralizar) · `Tab` (Lock-On) | `R3` | — |
| **Saltar** (evita ondas sísmicas!) | `Espaço` | Botão `A` / `X` | Botão `SALTAR` |
| **Esquiva com Invulnerabilidade** | `Shift` (toque), `Alt` ou `K` | Botão `B` / `O` | Medalhão `SHIFT` |
| **Ataque de Cajado (Combo 3x)** | `Clique Esquerdo` ou `F` | Botão `X` / `Quadrado` | Medalhão `LMB` |
| **Pulso das Águas (Magia)** | `Q` ou `Clique Direito` | Botão `Y` / `Triângulo` | Medalhão `Q` |
| **Interagir / Examinar / Ativar** | `E` | — | Botão contextual `[E]` |
| **Diário da Floresta** | `J` | — | Ícone Livro (topo dir.) |
| **Silenciar Áudio** | `M` | — | Ícone Som (topo dir.) |
| **Pausa & Perfis Gráficos** | `Esc` | — | Ícone Pausa (topo dir.) |

---

## 5. Guia da Aventura — Floresta do Brasil

1. **Exploração & Nascente Comprometida (Leste):** Siga o Beija-luz até a nascente e examine as **3 Pistas Ecológicas** (*Raízes da Mata Ciliar*, *Esponja de Serapilheira*, *Bromélia-Tanque*). Depois ative a bacia da nascente para restaurar o fluxo da água e desbloquear o **Pulso das Águas (`Q`)**!
2. **Exploração Livre:** Visite o **Mirante das Samambaias** (leste elevado, com saltos em rochas), o **Bosque dos Jacarandás** (oeste) e as **Ruínas do Saber** (3 Marcos opcionais que ampliam sua Vida e Energia Máxima). Colete até **5 Sementes de Luz** para fortalecer o *Pulso das Águas* (+10% cada).
3. **Combate em Tempo Real contra o Guardião das Raízes (Arena Norte):** Esquive dos golpes pesados, salte sobre as **Ondas Sísmicas** na Fase II e use o **Pulso das Águas (`Q`)** para estilhaçar o **Escudo de Corrupção**!
4. **Portal das Águas & Recompensa:** Com o Guardião purificado, o Portal desperta ao norte. Ative-o para concluir o território e coletar **+150 XP e +40 moedas** (um novo perfil inicia com 10 moedas, totalizando **50 moedas** e **150 XP**).

---

## 6. Perfis Gráficos (`Esc` → Perfil Gráfico)

- **Econômico:** Ideal para notebooks modestos ou renderização por software (sombras simplificadas, menor densidade de partículas).
- **Equilibrado (Padrão Desktop):** Materiais PBR completos (`Normal` + `Roughness`), sombras suaves (`PCFSoftShadowMap 1024px`) e atmosfera balanceada.
- **Cinematográfico:** Máxima fidelidade PBR, sombras 2048px, raios solares volumétricos e densidade máxima de flora e vagalumes.
