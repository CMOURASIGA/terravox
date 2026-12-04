import type { TerritoryManifest } from './types';

export interface TerritoryGameplayCopy {
  guardianAwakenTitle: string;
  guardianAwakenBody: string;
  guardianPhase2Title: string;
  guardianPhase2Body: string;
  guardianPurifiedTitle: string;
  guardianPurifiedBody: string;
  companionPurifiedHint: string;
  journalAriaLabel: string;
  journalHeading: string;
  cluesSectionTitle: string;
  clueUndiscoveredHint: string;
  relicBonusHint: string;
}

/**
 * Fonte unica e centralizada das mensagens de gameplay por territorio ativo (NC-V3-005).
 * Garante contextualizacao coerente nos 40 territorios sem textos fixos do Brasil.
 */
export function getTerritoryGameplayCopy(manifest: TerritoryManifest): TerritoryGameplayCopy {
  const gName = manifest.guardian.name;
  const ability = manifest.abilityName;
  const portal = manifest.portalName;
  const focus = manifest.focusSiteName;

  return {
    guardianAwakenTitle: `${gName} Desperto!`,
    guardianAwakenBody: `Corra (Shift), esquive (C/Alt), salte as ondas (Espaço), ataque com o cajado (Clique Esq.) e use ${ability} (Q)!`,
    guardianPhase2Title: `Fase II · ${gName} Enfurecido!`,
    guardianPhase2Body:
      manifest.guardian.vulnerabilityHint ||
      `${gName} ativou o Escudo de Corrupção! Use ${ability} (Q) para quebrá-lo e salte as ondas!`,
    guardianPurifiedTitle: `${gName} Purificado!`,
    guardianPurifiedBody: `${manifest.narrativeVictory} Avance ao norte para ativar o ${portal}!`,
    companionPurifiedHint: `${gName} foi purificado! O ${portal} despertou!`,
    journalAriaLabel: `Diário de Campo — ${manifest.name}`,
    journalHeading: `${manifest.name} (${manifest.regionTitle})`,
    cluesSectionTitle: `${focus.toUpperCase()} & DESCOBERTAS`,
    clueUndiscoveredHint: `Explore os arredores de ${focus} para investigar esta pista.`,
    relicBonusHint: `Aumenta em +10% o poder de ${ability}.`,
  };
}
