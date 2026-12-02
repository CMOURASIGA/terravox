# Manual de Instalação e Utilização — TerraVox (Floresta do Brasil 3D)

## 1. Requisitos do Sistema

### Execução Web / Pacote Offline (Windows, Linux ou macOS)
- **Node.js 22 ou superior** (para iniciar o servidor local offline; não requer acesso à internet após baixar o pacote).
- **Navegador moderno com WebGL 2**: Google Chrome, Microsoft Edge ou Firefox atualizados.
- **Hardware básico recomendado**: 8 GB RAM, Intel Iris Xe / Ryzen integrado ou GPU dedicada (ex.: GTX 1660 para 60 FPS em 1080p).
- Modo de desempenho reduzido (**75% de resolução 3D**) disponível no menu de pausa (`Esc`) para equipamentos mais modestos.

### Execução de Desenvolvimento / Pipeline 3D Blender (Opcional)
- **Git** e **Node.js 22+**
- **Blender 4.0+** (`blender -b`) para regenerar ou editar os modelos GLB em `art/igarape/`
- **Python 3.10+** com `Pillow`, `NumPy` e `Playwright` (para regeneração de texturas de solo e testes automatizados de navegador)

---

## 2. Como Executar — Pacote Offline / Windows (Sem Internet)

1. Extraia o arquivo `terravox-floresta-brasil-offline.zip` em uma pasta local (ex.: `C:\TerraVox`).
2. **No Windows:** dê duplo clique em **`INICIAR_TERRAVOX.cmd`**.
   - **No Linux/macOS:** execute `./INICIAR_TERRAVOX.sh` ou `npm start` no terminal dentro da pasta extraída.
3. Aguarde a mensagem `Server running on http://0.0.0.0:3000`.
4. Abra o navegador em **`http://localhost:3000`**.
5. Mantenha a janela do terminal aberta enquanto estiver jogando. Para encerrar, pressione `Ctrl+C`.

> **Modo 100% Offline:** Toda a experiência da **Floresta do Brasil 3D** — incluindo modelos 3D, animações, iluminação, magia, combate contra o Guardião das Raízes, 10 perguntas educacionais da trilha, áudio procedural e persistência local — funciona integralmente sem conexão com a internet.

---

## 3. Como Executar a Partir do Código-Fonte

```bash
git clone https://github.com/CMOURASIGA/terravox.git
cd terravox
git checkout work/antigravity-terravox-game
npm ci
npm run build
npm start
```

Para modo desenvolvimento com recarregamento automático:
```bash
npm run dev
```

Para regenerar os assets 3D no Blender CLI:
```bash
blender -b -P art/igarape/build.py
blender -b -P art/igarape/build_brazil_props.py
python3 art/igarape/soil.py
node scripts/validate-forest-v2-assets.mjs
```

---

## 4. Como Jogar — Floresta do Brasil 3D

### Entrada e Perfil
1. Na tela inicial, informe seu **nome de explorador** e escolha (ou envie) seu **avatar**.
2. Seu progresso (XP, moedas, níveis, conquistas, configurações de áudio/acessibilidade e **Diário da Floresta**) é salvo automaticamente neste navegador.
3. No **Mapa de Aventura**, clique em **Floresta do Brasil (Ruínas do Saber)** para jogar a campanha 3D completa com os 10 Marcos do Saber e o Guardião das Raízes, ou em **Explorar laboratório 3D** para exploração livre sem alterar XP ou moedas.

### Controles (Teclado, Mouse e Toque Mobile)
| Ação | Teclado / Mouse | Mobile / Touch |
|---|---|---|
| Caminhar | `W A S D` ou Setas / Clique no terreno | Direcional virtual (canto inferior esquerdo) |
| Correr | Segurar `Shift` enquanto caminha | — |
| **Pulso Espiritual** (magia que ilumina a trilha, marcos e Sementes de Luz) | `Q` ou botão **Pulso (Q)** | Botão **PULSO** (canto inferior direito) |
| Interagir com Marco do Saber / Enfrentar Guardião / Ativar Portal | `E` ou botão de ação na tela | Botão **ATIVAR** |
| Abrir **Diário da Floresta** (Sementes de Luz e saberes aprendidos) | `J` ou botão **Diário** | Botão **Diário** no topo |
| Silenciar / Ativar áudio | `M` ou ícone de som | Ícone de som no topo |
| Pausar / Configurações (Resolução 75%, Movimento Reduzido, Volume, FPS) | `Esc` ou botão **Pausar** | Botão **Pausar** no topo |

### Dinâmica de Missões, Magia e Combate Educacional
1. **Exploração e Sementes de Luz:** Siga a trilha guiado pelo **Beija-luz**. Use o **Pulso Espiritual (`Q`)** para enviar uma onda luminosa pela mata e encontrar as **5 Sementes de Luz** escondidas próximas às margens da trilha, desbloqueando curiosidades reais sobre a Mata Atlântica no Diário.
2. **Marcos do Saber (10 desafios):** Aproxime-se de cada totem iluminado (`Marco do Saber`) e pressione `E`. Os desafios alternam entre perguntas rápidas, investigação de pistas, montagem de estratégia (`OBSERVAR → PENSAR → PROTEGER`) e escolha de recursos.
   - **Acerto:** Cartógrafa Iara lança um feixe de energia do conhecimento com apoio do Beija-luz, purificando o Marco em esmeralda, aumentando a sequência de sabedoria e exibindo o cartão **Sabedoria da Floresta** com a explicação científica.
   - **Erro:** Perda controlada de energia (`-20`) com retorno visual e sonoro, permitindo nova tentativa.
3. **Confronto 3D contra o Guardião das Raízes:** Ao iluminar os 10 marcos, enfrente o **Guardião das Raízes** diante do **Portal das Águas** em 4 ataques de conhecimento (com transição para a **Fase 2** quando o Guardião atinge 50% de energia).
4. **Recompensa e Progressão:** Ao purificar o Guardião, colete **+150 XP** e **+40 moedas** (recompensa idempotente, sem duplicidade ao rejogar) e acompanhe toda a jornada de **10 níveis e 40 territórios** no **Passaporte Terravox**.
