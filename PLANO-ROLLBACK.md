# PLANO DE ROLLBACK — TerraVox V3 (OS-TVX-003)

Este documento define os procedimentos seguros, objetivos e auditáveis para reversão imediata caso qualquer incidente crítico seja identificado durante a homologação ou após uma futura publicação autorizada do **TerraVox V3**.

---

## 1. Linha do Tempo de Referências Preservadas (Imutáveis)

Nenhuma branch anterior foi alterada durante a OS-TVX-003. Todas permanecem integralmente preservadas para recuperação imediata:

| Versão | Branch | Commit de Referência | Papel no Rollback |
|---|---|---|---|
| **Produção atual** | `main` | *(inalterada)* | Estado de produção vigente antes da OS-TVX-003 |
| **Base de desenvolvimento** | `develop` | *(inalterada)* | Branch de integração pré-V2/V3 |
| **Entrega V1** | `work/antigravity-terravox-game` | `3abf58d` | Marco histórico V1 |
| **Entrega V2** | `work/antigravity-terravox-art-gameplay-v2` | `b642f36` | Fallback imediato caso se deseje retornar à versão V2 (Floresta do Brasil) |
| **Candidata V3 (RC)** | `work/antigravity-terravox-production-v3` | *(HEAD atual)* | Versão candidata à produção com 40 territórios e refinamento artístico |

---

## 2. Gatilhos de Rollback

Acionar o rollback imediatamente caso ocorra qualquer um dos eventos abaixo após promoção:

1. Erro fatal de inicialização (`HTTP 5xx`, tela branca ou falha de carregamento de bundle JS/CSS).
2. Falha de carregamento dos assets 3D essenciais (`.glb`) impedindo entrada em qualquer território do Nível 1.
3. Corrupção ou perda de progresso de jogadores durante migração de `localStorage` (`v1/v2/v3 → v4`).
4. Regressão crítica de estabilidade ou vazamento de memória WebGL causando travamento do navegador em hardware alvo.

---

## 3. Procedimentos de Reversão por Ambiente

### 3.1. Rollback Web (Vercel — após eventual publicação futura autorizada)

- **Tempo Estimado (RTO):** `< 2 minutos`.
- **Passos:**
  1. Abrir o painel do projeto na Vercel → aba **Deployments**.
  2. Localizar o último deployment estável anterior (commit de `main` pré-V3).
  3. Clicar em **`...` → Instant Rollback** (ou **Promote to Production**).
  4. Validar `GET /` (HTTP 200), `GET /favicon.ico` e abertura do Mapa sem erros no console.

### 3.2. Rollback via Git (Repositório Principal)

- **Tempo Estimado (RTO):** `< 5 minutos`.
- **Passos (somente após autorização do Product Owner):**
  ```bash
  # Opção 1: Reverter o merge commit na branch alvo sem reescrever histórico
  git checkout main
  git revert -m 1 <MERGE_COMMIT_SHA>
  git push origin main

  # Opção 2: Reconstruir pacote offline a partir da V2 estável (b642f36)
  git checkout work/antigravity-terravox-art-gameplay-v2
  npm ci && npm run build && npm run package:offline
  ```

### 3.3. Rollback dos Pacotes Offline / Windows

- **Tempo Estimado (RTO):** `< 3 minutos`.
- Os pacotes `TerraVox-Windows.zip` e `TerraVox-Offline.zip` são autocontidos por pasta.
- Para retornar à versão anterior em uma estação local:
  1. Encerrar `INICIAR_TERRAVOX.cmd` (`Ctrl + C`).
  2. Substituir a pasta pelo ZIP da versão estável anterior.
  3. Executar `INICIAR_TERRAVOX.cmd` normalmente.

---

## 4. Compatibilidade de Dados do Jogador no Rollback (Schema v4 ↔ v3/v2)

A persistência do TerraVox V3 foi projetada para **nunca destruir chaves legadas** durante a migração:

- As chaves de perfil (`terravox.profile.<nome>`, `terravox.last-player`) preservam exatamente o mesmo formato JSON (`name`, `avatar`, `xp`, `coins`, `level`, `unlockedTerritories`, `completedMissions`, `adventureXp`).
- As configurações (`terravox.settings.v3`) mantêm retrocompatibilidade total com a V2.
- O progresso específico de territórios V3 é gravado em namespace dedicado (`terravox.territory.v4.<jogador>.<territorio>`), sem apagar `terravox.brazil-adventure.v3.<jogador>` — permitindo retorno à V2 sem corrupção nem exceções de leitura (`safeParse` descarta entradas desconhecidas com segurança).

---

## 5. Validação Pós-Rollback

Após concluir qualquer reversão, confirmar:
1. Carregamento da tela inicial e login de um perfil existente com preservação de XP/Moedas.
2. Ausência de erros em `console.error` / `pageerror`.
3. Registro da causa raiz no arquivo [`BLOQUEIOS.md`](./BLOQUEIOS.md) e abertura de correção em nova branch isolada antes de nova tentativa de promoção.
