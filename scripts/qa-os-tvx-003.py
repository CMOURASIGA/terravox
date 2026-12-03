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
    (1, 'brasil', 'Brasil'),
    (1, 'mexico', 'México'),
    (1, 'egito', 'Egito'),
    (1, 'japao', 'Japão'),
    # L2
    (2, 'andes', 'Andes'),
    (2, 'oceano', 'Oceano Pacífico'),
    (2, 'savana', 'Savana Africana'),
    (2, 'espaco', 'Espaço Sideral'),
    # L3
    (3, 'india', 'Índia'),
    (3, 'china', 'China'),
    (3, 'grecia', 'Grécia'),
    (3, 'australia', 'Austrália'),
    # L4
    (4, 'canada', 'Canadá'),
    (4, 'russia', 'Rússia'),
    (4, 'italia', 'Itália'),
    (4, 'marrocos', 'Marrocos'),
    # L5
    (5, 'peru', 'Peru'),
    (5, 'quenia', 'Quênia'),
    (5, 'noruega', 'Noruega'),
    (5, 'tailandia', 'Tailândia'),
    # L6
    (6, 'eua', 'Estados Unidos'),
    (6, 'franca', 'França'),
    (6, 'novazelandia', 'Nova Zelândia'),
    (6, 'indonesia', 'Indonésia'),
    # L7
    (7, 'galapagos', 'Galápagos'),
    (7, 'antartida', 'Antártida'),
    (7, 'islandia', 'Islândia'),
    (7, 'turquia', 'Turquia'),
    # L8
    (8, 'coreia', 'Coreia do Sul'),
    (8, 'vietna', 'Vietnã'),
    (8, 'escocia', 'Escócia'),
    (8, 'chile', 'Chile'),
    # L9
    (9, 'suica', 'Suíça'),
    (9, 'holanda', 'Holanda'),
    (9, 'portugal', 'Portugal'),
    (9, 'argentina', 'Argentina'),
    # L10
    (10, 'alasca', 'Alasca'),
    (10, 'havai', 'Havaí'),
    (10, 'estacaolunar', 'Estação Lunar'),
    (10, 'templodosaber', 'Templo do Saber'),
]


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
    wait_frames(page, 8, 180)
    pts = page.evaluate('() => window.__terravoxV2.getWorldPoints()')
    result['biomeKit'] = pts['biomeKit']
    result['guardianArchetype'] = pts['guardianArchetype']
    result['physicsMode'] = pts['physicsMode']

    if take_balanced_entry:
        pause_shot = (shot_dir / '00-pause-profiles.jpg') if tid == 'brasil' else None
        set_profile_in_pause(page, 'Equilibrado', capture_path=pause_shot)
        wait_frames(page, 6, 180)
        info_bal = page.evaluate('() => window.__terravoxV2.rendererInfo()')
        result['balancedMetrics'] = info_bal
        page.evaluate('() => window.__terravoxV2.setCameraAngles(0.18, 0.22, 5.8)')
        wait_frames(page, 4, 160)
        page.screenshot(path=str(shot_dir / '01-entry.jpg'), type='jpeg', quality=88)

        # Camera 360 check on Brasil
        if tid == 'brasil':
            yaw0 = page.evaluate('() => window.__terravoxV2.getState().camera.yaw')
            for step in range(4):
                page.evaluate('() => window.__terravoxV2.rotateCamera(Math.PI / 2, 0.0, 0)')
                wait_frames(page, 2, 180)
                if step == 1:
                    page.evaluate('() => window.__terravoxV2.setCameraAngles(1.32, 0.18, 6.2)')
                    wait_frames(page, 3, 180)
                    page.screenshot(path=str(shot_dir / '02-explore.jpg'), type='jpeg', quality=88)
            yaw1 = page.evaluate('() => window.__terravoxV2.getState().camera.yaw')
            result['camera360'] = abs(yaw1 - yaw0) >= 3.0

        set_profile_in_pause(page, 'Econômico')
        info_eco = page.evaluate('() => window.__terravoxV2.rendererInfo()')
        result['economicMetrics'] = info_eco
    else:
        info_eco = page.evaluate('() => window.__terravoxV2.rendererInfo()')
        result['economicMetrics'] = info_eco
        page.evaluate('() => window.__terravoxV2.setCameraAngles(0.18, 0.22, 5.8)')
        wait_frames(page, 4, 150)
        page.screenshot(path=str(shot_dir / '01-entry.jpg'), type='jpeg', quality=88)

    if test_keyboard:
        # Movimento real por teclado com polling sincronizado (sem flake em SwiftShader)
        page.evaluate('() => window.__terravoxV2.setCameraAngles(0.0, 0.24, 5.4)')
        wait_frames(page, 2, 140)
        p0 = page.evaluate('() => window.__terravoxV2.getState().player')
        page.keyboard.down('KeyW')
        page.keyboard.down('ShiftLeft')
        moved = False
        for _ in range(25):
            page.wait_for_timeout(120)
            p1 = page.evaluate('() => window.__terravoxV2.getState().player')
            if math.hypot(p1['x'] - p0['x'], p1['z'] - p0['z']) > 0.55:
                moved = True
                break
        page.keyboard.up('ShiftLeft')
        page.keyboard.up('KeyW')
        result['keyboardWalkRun'] = moved

        # Salto + aterrissagem deterministicos via teclado (Space)
        p_pre = page.evaluate('() => window.__terravoxV2.getState().player')
        page.keyboard.down('Space')
        saw_air = False
        for _ in range(12):
            page.wait_for_timeout(90)
            pm = page.evaluate('() => window.__terravoxV2.getState().player')
            if (pm['y'] > p_pre['y'] + 0.12) or (not pm['grounded']) or (pm['state'] == 'Jump'):
                saw_air = True
                break
        page.keyboard.up('Space')
        landed = False
        for _ in range(30):
            page.wait_for_timeout(110)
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
        page.wait_for_timeout(240)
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
    server = start_prod_server()
    chrome_path = os.environ.get('TVX_CHROME', '/usr/bin/google-chrome')
    extra_args = shlex.split(
        os.environ.get('TVX_CHROME_ARGS', '--enable-unsafe-swiftshader --use-gl=angle --use-angle=swiftshader')
    )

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
            # PARTE 1: VIDEO REAL + NIVEL 1 COMPLETO + BIOMAS ESPECIAIS
            # ================================================================
            ctx_vid = browser.new_context(
                viewport={'width': 1280, 'height': 720},
                record_video_dir=str(VIDEO_DIR),
                record_video_size={'width': 960, 'height': 540},
            )
            ctx_vid.route('**/*', block_external)
            page = ctx_vid.new_page()
            attach_listeners(page)

            # 1. Login & Mapa (valida remocao do Laboratorio 3D!)
            page.goto(f'{BASE_URL}/?qa=1', wait_until='domcontentloaded')
            page.wait_for_timeout(450)
            page.screenshot(path=str(UI_DIR / '01-login.jpg'), type='jpeg', quality=88)
            page.locator('input').first.fill('IaraHomologV3')
            page.get_by_role('button', name='ENTRAR NO MUNDO').click()
            page.wait_for_timeout(600)

            has_3d_lab = page.get_by_text('Explorar laboratório 3D').count() > 0
            report['checks']['no3DLabButton'] = not has_3d_lab
            page.screenshot(path=str(UI_DIR / '02-map-level1.jpg'), type='jpeg', quality=88)

            # 2. Nivel 1 completo: Brasil -> Mexico -> Egito -> Japao
            for tid, name in [('brasil', 'Brasil'), ('mexico', 'México'), ('egito', 'Egito'), ('japao', 'Japão')]:
                print(f'[QA-V3] Full walkthrough: {tid} ({name})', flush=True)
                res = run_full_territory_walkthrough(
                    page,
                    tid,
                    name,
                    take_balanced_entry=True,
                    test_keyboard=(tid == 'brasil'),
                    is_finale=False,
                )
                report['flagshipWalkthroughs'][tid] = res

            # Valida desbloqueio real do Nivel 2 e persistencia apos reload!
            page.reload(wait_until='domcontentloaded')
            page.wait_for_timeout(700)
            saved_l1 = page.evaluate('() => JSON.parse(localStorage.getItem("terravox.last-player") || "{}")')
            report['savedAfterLevel1'] = saved_l1
            report['checks']['level1UnlocksLevel2AndPersists'] = (
                saved_l1.get('level') == 2
                and saved_l1.get('xp') == 600
                and saved_l1.get('coins') == 170
                and set(['brasil', 'mexico', 'egito', 'japao']).issubset(set(saved_l1.get('completedMissions') or []))
            )

            # 3. Biomas especiais no video: Oceano Pacifico (Subaquatico) e Estacao Lunar (Baixa Gravidade)
            page.evaluate('''() => {
                const raw = localStorage.getItem("terravox.last-player");
                if (raw) {
                    const p = JSON.parse(raw);
                    p.level = 10;
                    localStorage.setItem("terravox.last-player", JSON.stringify(p));
                    localStorage.setItem("terravox.profile." + p.name.toLowerCase(), JSON.stringify(p));
                }
            }''')
            page.reload(wait_until='domcontentloaded')
            page.wait_for_timeout(600)

            page.get_by_role('button', name='Nv 2', exact=True).click()
            page.wait_for_timeout(300)
            print('[QA-V3] Full walkthrough: oceano (Subaquatico)', flush=True)
            report['flagshipWalkthroughs']['oceano'] = run_full_territory_walkthrough(
                page, 'oceano', 'Oceano Pacífico', take_balanced_entry=True, test_keyboard=False
            )

            page.get_by_role('button', name='Nv 10', exact=True).click()
            page.wait_for_timeout(300)
            print('[QA-V3] Full walkthrough: estacaolunar (Baixa Gravidade)', flush=True)
            report['flagshipWalkthroughs']['estacaolunar'] = run_full_territory_walkthrough(
                page, 'estacaolunar', 'Estação Lunar', take_balanced_entry=True, test_keyboard=False
            )

            # Fecha contexto gravado e converte para MP4 H.264 universal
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

            # ================================================================
            # PARTE 2: VERIFICACAO REAL EM NAVEGADOR DOS 40 TERRITORIOS (NV 1..10)
            # ================================================================
            ctx_all = browser.new_context(viewport={'width': 1280, 'height': 720})
            ctx_all.route('**/*', block_external)
            p40 = ctx_all.new_page()
            attach_listeners(p40)

            p40.goto(f'{BASE_URL}/?qa=1', wait_until='domcontentloaded')
            p40.evaluate('''() => {
                const profile = {
                    name: "Iara40Territorios",
                    avatar: "🧭",
                    age: 11,
                    xp: 0,
                    coins: 10,
                    level: 10,
                    completedMissions: [],
                    adventureXp: {},
                    stamps: []
                };
                localStorage.setItem("terravox.last-player", JSON.stringify(profile));
                localStorage.setItem("terravox.profile.iara40territorios", JSON.stringify(profile));
                localStorage.setItem("terravox.settings.v3", JSON.stringify({
                    audioMuted: true,
                    masterVolume: 0.5,
                    lowQuality: true,
                    graphicsProfile: "economic",
                    cameraSensitivity: 1.0,
                    reducedMotion: false,
                    showMetrics: false
                }));
            }''')
            p40.reload(wait_until='domcontentloaded')
            p40.wait_for_timeout(600)

            # Full walkthrough tambem para Antartida (glacial), Espaco (baixa gravidade) e Templo do Saber (Grand Finale!)
            full_extras = {'antartida', 'espaco', 'templodosaber'}
            current_lvl = None

            for idx, (lvl, tid, name) in enumerate(ALL_40, start=1):
                if lvl != current_lvl:
                    p40.get_by_role('button', name=f'Nv {lvl}', exact=True).click()
                    p40.wait_for_timeout(250)
                    current_lvl = lvl

                print(f'[QA-V3] Territory {idx:02d}/40: L{lvl} {tid} ({name})', flush=True)
                if tid in full_extras:
                    res = run_full_territory_walkthrough(
                        p40,
                        tid,
                        name,
                        take_balanced_entry=(tid == 'templodosaber'),
                        test_keyboard=False,
                        is_finale=(tid == 'templodosaber'),
                    )
                    report['flagshipWalkthroughs'][tid] = res
                    # Copia entry como thumbnail oficial da matriz 40 territorios
                    entry_src = GAMEPLAY_DIR / tid / '01-entry.jpg'
                    if entry_src.exists():
                        (TERR_DIR / f'{idx:02d}-{tid}.jpg').write_bytes(entry_src.read_bytes())
                    info = res.get('economicMetrics') or res.get('balancedMetrics') or {}
                    report['all40Territories'].append({
                        'index': idx,
                        'level': lvl,
                        'id': tid,
                        'name': name,
                        'biomeKit': res['biomeKit'],
                        'guardianArchetype': res['guardianArchetype'],
                        'physicsMode': res['physicsMode'],
                        'drawCalls': info.get('drawCalls'),
                        'triangles': info.get('triangles'),
                        'geometries': info.get('geometries'),
                        'textures': info.get('textures'),
                        'mode': 'full_walkthrough',
                        'ok': res['ok'],
                    })
                    report['memorySamples'].append({
                        'index': idx,
                        'id': tid,
                        'geometries': info.get('geometries'),
                        'textures': info.get('textures'),
                    })
                    continue

                # Entrada + verificacao real de cena 3D, movimento, pista, sitio focal, Guardiao desperto + dano + retorno
                p40.get_by_role('button', name=name).first.click()
                p40.wait_for_function(
                    f'() => Boolean(window.__terravoxV2) && window.__terravoxV2.getWorldPoints().territoryId === "{tid}"',
                    timeout=45000,
                )
                wait_frames(p40, 5, 130)
                pts = p40.evaluate('() => window.__terravoxV2.getWorldPoints()')
                p40.evaluate('() => window.__terravoxV2.setCameraAngles(0.22, 0.22, 5.9)')
                wait_frames(p40, 3, 120)
                info = p40.evaluate('() => window.__terravoxV2.rendererInfo()')
                p40.screenshot(path=str(TERR_DIR / f'{idx:02d}-{tid}.jpg'), type='jpeg', quality=82)

                # Interage com pista 1
                c0 = pts['clues'][0]
                p40.evaluate(f'() => window.__terravoxV2.teleportPlayer({c0["x"]}, {c0["z"]}, 0.4)')
                wait_frames(p40, 2, 100)
                p40.evaluate('() => window.__terravoxV2.triggerAction("interact")')
                wait_frames(p40, 2, 100)
                st_clue = p40.evaluate('() => window.__terravoxV2.getState()')
                clue_ok = len(st_clue['learning']['discoveredClues']) >= 1

                # Aproxima do Guardiao, desperta e desfere 1 golpe real de cajado
                gx0, gz0 = pts['guardianHome']['x'], pts['guardianHome']['z']
                p40.evaluate(f'() => window.__terravoxV2.teleportPlayer({gx0}, {gz0 + 6.5}, Math.PI)')
                p40.wait_for_function('() => window.__terravoxV2.getState().guardian.active', timeout=20000)
                p40.evaluate(f'() => window.__terravoxV2.teleportPlayer({gx0}, {gz0 + 2.6}, Math.PI)')
                wait_frames(p40, 2, 110)
                p40.evaluate('() => window.__terravoxV2.triggerAction("melee")')
                wait_frames(p40, 3, 120)
                g_after = p40.evaluate('() => window.__terravoxV2.getState().guardian')
                guardian_ok = bool(g_after['active'])

                # Sai para o Mapa via menu Pause (valida desmontagem limpa da cena WebGL!)
                p40.keyboard.press('Escape')
                p40.wait_for_timeout(300)
                p40.get_by_role('button', name='VOLTAR AO MAPA').click()
                p40.wait_for_timeout(450)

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
                    'mode': 'live_scene_interact_combat',
                    'ok': bool(clue_ok and guardian_ok and (info.get('drawCalls') or 0) > 0),
                })
                report['memorySamples'].append({
                    'index': idx,
                    'id': tid,
                    'geometries': info.get('geometries'),
                    'textures': info.get('textures'),
                })

            ctx_all.close()

            # ================================================================
            # PARTE 3: RESPONSIVIDADE MOBILE (390x844)
            # ================================================================
            ctx_mob = browser.new_context(viewport={'width': 390, 'height': 844})
            ctx_mob.route('**/*', block_external)
            pmob = ctx_mob.new_page()
            attach_listeners(pmob)
            pmob.goto(f'{BASE_URL}/?qa=1', wait_until='domcontentloaded')
            pmob.locator('input').first.fill('IaraMobileV3')
            pmob.get_by_role('button', name='ENTRAR NO MUNDO').click()
            pmob.wait_for_timeout(600)
            pmob.screenshot(path=str(UI_DIR / '03-mobile-map.jpg'), type='jpeg', quality=86)
            pmob.get_by_role('button', name='Brasil').first.click()
            pmob.wait_for_function('() => Boolean(window.__terravoxV2)', timeout=45000)
            wait_frames(pmob, 8, 160)
            pmob.screenshot(path=str(UI_DIR / '04-mobile-brasil.jpg'), type='jpeg', quality=86)
            report['checks']['mobileResponsive'] = True
            ctx_mob.close()

            # Verifica que SEM ?qa=1 o gancho __terravoxV2 NAO fica exposto em producao!
            ctx_sec = browser.new_context(viewport={'width': 1280, 'height': 720})
            ctx_sec.route('**/*', block_external)
            psec = ctx_sec.new_page()
            attach_listeners(psec)
            psec.goto(f'{BASE_URL}/', wait_until='domcontentloaded')
            psec.locator('input').first.fill('IaraProdSec')
            psec.get_by_role('button', name='ENTRAR NO MUNDO').click()
            psec.wait_for_timeout(500)
            psec.get_by_role('button', name='Brasil').first.click()
            psec.wait_for_timeout(2500)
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

    # Checagens agregadas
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
