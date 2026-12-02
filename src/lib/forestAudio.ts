/**
 * 100% offline procedural Web Audio API soundscape & SFX engine for TerraVox: Floresta do Brasil.
 * - Unlocks cleanly on first user gesture (respects browser autoplay policies).
 * - Synthesizes Atlantic Forest canopy wind, ambient harmonic pad, distant bird chirps,
 *   Guardian battle pulse, footsteps, Spirit Pulse (Q), knowledge magic beam, impacts, and victory fanfare.
 * - Zero external network or audio file dependencies.
 */

type AudioMode = 'explore' | 'boss';

class ForestAudioEngine {
  private ctx: AudioContext | null = null;
  private masterGain: GainNode | null = null;
  private ambientGain: GainNode | null = null;
  private sfxGain: GainNode | null = null;
  private windNode: AudioBufferSourceNode | null = null;
  private padOscillators: OscillatorNode[] = [];
  private padGain: GainNode | null = null;
  private birdTimer: number | null = null;
  private bossPulseTimer: number | null = null;
  private started = false;
  private muted = false;
  private volume = 0.65;
  private mode: AudioMode = 'explore';
  private lastStepAt = 0;

  private ensureContext(): AudioContext | null {
    if (typeof window === 'undefined') return null;
    const AudioCtx = window.AudioContext || (window as unknown as { webkitAudioContext?: typeof AudioContext }).webkitAudioContext;
    if (!AudioCtx) return null;
    if (!this.ctx) {
      try {
        this.ctx = new AudioCtx();
        this.masterGain = this.ctx.createGain();
        this.ambientGain = this.ctx.createGain();
        this.sfxGain = this.ctx.createGain();
        this.ambientGain.gain.value = 0.34;
        this.sfxGain.gain.value = 0.85;
        this.ambientGain.connect(this.masterGain);
        this.sfxGain.connect(this.masterGain);
        this.masterGain.connect(this.ctx.destination);
        this.applyVolume();
      } catch {
        return null;
      }
    }
    if (this.ctx.state === 'suspended') {
      void this.ctx.resume().catch(() => {});
    }
    return this.ctx;
  }

  private applyVolume(): void {
    if (!this.masterGain || !this.ctx) return;
    const target = this.muted ? 0.0001 : Math.max(0.0001, Math.min(1, this.volume));
    this.masterGain.gain.setTargetAtTime(target, this.ctx.currentTime, 0.06);
  }

  configure(muted: boolean, volume: number): void {
    this.muted = muted;
    this.volume = Math.max(0, Math.min(1, volume));
    this.applyVolume();
  }

  unlockAndStart(mode: AudioMode = 'explore'): void {
    this.mode = mode;
    const ctx = this.ensureContext();
    if (!ctx || !this.ambientGain) return;
    if (this.started) {
      this.setMode(mode);
      return;
    }
    this.started = true;

    // 1. Canopy wind: looping filtered pink-ish noise buffer
    try {
      const length = ctx.sampleRate * 4;
      const buffer = ctx.createBuffer(1, length, ctx.sampleRate);
      const data = buffer.getChannelData(0);
      let b0 = 0, b1 = 0, b2 = 0;
      for (let i = 0; i < length; i++) {
        const white = Math.random() * 2 - 1;
        b0 = 0.997 * b0 + white * 0.029;
        b1 = 0.985 * b1 + white * 0.032;
        b2 = 0.950 * b2 + white * 0.048;
        data[i] = (b0 + b1 + b2) * 0.16;
      }
      const wind = ctx.createBufferSource();
      wind.buffer = buffer;
      wind.loop = true;
      const windFilter = ctx.createBiquadFilter();
      windFilter.type = 'bandpass';
      windFilter.frequency.value = 420;
      windFilter.Q.value = 0.85;
      const windGain = ctx.createGain();
      windGain.gain.value = 0.35;
      wind.connect(windFilter);
      windFilter.connect(windGain);
      windGain.connect(this.ambientGain);
      wind.start();
      this.windNode = wind;

      // 2. Warm pentatonic Atlantic Forest pad (D3, A3, E4)
      const padGain = ctx.createGain();
      padGain.gain.value = 0.11;
      const padFilter = ctx.createBiquadFilter();
      padFilter.type = 'lowpass';
      padFilter.frequency.value = 680;
      padGain.connect(padFilter);
      padFilter.connect(this.ambientGain);
      this.padGain = padGain;

      const freqs = [146.83, 220.0, 329.63];
      this.padOscillators = freqs.map((freq, idx) => {
        const osc = ctx.createOscillator();
        osc.type = idx === 0 ? 'sine' : 'triangle';
        osc.frequency.value = freq;
        osc.detune.value = (idx - 1) * 4;
        const g = ctx.createGain();
        g.gain.value = idx === 0 ? 0.5 : 0.25;
        osc.connect(g);
        g.connect(padGain);
        osc.start();
        return osc;
      });

      // 3. Occasional distant rainforest bird / hummingbird harmonic chirps
      this.birdTimer = window.setInterval(() => {
        if (this.muted || !this.ctx || this.ctx.state !== 'running') return;
        if (this.mode === 'explore' && Math.random() < 0.6) {
          this.playBirdChirp();
        }
      }, 4800);

      // 4. Subtle rhythmic Guardian heartbeat during boss mode
      this.bossPulseTimer = window.setInterval(() => {
        if (this.muted || !this.ctx || this.ctx.state !== 'running') return;
        if (this.mode === 'boss') {
          this.playBossDrumPulse();
        }
      }, 1400);
    } catch {
      // Ignore synthesis init issues in constrained browsers.
    }
  }

  setMode(mode: AudioMode): void {
    this.mode = mode;
    if (!this.ctx || !this.padGain || this.padOscillators.length < 3) return;
    const now = this.ctx.currentTime;
    const targetFreqs = mode === 'boss' ? [110.0, 164.81, 261.63] : [146.83, 220.0, 329.63];
    this.padOscillators.forEach((osc, idx) => {
      osc.frequency.setTargetAtTime(targetFreqs[idx], now, 0.5);
    });
    this.padGain.gain.setTargetAtTime(mode === 'boss' ? 0.16 : 0.11, now, 0.4);
  }

  stop(): void {
    if (this.birdTimer !== null) {
      window.clearInterval(this.birdTimer);
      this.birdTimer = null;
    }
    if (this.bossPulseTimer !== null) {
      window.clearInterval(this.bossPulseTimer);
      this.bossPulseTimer = null;
    }
    try {
      this.windNode?.stop();
    } catch {}
    this.windNode = null;
    for (const osc of this.padOscillators) {
      try {
        osc.stop();
      } catch {}
    }
    this.padOscillators = [];
    this.started = false;
  }

  private playBirdChirp(): void {
    const ctx = this.ctx;
    if (!ctx || !this.ambientGain) return;
    const now = ctx.currentTime;
    const osc = ctx.createOscillator();
    const gain = ctx.createGain();
    const base = 1500 + Math.random() * 900;
    osc.type = 'sine';
    osc.frequency.setValueAtTime(base, now);
    osc.frequency.exponentialRampToValueAtTime(base * 1.38, now + 0.09);
    osc.frequency.exponentialRampToValueAtTime(base * 0.92, now + 0.19);
    gain.gain.setValueAtTime(0.0001, now);
    gain.gain.exponentialRampToValueAtTime(0.06, now + 0.04);
    gain.gain.exponentialRampToValueAtTime(0.0001, now + 0.22);
    osc.connect(gain);
    gain.connect(this.ambientGain);
    osc.start(now);
    osc.stop(now + 0.24);
  }

  private playBossDrumPulse(): void {
    const ctx = this.ctx;
    if (!ctx || !this.ambientGain) return;
    const now = ctx.currentTime;
    const osc = ctx.createOscillator();
    const gain = ctx.createGain();
    osc.type = 'sine';
    osc.frequency.setValueAtTime(92, now);
    osc.frequency.exponentialRampToValueAtTime(42, now + 0.28);
    gain.gain.setValueAtTime(0.0001, now);
    gain.gain.linearRampToValueAtTime(0.24, now + 0.02);
    gain.gain.exponentialRampToValueAtTime(0.0001, now + 0.34);
    osc.connect(gain);
    gain.connect(this.ambientGain);
    osc.start(now);
    osc.stop(now + 0.36);
  }

  playFootstep(sprinting: boolean, surface: 'dirt' | 'grass' | 'stone' | 'water' | 'wood' = 'dirt'): void {
    const nowMs = performance.now();
    const interval = sprinting ? 260 : 410;
    if (nowMs - this.lastStepAt < interval) return;
    this.lastStepAt = nowMs;
    if (this.muted) return;
    const ctx = this.ensureContext();
    if (!ctx || !this.sfxGain) return;

    const now = ctx.currentTime;
    const osc = ctx.createOscillator();
    const gain = ctx.createGain();
    osc.type = surface === 'stone' ? 'triangle' : 'sine';
    const baseFreq =
      surface === 'stone' ? 280 : surface === 'water' ? 620 : surface === 'wood' ? 190 : surface === 'grass' ? 148 : 122;
    const pitch = (sprinting ? baseFreq * 1.18 : baseFreq) + (Math.random() - 0.5) * 24;
    const dur = surface === 'water' ? 0.12 : 0.075;
    osc.frequency.setValueAtTime(pitch, now);
    osc.frequency.exponentialRampToValueAtTime(surface === 'water' ? 240 : 46, now + dur);
    gain.gain.setValueAtTime(0.0001, now);
    gain.gain.linearRampToValueAtTime(sprinting ? 0.105 : 0.072, now + 0.008);
    gain.gain.exponentialRampToValueAtTime(0.0001, now + dur + 0.01);
    osc.connect(gain);
    gain.connect(this.sfxGain);
    osc.start(now);
    osc.stop(now + dur + 0.02);
  }

  playJump(): void {
    if (this.muted) return;
    const ctx = this.ensureContext();
    if (!ctx || !this.sfxGain) return;
    const now = ctx.currentTime;
    const osc = ctx.createOscillator();
    const gain = ctx.createGain();
    osc.type = 'sine';
    osc.frequency.setValueAtTime(185, now);
    osc.frequency.exponentialRampToValueAtTime(355, now + 0.13);
    gain.gain.setValueAtTime(0.09, now);
    gain.gain.exponentialRampToValueAtTime(0.0001, now + 0.15);
    osc.connect(gain);
    gain.connect(this.sfxGain);
    osc.start(now);
    osc.stop(now + 0.16);
  }

  playLand(surface: 'dirt' | 'grass' | 'stone' | 'water' | 'wood' = 'dirt'): void {
    if (this.muted) return;
    const ctx = this.ensureContext();
    if (!ctx || !this.sfxGain) return;
    const now = ctx.currentTime;
    const osc = ctx.createOscillator();
    const gain = ctx.createGain();
    osc.type = 'triangle';
    osc.frequency.setValueAtTime(surface === 'stone' ? 165 : surface === 'water' ? 280 : 112, now);
    osc.frequency.exponentialRampToValueAtTime(38, now + 0.12);
    gain.gain.setValueAtTime(0.16, now);
    gain.gain.exponentialRampToValueAtTime(0.0001, now + 0.14);
    osc.connect(gain);
    gain.connect(this.sfxGain);
    osc.start(now);
    osc.stop(now + 0.15);
  }

  playDodge(): void {
    if (this.muted) return;
    const ctx = this.ensureContext();
    if (!ctx || !this.sfxGain) return;
    const now = ctx.currentTime;
    const osc = ctx.createOscillator();
    const gain = ctx.createGain();
    osc.type = 'triangle';
    osc.frequency.setValueAtTime(410, now);
    osc.frequency.exponentialRampToValueAtTime(145, now + 0.16);
    gain.gain.setValueAtTime(0.12, now);
    gain.gain.exponentialRampToValueAtTime(0.0001, now + 0.18);
    osc.connect(gain);
    gain.connect(this.sfxGain);
    osc.start(now);
    osc.stop(now + 0.19);
  }

  playStaffSwing(comboStep = 1): void {
    if (this.muted) return;
    const ctx = this.ensureContext();
    if (!ctx || !this.sfxGain) return;
    const now = ctx.currentTime;
    const base = comboStep === 3 ? 370 : comboStep === 2 ? 300 : 250;
    const osc = ctx.createOscillator();
    const filter = ctx.createBiquadFilter();
    const gain = ctx.createGain();
    osc.type = 'sawtooth';
    osc.frequency.setValueAtTime(base, now);
    osc.frequency.exponentialRampToValueAtTime(base * 0.42, now + 0.14);
    filter.type = 'bandpass';
    filter.frequency.value = base * 1.5;
    gain.gain.setValueAtTime(comboStep === 3 ? 0.17 : 0.12, now);
    gain.gain.exponentialRampToValueAtTime(0.0001, now + 0.15);
    osc.connect(filter);
    filter.connect(gain);
    gain.connect(this.sfxGain);
    osc.start(now);
    osc.stop(now + 0.16);
  }

  playShieldBreak(): void {
    if (this.muted) return;
    const ctx = this.ensureContext();
    if (!ctx || !this.sfxGain) return;
    const now = ctx.currentTime;
    [784, 987.77, 1318.5, 1567.98].forEach((freq, i) => {
      const osc = ctx.createOscillator();
      const gain = ctx.createGain();
      osc.type = 'triangle';
      osc.frequency.setValueAtTime(freq, now + i * 0.04);
      gain.gain.setValueAtTime(0.14, now + i * 0.04);
      gain.gain.exponentialRampToValueAtTime(0.0001, now + i * 0.04 + 0.30);
      osc.connect(gain);
      gain.connect(this.sfxGain!);
      osc.start(now + i * 0.04);
      osc.stop(now + i * 0.04 + 0.32);
    });
  }

  playSpringRestore(): void {
    if (this.muted) return;
    const ctx = this.ensureContext();
    if (!ctx || !this.sfxGain) return;
    const now = ctx.currentTime;
    [392.0, 493.88, 587.33, 783.99, 987.77].forEach((freq, i) => {
      const osc = ctx.createOscillator();
      const gain = ctx.createGain();
      osc.type = 'sine';
      osc.frequency.setValueAtTime(freq, now + i * 0.08);
      gain.gain.setValueAtTime(0.14, now + i * 0.08);
      gain.gain.exponentialRampToValueAtTime(0.0001, now + i * 0.08 + 0.6);
      osc.connect(gain);
      gain.connect(this.sfxGain!);
      osc.start(now + i * 0.08);
      osc.stop(now + i * 0.08 + 0.62);
    });
  }

  playGuardianPhase2(): void {
    if (this.muted) return;
    const ctx = this.ensureContext();
    if (!ctx || !this.sfxGain) return;
    const now = ctx.currentTime;
    const osc = ctx.createOscillator();
    const filter = ctx.createBiquadFilter();
    const gain = ctx.createGain();
    osc.type = 'sawtooth';
    osc.frequency.setValueAtTime(108, now);
    osc.frequency.exponentialRampToValueAtTime(42, now + 0.85);
    filter.type = 'lowpass';
    filter.frequency.value = 310;
    gain.gain.setValueAtTime(0.24, now);
    gain.gain.exponentialRampToValueAtTime(0.0001, now + 0.9);
    osc.connect(filter);
    filter.connect(gain);
    gain.connect(this.sfxGain);
    osc.start(now);
    osc.stop(now + 0.92);
  }

  playSpiritPulse(): void {
    if (this.muted) return;
    const ctx = this.ensureContext();
    if (!ctx || !this.sfxGain) return;
    const now = ctx.currentTime;
    const chord = [392.0, 587.33, 783.99, 1046.5];
    chord.forEach((freq, idx) => {
      const osc = ctx.createOscillator();
      const gain = ctx.createGain();
      osc.type = idx % 2 === 0 ? 'sine' : 'triangle';
      osc.frequency.setValueAtTime(freq, now + idx * 0.045);
      osc.frequency.exponentialRampToValueAtTime(freq * 1.03, now + 1.1);
      gain.gain.setValueAtTime(0.0001, now + idx * 0.045);
      gain.gain.linearRampToValueAtTime(0.11 / (idx * 0.4 + 1), now + idx * 0.045 + 0.06);
      gain.gain.exponentialRampToValueAtTime(0.0001, now + 1.25);
      osc.connect(gain);
      gain.connect(this.sfxGain!);
      osc.start(now + idx * 0.045);
      osc.stop(now + 1.3);
    });
  }

  playKnowledgeAttack(): void {
    if (this.muted) return;
    const ctx = this.ensureContext();
    if (!ctx || !this.sfxGain) return;
    const now = ctx.currentTime;
    // Ascending magical beam + crystalline burst
    const notes = [523.25, 659.25, 783.99, 1046.5, 1318.5];
    notes.forEach((freq, i) => {
      const osc = ctx.createOscillator();
      const gain = ctx.createGain();
      osc.type = i < 3 ? 'triangle' : 'sine';
      const t0 = now + i * 0.055;
      osc.frequency.setValueAtTime(freq, t0);
      osc.frequency.exponentialRampToValueAtTime(freq * 1.12, t0 + 0.22);
      gain.gain.setValueAtTime(0.0001, t0);
      gain.gain.linearRampToValueAtTime(0.14, t0 + 0.03);
      gain.gain.exponentialRampToValueAtTime(0.0001, t0 + 0.45);
      osc.connect(gain);
      gain.connect(this.sfxGain!);
      osc.start(t0);
      osc.stop(t0 + 0.48);
    });
  }

  playGuardianCounter(): void {
    if (this.muted) return;
    const ctx = this.ensureContext();
    if (!ctx || !this.sfxGain) return;
    const now = ctx.currentTime;
    const osc = ctx.createOscillator();
    const gain = ctx.createGain();
    osc.type = 'sawtooth';
    const filter = ctx.createBiquadFilter();
    filter.type = 'lowpass';
    filter.frequency.setValueAtTime(420, now);
    filter.frequency.exponentialRampToValueAtTime(90, now + 0.45);
    osc.frequency.setValueAtTime(140, now);
    osc.frequency.exponentialRampToValueAtTime(52, now + 0.45);
    gain.gain.setValueAtTime(0.0001, now);
    gain.gain.linearRampToValueAtTime(0.22, now + 0.03);
    gain.gain.exponentialRampToValueAtTime(0.0001, now + 0.48);
    osc.connect(filter);
    filter.connect(gain);
    gain.connect(this.sfxGain);
    osc.start(now);
    osc.stop(now + 0.5);
  }

  playRelicPickup(): void {
    if (this.muted) return;
    const ctx = this.ensureContext();
    if (!ctx || !this.sfxGain) return;
    const now = ctx.currentTime;
    [659.25, 880.0, 1174.66, 1567.98].forEach((freq, i) => {
      const osc = ctx.createOscillator();
      const gain = ctx.createGain();
      osc.type = 'sine';
      const t0 = now + i * 0.06;
      osc.frequency.setValueAtTime(freq, t0);
      gain.gain.setValueAtTime(0.0001, t0);
      gain.gain.linearRampToValueAtTime(0.12, t0 + 0.02);
      gain.gain.exponentialRampToValueAtTime(0.0001, t0 + 0.4);
      osc.connect(gain);
      gain.connect(this.sfxGain!);
      osc.start(t0);
      osc.stop(t0 + 0.44);
    });
  }

  playPortalAwaken(): void {
    if (this.muted) return;
    const ctx = this.ensureContext();
    if (!ctx || !this.sfxGain) return;
    const now = ctx.currentTime;
    [293.66, 440.0, 587.33, 739.99, 880.0, 1174.66].forEach((freq, i) => {
      const osc = ctx.createOscillator();
      const gain = ctx.createGain();
      osc.type = i % 2 === 0 ? 'triangle' : 'sine';
      const t0 = now + i * 0.09;
      osc.frequency.setValueAtTime(freq, t0);
      gain.gain.setValueAtTime(0.0001, t0);
      gain.gain.linearRampToValueAtTime(0.14, t0 + 0.08);
      gain.gain.exponentialRampToValueAtTime(0.0001, t0 + 1.5);
      osc.connect(gain);
      gain.connect(this.sfxGain!);
      osc.start(t0);
      osc.stop(t0 + 1.55);
    });
  }

  playGuardianHit(): void {
    if (this.muted) return;
    const ctx = this.ensureContext();
    if (!ctx || !this.sfxGain) return;
    const now = ctx.currentTime;
    const osc = ctx.createOscillator();
    const gain = ctx.createGain();
    osc.type = 'sawtooth';
    osc.frequency.setValueAtTime(140, now);
    osc.frequency.exponentialRampToValueAtTime(48, now + 0.24);
    gain.gain.setValueAtTime(0.22, now);
    gain.gain.exponentialRampToValueAtTime(0.0001, now + 0.26);
    osc.connect(gain);
    gain.connect(this.sfxGain);
    osc.start(now);
    osc.stop(now + 0.28);
  }

  playVictory(): void {
    this.playPortalAwaken();
  }

  playUiTick(): void {
    if (this.muted) return;
    const ctx = this.ensureContext();
    if (!ctx || !this.sfxGain) return;
    const now = ctx.currentTime;
    const osc = ctx.createOscillator();
    const gain = ctx.createGain();
    osc.type = 'sine';
    osc.frequency.setValueAtTime(720, now);
    osc.frequency.exponentialRampToValueAtTime(980, now + 0.045);
    gain.gain.setValueAtTime(0.0001, now);
    gain.gain.linearRampToValueAtTime(0.055, now + 0.008);
    gain.gain.exponentialRampToValueAtTime(0.0001, now + 0.06);
    osc.connect(gain);
    gain.connect(this.sfxGain);
    osc.start(now);
    osc.stop(now + 0.07);
  }
}

export const forestAudio = new ForestAudioEngine();
