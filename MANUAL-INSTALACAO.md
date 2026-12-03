# MANUAL DE INSTALAÇÃO E UTILIZAÇÃO — TerraVox V3 (OS-TVX-003)

Este guia orienta a instalação, verificação de integridade (SHA-256), execução 100% offline e desenvolvimento local do **TerraVox V3 (10 Níveis · 40 Territórios 3D)**.

---

## 1. Requisitos do Sistema

| Componente | Mínimo (Perfil Econômico) | Recomendado (Perfil Equilibrado / Cinematográfico) |
|---|---|---|
| **Sistema Operacional** | Windows 10/11 (64-bit), macOS 12+ ou Linux Ubuntu 22.04+ | Windows 11 (64-bit) / macOS 14+ / Linux recente |
| **Navegador** | Google Chrome 120+, Edge 120+, Firefox 120+ com WebGL2 | Chrome/Edge atualizado com aceleração de hardware ativada |
| **Placa de Vídeo (GPU)** | GPU integrada com suporte WebGL2 | GPU dedicada (GTX 1050 / RX 560 / Apple M1 ou superior) |
| **Memória RAM** | 4 GB | 8 GB ou mais |
| **Espaço em Disco** | 350 MB livres | 500 MB livres |
| **Conexão com Internet** | **Não necessária** (100% offline após extração) | **Não necessária** (100% offline) |

---

## 2. Opção A — Windows Autocontido (`TerraVox-Windows.zip`) — Recomendado

O pacote `TerraVox-Windows.zip` inclui o runtime oficial do **Node.js v22.14.0 LTS (licença MIT)** em `runtime\node.exe`. **Não é necessário instalar Node.js nem possuir internet.**

1. Extraia `TerraVox-Windows.zip` em uma pasta local simples (ex.: `C:\TerraVox`).
2. *(Opcional — Verificação SHA-256 no PowerShell)*:
   ```powershell
   Get-FileHash .\TerraVox-Windows.zip -Algorithm SHA256
   ```
   Compare o hash retornado com o arquivo `SHA256SUMS.txt`.
3. Dê duplo clique em **`INICIAR_TERRAVOX.cmd`**.
4. O terminal local iniciará o servidor em `http://localhost:3000` e abrirá o navegador automaticamente.
5. Mantenha a janela do terminal aberta enquanto estiver jogando. Para encerrar, pressione `Ctrl + C` ou feche a janela.

> **Nota sobre Windows Defender / SmartScreen:** Caso o Windows exiba um aviso ao executar um script `.cmd` baixado da internet, clique em *"Mais informações"* → *"Executar assim mesmo"* após conferir o hash em `SHA256SUMS.txt`.

---

## 3. Opção B — Linux e macOS Offline (`TerraVox-Offline.zip`)

Requer **Node.js 22+** instalado localmente (nenhuma conexão com internet necessária após extração).

```bash
unzip TerraVox-Offline.zip -d terravox-v3
cd terravox-v3
./INICIAR_TERRAVOX.sh
```

Abra `http://localhost:3000` no navegador. Caso a porta `3000` já esteja em uso, defina outra porta:

```bash
PORT=3030 ./INICIAR_TERRAVOX.sh
```

---

## 4. Opção C — Execução a partir do Código-Fonte (`TerraVox-Source.zip` ou Git)

Requer **Node.js 22+** e `npm` (internet necessária apenas durante o `npm ci` inicial):

```bash
git clone -b work/antigravity-terravox-production-v3 https://github.com/CMOURASIGA/terravox.git
cd terravox
npm ci
npm run build
npm start
```

Acesse `http://localhost:3000`.

### Comandos Úteis para Desenvolvimento e Validação

| Comando | Finalidade |
|---|---|
| `npm run dev` | Inicia servidor de desenvolvimento com hot-reload (`tsx server.ts`) |
| `npm run lint` | Verificação estrita TypeScript (`tsconfig.game.json`) |
| `npm run test:core` | Executa as 9 suítes unitárias/simulação (incluindo 40 territórios, física especial e Schema v4) |
| `npm run validate:assets` | Valida estrutura glTF/GLB, contagem de animações e esqueletos dos assets 3D |
| `npm run build` | Gera build de produção do cliente (`dist/`) e servidor (`dist/server.cjs`) |
| `npm run test:smoke` | Sobe `dist/server.cjs` e testa SPA, `/favicon.ico`, 26 GLBs V2+V3 e invariantes arquiteturais |
| `npm run package:offline` | Constrói `TerraVox-Offline.zip`, `TerraVox-Windows.zip`, `TerraVox-Source.zip` e `SHA256SUMS.txt` |

---

## 5. Solução de Problemas Comuns

- **Porta 3000 ocupada (`EADDRINUSE`):** Execute com `PORT=3010 node dist/server.cjs` (Linux/macOS) ou `set PORT=3010 && runtime\node.exe dist\server.cjs` (Windows).
- **Queda de FPS em notebooks sem GPU dedicada:** Pressione `Esc` dentro de qualquer território e selecione o perfil gráfico **`Econômico`** (desativa shadow maps preservando 100% dos materiais PBR e da jogabilidade).
- **Tela preta ou erro WebGL:** Verifique nas configurações do navegador se *"Usar aceleração gráfica quando disponível"* está ativado e atualize o driver de vídeo.
- **Reiniciar progresso:** Clique no avatar do explorador no canto superior esquerdo do Mapa → **`Reiniciar progresso`** (limpa com segurança todas as chaves Schema v4 do jogador).
