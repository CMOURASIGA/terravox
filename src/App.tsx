import { ChangeEvent, Dispatch, SetStateAction, useEffect, useState } from 'react';
import { GameState, PlayerProfile } from './types';
import { MapScreen, MAX_LEVEL, TERRITORIES } from './components/MapScreen';
import { ExpeditionScreen } from './components/ExpeditionScreen';
import { BattleScreen } from './components/BattleScreen';
import { PassportScreen } from './components/PassportScreen';
import { progressRepository } from './lib/progressRepository';
import { Camera, Check, Compass, Play, Share2 } from 'lucide-react';

const AVATARS = ['🦊', '🐯', '🐼', '🦁', '🦉', '🐸', '🧙', '🧭'];

function territoriesForLevel(level: number): string[] {
  return TERRITORIES.filter((territory) => territory.chapter === level).map((territory) => territory.id);
}
function isLevelComplete(level: number, completedMissions: string[]): boolean {
  const territories = territoriesForLevel(level);
  return territories.length > 0 && territories.every((id) => completedMissions.includes(id));
}
function unlockedLevelFor(completedMissions: string[]): number {
  let level = 1;
  while (level < MAX_LEVEL && isLevelComplete(level, completedMissions)) level += 1;
  return level;
}
function unlockedTerritoriesFor(completedMissions: string[]): string[] {
  const level = unlockedLevelFor(completedMissions);
  return TERRITORIES.filter((territory) => territory.chapter <= level).map((territory) => territory.id);
}

const emptyProfile = (): PlayerProfile => ({
  name: '',
  avatar: '🦊',
  xp: 0,
  coins: 10,
  level: 1,
  unlockedTerritories: territoriesForLevel(1),
  completedMissions: [],
  adventureXp: {},
});

function normalizeProfile(value: Partial<PlayerProfile>): PlayerProfile {
  const base = emptyProfile();
  const completedMissions = value.completedMissions || [];
  const level = unlockedLevelFor(completedMissions);
  return {
    ...base,
    ...value,
    avatar: value.avatar || base.avatar,
    level,
    completedMissions,
    unlockedTerritories: [
      ...new Set([...(value.unlockedTerritories || base.unlockedTerritories), ...unlockedTerritoriesFor(completedMissions)]),
    ],
    adventureXp: value.adventureXp || {},
  };
}

export function Avatar({ value, className = '' }: { value: string; className?: string }) {
  return (
    <div
      className={`grid shrink-0 place-items-center overflow-hidden bg-gradient-to-br from-emerald-300 via-teal-400 to-amber-300 font-black text-slate-950 ${className}`}
    >
      {value.startsWith('data:image') ? (
        <img src={value} alt="Avatar do jogador" className="h-full w-full object-cover" />
      ) : (
        <span>{value}</span>
      )}
    </div>
  );
}

export default function App() {
  // Fluxo oficial unificado TerraVox V3 (OS-TVX-003): rota ARENA_3D / Laboratorio removida da interface publica!
  const [gameState, setGameState] = useState<GameState | 'LOGIN' | 'PROFILE'>('LOGIN');
  const [activeTerritory, setActiveTerritory] = useState<string | null>(null);
  const [profile, setProfile] = useState<PlayerProfile>(emptyProfile());
  const [inputName, setInputName] = useState('');
  const [inputAvatar, setInputAvatar] = useState('🦊');

  useEffect(() => {
    const lastPlayer = progressRepository.loadLastPlayer();
    if (!lastPlayer || !lastPlayer.name) return;
    setProfile(normalizeProfile(lastPlayer));
    setGameState('MAP');
  }, []);

  useEffect(() => {
    if (!profile.name) return;
    progressRepository.saveProfile(profile);
  }, [profile]);

  const readAvatar = (event: ChangeEvent<HTMLInputElement>, setter = setInputAvatar) => {
    const file = event.target.files?.[0];
    if (!file || !file.type.startsWith('image/')) return;
    const reader = new FileReader();
    reader.onload = () => setter(String(reader.result));
    reader.readAsDataURL(file);
  };

  const handleLogin = (e: React.FormEvent) => {
    e.preventDefault();
    const name = inputName.trim();
    if (!name) return;
    const stored = progressRepository.loadProfile(name);
    const next = stored ? normalizeProfile(stored) : { ...emptyProfile(), name, avatar: inputAvatar };
    setProfile(next);
    setGameState('MAP');
  };

  const handleSelectTerritory = (territoryId: string) => {
    setActiveTerritory(territoryId);
    setGameState(profile.unlockedTerritories.includes(territoryId) ? 'BATTLE' : 'EXPEDITION');
  };

  const handleExpeditionComplete = (success: boolean) => {
    if (success && activeTerritory) {
      setProfile((prev) => ({
        ...prev,
        unlockedTerritories: [...new Set([...prev.unlockedTerritories, activeTerritory])],
      }));
    }
    setGameState('MAP');
    setActiveTerritory(null);
  };

  const handleBattleWin = (territory: string, xp: number, coins: number) => {
    setProfile((prev) => {
      const alreadyEarned = prev.completedMissions.includes(territory);
      const earnedXp = alreadyEarned ? 0 : xp;
      const newXp = prev.xp + earnedXp;
      const completedMissions = alreadyEarned ? prev.completedMissions : [...prev.completedMissions, territory];
      const level = unlockedLevelFor(completedMissions);
      return {
        ...prev,
        xp: newXp,
        coins: prev.coins + (alreadyEarned ? 0 : coins),
        level,
        unlockedTerritories: [
          ...new Set([...prev.unlockedTerritories, ...unlockedTerritoriesFor(completedMissions)]),
        ],
        completedMissions,
        adventureXp: {
          ...prev.adventureXp,
          [territory]: (prev.adventureXp[territory] || 0) + earnedXp,
        },
      };
    });
    setGameState('MAP');
    setActiveTerritory(null);
  };

  const handleResetProgress = () => {
    progressRepository.resetProfile(profile.name);
    const fresh = { ...emptyProfile(), name: profile.name, avatar: profile.avatar };
    setProfile(fresh);
    progressRepository.saveProfile(fresh);
  };

  const logout = () => {
    progressRepository.clearLastPlayer();
    setProfile(emptyProfile());
    setInputName('');
    setInputAvatar('🦊');
    setActiveTerritory(null);
    setGameState('LOGIN');
  };

  if (gameState === 'LOGIN') {
    return (
      <LoginScreen
        name={inputName}
        avatar={inputAvatar}
        onName={setInputName}
        onAvatar={setInputAvatar}
        onUpload={readAvatar}
        onSubmit={handleLogin}
      />
    );
  }
  if (gameState === 'PROFILE') {
    return (
      <ProfileEditor
        profile={profile}
        onSave={(next) => {
          setProfile(next);
          setGameState('MAP');
        }}
        onCancel={() => setGameState('MAP')}
        onUpload={readAvatar}
      />
    );
  }
  if (gameState === 'MAP') {
    return (
      <MapScreen
        profile={profile}
        onSelectTerritory={handleSelectTerritory}
        onOpenPassport={() => setGameState('PASSPORT')}
        onEditProfile={() => setGameState('PROFILE')}
        onLogout={logout}
      />
    );
  }
  if (gameState === 'EXPEDITION' && activeTerritory) {
    return (
      <ExpeditionScreen
        territoryId={activeTerritory}
        onComplete={handleExpeditionComplete}
        onCancel={() => {
          setGameState('MAP');
          setActiveTerritory(null);
        }}
      />
    );
  }
  if (gameState === 'BATTLE' && activeTerritory) {
    return (
      <BattleScreen
        territoryId={activeTerritory}
        profile={profile}
        onWin={handleBattleWin}
        onLeave={() => {
          setGameState('MAP');
          setActiveTerritory(null);
        }}
      />
    );
  }
  if (gameState === 'PASSPORT') {
    return (
      <PassportScreen
        profile={profile}
        onBack={() => setGameState('MAP')}
        onEditProfile={() => setGameState('PROFILE')}
        onResetProgress={handleResetProgress}
      />
    );
  }
  return null;
}

function LoginScreen({
  name,
  avatar,
  onName,
  onAvatar,
  onUpload,
  onSubmit,
}: {
  name: string;
  avatar: string;
  onName: (value: string) => void;
  onAvatar: (value: string) => void;
  onUpload: (event: ChangeEvent<HTMLInputElement>) => void;
  onSubmit: (event: React.FormEvent) => void;
}) {
  return (
    <div className="relative min-h-screen overflow-hidden bg-[#071618] p-5 text-white">
      <img
        src="/assets/brazil-adventure-world.webp"
        alt="Mundo TerraVox"
        className="absolute inset-0 h-full w-full object-cover opacity-35"
      />
      <div className="absolute inset-0 bg-[radial-gradient(circle_at_top,rgba(20,120,104,0.45),rgba(5,16,19,0.92)_68%)]" />
      <main className="relative z-10 mx-auto flex min-h-[100dvh] max-w-md items-center">
        <section className="w-full rounded-[2rem] border border-emerald-200/25 bg-[#081a1c]/85 p-6 text-center shadow-2xl backdrop-blur-md sm:p-8">
          <div className="mx-auto mb-4 grid h-20 w-20 place-items-center rounded-3xl bg-gradient-to-br from-emerald-400 via-teal-400 to-amber-300 text-slate-950 shadow-lg shadow-emerald-500/30">
            <Compass className="h-10 w-10" />
          </div>
          <p className="text-[11px] font-black uppercase tracking-[0.28em] text-amber-300">
            AVENTURA 3D · 10 NÍVEIS · 40 TERRITÓRIOS
          </p>
          <h1 className="mt-1 text-3xl font-black text-white">TerraVox</h1>
          <p className="mt-2 text-sm text-emerald-100/85">
            Explore biomas vivos, desperte saberes ancestrais e restaure os Guardiões. Seu progresso fica salvo offline neste dispositivo.
          </p>
          <form onSubmit={onSubmit} className="mt-6 space-y-4 text-left">
            <label className="block text-xs font-black tracking-wider text-emerald-200">
              NOME DO EXPLORADOR
              <input
                value={name}
                onChange={(e) => onName(e.target.value)}
                placeholder="Digite seu nome"
                className="mt-1.5 w-full rounded-xl border border-emerald-200/25 bg-slate-950/80 px-4 py-3 text-white outline-none focus:border-amber-300"
                required
              />
            </label>
            <div>
              <p className="text-xs font-black tracking-wider text-emerald-200">ESCOLHA SEU EMBLEMA</p>
              <div className="mt-2 flex flex-wrap gap-2">
                {AVATARS.map((item) => (
                  <button
                    key={item}
                    type="button"
                    onClick={() => onAvatar(item)}
                    className={`grid h-11 w-11 place-items-center rounded-xl text-xl transition ${
                      avatar === item
                        ? 'bg-emerald-400 text-slate-950 ring-2 ring-amber-200'
                        : 'bg-white/10 hover:bg-white/20'
                    }`}
                  >
                    {item}
                  </button>
                ))}
                <label className="grid h-11 w-11 cursor-pointer place-items-center rounded-xl bg-white/10 hover:bg-white/20">
                  <Camera className="h-5 w-5" />
                  <input type="file" accept="image/*" onChange={onUpload} className="hidden" />
                </label>
              </div>
            </div>
            <div className="flex items-center gap-3 rounded-2xl border border-white/10 bg-white/5 p-3">
              <Avatar value={avatar} className="h-12 w-12 rounded-xl text-2xl" />
              <span className="text-xs font-bold text-slate-200">
                Pronto para explorar os 40 territórios com Iara e o Beija-luz!
              </span>
            </div>
            <button
              type="submit"
              className="flex w-full items-center justify-center gap-2 rounded-xl bg-gradient-to-r from-emerald-400 via-teal-300 to-amber-300 py-3.5 font-black text-slate-950 shadow-lg transition hover:brightness-105"
            >
              <Play className="h-5 w-5 fill-slate-950" />
              INICIAR AVENTURA
            </button>
          </form>
        </section>
      </main>
    </div>
  );
}

function ProfileEditor({
  profile,
  onSave,
  onCancel,
  onUpload,
}: {
  profile: PlayerProfile;
  onSave: (profile: PlayerProfile) => void;
  onCancel: () => void;
  onUpload: (event: ChangeEvent<HTMLInputElement>, setter?: Dispatch<SetStateAction<string>>) => void;
}) {
  const [name, setName] = useState(profile.name);
  const [avatar, setAvatar] = useState(profile.avatar);
  const upload = (event: ChangeEvent<HTMLInputElement>) => onUpload(event, setAvatar);
  const share = async () => {
    const text = `${name || profile.name} conquistou ${profile.xp} XP no TerraVox (${profile.completedMissions.length}/40 territórios)!`;
    const url = window.location.origin;
    try {
      if (navigator.share) await navigator.share({ title: 'Meu card TerraVox', text, url });
      else await navigator.clipboard.writeText(`${text} ${url}`);
    } catch {}
  };
  return (
    <div className="min-h-screen bg-[#071618] p-5 text-white">
      <main className="mx-auto max-w-lg pt-8">
        <button onClick={onCancel} className="text-sm font-bold text-emerald-200">
          ← Voltar ao mapa
        </button>
        <section className="mt-5 rounded-[2rem] border border-emerald-200/20 bg-[#0a2022] p-6 shadow-2xl">
          <div className="flex items-center gap-3">
            <Avatar value={avatar} className="h-16 w-16 rounded-2xl text-3xl" />
            <div>
              <p className="text-xs font-black tracking-[0.2em] text-amber-300">PERFIL DO EXPLORADOR</p>
              <h1 className="text-2xl font-black">Personalize seu explorador</h1>
            </div>
          </div>
          <label className="mt-6 block text-xs font-black text-emerald-200">
            NOME DO JOGADOR
            <input
              value={name}
              onChange={(e) => setName(e.target.value)}
              className="mt-1 w-full rounded-xl border border-white/15 bg-slate-950 px-4 py-3 text-white"
            />
          </label>
          <p className="mt-5 text-xs font-black text-emerald-200">AVATAR</p>
          <div className="mt-2 flex flex-wrap gap-2">
            {AVATARS.map((item) => (
              <button
                key={item}
                onClick={() => setAvatar(item)}
                className={`grid h-11 w-11 place-items-center rounded-xl text-xl ${
                  avatar === item ? 'bg-emerald-400 text-slate-950 ring-2 ring-white' : 'bg-white/10'
                }`}
              >
                {item}
              </button>
            ))}
            <label className="grid h-11 w-11 cursor-pointer place-items-center rounded-xl bg-white/10">
              <Camera className="h-5 w-5" />
              <input type="file" accept="image/*" onChange={upload} className="hidden" />
            </label>
          </div>
          <div className="relative mt-7 min-h-44 overflow-hidden rounded-2xl border border-emerald-200/35 bg-slate-950">
            <img
              src="/assets/brazil-adventure-world.webp"
              alt="Card de compartilhamento"
              className="absolute inset-0 h-full w-full object-cover opacity-45"
            />
            <div className="relative p-5">
              <p className="text-xs font-black tracking-[0.18em] text-amber-300">MEU CARD TERRAVOX</p>
              <p className="mt-3 text-2xl font-black">{name || profile.name}</p>
              <p className="mt-1 font-black text-emerald-200">
                {profile.xp} XP · Nível {profile.level}/{MAX_LEVEL} · {profile.completedMissions.length}/40 territórios
              </p>
            </div>
          </div>
          <button
            onClick={share}
            className="mt-4 flex w-full items-center justify-center gap-2 rounded-xl border border-emerald-200/40 bg-emerald-700/80 py-3 font-black hover:bg-emerald-600"
          >
            <Share2 className="h-5 w-5" />
            COMPARTILHAR RESULTADO
          </button>
          <button
            onClick={() => name.trim() && onSave({ ...profile, name: name.trim(), avatar })}
            className="mt-3 flex w-full items-center justify-center gap-2 rounded-xl bg-gradient-to-r from-emerald-400 to-amber-300 py-3 font-black text-slate-950"
          >
            <Check className="h-5 w-5" />
            SALVAR PERFIL
          </button>
        </section>
      </main>
    </div>
  );
}
