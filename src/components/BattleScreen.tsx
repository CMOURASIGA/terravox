import { PlayerProfile } from '../types';
import { Arena3DPreview } from './Arena3DPreview';

interface BattleScreenProps {
  territoryId: string;
  profile: PlayerProfile;
  onWin: (territory: string, xp: number, coins: number) => void;
  onLeave: () => void;
}

/**
 * Fluxo oficial unificado TerraVox V3 (OS-TVX-003):
 * TODOS os 40 territorios (10 niveis) entram diretamente na aventura 3D em tempo real,
 * eliminando completamente o fluxo antigo de combate baseado em questionarios 2D.
 */
export function BattleScreen({ territoryId, profile, onWin, onLeave }: BattleScreenProps) {
  const isFirstTimeExplorer = profile.completedMissions.length === 0 && territoryId === 'brasil';
  return (
    <Arena3DPreview
      territoryId={territoryId}
      playerName={profile.name}
      isFirstTimeExplorer={isFirstTimeExplorer}
      onBack={onLeave}
      onAdventureWin={(xp, coins) => onWin(territoryId, xp, coins)}
    />
  );
}
