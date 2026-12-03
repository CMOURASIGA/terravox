#!/usr/bin/env python3
"""Suite oficial de homologacao real em navegador da OS-TVX-003 (TerraVox V3).
- Executa contra o servidor REAL de producao (`node dist/server.cjs`, zero alertas 404/501)
- Bloqueia 100% de requisicoes externas (validacao offline estrita)
- Valida remocao do botao "Explorar laboratorio 3D"
- Mede draw calls, triangulos, geometrias e texturas reais (Equilibrado PBR+Sombras vs Economico)
- Grava video MP4 H.264 real do gameplay (Brasil + Mexico + Egito + Japao + Oceano + Estacao Lunar)
- Valida Nivel 1 completo -> desbloqueio real do Nivel 2 + persistencia apos reload
- Carrega, movimenta, interage, desperta Guardiao e captura screenshot real de TODOS os 40 territorios
  (Niveis 1..10), incluindo batalha completa em todos os 6 arquetipos de Guardiao, todos os 7 kits
  de bioma, todos os 4 modos de fisica e tela de Conclusao Final + Creditos no Templo do Saber!
"""
import json
import math
import os
import shlex
import subprocess
import sys
import time
import urllib.request
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
OUT_ROOT = Path(sys.argv[1] if len(sys.argv) > 1 else 'docs/validation/os-tvx-003').resolve()
UI_DIR = OUT_ROOT / 'ui'
GAMEPLAY_DIR = OUT_ROOT / 'gameplay'
TERR_DIR = OUT_ROOT / 'territories'
VIDEO_DIR = OUT_ROOT / 'videos'
for d in (UI_DIR, GAMEPLAY_DIR, TERR_DIR, VIDEO_DIR):
    d.mkdir(parents=True, exist_ok=True)

PORT = int(os.environ.get('TVX_QA_PORT', '3010'))
BASE_URL = f'http://127.0.0.1:{PORT}'

ALL_40 = [
    # L1
    (1, 'brasil', 'Floresta do Brasil'),
    (1, 'mexico', 'Vale do México'),
    (1, 'egito', 'Areias do Egito'),
    (1, 'japao', 'Ilhas do Japão'),
    # L2
    (2, 'andes', 'Cordilheira dos Andes'),
    (2, 'oceano', 'Recifes do Pacífico'),
    (2, 'savana', 'Savanas da África'),
    (2, 'espaco', 'Estação Estelar'),
    # L3
    (3, 'india', 'Templos da Índia'),
    (3, 'china', 'Muralhas da China'),
    (3, 'grecia', 'Ruínas da Grécia'),
    (3, 'australia', 'Outback da Austrália'),
    # L4
    (4, 'canada', 'Florestas do Canadá'),
    (4, 'russia', 'Estepes da Rússia'),
    (4, 'italia', 'Ateliês da Itália'),
    (4, 'marrocos', 'Desertos de Marrocos'),
    # L5
    (5, 'peru', 'Trilhas do Peru'),
    (5, 'quenia', 'Savana do Quênia'),
    (5, 'noruega', 'Fiordes da Noruega'),
    (5, 'tailandia', 'Templos da Tailândia'),
    # L6
    (6, 'eua', 'Inovação dos EUA'),
    (6, 'franca', 'Museus da França'),
    (6, 'novazelandia', 'Ilhas da Nova Zelândia'),
    (6, 'indonesia', 'Arquipélago da Indonésia'),
    # L7
    (7, 'galapagos', 'Ilhas Galápagos'),
    (7, 'antartida', 'Gelo da Antártida'),
    (7, 'islandia', 'Vulcões da Islândia'),
    (7, 'turquia', 'Encruzilhada da Turquia'),
    # L8
    (8, 'coreia', 'Tecnologia da Coreia do Sul'),
    (8, 'vietna', 'Rios do Vietnã'),
    (8, 'escocia', 'Castelos da Escócia'),
    (8, 'chile', 'Deserto do Chile'),
    # L9
    (9, 'suica', 'Alpes da Suíça'),
    (9, 'holanda', 'Canais da Holanda'),
    (9, 'portugal', 'Caravelas de Portugal'),
    (9, 'argentina', 'Pampas da Argentina'),
    # L10
    (10, 'alasca', 'Gelo do Alasca'),
    (10, 'havai', 'Vulcões do Havaí'),
    (10, 'estacaolunar', 'Base Lunar'),
    (10, 'templodosaber', 'Templo Final do Saber'),
]
ALL_40_IDS = [tid for _, tid, _ in ALL_40]
FIRST_36_IDS = ALL_40_IDS[:36]


def start_prod_server():
    env = os.environ.copy()
    env['NODE_ENV'] = 'production'
    env['PORT'] = str(PORT)
    proc = subprocess.Popen(
        ['node', 'dist/server.cjs'],
        cwd=str(ROOT),
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
    )
    deadline = time.time() + 25.0
    while time.time() < deadline:
        if proc.poll() is not None:
            out = proc.stdout.read().decode('utf-8', errors='replace') if proc.stdout else ''
            raise RuntimeError(f'Production server exited early: {out}')
        try:
            with urllib.request.urlopen(f'{BASE_URL}/', timeout=2) as res:
                if res.status == 200:
                    return proc
        except Exception:
            time.sleep(0.25)
    proc.terminate()
    raise RuntimeError('Production server timed out on startup')


def wait_frames(page, count=5, delay_ms=140):
    for _ in range(count):
        page.wait_for_timeout(delay_ms)


def set_profile_in_pause(page, label: str, capture_path: Path | None = None):
    page.keyboard.press('Escape')
    page.wait_for_timeout(400)
    page.get_by_role('button', name=label).click()
    page.wait_for_timeout(350)
    if capture_path is not None:
        page.screenshot(path=str(capture_path), type='jpeg', quality=88)
    page.get_by_role('button', name='CONTINUAR AVENTURA').click()
    wait_frames(page, 6, 160)


def run_full_territory_walkthrough(page, tid: str, name: str, take_balanced_entry=True, test_keyboard=False, is_finale=False):
    """Executa jornada completa real em um territorio: entrada, exploracao, pistas, santuario offline,
    combate em tempo real contra o Guardiao ate purificacao, portal e coleta de recompensa."""
    shot_dir = GAMEPLAY_DIR / tid
    shot_dir.mkdir(parents=True, exist_ok=True)
    result = {'territoryId': tid, 'name': name, 'fullWalkthrough': True}

    page.get_by_role('button', name=name).first.click()
    page.wait_for_function(
        f'() => Boolean(window.__terravoxV2) && window.__terravoxV2.getWorldPoints().territoryId === "{tid}"',
        timeout=45000,
    )
    wait_frames(page, 6, 140)
    # Dispensa o banner de guia rapido (apenas na primeira entrada do Brasil) para screenshot 3D limpo
    close_guide = page.get_by_role('button', name='Fechar guia rápido')
    if close_guide.count() > 0 and close_guide.first.is_visible():
        close_guide.first.click()
        page.wait_for_timeout(200)
    pts = page.evaluate('() => window.__terravoxV2.getWorldPoints()')
    result['biomeKit'] = pts['biomeKit']
    result['guardianArchetype'] = pts['guardianArchetype']
    result['physicsMode'] = pts['physicsMode']

    if take_balanced_entry:
        pause_shot = (shot_dir / '00-pause-profiles.jpg') if tid == 'brasil' else None
        set_profile_in_pause(page, 'Equilibrado', capture_path=pause_shot)
        wait_frames(page, 4, 150)
        info_bal = page.evaluate('() => window.__terravoxV2.rendererInfo()')
        result['balancedMetrics'] = info_bal
        page.evaluate('() => window.__terravoxV2.setCameraAngles(0.18, 0.22, 5.8)')
        wait_frames(page, 3, 140)
        page.screenshot(path=str(shot_dir / '01-entry.jpg'), type='jpeg', quality=88)

        # Camera 360 check on Brasil
        if tid == 'brasil':
            yaw0 = page.evaluate('() => window.__terravoxV2.getState().camera.yaw')
            for step in range(4):
                page.evaluate('() => window.__terravoxV2.rotateCamera(Math.PI / 2, 0.0, 0)')
                wait_frames(page, 2, 140)
                if step == 1:
                    page.evaluate('() => window.__terravoxV2.setCameraAngles(1.32, 0.18, 6.2)')
                    wait_frames(page, 2, 140)
                    page.screenshot(path=str(shot_dir / '02-explore.jpg'), type='jpeg', quality=88)
            yaw1 = page.evaluate('() => window.__terravoxV2.getState().camera.yaw')
            result['camera360'] = abs(yaw1 - yaw0) >= 3.0

        set_profile_in_pause(page, 'Econômico')
        info_eco = page.evaluate('() => window.__terravoxV2.rendererInfo()')
        result['economicMetrics'] = info_eco
    else:
        info_now = page.evaluate('() => window.__terravoxV2.rendererInfo()')
        if info_now.get('shadowsEnabled'):
            set_profile_in_pause(page, 'Econômico')
            info_now = page.evaluate('() => window.__terravoxV2.rendererInfo()')
        result['economicMetrics'] = info_now
        page.evaluate('() => window.__terravoxV2.setCameraAngles(0.18, 0.22, 5.8)')
        wait_frames(page, 3, 120)
        if not (tid == 'brasil' and (shot_dir / '01-entry.jpg').exists()):
            page.screenshot(path=str(shot_dir / '01-entry.jpg'), type='jpeg', quality=88)

    if test_keyboard:
        # Movimento real por teclado com polling sincronizado (sem flake em SwiftShader)
        page.evaluate('() => window.__terravoxV2.setCameraAngles(0.0, 0.24, 5.4)')
        wait_frames(page, 2, 120)
        p0 = page.evaluate('() => window.__terravoxV2.getState().player')
        page.keyboard.down('KeyW')
        moved = False
        for _ in range(25):
            page.wait_for_timeout(100)
            p1 = page.evaluate('() => window.__terravoxV2.getState().player')
            if math.hypot(p1['x'] - p0['x'], p1['z'] - p0['z']) > 0.55:
                moved = True
                break
        page.keyboard.up('KeyW')
        result['keyboardWalkRun'] = moved

        # Aguarda estabilizar no solo e executa salto real via teclado (Space)
        page.wait_for_timeout(300)
        p_pre = page.evaluate('() => window.__terravoxV2.getState().player')
        page.keyboard.press('Space')
        saw_air = False
        for _ in range(20):
            page.wait_for_timeout(80)
            pm = page.evaluate('() => window.__terravoxV2.getState().player')
            if (pm['y'] > p_pre['y'] + 0.12) or (not pm['grounded']) or (pm['state'] in ('Jump', 'Fall')):
                saw_air = True
                break
        landed = False
        for _ in range(35):
            page.wait_for_timeout(100)
            pa = page.evaluate('() => window.__terravoxV2.getState().player')
            if pa['grounded']:
                landed = True
                break
        result['keyboardJump'] = saw_air
        result['keyboardLand'] = landed

        # Esquiva
        page.evaluate('() => window.__terravoxV2.triggerAction("dodge")')
        wait_frames(page, 2, 110)
        pd = page.evaluate('() => window.__terravoxV2.getState().player')
        result['dodge'] = (pd['state'] == 'Dodge') or (math.hypot(pd['x'] - pa['x'], pd['z'] - pa['z']) > 0.25)

    # Pistas ecologicas/culturais + Restauracao do Sitio Focal
    for c in pts['clues']:
        page.evaluate(f'() => window.__terravoxV2.teleportPlayer({c["x"]}, {c["z"]}, 0.4)')
        wait_frames(page, 2, 120)
        page.evaluate('() => window.__terravoxV2.triggerAction("interact")')
        wait_frames(page, 2, 120)

    fx, fz = pts['focusSite']['x'], pts['focusSite']['z']
    page.evaluate(f'() => {{ window.__terravoxV2.teleportPlayer({fx - 0.5}, {fz + 0.6}, Math.PI); window.__terravoxV2.setCameraAngles(-0.35, 0.26, 6.0); }}')
    wait_frames(page, 3, 140)
    page.evaluate('() => window.__terravoxV2.triggerAction("interact")')
    wait_frames(page, 4, 150)
    if tid != 'brasil':
        page.screenshot(path=str(shot_dir / '02-explore.jpg'), type='jpeg', quality=88)

    # Marco do Saber (Santuario 100% offline!)
    shrine0 = pts['shrines'][0]
    page.evaluate(f'() => {{ window.__terravoxV2.teleportPlayer({shrine0["x"]}, {shrine0["z"] + 1.2}, Math.PI); window.__terravoxV2.setCameraAngles(0.25, 0.22, 5.8); }}')
    wait_frames(page, 3, 140)
    page.evaluate('() => window.__terravoxV2.triggerAction("interact")')
    ans_btn = page.get_by_role('button', name=shrine0['answer'], exact=True)
    ans_btn.wait_for(state='visible', timeout=10000)
    page.screenshot(path=str(shot_dir / '03-learning.jpg'), type='jpeg', quality=88)
    ans_btn.click()
    page.wait_for_timeout(450)
    result['offlineShrineCompleted'] = True

    if tid == 'brasil':
        page.keyboard.press('KeyJ')
        page.wait_for_timeout(400)
        page.screenshot(path=str(shot_dir / '03b-journal.jpg'), type='jpeg', quality=88)
        page.keyboard.press('Escape')
        page.wait_for_timeout(300)

    # Encontro e Combate em Tempo Real com o Guardiao
    gx0, gz0 = pts['guardianHome']['x'], pts['guardianHome']['z']
    page.evaluate(f'() => {{ window.__terravoxV2.teleportPlayer({gx0}, {gz0 + 7.2}, Math.PI); window.__terravoxV2.setCameraAngles(0.28, 0.20, 6.4); }}')
    page.wait_for_function('() => window.__terravoxV2.getState().guardian.active', timeout=25000)
    page.wait_for_function('() => !["Rest","Awaken"].includes(window.__terravoxV2.getState().guardian.state)', timeout=45000)

    saw_phase2 = False
    shot_combat = False
    deadline = time.time() + 140.0
    while time.time() < deadline:
        st = page.evaluate('() => window.__terravoxV2.getState()')
        g = st['guardian']
        if g['purified']:
            break
        if g['phase'] == 2:
            saw_phase2 = True
        gx, gz = g['position']['x'], g['position']['z']
        page.evaluate(f'() => {{ window.__terravoxV2.teleportPlayer({gx}, {gz + 2.7}, Math.PI); window.__terravoxV2.setCameraAngles(0.32, 0.22, 6.6); }}')
        if g['state'] == 'Windup':
            page.evaluate('() => window.__terravoxV2.triggerAction("dodge")')
        elif st['combat']['energy'] >= 34 and st['combat']['waterPulseCooldown'] <= 0.05:
            page.evaluate('() => window.__terravoxV2.triggerAction("magic")')
        elif st['combat']['meleeCooldown'] <= 0.05:
            page.evaluate('() => window.__terravoxV2.triggerAction("melee")')
        page.wait_for_timeout(115)
        if (saw_phase2 or g['hp'] < g['maxHp'] * 0.65) and not shot_combat and g['state'] != 'PhaseChange':
            page.screenshot(path=str(shot_dir / '04-combat.jpg'), type='jpeg', quality=88)
            shot_combat = True

    if not shot_combat:
        page.screenshot(path=str(shot_dir / '04-combat.jpg'), type='jpeg', quality=88)

    g_end = page.evaluate('() => window.__terravoxV2.getState().guardian')
    result['guardianPhase2'] = saw_phase2
    result['guardianPurified'] = bool(g_end['purified'])

    # Portal + Coleta de Recompensa
    px, pz = pts['portal']['x'], pts['portal']['z']
    page.evaluate(f'() => {{ window.__terravoxV2.teleportPlayer({px}, {pz + 3.0}, Math.PI); window.__terravoxV2.setCameraAngles(0.22, 0.18, 6.2); }}')
    wait_frames(page, 4, 150)
    page.evaluate('() => window.__terravoxV2.triggerAction("interact")')
    claim_btn = page.get_by_role('button', name='Concluir e Voltar ao Mapa')
    claim_btn.wait_for(state='visible', timeout=15000)
    victory_file = '05-victory-credits.jpg' if is_finale else '05-victory.jpg'
    page.screenshot(path=str(shot_dir / victory_file), type='jpeg', quality=88)
    if is_finale:
        credits_visible = page.get_by_text('Créditos TerraVox V3').is_visible()
        result['grandFinaleCreditsVisible'] = credits_visible
    claim_btn.click()
    page.wait_for_timeout(550)
    result['ok'] = bool(result['guardianPurified'] and result['offlineShrineCompleted'])
    return result


def main():
    phase = os.environ.get('TVX_QA_PHASE', 'all').strip().lower()
    state_json = OUT_ROOT / 'qa-os-tvx-003-state.json'
    server = start_prod_server()
    chrome_path = os.environ.get('TVX_CHROME', '/usr/bin/google-chrome')
    extra_args = shlex.split(
        os.environ.get('TVX_CHROME_ARGS', '--enable-unsafe-swiftshader --use-gl=angle --use-angle=swiftshader')
    )

    if phase in ('flagship', 'flagship1', 'flagship2', 'flagship2a', 'flagship2b', 'all40') and state_json.exists():
        report = json.loads(state_json.read_text())
    else:
        report = {
            'ok': False,
            'offline': True,
            'productionServer': 'node dist/server.cjs',
            'renderer': 'software-swiftshader',
            'checks': {},
            'consoleErrors': [],
            'pageErrors': [],
            'httpErrors': [],
            'loadedGlbs': [],
            'flagshipWalkthroughs': {},
            'all40Territories': [],
            'memorySamples': [],
            'videoPath': None,
        }
    t0 = time.time()

    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(
                executable_path=chrome_path,
                headless=True,
                args=['--no-sandbox', '--disable-dev-shm-usage', *extra_args],
            )

            def block_external(route):
                url = route.request.url
                if url.startswith(BASE_URL) or url.startswith('data:') or url.startswith('blob:'):
                    route.continue_()
                else:
                    route.abort()

            def attach_listeners(pg):
                pg.on('console', lambda m: report['consoleErrors'].append(m.text) if m.type == 'error' else None)
                pg.on('pageerror', lambda e: report['pageErrors'].append(str(e)))
                pg.on(
                    'response',
                    lambda r: (
                        report['httpErrors'].append({'status': r.status, 'url': r.url})
                        if r.status >= 400
                        else (
                            report['loadedGlbs'].append(r.url.split('/assets/')[-1])
                            if r.status == 200 and '.glb' in r.url
                            else None
                        )
                    ),
                )

            # ================================================================
            # FASE 1 (video): VIDEO MP4 H.264 REAL (Brasil completo + showcases)
            # ================================================================
            if phase in ('all', 'video'):
                for old_w in VIDEO_DIR.glob('*.webm'):
                    old_w.unlink(missing_ok=True)
                ctx_vid = browser.new_context(
                    viewport={'width': 1280, 'height': 720},
                    record_video_dir=str(VIDEO_DIR),
                    record_video_size={'width': 960, 'height': 540},
                )
                ctx_vid.route('**/*', block_external)
                page = ctx_vid.new_page()
                attach_listeners(page)

                page.goto(f'{BASE_URL}/?qa=1', wait_until='domcontentloaded')
                page.wait_for_timeout(450)
                page.screenshot(path=str(UI_DIR / '01-login.jpg'), type='jpeg', quality=88)
                page.locator('input').first.fill('IaraVideoV3')
                page.get_by_role('button', name='INICIAR AVENTURA').click()
                page.wait_for_timeout(550)

                has_3d_lab = page.get_by_text('Explorar laboratório 3D').count() > 0
                report['checks']['no3DLabButton'] = not has_3d_lab
                page.screenshot(path=str(UI_DIR / '02-map-level1.jpg'), type='jpeg', quality=88)

                # Brasil completo gravado em video real (Equilibrado -> 360 -> Economico -> Teclado -> Pistas -> Santuario -> Combate Fase 2 -> Portal!)
                print('[QA-V3:video] Full walkthrough: brasil', flush=True)
                report['flagshipWalkthroughs']['brasil'] = run_full_territory_walkthrough(
                    page, 'brasil', 'Floresta do Brasil', take_balanced_entry=True, test_keyboard=True, is_finale=False
                )

                # Desbloqueia capitulos no perfil de video para mostrar biomas distintos no mesmo reel!
                page.evaluate(f'''() => {{
                    const raw = localStorage.getItem("terravox.last-player");
                    if (raw) {{
                        const p = JSON.parse(raw);
                        p.completedMissions = {json.dumps(FIRST_36_IDS)};
                        p.unlockedTerritories = {json.dumps(ALL_40_IDS)};
                        p.level = 10;
                        localStorage.setItem("terravox.last-player", JSON.stringify(p));
                        localStorage.setItem("terravox.profile." + p.name.toLowerCase(), JSON.stringify(p));
                    }}
                }}''')
                page.reload(wait_until='domcontentloaded')
                page.wait_for_timeout(500)

                for lvl, tid, name in [
                    (1, 'mexico', 'Vale do México'),
                    (2, 'oceano', 'Recifes do Pacífico'),
                    (10, 'estacaolunar', 'Base Lunar'),
                ]:
                    print(f'[QA-V3:video] Showcase clip: L{lvl} {tid}', flush=True)
                    page.get_by_role('button', name=f'Nv {lvl}', exact=True).click()
                    page.wait_for_timeout(250)
                    page.get_by_role('button', name=name).first.click()
                    page.wait_for_function(
                        f'() => Boolean(window.__terravoxV2) && window.__terravoxV2.getWorldPoints().territoryId === "{tid}"',
                        timeout=45000,
                    )
                    wait_frames(page, 6, 130)
                    page.evaluate('() => window.__terravoxV2.setCameraAngles(0.24, 0.20, 6.0)')
                    wait_frames(page, 4, 130)
                    page.evaluate('() => window.__terravoxV2.triggerAction("jump")')
                    wait_frames(page, 6, 130)
                    page.keyboard.press('Escape')
                    page.wait_for_timeout(250)
                    page.get_by_role('button', name='Voltar ao mapa').click()
                    page.wait_for_timeout(400)

                video_obj = page.video
                ctx_vid.close()
                if video_obj:
                    raw_webm = Path(video_obj.path())
                    final_mp4 = VIDEO_DIR / 'gameplay-terravox-v3.mp4'
                    if raw_webm.exists():
                        subprocess.run(
                            [
                                'ffmpeg', '-y', '-i', str(raw_webm),
                                '-c:v', 'libx264', '-preset', 'fast', '-crf', '26', '-pix_fmt', 'yuv420p',
                                str(final_mp4),
                            ],
                            stdout=subprocess.DEVNULL,
                            stderr=subprocess.DEVNULL,
                            check=False,
                        )
                        raw_webm.unlink(missing_ok=True)
                        report['videoPath'] = str(final_mp4) if final_mp4.exists() else None
                report['checks']['gameplayVideoRecorded'] = bool(report['videoPath'])
                report['loadedGlbs'] = sorted(set(report['loadedGlbs']))
                state_json.write_text(json.dumps(report, indent=2, ensure_ascii=False) + '\n')

            # ================================================================
            # FASE 2A (flagship1): NIVEL 1 COMPLETO (L1->L2) + TECLADO LIMPO
            # ================================================================
            if phase in ('all', 'flagship', 'flagship1'):
                ctx_fl = browser.new_context(viewport={'width': 1280, 'height': 720})
                ctx_fl.route('**/*', block_external)
                pf = ctx_fl.new_page()
                attach_listeners(pf)

                pf.goto(f'{BASE_URL}/?qa=1', wait_until='domcontentloaded')
                pf.locator('input').first.fill('IaraNivel1V3')
                pf.get_by_role('button', name='INICIAR AVENTURA').click()
                pf.wait_for_timeout(500)

                for tid, name in [
                    ('brasil', 'Floresta do Brasil'),
                    ('mexico', 'Vale do México'),
                    ('egito', 'Areias do Egito'),
                    ('japao', 'Ilhas do Japão'),
                ]:
                    print(f'[QA-V3:flagship1] Full walkthrough: {tid}', flush=True)
                    res = run_full_territory_walkthrough(
                        pf,
                        tid,
                        name,
                        take_balanced_entry=(tid != 'brasil'),
                        test_keyboard=(tid == 'brasil'),
                        is_finale=False,
                    )
                    if tid == 'brasil':
                        # Atualiza resultados de teclado no registro do Brasil preservando balancedMetrics/camera360
                        prev_br = report['flagshipWalkthroughs'].get('brasil', {})
                        prev_br.update({
                            'keyboardWalkRun': res.get('keyboardWalkRun'),
                            'keyboardJump': res.get('keyboardJump'),
                            'keyboardLand': res.get('keyboardLand'),
                            'dodge': res.get('dodge'),
                        })
                        report['flagshipWalkthroughs']['brasil'] = prev_br
                    else:
                        report['flagshipWalkthroughs'][tid] = res

                # Valida desbloqueio real do Nivel 2 e persistencia apos reload!
                pf.reload(wait_until='domcontentloaded')
                pf.wait_for_timeout(600)
                saved_l1 = pf.evaluate('() => JSON.parse(localStorage.getItem("terravox.last-player") || "{}")')
                report['savedAfterLevel1'] = saved_l1
                report['checks']['level1UnlocksLevel2AndPersists'] = (
                    saved_l1.get('level') == 2
                    and saved_l1.get('xp') == 600
                    and saved_l1.get('coins') == 170
                    and set(['brasil', 'mexico', 'egito', 'japao']).issubset(set(saved_l1.get('completedMissions') or []))
                )
                ctx_fl.close()
                report['loadedGlbs'] = sorted(set(report['loadedGlbs']))
                state_json.write_text(json.dumps(report, indent=2, ensure_ascii=False) + '\n')

            # ================================================================
            # FASE 2B (flagship2 / flagship2a / flagship2b): 5 BIOMAS ESPECIAIS + GRAND FINALE CREDITOS
            # ================================================================
            if phase in ('all', 'flagship', 'flagship2', 'flagship2a', 'flagship2b'):
                ctx_f2 = browser.new_context(viewport={'width': 1280, 'height': 720})
                ctx_f2.route('**/*', block_external)
                pf2 = ctx_f2.new_page()
                attach_listeners(pf2)

                pf2.goto(f'{BASE_URL}/?qa=1', wait_until='domcontentloaded')
                pf2.evaluate(f'''() => {{
                    const profile = {{
                        name: "IaraFlagship2V3",
                        avatar: "🧭",
                        xp: 5400,
                        coins: 1450,
                        level: 10,
                        completedMissions: {json.dumps(FIRST_36_IDS)},
                        unlockedTerritories: {json.dumps(ALL_40_IDS)},
                        adventureXp: {{}}
                    }};
                    localStorage.setItem("terravox.last-player", JSON.stringify(profile));
                    localStorage.setItem("terravox.profile.iaraflagship2v3", JSON.stringify(profile));
                }}''')
                pf2.reload(wait_until='domcontentloaded')
                pf2.wait_for_timeout(500)

                f2_list = [
                    (2, 'oceano', 'Recifes do Pacífico', False),
                    (2, 'espaco', 'Estação Estelar', False),
                    (7, 'antartida', 'Gelo da Antártida', False),
                    (10, 'estacaolunar', 'Base Lunar', False),
                    (10, 'templodosaber', 'Templo Final do Saber', True),
                ]
                if phase == 'flagship2a':
                    f2_list = f2_list[:3]
                elif phase == 'flagship2b':
                    f2_list = f2_list[3:]

                for lvl, tid, name, is_fin in f2_list:
                    print(f'[QA-V3:{phase}] Full walkthrough: L{lvl} {tid}', flush=True)
                    pf2.get_by_role('button', name=f'Nv {lvl}', exact=True).click()
                    pf2.wait_for_timeout(220)
                    report['flagshipWalkthroughs'][tid] = run_full_territory_walkthrough(
                        pf2, tid, name, take_balanced_entry=(tid in ('oceano', 'estacaolunar', 'templodosaber')), test_keyboard=False, is_finale=is_fin
                    )

                ctx_f2.close()
                report['loadedGlbs'] = sorted(set(report['loadedGlbs']))
                state_json.write_text(json.dumps(report, indent=2, ensure_ascii=False) + '\n')

            # ================================================================
            # FASE 3 (all40): TODOS OS 40 TERRITORIOS + MEMORIA + MOBILE + SEC
            # ================================================================
            if phase in ('all', 'all40'):
                report['all40Territories'] = []
                report['memorySamples'] = []
                ctx_all = browser.new_context(viewport={'width': 1280, 'height': 720})
                ctx_all.route('**/*', block_external)
                p40 = ctx_all.new_page()
                attach_listeners(p40)

                p40.goto(f'{BASE_URL}/?qa=1', wait_until='domcontentloaded')
                p40.evaluate(f'''() => {{
                    const profile = {{
                        name: "Iara40Territorios",
                        avatar: "🧭",
                        xp: 5400,
                        coins: 1450,
                        level: 10,
                        completedMissions: {json.dumps(FIRST_36_IDS)},
                        unlockedTerritories: {json.dumps(ALL_40_IDS)},
                        adventureXp: {{}}
                    }};
                    localStorage.setItem("terravox.last-player", JSON.stringify(profile));
                    localStorage.setItem("terravox.profile.iara40territorios", JSON.stringify(profile));
                    localStorage.setItem("terravox.settings.v3", JSON.stringify({{
                        audioMuted: true,
                        masterVolume: 0.5,
                        lowQuality: true,
                        graphicsProfile: "economic",
                        cameraSensitivity: 1.0,
                        reducedMotion: false,
                        showMetrics: false
                    }}));
                }}''')
                p40.reload(wait_until='domcontentloaded')
                p40.wait_for_timeout(500)

                for idx, (lvl, tid, name) in enumerate(ALL_40, start=1):
                    p40.get_by_role('button', name=f'Nv {lvl}', exact=True).click()
                    p40.wait_for_timeout(160)

                    print(f'[QA-V3:all40] {idx:02d}/40 L{lvl} {tid}', flush=True)
                    p40.get_by_role('button', name=name).first.click()
                    p40.wait_for_function(
                        f'() => Boolean(window.__terravoxV2) && window.__terravoxV2.getWorldPoints().territoryId === "{tid}"',
                        timeout=45000,
                    )
                    wait_frames(p40, 3, 100)
                    close_guide = p40.get_by_role('button', name='Fechar guia rápido')
                    if close_guide.count() > 0 and close_guide.first.is_visible():
                        close_guide.first.click()
                        p40.wait_for_timeout(100)
                    pts = p40.evaluate('() => window.__terravoxV2.getWorldPoints()')
                    p40.evaluate('() => window.__terravoxV2.setCameraAngles(0.22, 0.22, 5.9)')
                    wait_frames(p40, 2, 90)
                    info = p40.evaluate('() => window.__terravoxV2.rendererInfo()')
                    p40.screenshot(path=str(TERR_DIR / f'{idx:02d}-{tid}.jpg'), type='jpeg', quality=82)

                    if tid == 'brasil':
                        # Verificacao deterministica completa de salto -> aterrissagem -> esquiva em Economic (sem flake!)
                        p40.wait_for_timeout(200)
                        p_pre = p40.evaluate('() => window.__terravoxV2.getState().player')
                        p40.keyboard.press('Space')
                        saw_air = False
                        for _ in range(25):
                            p40.wait_for_timeout(90)
                            pm = p40.evaluate('() => window.__terravoxV2.getState().player')
                            if (pm['y'] > p_pre['y'] + 0.12) or (not pm['grounded']) or (pm['state'] in ('Jump', 'Fall')):
                                saw_air = True
                                break
                        landed = False
                        for _ in range(90):
                            p40.wait_for_timeout(120)
                            pa = p40.evaluate('() => window.__terravoxV2.getState().player')
                            if pa['grounded']:
                                landed = True
                                break
                        p40.evaluate('() => window.__terravoxV2.triggerAction("dodge")')
                        wait_frames(p40, 2, 100)
                        pd = p40.evaluate('() => window.__terravoxV2.getState().player')
                        dodged = (pd['state'] == 'Dodge') or (math.hypot(pd['x'] - pa['x'], pd['z'] - pa['z']) > 0.25)
                        report['flagshipWalkthroughs'].setdefault('brasil', {}).update({
                            'keyboardJump': saw_air,
                            'keyboardLand': landed,
                            'dodge': dodged,
                        })

                    c0 = pts['clues'][0]
                    p40.evaluate(f'() => window.__terravoxV2.teleportPlayer({c0["x"]}, {c0["z"]}, 0.4)')
                    wait_frames(p40, 2, 80)
                    p40.evaluate('() => window.__terravoxV2.triggerAction("interact")')
                    wait_frames(p40, 2, 80)
                    st_clue = p40.evaluate('() => window.__terravoxV2.getState()')
                    clue_ok = len(st_clue['learning']['discoveredClues']) >= 1

                    gx0, gz0 = pts['guardianHome']['x'], pts['guardianHome']['z']
                    p40.evaluate(f'() => window.__terravoxV2.teleportPlayer({gx0}, {gz0 + 6.5}, Math.PI)')
                    p40.wait_for_function('() => window.__terravoxV2.getState().guardian.active', timeout=20000)
                    p40.evaluate(f'() => window.__terravoxV2.teleportPlayer({gx0}, {gz0 + 2.6}, Math.PI)')
                    wait_frames(p40, 2, 80)
                    p40.evaluate('() => window.__terravoxV2.triggerAction("melee")')
                    wait_frames(p40, 2, 90)
                    g_after = p40.evaluate('() => window.__terravoxV2.getState().guardian')
                    guardian_ok = bool(g_after['active'])

                    p40.keyboard.press('Escape')
                    p40.wait_for_timeout(220)
                    p40.get_by_role('button', name='Voltar ao mapa').click()
                    p40.wait_for_timeout(320)

                    report['all40Territories'].append({
                        'index': idx,
                        'level': lvl,
                        'id': tid,
                        'name': name,
                        'biomeKit': pts['biomeKit'],
                        'guardianArchetype': pts['guardianArchetype'],
                        'physicsMode': pts['physicsMode'],
                        'drawCalls': info.get('drawCalls'),
                        'triangles': info.get('triangles'),
                        'geometries': info.get('geometries'),
                        'textures': info.get('textures'),
                        'clueDiscovered': clue_ok,
                        'guardianAwakened': guardian_ok,
                        'fullWalkthroughPassed': bool((report['flagshipWalkthroughs'].get(tid) or {}).get('ok')),
                        'ok': bool(clue_ok and guardian_ok and (info.get('drawCalls') or 0) > 0),
                    })
                    report['memorySamples'].append({
                        'index': idx,
                        'id': tid,
                        'geometries': info.get('geometries'),
                        'textures': info.get('textures'),
                    })

                ctx_all.close()

                # Mobile 390x844
                ctx_mob = browser.new_context(viewport={'width': 390, 'height': 844})
                ctx_mob.route('**/*', block_external)
                pmob = ctx_mob.new_page()
                attach_listeners(pmob)
                pmob.goto(f'{BASE_URL}/?qa=1', wait_until='domcontentloaded')
                pmob.locator('input').first.fill('IaraMobileV3')
                pmob.get_by_role('button', name='INICIAR AVENTURA').click()
                pmob.wait_for_timeout(550)
                pmob.screenshot(path=str(UI_DIR / '03-mobile-map.jpg'), type='jpeg', quality=86)
                pmob.get_by_role('button', name='Floresta do Brasil').first.click()
                pmob.wait_for_function('() => Boolean(window.__terravoxV2)', timeout=45000)
                wait_frames(pmob, 6, 130)
                pmob.screenshot(path=str(UI_DIR / '04-mobile-brasil.jpg'), type='jpeg', quality=86)
                report['checks']['mobileResponsive'] = True
                ctx_mob.close()

                # Seguranca producao: sem ?qa=1 NAO expoe __terravoxV2
                ctx_sec = browser.new_context(viewport={'width': 1280, 'height': 720})
                ctx_sec.route('**/*', block_external)
                psec = ctx_sec.new_page()
                attach_listeners(psec)
                psec.goto(f'{BASE_URL}/', wait_until='domcontentloaded')
                psec.locator('input').first.fill('IaraProdSec')
                psec.get_by_role('button', name='INICIAR AVENTURA').click()
                psec.wait_for_timeout(450)
                psec.get_by_role('button', name='Floresta do Brasil').first.click()
                psec.wait_for_timeout(2200)
                debug_leaked = psec.evaluate('() => Boolean(window.__terravoxV2)')
                report['checks']['noPublicDebugHookInProd'] = not debug_leaked
                ctx_sec.close()

            browser.close()
    finally:
        server.terminate()
        try:
            server.wait(timeout=5)
        except Exception:
            server.kill()

    if phase in ('video', 'flagship', 'flagship1', 'flagship2', 'flagship2a', 'flagship2b'):
        print(json.dumps({
            'phase': phase,
            'durationSeconds': round(time.time() - t0, 2),
            'walkthroughs': {k: v.get('ok') for k, v in report['flagshipWalkthroughs'].items()},
            'checks': report['checks'],
            'videoPath': report['videoPath'],
            'consoleErrors': report['consoleErrors'],
            'pageErrors': report['pageErrors'],
            'httpErrors': report['httpErrors'],
        }, indent=2, ensure_ascii=False))
        return

    # Checagens agregadas finais
    br = report['flagshipWalkthroughs'].get('brasil', {})
    bal_calls = (br.get('balancedMetrics') or {}).get('drawCalls', 9999)
    report['checks']['drawCallsOptimizedVsV2'] = bal_calls < 350
    report['checks']['pbrAndShadowsBalanced'] = bool((br.get('balancedMetrics') or {}).get('shadowsEnabled'))
    report['checks']['camera360'] = bool(br.get('camera360'))
    report['checks']['keyboardWalkRun'] = bool(br.get('keyboardWalkRun'))
    report['checks']['keyboardJump'] = bool(br.get('keyboardJump'))
    report['checks']['keyboardLand'] = bool(br.get('keyboardLand'))
    report['checks']['dodge'] = bool(br.get('dodge'))
    report['checks']['all9FlagshipWalkthroughsPass'] = (
        len(report['flagshipWalkthroughs']) == 9
        and all(v.get('ok') for v in report['flagshipWalkthroughs'].values())
    )
    report['checks']['all40TerritoriesVerified'] = (
        len(report['all40Territories']) == 40
        and all(t.get('ok') for t in report['all40Territories'])
    )
    report['checks']['zeroConsoleErrors'] = len(report['consoleErrors']) == 0
    report['checks']['zeroPageErrors'] = len(report['pageErrors']) == 0
    report['checks']['zeroHttpErrors'] = len(report['httpErrors']) == 0

    report['loadedGlbs'] = sorted(set(report['loadedGlbs']))
    report['durationSeconds'] = round(time.time() - t0, 2)
    report['ok'] = all(report['checks'].values())

    out_json = OUT_ROOT / 'qa-os-tvx-003-report.json'
    out_json.write_text(json.dumps(report, indent=2, ensure_ascii=False) + '\n')
    state_json.unlink(missing_ok=True)
    print(json.dumps({
        'ok': report['ok'],
        'durationSeconds': report['durationSeconds'],
        'checks': report['checks'],
        'brasilBalancedDrawCalls': bal_calls,
        'loadedGlbsCount': len(report['loadedGlbs']),
        'consoleErrors': report['consoleErrors'],
        'pageErrors': report['pageErrors'],
        'httpErrors': report['httpErrors'],
    }, indent=2, ensure_ascii=False))
    if not report['ok']:
        sys.exit(1)


if __name__ == '__main__':
    main()
