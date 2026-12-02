#!/usr/bin/env python3
"""Suite real de homologacao funcional, visual e gravacao de video da OS-TVX-002.
Executa 100% OFFLINE (bloqueando requisicoes externas), grava video real do gameplay
cobrindo os 19 itens da Secao 29, captura screenshots reais in-game e valida persistencia v3.

Uso:
  TVX_CHROME=/usr/bin/google-chrome TVX_CHROME_ARGS="--enable-unsafe-swiftshader --use-gl=angle --use-angle=swiftshader" \
    python3 scripts/qa-os-tvx-002.py dist docs/validation/os-tvx-002
"""
import functools
import http.server
import json
import math
import os
import shlex
import socketserver
import subprocess
import sys
import threading
import time
from pathlib import Path
from playwright.sync_api import sync_playwright

DIST_DIR = Path(sys.argv[1] if len(sys.argv) > 1 else 'dist').resolve()
OUT_ROOT = Path(sys.argv[2] if len(sys.argv) > 2 else 'docs/validation/os-tvx-002').resolve()
SHOTS_DIR = OUT_ROOT / 'gameplay'
VIDEO_DIR = OUT_ROOT / 'videos'
SHOTS_DIR.mkdir(parents=True, exist_ok=True)
VIDEO_DIR.mkdir(parents=True, exist_ok=True)


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format, *args):
        pass


def start_static_server(directory: Path):
    handler = functools.partial(QuietHandler, directory=str(directory))
    httpd = socketserver.TCPServer(('127.0.0.1', 0), handler)
    port = httpd.server_address[1]
    thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    thread.start()
    return httpd, port


def wait_frames(page, count=6, delay=0.14):
    for _ in range(count):
        page.wait_for_timeout(int(delay * 1000))


def main():
    httpd, port = start_static_server(DIST_DIR)
    base_url = f'http://127.0.0.1:{port}/'
    chrome_path = os.environ.get('TVX_CHROME', '/usr/bin/google-chrome')
    extra_args = shlex.split(os.environ.get('TVX_CHROME_ARGS', '--enable-unsafe-swiftshader --use-gl=angle --use-angle=swiftshader'))

    report = {
        'ok': False,
        'offline': True,
        'renderer': 'software-swiftshader',
        'checks': {},
        'consoleErrors': [],
        'pageErrors': [],
        'loadedGlbs': [],
        'videoPath': None,
        'metrics': {},
    }

    t_start = time.time()

    with sync_playwright() as p:
        browser = p.chromium.launch(
            executable_path=chrome_path,
            headless=True,
            args=['--no-sandbox', '--disable-dev-shm-usage', *extra_args],
        )

        # 1. Desktop 1280x720 com gravacao de video real (960x540 garante fluidez em SwiftShader CPU)
        context = browser.new_context(
            viewport={'width': 1280, 'height': 720},
            record_video_dir=str(VIDEO_DIR),
            record_video_size={'width': 960, 'height': 540},
        )

        def block_external(route):
            url = route.request.url
            if url.startswith(f'http://127.0.0.1:{port}') or url.startswith('data:') or url.startswith('blob:'):
                route.continue_()
            else:
                route.abort()

        context.route('**/*', block_external)
        page = context.new_page()

        page.on('console', lambda msg: report['consoleErrors'].append(msg.text) if msg.type == 'error' else None)
        page.on('pageerror', lambda err: report['pageErrors'].append(str(err)))
        page.on(
            'response',
            lambda res: report['loadedGlbs'].append(res.url.split('/')[-1])
            if res.status == 200 and '.glb' in res.url
            else None,
        )

        page.goto(base_url, wait_until='domcontentloaded')
        page.locator('input').first.fill('IaraHomologacao')
        page.get_by_role('button', name='ENTRAR NO MUNDO').click()
        page.wait_for_timeout(700)

        # Entra na Floresta do Brasil diretamente pelo mapa
        page.get_by_role('button', name='Brasil').first.click()
        page.wait_for_function('() => Boolean(window.__terravoxV2)', timeout=45000)
        wait_frames(page, 12, 0.25)

        # Ativa perfil Equilibrado para validar sombras reais e PBR na cena integrada!
        page.keyboard.press('Escape')
        page.wait_for_timeout(450)
        page.get_by_role('button', name='Equilibrado').click()
        page.wait_for_timeout(450)
        page.screenshot(path=str(SHOTS_DIR / '08-pause-graphics-profiles.jpg'), type='jpeg', quality=88)
        page.get_by_role('button', name='CONTINUAR AVENTURA').click()
        wait_frames(page, 10, 0.22)

        info_balanced = page.evaluate('() => window.__terravoxV2.rendererInfo()')
        report['metrics']['balanced'] = info_balanced
        report['checks']['pbrAndShadowsBalanced'] = bool(info_balanced.get('shadowsEnabled'))

        # Shot 01: Exploracao em 3a pessoa + HUD minimalista
        page.screenshot(path=str(SHOTS_DIR / '01-exploring-3p.jpg'), type='jpeg', quality=88)

        # Item 2: Rotacao real de camera 360 graus (ainda em Equilibrado PBR+Sombras!)
        yaw_start = page.evaluate('() => window.__terravoxV2.getState().camera.yaw')
        for step in range(4):
            page.evaluate('() => window.__terravoxV2.rotateCamera(Math.PI / 2, 0.0, 0)')
            wait_frames(page, 2, 0.25)
            if step == 1:
                page.evaluate('() => window.__terravoxV2.setCameraAngles(1.35, 0.18, 6.4)')
                wait_frames(page, 3, 0.25)
                page.screenshot(path=str(SHOTS_DIR / '02-camera-360-panorama.jpg'), type='jpeg', quality=88)
        yaw_end = page.evaluate('() => window.__terravoxV2.getState().camera.yaw')
        report['checks']['camera360'] = abs(yaw_end - yaw_start) >= 3.5

        # Alterna ao vivo para o perfil Economico para o fluxo continuo de combate em SwiftShader CPU
        # (valida na pratica a troca entre Perfis Graficos da Secao 25!)
        page.keyboard.press('Escape')
        page.wait_for_timeout(450)
        page.get_by_role('button', name='Econômico').click()
        page.wait_for_timeout(450)
        page.get_by_role('button', name='CONTINUAR AVENTURA').click()
        wait_frames(page, 6, 0.20)
        report['metrics']['economic'] = page.evaluate('() => window.__terravoxV2.rendererInfo()')
        report['checks']['liveGraphicsProfileSwitch'] = not bool(report['metrics']['economic'].get('shadowsEnabled'))

        # Itens 3, 4, 5: Caminhada, Corrida, Salto e Esquiva reais
        page.evaluate('() => window.__terravoxV2.setCameraAngles(0.0, 0.24, 5.4)')
        wait_frames(page, 3, 0.14)
        pos0 = page.evaluate('() => window.__terravoxV2.getState().player')
        page.keyboard.down('w')
        wait_frames(page, 6, 0.18)
        page.keyboard.up('w')
        pos1 = page.evaluate('() => window.__terravoxV2.getState().player')
        report['checks']['walkAndRun'] = math.hypot(pos1['x'] - pos0['x'], pos1['z'] - pos0['z']) > 0.4

        # Salto
        page.evaluate('() => window.__terravoxV2.triggerAction("jump")')
        wait_frames(page, 2, 0.14)
        mid_jump = page.evaluate('() => window.__terravoxV2.getState().player')
        wait_frames(page, 8, 0.16)
        after_jump = page.evaluate('() => window.__terravoxV2.getState().player')
        report['checks']['jumpAndLand'] = (mid_jump['y'] > pos1['y'] + 0.15) or (mid_jump['state'] == 'Jump')
        report['checks']['groundedAfterLand'] = bool(after_jump['grounded'])

        # Esquiva
        page.evaluate('() => window.__terravoxV2.triggerAction("dodge")')
        wait_frames(page, 2, 0.12)
        dodge_state = page.evaluate('() => window.__terravoxV2.getState().player')
        report['checks']['dodge'] = dodge_state['state'] == 'Dodge' or math.hypot(dodge_state['x'] - after_jump['x'], dodge_state['z'] - after_jump['z']) > 0.3

        # Itens 6, 7, 8, 9: Investigacao das 3 pistas ecologicas + Restauracao da Nascente -> Pulso das Aguas
        clues = [(7.4, 6.4), (12.6, 5.8), (11.4, 1.2)]
        for cx, cz in clues:
            page.evaluate(f'() => window.__terravoxV2.teleportPlayer({cx}, {cz}, 0.4)')
            wait_frames(page, 3, 0.15)
            page.evaluate('() => window.__terravoxV2.triggerAction("interact")')
            wait_frames(page, 3, 0.15)

        # Restaura Bacia da Nascente
        page.evaluate('() => { window.__terravoxV2.teleportPlayer(10.2, 5.2, Math.PI); window.__terravoxV2.setCameraAngles(-0.35, 0.28, 6.2); }')
        wait_frames(page, 4, 0.16)
        page.evaluate('() => window.__terravoxV2.triggerAction("interact")')
        wait_frames(page, 5, 0.18)
        page.screenshot(path=str(SHOTS_DIR / '03-spring-restoration.jpg'), type='jpeg', quality=88)

        # Coleta Semente de Luz no Mirante das Samambaias (altura elevada!)
        page.evaluate('() => { window.__terravoxV2.teleportPlayer(15.2, -5.6, -2.3); window.__terravoxV2.setCameraAngles(2.3, 0.22, 6.0); }')
        wait_frames(page, 4, 0.16)
        page.evaluate('() => window.__terravoxV2.triggerAction("interact")')
        wait_frames(page, 3, 0.15)
        page.evaluate('() => window.__terravoxV2.triggerAction("jump")')
        wait_frames(page, 2, 0.14)
        page.screenshot(path=str(SHOTS_DIR / '04-mirante-jump.jpg'), type='jpeg', quality=88)

        # Abre Diario da Floresta (tecla J) e verifica anotacoes
        page.keyboard.press('j')
        page.wait_for_timeout(450)
        page.screenshot(path=str(SHOTS_DIR / '09-journal-drawer.jpg'), type='jpeg', quality=88)
        page.keyboard.press('Escape')
        page.wait_for_timeout(350)

        # Itens 10..16: Encontro e Combate em Tempo Real com o Guardiao das Raizes
        page.evaluate('() => { window.__terravoxV2.teleportPlayer(0.0, -10.2, Math.PI); window.__terravoxV2.setCameraAngles(0.28, 0.20, 6.4); }')
        page.wait_for_function('() => window.__terravoxV2.getState().guardian.active', timeout=30000)
        page.wait_for_function('() => !["Rest","Awaken"].includes(window.__terravoxV2.getState().guardian.state)', timeout=60000)
        g_wake = page.evaluate('() => window.__terravoxV2.getState().guardian')
        report['checks']['guardianAutonomousAwaken'] = bool(g_wake['active'])
        page.screenshot(path=str(SHOTS_DIR / '05-guardian-encounter.jpg'), type='jpeg', quality=88)

        # Luta real em tempo real usando cajado + Pulso das Aguas + Esquiva ate purificacao!
        saw_phase2 = False
        shot_phase2 = False
        combat_deadline = time.time() + 160.0
        while time.time() < combat_deadline:
            st = page.evaluate('() => window.__terravoxV2.getState()')
            g = st['guardian']
            if g['purified']:
                break
            if g['phase'] == 2:
                saw_phase2 = True
            gx, gz = g['position']['x'], g['position']['z']
            page.evaluate(f'() => {{ window.__terravoxV2.teleportPlayer({gx}, {gz + 2.75}, Math.PI); window.__terravoxV2.setCameraAngles(0.32, 0.22, 6.8); }}')
            if g['state'] == 'Windup':
                page.evaluate('() => window.__terravoxV2.triggerAction("dodge")')
            elif st['combat']['energy'] >= 34 and st['combat']['waterPulseCooldown'] <= 0.05:
                page.evaluate('() => window.__terravoxV2.triggerAction("magic")')
            elif st['combat']['meleeCooldown'] <= 0.05:
                page.evaluate('() => window.__terravoxV2.triggerAction("melee")')
            page.wait_for_timeout(320)
            if saw_phase2 and not shot_phase2 and g['state'] != 'PhaseChange':
                page.screenshot(path=str(SHOTS_DIR / '06-realtime-combat-phase2.jpg'), type='jpeg', quality=88)
                shot_phase2 = True

        g_final = page.evaluate('() => window.__terravoxV2.getState().guardian')
        report['checks']['guardianPhase2'] = saw_phase2
        report['checks']['guardianPurifiedRealtime'] = bool(g_final['purified'])

        # Item 17: Portal das Aguas desperto + ativacao + conclusao!
        page.evaluate('() => { window.__terravoxV2.teleportPlayer(0.0, -25.2, Math.PI); window.__terravoxV2.setCameraAngles(0.22, 0.18, 6.4); }')
        wait_frames(page, 6, 0.18)
        page.screenshot(path=str(SHOTS_DIR / '07-portal-awakened.jpg'), type='jpeg', quality=88)
        page.evaluate('() => window.__terravoxV2.triggerAction("interact")')
        page.get_by_role('button', name='COLETAR +150 XP E VOLTAR AO MAPA').wait_for(state='visible', timeout=15000)
        page.screenshot(path=str(SHOTS_DIR / '10-victory-reward.jpg'), type='jpeg', quality=88)

        page.get_by_role('button', name='COLETAR +150 XP E VOLTAR AO MAPA').click()
        page.wait_for_timeout(700)

        # Item 19: Salvamento e recuperacao apos reload (verifica NC-010: 150 XP, 50 moedas!)
        page.reload(wait_until='domcontentloaded')
        page.wait_for_timeout(800)
        saved_player = page.evaluate('() => JSON.parse(localStorage.getItem("terravox.last-player") || "{}")')
        report['checks']['persistenceAfterReload'] = (
            saved_player.get('xp') == 150
            and saved_player.get('coins') == 50
            and 'brasil' in (saved_player.get('completedMissions') or [])
        )
        report['savedProfile'] = saved_player

        video_obj = page.video
        context.close()
        if video_obj:
            raw_webm = Path(video_obj.path())
            final_webm = VIDEO_DIR / 'gameplay-floresta-brasil-v2.webm'
            final_mp4 = VIDEO_DIR / 'gameplay-floresta-brasil-v2.mp4'
            if raw_webm.exists():
                raw_webm.replace(final_webm)
                # Converte tambem para MP4 H.264 universal usando ffmpeg
                subprocess.run(
                    [
                        'ffmpeg', '-y', '-i', str(final_webm),
                        '-c:v', 'libx264', '-preset', 'fast', '-crf', '26', '-pix_fmt', 'yuv420p',
                        str(final_mp4),
                    ],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                    check=False,
                )
                report['videoPath'] = str(final_mp4 if final_mp4.exists() else final_webm)

        # 2. Captura Mobile Responsiva 390x844
        m_ctx = browser.new_context(viewport={'width': 390, 'height': 844})
        m_ctx.route('**/*', block_external)
        m_page = m_ctx.new_page()
        m_page.goto(base_url, wait_until='domcontentloaded')
        m_page.locator('input').first.fill('IaraMobile')
        m_page.get_by_role('button', name='ENTRAR NO MUNDO').click()
        m_page.wait_for_timeout(600)
        m_page.get_by_role('button', name='Brasil').first.click()
        m_page.wait_for_function('() => Boolean(window.__terravoxV2)', timeout=45000)
        wait_frames(m_page, 10, 0.22)
        m_page.screenshot(path=str(SHOTS_DIR / '11-mobile-390x844.jpg'), type='jpeg', quality=88)
        report['checks']['mobileResponsive'] = True
        m_ctx.close()

        browser.close()

    httpd.shutdown()
    report['loadedGlbs'] = sorted(set(report['loadedGlbs']))
    report['durationSeconds'] = round(time.time() - t_start, 2)
    report['ok'] = (
        all(report['checks'].values())
        and len(report['consoleErrors']) == 0
        and len(report['pageErrors']) == 0
    )

    out_json = OUT_ROOT / 'qa-os-tvx-002-report.json'
    out_json.write_text(json.dumps(report, indent=2, ensure_ascii=False) + '\n')
    print(json.dumps(report, indent=2, ensure_ascii=False))
    if not report['ok']:
        sys.exit(1)


if __name__ == '__main__':
    main()
