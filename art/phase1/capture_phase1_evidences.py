#!/usr/bin/env python3
"""Captura real in-game (servidor offline `node dist/server.cjs`, perfil Equilibrado PBR+Sombras)
e montagem das pranchas comparativas para a Fase 1 da OS-TVX-004:
  - Beija-luz in-game close + comparativo Ref 03 x V3 x Fase 1
  - Guardiao das Raizes in-game combat + comparativo Ref 02 x V3 x Fase 1
  - Floresta do Brasil panoramica, 3a pessoa integrada (Iara + Beija-luz), marco ambiental (cachoeira/ponte/lagoa),
    combate real contra o Guardiao, comparativo V3 x Fase 1 e video curto H.264 MP4 real!
"""
import json
import os
import subprocess
import time
import urllib.request
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent.parent
OUT_ROOT = ROOT / 'docs/validation/os-tvx-004-phase1'
OUT_BL = OUT_ROOT / 'beijaluz'
OUT_GD = OUT_ROOT / 'guardian'
OUT_INT = OUT_ROOT / 'integrated'
for d in (OUT_BL, OUT_GD, OUT_INT):
    d.mkdir(parents=True, exist_ok=True)

REF02 = Path('/home/antigravity/Screenshot_20261202_203134_ChatGPT.jpg')  # Guardiao
REF03 = Path('/home/antigravity/Screenshot_20261202_203142_ChatGPT.jpg')  # Beija-luz
REF05 = Path('/home/antigravity/Screenshot_20261202_204404_ChatGPT.jpg')  # Floresta do Brasil

V3_RENDERS = ROOT / 'docs/validation/os-tvx-003/renders'
V3_SCREENS = ROOT / 'docs/validation/os-tvx-003'

PORT = 3018
BASE_URL = f'http://127.0.0.1:{PORT}'


def start_server():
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
            raise RuntimeError(f'Server exited early: {out}')
        try:
            with urllib.request.urlopen(f'{BASE_URL}/', timeout=2) as res:
                if res.status == 200:
                    return proc
        except Exception:
            time.sleep(0.25)
    proc.terminate()
    raise RuntimeError('Server startup timeout')


def wait_frames(page, count=6, delay_ms=160):
    for _ in range(count):
        page.wait_for_timeout(delay_ms)


def enter_brazil_balanced(page, player_name):
    page.goto(f'{BASE_URL}/?qa=1', wait_until='domcontentloaded')
    page.locator('input').first.fill(player_name)
    page.get_by_role('button', name='INICIAR AVENTURA').click()
    page.wait_for_timeout(400)
    page.get_by_role('button', name='Floresta do Brasil').first.click()
    page.wait_for_function(
        '() => Boolean(window.__terravoxV2) && window.__terravoxV2.getWorldPoints().territoryId === "brasil"',
        timeout=45000,
    )
    wait_frames(page, 6, 170)
    cg = page.get_by_role('button', name='Fechar guia rápido')
    if cg.count() > 0 and cg.first.is_visible():
        cg.first.click()
        page.wait_for_timeout(180)
    page.keyboard.press('Escape')
    page.wait_for_timeout(280)
    page.get_by_role('button', name='Equilibrado').click()
    page.wait_for_timeout(220)
    page.get_by_role('button', name='CONTINUAR AVENTURA').click()
    wait_frames(page, 7, 170)


def capture_ingame():
    server = start_server()
    console_errors, page_errors, http_errors = [], [], []
    metrics = {}
    tmp_vid = OUT_INT / '_tmp_vid'
    tmp_vid.mkdir(parents=True, exist_ok=True)

    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(
                executable_path='/usr/bin/google-chrome',
                headless=True,
                args=[
                    '--no-sandbox',
                    '--disable-dev-shm-usage',
                    '--enable-unsafe-swiftshader',
                    '--use-gl=angle',
                    '--use-angle=swiftshader',
                ],
            )
            # 1. High-res 1280x720 screenshots (Equilibrado PBR + Sombras reais)
            ctx = browser.new_context(viewport={'width': 1280, 'height': 720})
            ctx.route('**/*', lambda r: r.continue_() if r.request.url.startswith(BASE_URL) or r.request.url.startswith(('data:', 'blob:')) else r.abort())
            page = ctx.new_page()
            page.on('console', lambda m: console_errors.append(m.text) if m.type == 'error' else None)
            page.on('pageerror', lambda e: page_errors.append(str(e)))
            page.on('response', lambda r: http_errors.append(f'{r.status} {r.url}') if r.status >= 400 else None)

            enter_brazil_balanced(page, 'Phase1QA')

            # A. Integrated 3rd-person: Iara PoC v2 + new Beija-luz in sunlit clearing looking north!
            page.evaluate('''() => {
                window.__terravoxV2.teleportPlayer(0.0, 14.5, Math.PI);
                window.__terravoxV2.setCameraAngles(0.18, 0.20, 4.4);
            }''')
            wait_frames(page, 8, 170)
            page.screenshot(path=str(OUT_INT / '02-brasil-third-person-iara-beijaluz.jpg'), type='jpeg', quality=92)
            metrics['renderInfoClearing'] = page.evaluate('() => window.__terravoxV2.rendererInfo()')

            # B. Panoramic valley vista: elevated angle showing sunlit sky, northern cliffs, waterfalls, canopy, palms, ruins & lagoon!
            page.evaluate('''() => {
                window.__terravoxV2.teleportPlayer(-2.5, 16.5, Math.PI);
                window.__terravoxV2.setCameraAngles(-0.22, 0.34, 8.8);
            }''')
            wait_frames(page, 7, 170)
            page.screenshot(path=str(OUT_INT / '01-brasil-panoramic.jpg'), type='jpeg', quality=92)

            # C. Close-up of Iara + new Beija-luz hovering beside her in sunlit clearing
            page.evaluate('''() => {
                window.__terravoxV2.teleportPlayer(0.0, 13.8, 0.25);
                window.__terravoxV2.setCameraAngles(-0.18, 0.14, 2.55);
            }''')
            wait_frames(page, 8, 170)
            page.screenshot(path=str(OUT_BL / '05-beijaluz-ingame-close.jpg'), type='jpeg', quality=92)

            # D. Environmental landmark: turquoise lagoon, ancient waterfall bridge, cascading falls & palms!
            page.evaluate('''() => {
                window.__terravoxV2.teleportPlayer(7.6, 5.2, 2.75);
                window.__terravoxV2.setCameraAngles(-0.35, 0.16, 4.8);
            }''')
            wait_frames(page, 7, 170)
            page.screenshot(path=str(OUT_INT / '03-brasil-waterfall-ruins-landmark.jpg'), type='jpeg', quality=92)

            # E. Guardian encounter & real-time combat in the Arena!
            page.evaluate('''() => {
                window.__terravoxV2.teleportPlayer(0.0, -10.5, Math.PI);
                window.__terravoxV2.setCameraAngles(0.24, 0.14, 5.4);
            }''')
            wait_frames(page, 10, 180)
            page.screenshot(path=str(OUT_GD / '05-guardian-ingame-combat.jpg'), type='jpeg', quality=92)

            # Trigger melee slash against awakened Guardian for combat action frame!
            page.evaluate('''() => {
                window.__terravoxV2.teleportPlayer(-1.2, -12.8, Math.PI - 0.18);
                window.__terravoxV2.setCameraAngles(0.32, 0.18, 5.8);
                window.__terravoxV2.triggerAction("melee");
            }''')
            wait_frames(page, 4, 150)
            page.screenshot(path=str(OUT_INT / '04-brasil-arena-guardian-combat.jpg'), type='jpeg', quality=92)
            metrics['renderInfoArena'] = page.evaluate('() => window.__terravoxV2.rendererInfo()')
            ctx.close()

            # 2. Short integrated real gameplay video (960x540 -> H.264 MP4)
            t_vid_created = time.time()
            ctx_v = browser.new_context(
                viewport={'width': 960, 'height': 540},
                record_video_dir=str(tmp_vid),
                record_video_size={'width': 960, 'height': 540},
            )
            ctx_v.route('**/*', lambda r: r.continue_() if r.request.url.startswith(BASE_URL) or r.request.url.startswith(('data:', 'blob:')) else r.abort())
            pv = ctx_v.new_page()
            pv.on('console', lambda m: console_errors.append(m.text) if m.type == 'error' else None)
            pv.on('pageerror', lambda e: page_errors.append(str(e)))

            enter_brazil_balanced(pv, 'Phase1Vid')

            pv.evaluate('''() => {
                window.__terravoxV2.teleportPlayer(0.0, 14.5, Math.PI);
                window.__terravoxV2.setCameraAngles(0.20, 0.22, 4.8);
            }''')
            wait_frames(pv, 4, 150)
            t_anim_start = time.time()
            pv.screenshot(path=str(tmp_vid / 'v1_clearing.jpg'), type='jpeg', quality=90)

            # Walk forward along sunlit trail with Beija-luz guiding
            pv.keyboard.down('KeyW')
            for i in range(10):
                pv.wait_for_timeout(170)
                if i == 5:
                    pv.screenshot(path=str(tmp_vid / 'v2_explore.jpg'), type='jpeg', quality=90)
            pv.keyboard.up('KeyW')

            # Pan toward eastern waterfall & turquoise lagoon
            pv.evaluate('''() => {
                window.__terravoxV2.teleportPlayer(7.8, 4.2, 2.75);
                window.__terravoxV2.setCameraAngles(-0.34, 0.16, 4.8);
            }''')
            wait_frames(pv, 6, 160)
            pv.screenshot(path=str(tmp_vid / 'v3_waterfall.jpg'), type='jpeg', quality=90)

            # Enter Guardian Arena & perform melee + dodge combat against new Guardiao das Raizes!
            pv.evaluate('''() => {
                window.__terravoxV2.teleportPlayer(0.0, -11.5, Math.PI);
                window.__terravoxV2.setCameraAngles(0.26, 0.16, 5.6);
            }''')
            wait_frames(pv, 7, 170)
            for k in range(3):
                pv.evaluate('() => window.__terravoxV2.triggerAction("melee")')
                wait_frames(pv, 3, 150)
                if k == 1:
                    pv.screenshot(path=str(tmp_vid / 'v4_combat.jpg'), type='jpeg', quality=90)

            wait_frames(pv, 4, 150)
            raw_webm = Path(pv.video.path())
            ctx_v.close()
            browser.close()

            final_mp4 = OUT_INT / '06-phase1-integrated-showcase.mp4'
            trim_start = max(0.0, t_anim_start - t_vid_created - 0.4)
            if raw_webm.exists():
                subprocess.run(
                    [
                        'ffmpeg', '-y', '-ss', f'{trim_start:.2f}', '-i', str(raw_webm),
                        '-c:v', 'libx264', '-preset', 'fast', '-crf', '24', '-pix_fmt', 'yuv420p',
                        '-movflags', '+faststart', str(final_mp4),
                    ],
                    check=True,
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                )
                raw_webm.unlink(missing_ok=True)
                metrics['videoBytes'] = final_mp4.stat().st_size if final_mp4.exists() else 0
                metrics['videoTrimStartSec'] = round(trim_start, 2)
    finally:
        server.terminate()
        try:
            server.wait(timeout=5)
        except Exception:
            server.kill()

    metrics['consoleErrors'] = console_errors
    metrics['pageErrors'] = page_errors
    metrics['httpErrors'] = http_errors
    (OUT_INT / 'phase1-ingame-report.json').write_text(json.dumps(metrics, indent=2, ensure_ascii=False) + '\n')
    print('[PHASE1] In-game capture & video done! Errors:', len(console_errors), len(page_errors), len(http_errors))


def fit_box(img: Image.Image, w: int, h: int, bg=(14, 24, 20), crop_phone=False) -> Image.Image:
    im = img.convert('RGB')
    if crop_phone:
        # Remove mobile screenshot top/bottom black bars cleanly
        W, H = im.size
        im = im.crop((0, int(H * 0.20), W, int(H * 0.80)))
    canvas = Image.new('RGB', (w, h), bg)
    scale = min(w / im.width, h / im.height)
    nw, nh = max(1, int(im.width * scale)), max(1, int(im.height * scale))
    res = im.resize((nw, nh), Image.Resampling.LANCZOS)
    canvas.paste(res, ((w - nw) // 2, (h - nh) // 2))
    return canvas


def load_font(size):
    for p in ['/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf']:
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def build_board(title, panels, cols, pw, ph, out_path):
    rows = (len(panels) + cols - 1) // cols
    pad, hdr, chdr = 16, 56, 30
    cw = cols * pw + (cols + 1) * pad
    ch = hdr + rows * (ph + chdr) + (rows + 1) * pad
    board = Image.new('RGB', (cw, ch), (11, 20, 17))
    draw = ImageDraw.Draw(board)
    f_title = load_font(22)
    f_lbl = load_font(15)
    draw.text((pad, 15), title, fill=(235, 252, 242), font=f_title)
    for idx, (label, path, crop_phone) in enumerate(panels):
        r, c = divmod(idx, cols)
        x = pad + c * (pw + pad)
        y = hdr + pad + r * (ph + chdr + pad)
        draw.rectangle((x - 2, y - 2, x + pw + 2, y + chdr + ph + 2), outline=(48, 126, 98), width=2)
        draw.rectangle((x, y, x + pw, y + chdr), fill=(22, 48, 39))
        draw.text((x + 10, y + 6), label, fill=(228, 250, 240), font=f_lbl)
        if Path(path).is_file():
            tile = fit_box(Image.open(path), pw, ph, crop_phone=crop_phone)
            board.paste(tile, (x, y + chdr))
    board.save(out_path, 'JPEG', quality=92)
    print('[PHASE1] Saved board:', out_path)


def build_all_boards():
    # 1. Beija-luz comparison: Ref 03 x V3 x Fase 1 (3/4 + In-game)
    v3_spirit = V3_RENDERS / 'beijaluz_v3_studio.jpg'
    build_board(
        'TERRAVOX OS-TVX-004 FASE 1 — BEIJA-LUZ: REFERÊNCIA 03 × V3 × NOVO MODELO ORGÂNICO',
        [
            ('REFERÊNCIA ORIGINAL (PO — Ref 03)', REF03, True),
            ('V3 ANTERIOR (Reprovado)', v3_spirit, False),
            ('FASE 1 — Perspectiva 3/4 (Cycles)', OUT_BL / '02-beijaluz-3q.jpg', False),
            ('FASE 1 — Perfil Lateral (Cycles)', OUT_BL / '03-beijaluz-profile.jpg', False),
            ('FASE 1 — Corpo Inteiro (Cycles)', OUT_BL / '04-beijaluz-fullbody.jpg', False),
            ('FASE 1 — Dentro do Jogo (WebGL2)', OUT_BL / '05-beijaluz-ingame-close.jpg', False),
        ],
        cols=3, pw=500, ph=400, out_path=OUT_BL / '06-beijaluz-comparison-ref03-v3-v4.jpg',
    )

    # 2. Guardiao das Raizes comparison: Ref 02 x V3 x Fase 1
    v3_guard = V3_RENDERS / 'guardian_roots_v3_threequarter.jpg'
    build_board(
        'TERRAVOX OS-TVX-004 FASE 1 — GUARDIÃO DAS RAÍZES: REF 02 × V3 × NOVO MODELO ESCULPIDO',
        [
            ('REFERÊNCIA ORIGINAL (PO — Ref 02)', REF02, True),
            ('V3 ANTERIOR', v3_guard, False),
            ('FASE 1 — Rosto Frontal (Cycles)', OUT_GD / '01-guardian-front.jpg', False),
            ('FASE 1 — Perspectiva 3/4 (Cycles)', OUT_GD / '02-guardian-3q.jpg', False),
            ('FASE 1 — Corpo Inteiro (Cycles)', OUT_GD / '04-guardian-fullbody.jpg', False),
            ('FASE 1 — Arena Real no Jogo (WebGL2)', OUT_GD / '05-guardian-ingame-combat.jpg', False),
        ],
        cols=3, pw=500, ph=400, out_path=OUT_GD / '06-guardian-comparison-ref02-v3-v4.jpg',
    )

    # 3. Integrated Floresta do Brasil Before (V3/PoC-Iara) vs After (OS-TVX-004 Phase 1)
    prev_ingame = ROOT / 'docs/validation/poc-iara-v2/05-iara-v2-ingame.jpg'
    build_board(
        'TERRAVOX OS-TVX-004 FASE 1 — FLORESTA DO BRASIL & CONJUNTO INTEGRADO (ANTES × DEPOIS)',
        [
            ('REFERÊNCIA ORIGINAL (PO — Ref 05)', REF05, True),
            ('CENÁRIO ANTERIOR (V3 + Iara PoC v2)', prev_ingame, False),
            ('FASE 1 — Panorâmica Floresta do Brasil', OUT_INT / '01-brasil-panoramic.jpg', False),
            ('FASE 1 — 3ª Pessoa: Iara + Novo Beija-luz', OUT_INT / '02-brasil-third-person-iara-beijaluz.jpg', False),
            ('FASE 1 — Ponte, Cachoeiras & Lagoa Turquesa', OUT_INT / '03-brasil-waterfall-ruins-landmark.jpg', False),
            ('FASE 1 — Combate Real vs Novo Guardião', OUT_INT / '04-brasil-arena-guardian-combat.jpg', False),
        ],
        cols=3, pw=540, ph=360, out_path=OUT_INT / '05-phase1-comparison-v3-vs-phase1.jpg',
    )

    # 4. Video keyframe strip
    tmp = OUT_INT / '_tmp_vid'
    build_board(
        'TERRAVOX OS-TVX-004 FASE 1 — QUADROS DO VÍDEO INTEGRADO EM TEMPO REAL (WEBGL2 PBR+SOMBRAS)',
        [
            ('1. Clareira Ensolarada (Iara + Beija-luz)', tmp / 'v1_clearing.jpg', False),
            ('2. Exploração pela Trilha da Mata Atlântica', tmp / 'v2_explore.jpg', False),
            ('3. Ponte Ancestral, Cachoeiras & Lagoa', tmp / 'v3_waterfall.jpg', False),
            ('4. Combate Real contra o Guardião das Raízes', tmp / 'v4_combat.jpg', False),
        ],
        cols=2, pw=620, ph=360, out_path=OUT_INT / '06-phase1-video-strip.jpg',
    )
    for f in tmp.glob('*'):
        f.unlink(missing_ok=True)
    tmp.rmdir()


if __name__ == '__main__':
    capture_ingame()
    build_all_boards()
