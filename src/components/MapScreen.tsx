import { useState } from 'react';
import { PlayerProfile } from '../types';
import { Award, Compass, Crown, Lock, LogOut, Pencil, Play, Sparkles } from 'lucide-react';
import { ALL_TERRITORY_MANIFESTS, getTerritoryManifest } from '../game/territories/catalog';

interface MapScreenProps {
  profile: PlayerProfile;
  onSelectTerritory: (territoryId: string) => void;
  onOpenPassport: () => void;
  onEditProfile: () => void;
  onLogout: () => void;
}

// Catálogo único oficial de 40 territórios (10 níveis) preservando 100% dos IDs, nomes, ordem e capítulos.
export const TERRITORIES = ALL_TERRITORY_MANIFESTS.map((m) => ({
  id: m.id,
  name: m.name,
  subtitle: m.subtitle,
  emoji: m.emoji,
  chapter: m.level,
}));

export const MAX_LEVEL = Math.max(...TERRITORIES.map((territory) => territory.chapter));

function PlayerAvatar({ profile }: { profile: PlayerProfile }) {
  return (
    <div className="grid h-11 w-11 shrink-0 place-items-center overflow-hidden rounded-2xl bg-gradient-to-br from-emerald-300 via-teal-400 to-amber-300 text-xl font-black text-slate-950 shadow-lg shadow-emerald-500/20">
      {profile.avatar.startsWith('data:image') ? (
        <img src={profile.avatar} alt="Avatar" className="h-full w-full object-cover" />
      ) : (
        profile.avatar
      )}
    </div>
  );
}

export function MapScreen({
  profile,
  onSelectTerritory,
  onOpenPassport,
  onEditProfile,
  onLogout,
}: MapScreenProps) {
  const maxUnlockedChapter = Math.min(profile.level, MAX_LEVEL);
  const [selectedChapter, setSelectedChapter] = useState<number>(maxUnlockedChapter);
  const activeChapter = Math.min(selectedChapter, maxUnlockedChapter);

  const missions = TERRITORIES.filter((territory) => territory.chapter === activeChapter);
  const completedInChapter = missions.filter((territory) =>
    profile.completedMissions.includes(territory.id)
  ).length;
  const totalCompleted = profile.completedMissions.length;
  const isAllComplete = totalCompleted >= TERRITORIES.length;

  return (
    <main className="min-h-[100dvh] bg-[#071618] text-white">
      <header className="sticky top-0 z-30 flex items-center justify-between border-b border-emerald-200/15 bg-[#071618]/92 px-3 py-3 backdrop-blur md:px-8">
        <button onClick={onEditProfile} className="flex min-w-0 items-center gap-3 text-left">
          <PlayerAvatar profile={profile} />
          <div className="min-w-0">
            <h1 className="truncate font-black text-white">{profile.name}</h1>
            <p className="text-xs font-bold text-emerald-300 sm:text-sm">
              Nível {profile.level}/{MAX_LEVEL} · {profile.xp} XP
            </p>
          </div>
          <Pencil className="h-4 w-4 shrink-0 text-emerald-200/80" />
        </button>

        <div className="flex items-center gap-2">
          <div className="hidden rounded-full border border-amber-300/30 bg-amber-500/10 px-3.5 py-1.5 text-sm font-black text-amber-200 sm:block">
            <span className="mr-1.5 text-amber-300">●</span>
            {profile.coins}
          </div>
          <button
            onClick={onOpenPassport}
            aria-label="Abrir passaporte e XP"
            title="Passaporte e Diário"
            className="grid h-10 w-10 place-items-center rounded-xl border border-emerald-300/35 bg-emerald-600/80 text-white transition hover:bg-emerald-500"
          >
            <Compass className="h-5 w-5" />
          </button>
          <button
            onClick={onLogout}
            aria-label="Trocar jogador"
            title="Trocar jogador"
            className="grid h-10 w-10 place-items-center rounded-xl border border-white/20 bg-white/10 text-slate-100 transition hover:bg-white/20"
          >
            <LogOut className="h-5 w-5" />
          </button>
        </div>
      </header>

      <section className="relative min-h-[calc(100dvh-68px)] overflow-hidden">
        <img
          src="/assets/brazil-adventure-world.webp"
          alt="Mapa de aventura Terravox"
          className="absolute inset-0 h-full w-full object-cover opacity-45"
        />
        <div className="absolute inset-0 bg-[radial-gradient(circle_at_top,rgba(16,95,88,0.42),rgba(5,16,19,0.92)_68%)]" />

        <div className="relative z-10 mx-auto max-w-6xl px-4 py-7 sm:px-8 sm:py-10">
          <div className="flex flex-wrap items-end justify-between gap-4">
            <div>
              <p className="text-xs font-black tracking-[0.26em] text-amber-300">
                MAPA DE AVENTURA TERRAVOX
              </p>
              <h2 className="mt-1 max-w-2xl text-3xl font-black leading-tight text-white sm:text-5xl">
                Escolha seu próximo destino 3D
              </h2>
            </div>
            <div className="rounded-2xl border border-emerald-200/25 bg-slate-950/70 px-4 py-2.5 text-right backdrop-blur">
              <p className="text-[11px] font-bold uppercase tracking-wider text-emerald-200/80">
                Jornada Global
              </p>
              <p className="text-lg font-black text-white">
                {totalCompleted}/{TERRITORIES.length} territórios
              </p>
            </div>
          </div>

          {/* Seletor de Capitulos (Niveis 1..10): permite revisitar qualquer nivel desbloqueado */}
          <div className="mt-5 flex flex-wrap items-center gap-1.5">
            {Array.from({ length: MAX_LEVEL }, (_, idx) => idx + 1).map((lvl) => {
              const unlocked = lvl <= maxUnlockedChapter;
              const isSelected = lvl === activeChapter;
              return (
                <button
                  key={lvl}
                  type="button"
                  disabled={!unlocked}
                  onClick={() => unlocked && setSelectedChapter(lvl)}
                  className={`inline-flex items-center gap-1.5 rounded-full border px-3 py-1 text-xs font-black transition ${
                    isSelected
                      ? 'border-amber-300 bg-amber-400/20 text-amber-100 shadow'
                      : unlocked
                        ? 'border-emerald-200/30 bg-slate-950/60 text-emerald-100 hover:border-emerald-200/60'
                        : 'cursor-not-allowed border-white/10 bg-slate-950/35 text-slate-500'
                  }`}
                >
                  {!unlocked && <Lock className="h-3 w-3" />}
                  Nv {lvl}
                </button>
              );
            })}
          </div>

          <div className="mt-3 flex flex-wrap items-center gap-2 text-xs font-bold text-slate-100 sm:text-sm">
            <span className="rounded-full border border-emerald-200/30 bg-slate-950/55 px-3 py-1 text-emerald-100">
              Capítulo {activeChapter} de {MAX_LEVEL}
            </span>
            <span className="rounded-full border border-amber-200/25 bg-slate-950/55 px-3 py-1 text-amber-100">
              {completedInChapter}/{missions.length} territórios restaurados neste nível
            </span>
          </div>

          <p className="mt-3 max-w-2xl text-sm font-medium text-slate-200">
            {activeChapter < MAX_LEVEL
              ? `Explore cada território em 3D, desperte sua habilidade elemental e purifique o Guardião. Conclua os ${missions.length} territórios do Nível ${activeChapter} para liberar o próximo nível.`
              : 'Etapa final da jornada! Complete os últimos territórios até o Templo Final do Saber e torne-se Mestre Explorador do TerraVox.'}
          </p>

          <div className="mt-7 grid gap-4 sm:grid-cols-2 lg:gap-6">
            {missions.map((territory) => {
              const manifest = getTerritoryManifest(territory.id);
              const xp = profile.adventureXp[territory.id] || 0;
              const completed = profile.completedMissions.includes(territory.id);
              return (
                <button
                  key={territory.id}
                  onClick={() => onSelectTerritory(territory.id)}
                  className="group w-full text-left transition hover:-translate-y-1 focus:outline-none focus-visible:ring-2 focus-visible:ring-amber-300"
                >
                  <div
                    className={`relative min-h-40 overflow-hidden rounded-3xl border bg-gradient-to-br p-5 shadow-2xl backdrop-blur-md transition ${
                      completed
                        ? 'border-emerald-300/75'
                        : 'border-white/25 group-hover:border-amber-300/75'
                    } ${manifest.cardGradient}`}
                  >
                    <div
                      className="absolute inset-y-0 left-0 w-1.5"
                      style={{ backgroundColor: manifest.accentColor }}
                    />
                    <div className="flex items-start gap-3.5">
                      <div className="grid h-13 w-13 shrink-0 place-items-center rounded-2xl border border-white/15 bg-slate-950/50 text-2xl shadow-inner">
                        {territory.emoji}
                      </div>
                      <div className="min-w-0 flex-1">
                        <p className="text-[10px] font-black uppercase tracking-[0.2em] text-amber-200/90">
                          {manifest.regionTitle}
                        </p>
                        <p className="truncate text-lg font-black text-white">{territory.name}</p>
                        <p className="truncate text-xs font-semibold text-slate-200/90">
                          {territory.subtitle} · {manifest.guardian.name}
                        </p>
                      </div>
                      <div className="grid h-10 w-10 shrink-0 place-items-center rounded-full bg-amber-300/20 text-amber-300 transition group-hover:scale-110 group-hover:bg-amber-300 group-hover:text-slate-950">
                        <Play className="h-5 w-5 fill-current" />
                      </div>
                    </div>

                    <p className="mt-3 line-clamp-2 text-xs leading-relaxed text-slate-200/85">
                      {manifest.narrativeIntro}
                    </p>

                    <div className="mt-4 flex items-center justify-between border-t border-white/15 pt-3 text-xs font-black">
                      <span className="flex items-center gap-1.5 text-amber-100">
                        {completed ? (
                          <>
                            <Crown className="h-4 w-4 text-amber-300" />
                            {xp} XP · Restaurado
                          </>
                        ) : (
                          <>
                            <Sparkles className="h-4 w-4 text-emerald-300" />
                            +{manifest.rewards.xp} XP · +{manifest.rewards.coins} moedas
                          </>
                        )}
                      </span>
                      <span className="rounded-full bg-white/10 px-3 py-1 text-[11px] tracking-wider text-white group-hover:bg-amber-300 group-hover:text-slate-950">
                        {completed ? 'REJOGAR 3D' : 'EXPLORAR 3D'}
                      </span>
                    </div>
                  </div>
                </button>
              );
            })}
          </div>

          <div className="mt-7 inline-flex items-center gap-2 rounded-full border border-emerald-200/25 bg-slate-950/75 px-4 py-2 text-xs font-bold text-emerald-100 backdrop-blur">
            {isAllComplete ? (
              <>
                <Award className="h-4 w-4 text-amber-300" /> Parabéns! Você completou os 10 níveis e os 40 territórios do TerraVox!
              </>
            ) : activeChapter < MAX_LEVEL ? (
              <>
                <Sparkles className="h-4 w-4 text-amber-300" /> Conclua os {missions.length} territórios do Nível {activeChapter} para liberar o Nível {activeChapter + 1}.
              </>
            ) : (
              <>
                <Sparkles className="h-4 w-4 text-amber-300" /> Conclua o Templo Final do Saber para encerrar sua jornada lendária!
              </>
            )}
          </div>

          {isAllComplete && (
            <div
              role="region"
              aria-label="Encerramento da Campanha e Créditos Finais"
              className="mt-6 rounded-3xl border border-amber-300/40 bg-gradient-to-br from-emerald-950/90 via-slate-950/90 to-amber-950/80 p-6 shadow-2xl backdrop-blur"
            >
              <p className="text-xs font-black tracking-[0.24em] text-amber-300">
                ENCERRAMENTO DA CAMPANHA · TEMPLO FINAL DO SABER CONCLUÍDO
              </p>
              <h3 className="mt-1 text-2xl font-black text-white">
                Iara e Beija-luz restauraram a harmonia dos 40 territórios!
              </h3>
              <p className="mt-2 max-w-3xl text-sm leading-relaxed text-emerald-100/90">
                Sua jornada atravessou os 10 níveis do TerraVox — da Floresta do Brasil ao Templo Final do Saber —
                reunindo conhecimentos de geografia, ciências, história, cultura e sustentabilidade com{' '}
                <strong>{profile.xp} XP</strong> e <strong>{profile.coins} moedas</strong> registradas no seu Passaporte.
              </p>
              <div className="mt-4 border-t border-white/15 pt-3 text-xs text-slate-300">
                <p className="font-bold text-amber-200">CRÉDITOS FINAIS · TERRAVOX</p>
                <p className="mt-1">
                  Concepção e Direção de Produto: Equipe TerraVox · Engenharia, Arte 3D PBR e Simulação: TerraVox Studio
                  (assets gratuitos CC0-1.0 Poly Haven / MakeHuman MPFB2 e modelos autorais) · Operação 100% Offline.
                </p>
              </div>
            </div>
          )}
        </div>
      </section>
    </main>
  );
}
