export type GraphicsProfileId = 'economic' | 'balanced' | 'cinematic';

export type SurfaceType = 'dirt' | 'grass' | 'stone' | 'water' | 'wood';

export type PlayerActionState =
  | 'Idle'
  | 'IdleAlt'
  | 'Walk'
  | 'Run'
  | 'Turn'
  | 'Jump'
  | 'Land'
  | 'Dodge'
  | 'Interact'
  | 'AttackBasic'
  | 'AttackMagic'
  | 'Hit'
  | 'Recover'
  | 'Celebrate';

export type GuardianStateId =
  | 'Rest'
  | 'Awaken'
  | 'Alert'
  | 'Move'
  | 'Windup'
  | 'AttackMelee'
  | 'AttackMagic'
  | 'AttackAoE'
  | 'Defend'
  | 'Hit'
  | 'Recover'
  | 'PhaseChange'
  | 'Purify'
  | 'Defeat';

export type CompanionStateId =
  | 'Hover'
  | 'Dart'
  | 'Alert'
  | 'Guide'
  | 'Celebrate'
  | 'MagicAssist';

export interface Vec3 {
  x: number;
  y: number;
  z: number;
}

export interface ObstacleCylinder {
  x: number;
  z: number;
  r: number;
  height?: number;
  kind?: 'tree' | 'rock' | 'ruin' | 'portal';
}

export interface EcologyClue {
  id: string;
  title: string;
  shortLabel: string;
  position: Vec3;
  summary: string;
  gameplayEffect: string;
}

export interface KnowledgeShrinePoint {
  id: string;
  name: string;
  topic: string;
  position: Vec3;
  questionIndex: number;
  rewardLabel: string;
}

export interface WorldRelicPoint {
  id: string;
  name: string;
  region: string;
  position: Vec3;
  fact: string;
}

export interface CombatEvent {
  type:
    | 'player_melee_swing'
    | 'player_melee_hit'
    | 'player_magic_cast'
    | 'player_magic_hit'
    | 'player_dodge'
    | 'player_perfect_dodge'
    | 'player_hit'
    | 'player_defeated'
    | 'guardian_awaken'
    | 'guardian_windup'
    | 'guardian_melee'
    | 'guardian_magic'
    | 'guardian_aoe'
    | 'guardian_shield_up'
    | 'guardian_shield_break'
    | 'guardian_phase_2'
    | 'guardian_purified';
  position: Vec3;
  damage?: number;
  comboStep?: number;
  radius?: number;
}

export interface GuardianProjectile {
  id: number;
  position: Vec3;
  velocity: Vec3;
  radius: number;
  ttl: number;
  damage: number;
  active: boolean;
}

export interface GuardianShockwave {
  id: number;
  origin: Vec3;
  radius: number;
  maxRadius: number;
  speed: number;
  damage: number;
  hitPlayer: boolean;
  active: boolean;
}

export interface InteractivePrompt {
  id: string;
  kind: 'clue' | 'spring' | 'shrine' | 'relic' | 'portal';
  label: string;
  sublabel: string;
  position: Vec3;
  distance: number;
}

export interface AdventureSnapshot {
  zoneName: string;
  objectiveTitle: string;
  objectiveDetail: string;
  objectiveTarget: Vec3;
  playerHp: number;
  playerMaxHp: number;
  playerEnergy: number;
  playerMaxEnergy: number;
  playerStamina: number;
  playerMaxStamina: number;
  playerState: PlayerActionState;
  playerPosition: Vec3;
  cameraYaw: number;
  lockOnActive: boolean;
  waterPulseUnlocked: boolean;
  waterPulseCooldown: number;
  waterPulseMaxCooldown: number;
  dodgeCooldown: number;
  comboStep: number;
  discoveredClues: string[];
  springRestored: boolean;
  completedShrines: string[];
  discoveredRelics: string[];
  guardianActive: boolean;
  guardianPurified: boolean;
  guardianPhase: 1 | 2;
  guardianHp: number;
  guardianMaxHp: number;
  guardianShielded: boolean;
  guardianVulnerable: boolean;
  guardianState: GuardianStateId;
  portalAwakened: boolean;
  adventureCompleted: boolean;
  activePrompt: InteractivePrompt | null;
  companionMood: CompanionStateId;
  companionHint: string | null;
  territoryId?: string;
  territoryName?: string;
  territoryLevel?: number;
  abilityName?: string;
  abilityColor?: string;
  guardianName?: string;
  guardianTitle?: string;
  portalName?: string;
  physicsMode?: 'standard' | 'underwater' | 'low_gravity' | 'icy';
}
