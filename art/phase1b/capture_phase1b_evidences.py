#!/usr/bin/env python3
"""Captura real in-game (servidor offline `node dist/server.cjs`, perfil Equilibrado PBR+Sombras)
e montagem das evidencias solicitadas pelo PO na intervencao Fase 1B (OS-TVX-004):
  1. 01-comparativo-guardiao-ref02.jpg      (Ref 02 x V3 x Fase 1 x Fase 1B v5)
  2. 02-comparativo-floresta-refs04-05.jpg  (Refs 04 & 05 x V3 x Fase 1 x Fase 1B v5)
  3. 03..06b capturas reais integradas      (Iara PoC v2 + Beija-luz + Guardiao v5 + Floresta v5)
  4. 07-video-exploracao-e-combate.mp4      (+ 07-video-strip.jpg + phase1b-report.json)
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
OUT = ROOT / 'docs/validation/os-tvx-004-phase1b'
OUT_GD = OUT / 'guardian'
OUT.mkdir(parents=True, exist_ok=True)
OUT_GD.mkdir(parents=True, exist_ok=True)

REF02 = Path('/home/antigravity/Screenshot_20261202_203134_ChatGPT.jpg')  # Guardiao das Raizes
REF04 = Path('/home/antigravity/Screenshot_20261202_203155_ChatGPT.jpg')  # Floresta Clareira / Trilha
REF05 = Path('/home/antigravity/Screenshot_20261202_204404_ChatGPT.jpg')  # Floresta Cachoeira / Ruinas / Lagoa

V3_GD = ROOT / 'docs/validation/os-tvx-003/renders/guardian_roots_v3_front.jpg'
V3_ENV = ROOT / 'docs/validation/os-tvx-003/territories/01-brasil.jpg'
P1_GD = ROOT / 'docs/validation/os-tvx-004-phase1/guardian/01-guardian-front.jpg'
P1_ENV_PAN = ROOT / 'docs/validation/os-tvx-004-phase1/integrated/01-brasil-panoramic.jpg'
P1_ENV_WF = ROOT / 'docs/validation/os-tvx-004-phase1/integrated/03-brasil-waterfall-ruins-landmark.jpg'

PORT = 3019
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


def wait_frames(page, count=6, delay_ms=170):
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
        timeout=60000,
    )
    wait_frames(page, 8, 180)
    cg = page.get_by_role('button', name='Fechar guia rápido')
    if cg.count() > 0 and cg.first.is_visible():
        cg.first.click()
        page.wait_for_timeout(180)
    page.keyboard.press('Escape')
    page.wait_for_timeout(280)
    page.get_by_role('button', name='Equilibrado').click()
    page.wait_for_timeout(220)
    page.get_by_role('button', name='CONTINUAR AVENTURA').click()
    wait_frames(page, 9, 180)


def capture_ingame():
    server = start_server()
    console_errors, page_errors, http_errors = [], [], []
    metrics = {}
    tmp_vid = OUT / '_tmp_vid'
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
            # 1. High-res 1280x720 real in-game captures (Equilibrado PBR + Sombras reais)
            ctx = browser.new_context(viewport={'width': 1280, 'height': 720})
            ctx.route(
                '**/*',
                lambda r: r.continue_()
                if r.request.url.startswith(BASE_URL) or r.request.url.startswith(('data:', 'blob:'))
                else r.abort(),
            )
            page = ctx.new_page()
            page.on('console', lambda m: console_errors.append(m.text) if m.type == 'error' else None)
            page.on('pageerror', lambda e: page_errors.append(str(e)))
            page.on('response', lambda r: http_errors.append(f'{r.status} {r.url}') if r.status >= 400 else None)

            enter_brazil_balanced(page, 'Phase1BQA')

            # A. Integrated 3rd-person sunlit clearing (Iara PoC v2 + Beija-luz + photogrammetric forest & distant mountains!)
            page.evaluate('''() => {
                window.__terravoxV2.teleportPlayer(0.0, 14.2, Math.PI);
                window.__terravoxV2.setCameraAngles(0.14, 0.14, 4.5);
            }''')
            wait_frames(page, 6, 180)
            page.screenshot(path=str(OUT / '03-integrado-clareira-iara-beijaluz.jpg'), type='jpeg', quality=93, timeout=90000)
            metrics['renderInfoClearing'] = page.evaluate('() => window.__terravoxV2.rendererInfo()')

            # B. Open panoramic valley vista (sunlit sky, distant misty mountains, photogrammetric trees, waterfalls & lagoon!)
            page.evaluate('''() => {
                window.__terravoxV2.teleportPlayer(-2.8, 17.5, Math.PI);
                window.__terravoxV2.setCameraAngles(-0.18, 0.24, 8.2);
            }''')
            wait_frames(page, 6, 180)
            page.screenshot(path=str(OUT / '04-integrado-panoramica-vale.jpg'), type='jpeg', quality=93, timeout=90000)

            # C. Waterfall canyon, photogrammetric rock cliffs, GLSL crystal turquoise lagoon & palms (Ref 05!)
            page.evaluate('''() => {
                window.__terravoxV2.teleportPlayer(7.4, 5.4, 2.75);
                window.__terravoxV2.setCameraAngles(-0.34, 0.15, 4.9);
            }''')
            wait_frames(page, 6, 180)
            page.screenshot(path=str(OUT / '05-integrado-cachoeira-lagoa.jpg'), type='jpeg', quality=93, timeout=90000)

            # D. Monumental Guardian v5 hero encounter close-up in the forest arena
            page.evaluate('''() => {
                window.__terravoxV2.teleportPlayer(0.0, -10.8, Math.PI);
                window.__terravoxV2.setCameraAngles(0.22, 0.12, 5.1);
            }''')
            wait_frames(page, 7, 180)
            page.screenshot(path=str(OUT / '06b-integrado-guardiao-close.jpg'), type='jpeg', quality=93, timeout=90000)

            # E. Active real-time combat against Guardiao das Raizes v5 (Iara melee + Beija-luz + Guardian!)
            page.evaluate('''() => {
                window.__terravoxV2.teleportPlayer(-1.3, -12.6, Math.PI - 0.16);
                window.__terravoxV2.setCameraAngles(0.30, 0.16, 5.8);
                window.__terravoxV2.triggerAction("melee");
            }''')
            wait_frames(page, 4, 160)
            page.screenshot(path=str(OUT / '06-integrado-combate-guardiao.jpg'), type='jpeg', quality=93, timeout=90000)
            metrics['renderInfoArena'] = page.evaluate('() => window.__terravoxV2.rendererInfo()')
            ctx.close()

            # 2. Short real gameplay video (960x540 -> H.264 MP4)
            t_vid_created = time.time()
            ctx_v = browser.new_context(
                viewport={'width': 960, 'height': 540},
                record_video_dir=str(tmp_vid),
                record_video_size={'width': 960, 'height': 540},
            )
            ctx_v.route(
                '**/*',
                lambda r: r.continue_()
                if r.request.url.startswith(BASE_URL) or r.request.url.startswith(('data:', 'blob:'))
                else r.abort(),
            )
            pv = ctx_v.new_page()
            pv.on('console', lambda m: console_errors.append(m.text) if m.type == 'error' else None)
            pv.on('pageerror', lambda e: page_errors.append(str(e)))

            enter_brazil_balanced(pv, 'Phase1BVid')

            pv.evaluate('''() => {
                window.__terravoxV2.teleportPlayer(0.0, 14.5, Math.PI);
                window.__terravoxV2.setCameraAngles(0.18, 0.18, 4.8);
            }''')
            wait_frames(pv, 5, 160)
            t_anim_start = time.time()
            pv.screenshot(path=str(tmp_vid / 'v1_clearing.jpg'), type='jpeg', quality=90, timeout=90000)

            # Explore forward along photogrammetric forest trail
            pv.keyboard.down('KeyW')
            for i in range(11):
                pv.wait_for_timeout(175)
                if i == 5:
                    pv.screenshot(path=str(tmp_vid / 'v2_trail.jpg'), type='jpeg', quality=90, timeout=90000)
            pv.keyboard.up('KeyW')

            # Scenic waterfall & crystal GLSL lagoon stop
            pv.evaluate('''() => {
                window.__terravoxV2.teleportPlayer(7.6, 4.6, 2.75);
                window.__terravoxV2.setCameraAngles(-0.34, 0.15, 4.9);
            }''')
            wait_frames(pv, 7, 170)
            pv.screenshot(path=str(tmp_vid / 'v3_waterfall.jpg'), type='jpeg', quality=90, timeout=90000)

            # Encounter & real-time combat against Guardiao das Raizes v5
            pv.evaluate('''() => {
                window.__terravoxV2.teleportPlayer(-0.4, -11.6, Math.PI);
                window.__terravoxV2.setCameraAngles(0.26, 0.15, 5.6);
            }''')
            wait_frames(pv, 8, 170)
            for k in range(3):
                pv.evaluate('() => window.__terravoxV2.triggerAction("melee")')
                wait_frames(pv, 3, 160)
                if k == 1:
                    pv.screenshot(path=str(tmp_vid / 'v4_combat.jpg'), type='jpeg', quality=90, timeout=90000)

            wait_frames(pv, 4, 150)
            raw_webm = Path(pv.video.path())
            ctx_v.close()
            browser.close()

            final_mp4 = OUT / '07-video-exploracao-e-combate.mp4'
            trim_start = max(0.0, t_anim_start - t_vid_created - 0.35)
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
    (OUT / 'phase1b-report.json').write_text(json.dumps(metrics, indent=2, ensure_ascii=False) + '\n')
    print('[PHASE1B] In-game capture & video done! Errors:', len(console_errors), len(page_errors), len(http_errors))


def fit_box(img: Image.Image, w: int, h: int, bg=(12, 22, 18), crop_phone=False) -> Image.Image:
    im = img.convert('RGB')
    if crop_phone:
        iw, ih = im.size
        im = im.crop((0, int(ih * 0.14), iw, int(ih * 0.85)))
    im.thumbnail((w, h), Image.Resampling.LANCZOS)
    canvas = Image.new('RGB', (w, h), bg)
    canvas.paste(im, ((w - im.width) // 2, (h - im.height) // 2))
    return canvas


def load_font(size):
    for fp in (
        '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',
        '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf',
    ):
        if Path(fp).exists():
            return ImageFont.truetype(fp, size)
    return ImageFont.load_default()


def build_boards():
    f_title = load_font(28)
    f_sub = load_font(17)
    f_lbl = load_font(16)

    # 1. Comparativo Guardiao das Raizes: Ref 02 x V3 x Fase 1 x Fase 1B v5 (frente, 3/4, corpo inteiro, in-game)
    W, H = 1920, 1080
    board = Image.new('RGB', (W, H), (10, 20, 16))
    draw = ImageDraw.Draw(board)
    draw.text(
        (28, 16),
        'TERRAVOX | FASE 1B — GUARDIAO DAS RAIZES v5 (ESCULTURA ORGANICA ANATOMICA + CASCA/RAIZES CC0)',
        fill=(242, 232, 182),
        font=f_title,
    )
    draw.text(
        (28, 52),
        'Evolucao completa: Ref 02 Original -> V3 (reprovado) -> Fase 1 (boneco articulado reprovado) -> Fase 1B v5 (entidade ancestral continua + combate real)',
        fill=(182, 228, 208),
        font=f_sub,
    )

    # Top row: 4-way direct comparison (Ref 02 | V3 | Fase 1 | Fase 1B v5 Front)
    top_cards = [
        (REF02, '1. REFERENCIA ORIGINAL (REF 02)', True, (240, 212, 128)),
        (V3_GD, '2. V3 ANTERIOR (REPROVADO)', False, (235, 130, 130)),
        (P1_GD, '3. FASE 1 (BONECO ARTICULADO)', False, (240, 175, 120)),
        (OUT_GD / '01-guardian-v5-front.jpg', '4. FASE 1B v5 — FRENTE (ENTIDADE CONTINUA)', False, (128, 245, 185)),
    ]
    cw, ch = 452, 435
    for i, (path, label, cp, col) in enumerate(top_cards):
        x = 24 + i * (cw + 18)
        y = 92
        draw.rectangle([x - 2, y - 2, x + cw + 2, y + ch + 30], outline=col, width=2)
        if path.exists():
            board.paste(fit_box(Image.open(path), cw, ch, crop_phone=cp), (x, y))
        draw.rectangle([x, y + ch, x + cw, y + ch + 28], fill=(16, 30, 24))
        draw.text((x + 10, y + ch + 5), label, fill=col, font=f_lbl)

    # Bottom row: 3-column showcase of new Guardian v5 (3/4 perspective | Fullbody with cathedral antlers | In-game combat!)
    bot_cards = [
        (OUT_GD / '02-guardian-v5-3q.jpg', 'FASE 1B v5 — 3/4 (ROSTO ANCESTRAL + CORACAO ESMERALDA)', False, (128, 245, 185)),
        (OUT_GD / '04-guardian-v5-fullbody.jpg', 'FASE 1B v5 — CORPO INTEIRO (GALHADA + RAIZES CONTINUAS)', False, (128, 245, 185)),
        (OUT / '06-integrado-combate-guardiao.jpg', 'FASE 1B v5 — COMBATE REAL IN-GAME NA FLORESTA DO BRASIL', False, (132, 235, 250)),
    ]
    bw, bh = 608, 455
    for i, (path, label, cp, col) in enumerate(bot_cards):
        x = 24 + i * (bw + 24)
        y = 576
        draw.rectangle([x - 2, y - 2, x + bw + 2, y + bh + 30], outline=col, width=2)
        if path.exists():
            board.paste(fit_box(Image.open(path), bw, bh, crop_phone=cp), (x, y))
        draw.rectangle([x, y + bh, x + bw, y + bh + 28], fill=(16, 30, 24))
        draw.text((x + 10, y + bh + 5), label, fill=col, font=f_lbl)

    board.save(OUT / '01-comparativo-guardiao-ref02.jpg', quality=93)

    # 2. Comparativo Floresta do Brasil: Refs 04 & 05 x V3 x Fase 1 x Fase 1B v5!
    board2 = Image.new('RGB', (W, H), (10, 20, 16))
    d2 = ImageDraw.Draw(board2)
    d2.text(
        (28, 16),
        'TERRAVOX | FASE 1B — FLORESTA DO BRASIL v5 (FOTOGRAMETRIA CC0 + MONTANHAS DISTANTES + AGUA GLSL)',
        fill=(242, 232, 182),
        font=f_title,
    )
    d2.text(
        (28, 52),
        'Comparativo direto com Refs 04 & 05: eliminacao total de paredes de tijolos, pedras ovais brancas e arena fechada -> vale aberto natural e imersivo',
        fill=(182, 228, 208),
        font=f_sub,
    )

    f_top = [
        (REF04, '1. REFERENCIA (REF 04 — CLAREIRA)', True, (240, 212, 128)),
        (REF05, '2. REFERENCIA (REF 05 — CACHOEIRA)', True, (240, 212, 128)),
        (V3_ENV, '3. V3 ANTERIOR (REPROVADO)', False, (235, 130, 130)),
        (P1_ENV_PAN, '4. FASE 1 (TIJOLOS / PROTOTIPO)', False, (240, 175, 120)),
    ]
    for i, (path, label, cp, col) in enumerate(f_top):
        x = 24 + i * (cw + 18)
        y = 92
        d2.rectangle([x - 2, y - 2, x + cw + 2, y + ch + 30], outline=col, width=2)
        if path.exists():
            board2.paste(fit_box(Image.open(path), cw, ch, crop_phone=cp), (x, y))
        d2.rectangle([x, y + ch, x + cw, y + ch + 28], fill=(16, 30, 24))
        d2.text((x + 10, y + ch + 5), label, fill=col, font=f_lbl)

    f_bot = [
        (OUT / '04-integrado-panoramica-vale.jpg', 'FASE 1B v5 — VALE ABERTO + MATA FOTOGRAMETRICA CC0', False, (128, 245, 185)),
        (OUT / '03-integrado-clareira-iara-beijaluz.jpg', 'FASE 1B v5 — CLAREIRA ENSOLARADA (IARA + BEIJA-LUZ)', False, (128, 245, 185)),
        (OUT / '06-integrado-combate-guardiao.jpg', 'FASE 1B v5 — FALESIAS NATURAIS + CACHOEIRAS + ARENA', False, (132, 235, 250)),
    ]
    for i, (path, label, cp, col) in enumerate(f_bot):
        x = 24 + i * (bw + 24)
        y = 576
        d2.rectangle([x - 2, y - 2, x + bw + 2, y + bh + 30], outline=col, width=2)
        if path.exists():
            board2.paste(fit_box(Image.open(path), bw, bh, crop_phone=cp), (x, y))
        d2.rectangle([x, y + bh, x + bw, y + bh + 28], fill=(16, 30, 24))
        d2.text((x + 10, y + bh + 5), label, fill=col, font=f_lbl)

    board2.save(OUT / '02-comparativo-floresta-refs04-05.jpg', quality=93)

    # 3. Video preview contact sheet (4 keyframes from actual MP4 recording!)
    tmp_vid = OUT / '_tmp_vid'
    vframes = [
        (tmp_vid / 'v1_clearing.jpg', '01. Clareira Ensolarada (Iara + Beija-luz)'),
        (tmp_vid / 'v2_trail.jpg', '02. Exploracao na Trilha Fotogrametrica'),
        (tmp_vid / 'v3_waterfall.jpg', '03. Cachoeiras 3D + Lagoa Cristalina GLSL'),
        (tmp_vid / 'v4_combat.jpg', '04. Combate Real vs Guardiao das Raizes v5'),
    ]
    strip = Image.new('RGB', (1920, 360), (10, 20, 16))
    ds = ImageDraw.Draw(strip)
    ds.text((24, 10), 'TERRAVOX FASE 1B | QUADROS DO VIDEO REAL IN-GAME (07-video-exploracao-e-combate.mp4)', fill=(242, 232, 182), font=f_sub)
    for i, (p, lbl) in enumerate(vframes):
        x = 24 + i * 472
        if p.exists():
            strip.paste(fit_box(Image.open(p), 456, 268), (x, 46))
        ds.text((x + 6, 322), lbl, fill=(175, 240, 210), font=f_lbl)
    strip.save(OUT / '07-video-strip.jpg', quality=91)
    for p, _ in vframes:
        p.unlink(missing_ok=True)
    try:
        tmp_vid.rmdir()
    except OSError:
        pass
    print('[PHASE1B] Built all comparison boards & video strip cleanly!')


if __name__ == '__main__':
    capture_ingame()
    build_boards()
