import * as THREE from 'three';

export interface CrossFadeState {
  currentName: string;
  currentAction: THREE.AnimationAction | null;
}

const LOOP_ONCE_CLIPS = new Set([
  'Jump',
  'Land',
  'Dodge',
  'Interact',
  'AttackBasic',
  'AttackMagic',
  'Hit',
  'Recover',
  'Awaken',
  'Windup',
  'AttackMelee',
  'AttackAoE',
  'PhaseChange',
  'Purify',
  'Defeat',
]);

/**
 * Gerenciador reutilizavel de transicoes suaves (`crossFadeTo`) entre clipes de animacao
 * esquelética, com ajuste dinamico de `timeScale` para eliminar foot sliding.
 */
export function playSmoothClip(
  actions: Record<string, THREE.AnimationAction | null | undefined>,
  state: CrossFadeState,
  desiredName: string,
  fadeSeconds = 0.16,
  timeScale = 1.0
): void {
  const next = actions[desiredName] || actions.Idle || actions.Rest || actions.Hover || null;
  if (!next) return;

  if (state.currentName === desiredName && state.currentAction === next) {
    next.setEffectiveTimeScale(timeScale);
    return;
  }

  const isOnce = LOOP_ONCE_CLIPS.has(desiredName);
  next.reset();
  next.setLoop(isOnce ? THREE.LoopOnce : THREE.LoopRepeat, isOnce ? 1 : Infinity);
  next.clampWhenFinished = isOnce;
  next.setEffectiveTimeScale(timeScale);
  next.setEffectiveWeight(1);
  next.play();

  if (state.currentAction && state.currentAction !== next) {
    state.currentAction.crossFadeTo(next, fadeSeconds, false);
  }

  state.currentName = desiredName;
  state.currentAction = next;
}
