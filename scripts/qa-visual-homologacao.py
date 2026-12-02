"""Extended visual & functional E2E homologation script for TerraVox: Floresta do Brasil 3D.
Tests 100% offline operation (all external HTTP/HTTPS blocked) and captures real screenshots
for visual inspection of every pillar:
  - Map, Entrada 3D, Spirit Pulse (Q), Shrine checkpoint, Educational challenge & explanation,
    3D Guardian Phase 1 & Phase 2 combat, Victory reward, Pause/Audio/Accessibility,
    Passport & Diário da Floresta, and Mobile 390x844 touch layout.
Usage: python3 scripts/qa-visual-homologacao.py dist docs/validation/antigravity-homologacao
"""
import argparse
import json
import os
import re
import threading
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from time import monotonic
from urllib.parse import urlsplit
from playwright.sync_api import sync_playwright


PROBE_SCRIPT = """
window.frames3D = [];
window.calls = 0;
for (const key of ['drawArrays', 'drawElements', 'drawArraysInstanced', 'drawElementsInstanced']) {
  const draw = WebGL2RenderingContext.prototype[key];
  WebGL2RenderingContext.prototype[key] = function (...args) {
    window.calls++;
    return draw.apply(this, args);
  };
}
let previous = 0;
function sample(t) {
  if (window.calls && previous) window.frames3D.push([t - previous, window.calls]);
  previous = t;
  window.calls = 0;
  requestAnimationFrame(sample);
}
requestAnimationFrame(sample);
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('dist', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)

    server = ThreadingHTTPServer(('127.0.0.1', 0), partial(SimpleHTTPRequestHandler, directory=args.dist))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    url = f'http://127.0.0.1:{server.server_port}'

    errors = []
    loaded_glbs = set()
    chrome_path = os.getenv('TVX_CHROME') or ('/usr/bin/google-chrome' if Path('/usr/bin/google-chrome').exists() else None)
    chrome_args = os.getenv('TVX_CHROME_ARGS', '--enable-unsafe-swiftshader --use-gl=angle --use-angle=swiftshader').split()

    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=chrome_path, args=chrome_args)
        context = browser.new_context(viewport={'width': 1280, 'height': 720})

        def block_external(route):
            req_url = route.request.url
            if urlsplit(req_url).scheme in ('http', 'https') and not req_url.startswith(url + '/'):
                route.abort()
            else:
                route.continue_()

        context.route('**/*', block_external)
        page = context.new_page()
        page.on('pageerror', lambda err: errors.append(str(err)))
        page.on('response', lambda res: loaded_glbs.add(res.url.split('/')[-1]) if res.ok and res.url.endswith('.glb') else None)
        page.add_init_script(PROBE_SCRIPT)

        # 1. Login -> Map (100% offline - NO mocked question API, uses offline brazilTrailQuestions!)
        page.goto(url)
        page.get_by_placeholder('Nome do Jogador').fill('ExploradorQA')
        page.locator('button[type=submit]').click()
        page.get_by_text('Floresta do Brasil').wait_for(timeout=15000)
        page.screenshot(path=args.output / '01-mapa.jpg', type='jpeg', quality=88)

        # 2. Enter Floresta do Brasil 3D Campaign
        start = monotonic()
        page.get_by_role('button', name=re.compile('Floresta do Brasil', re.I)).click()
        page.get_by_role('heading', name='Ruínas do Brasil').wait_for(timeout=15000)
        page.wait_for_function('window.frames3D.length >= 6', timeout=120000)
        entry_sec = round(monotonic() - start, 2)
        page.wait_for_timeout(1200)
        page.screenshot(path=args.output / '02-entrada-floresta.jpg', type='jpeg', quality=88)

        # 3. Trigger Spirit Pulse (Q) and capture bioluminescent wave
        page.keyboard.press('q')
        page.wait_for_timeout(450)
        page.screenshot(path=args.output / '03-pulso-espiritual.jpg', type='jpeg', quality=88)

        # 4. Walk to Shrine 1, answer offline question, capture modal + explanation banner
        interact_btn = page.get_by_role('button', name=re.compile('Responder desafio|Enfrentar o Guardião'))
        # Known correct answers for the 10 offline Brazil trail questions
        correct_answers = [
            'O solo contra a erosão',
            'Beija-flor',
            'Manter a vegetação ao redor',
            'Legenda',
            'Ela pode abastecer águas subterrâneas',
            'Fungos e bactérias',
            'Bússola',
            'Luz do Sol',
            'Facilitar o deslocamento de animais',
            'Sul',
        ]

        for step in range(14):
            for _ in range(95):
                if interact_btn.is_visible():
                    break
                page.keyboard.down('w')
                page.wait_for_timeout(160)
                page.keyboard.up('w')
            assert interact_btn.is_visible(), f'Interact button never appeared at step {step}'

            if step == 10:
                # Reached the 3D Guardião das Raízes Phase 1!
                page.wait_for_timeout(800)
                page.screenshot(path=args.output / '06-guardiao-3d.jpg', type='jpeg', quality=88)

            interact_btn.click(timeout=15000)
            dialog = page.get_by_role('dialog')
            dialog.wait_for(timeout=15000)

            if step == 0:
                page.screenshot(path=args.output / '04-desafio-educacional.jpg', type='jpeg', quality=88)

            if step in (2, 6):
                for word in ['OBSERVAR', 'PENSAR', 'PROTEGER']:
                    dialog.get_by_role('button', name=word, exact=True).click(timeout=15000)

            ans = correct_answers[step] if step < 10 else correct_answers[step - 10]
            dialog.get_by_role('button', name=ans, exact=True).click(timeout=15000)
            dialog.wait_for(state='detached', timeout=15000)

            if step == 0:
                page.wait_for_timeout(350)
                page.screenshot(path=args.output / '05-sabedoria-explicacao.jpg', type='jpeg', quality=88)
            elif step == 11:
                # Guardian hit into Phase 2 (50/100 HP)!
                page.wait_for_timeout(350)
                page.screenshot(path=args.output / '07-guardiao-fase2-combate.jpg', type='jpeg', quality=88)

        # 5. Victory modal & Reward claim
        page.get_by_text('Território restaurado!').wait_for(timeout=10000)
        page.wait_for_timeout(400)
        page.screenshot(path=args.output / '08-vitoria-recompensa.jpg', type='jpeg', quality=88)
        page.get_by_role('button', name=re.compile('COLETAR')).click()
        page.get_by_text('Floresta do Brasil').wait_for(timeout=10000)

        # 6. Verify persistence & Passport with Diário da Floresta
        profile = page.evaluate("JSON.parse(localStorage.getItem('terravox.last-player'))")
        assert profile['xp'] == 150 and profile['coins'] == 50 and 'brasil' in profile['completedMissions'], profile
        page.get_by_role('button', name='Abrir passaporte e XP').click()
        page.get_by_text('Diário da Floresta do Brasil').wait_for(timeout=10000)
        page.screenshot(path=args.output / '10-passaporte-diario.jpg', type='jpeg', quality=88)
        page.get_by_role('button', name='Voltar ao mapa').click()

        # 7. Pause & Settings check + WebGL metrics snapshot in Free Exploration
        page.get_by_role('button', name=re.compile('Explorar laboratório 3D', re.I)).click()
        page.wait_for_function('window.frames3D.length >= 6', timeout=120000)
        page.wait_for_timeout(1200)
        perf = page.evaluate("""() => {
          const gl = document.querySelector('canvas').getContext('webgl2');
          const ext = gl.getExtension('WEBGL_debug_renderer_info');
          return {
            frames: window.frames3D.slice(),
            renderer: ext ? gl.getParameter(ext.UNMASKED_RENDERER_WEBGL) : 'unknown',
            jsHeapBytes: performance.memory?.usedJSHeapSize ?? null,
            buffer: [gl.drawingBufferWidth, gl.drawingBufferHeight],
          };
        }""")
        page.keyboard.press('Escape')
        page.get_by_role('dialog', name='Jogo pausado').wait_for(timeout=5000)
        page.screenshot(path=args.output / '09-pausa-configuracoes.jpg', type='jpeg', quality=88)
        context.close()

        # 8. Mobile 390x844 responsive touch layout
        mob_ctx = browser.new_context(viewport={'width': 390, 'height': 844}, has_touch=True, is_mobile=True)
        mob_ctx.route('**/*', block_external)
        mob_page = mob_ctx.new_page()
        mob_page.on('pageerror', lambda err: errors.append(str(err)))
        mob_page.add_init_script(PROBE_SCRIPT)
        mob_page.goto(url)
        mob_page.get_by_placeholder('Nome do Jogador').fill('MobileQA')
        mob_page.locator('button[type=submit]').click()
        mob_page.get_by_role('button', name=re.compile('Floresta do Brasil', re.I)).click()
        mob_page.wait_for_function('window.frames3D.length >= 4', timeout=120000)
        mob_page.wait_for_timeout(1000)
        mob_page.screenshot(path=args.output / '11-mobile-390x844.jpg', type='jpeg', quality=88)
        mob_ctx.close()
        browser.close()

    server.shutdown()

    required_glbs = {'environment.glb', 'explorer.glb', 'portal.glb', 'spirit.glb', 'guardian.glb', 'shrine.glb', 'relic.glb'}
    missing_glbs = sorted(required_glbs - loaded_glbs)
    assert not missing_glbs, f'Missing loaded GLBs: {missing_glbs}'
    assert not errors, f'Browser page errors: {errors}'

    frames = perf.pop('frames')
    times = sorted(ms for ms, _ in frames if ms > 0)
    draws = sorted(n for _, n in frames)
    summary = {
        'ok': True,
        'offlineExternalBlocked': True,
        'entryToSixFramesSeconds': entry_sec,
        'loadedGlbs': sorted(loaded_glbs),
        'renderer': perf['renderer'],
        'buffer': perf['buffer'],
        'jsHeapMB': round(perf['jsHeapBytes'] / (1024 * 1024), 2) if perf['jsHeapBytes'] else None,
        'sampleFrames': len(times),
        'averageFPS': round(1000 * len(times) / sum(times), 2) if times else 0,
        'p95FrameMs': round(times[int((len(times) - 1) * 0.95)], 2) if times else 0,
        'medianDrawCalls': draws[len(draws) // 2] if draws else 0,
        'profileVerified': {'xp': profile['xp'], 'coins': profile['coins'], 'completedMissions': profile['completedMissions']},
        'screenshots': sorted(p.name for p in args.output.glob('*.jpg')),
    }
    (args.output / 'qa-summary.json').write_text(json.dumps(summary, indent=2, ensure_ascii=False))
    print(json.dumps(summary, indent=2, ensure_ascii=False))


if __name__ == '__main__':
    main()
