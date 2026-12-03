#!/usr/bin/env python3
"""Captura real in-game WebGL2 (servidor offline `node dist/server.cjs`, perfil Equilibrado PBR+Sombras),
gravacao de video H.264 MP4 e montagem de pranchas comparativas (Ref Original x V3 x Fase 2)
para cada territorio da Fase 2 (mexico, egito, japao), executado sequencialmente!
"""
import argparse
import json
import os
import subprocess
import time
import urllib.request
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent.parent
OUT_BASE = ROOT / 'docs/validation/os-tvx-004-phase2'

CONFIGS = {
    'mexico': {
        'button': 'Vale do México',
        'title': 'VALE DO MEXICO — TEMPLOS DO SOL (REF 06)',
        'guardian_title': 'GUARDIAO DO SOL — COLOSSO DE TEOTIHUACAN (EXCLUSIVO)',
        'ref_env': Path('/home/antigravity/Screenshot_20261202_204411_ChatGPT.jpg'),
        'v3_env': ROOT / 'docs/validation/os-tvx-003/territories/02-mexico.jpg',
        'v3_gd': ROOT / 'docs/validation/os-tvx-003/renders/guardian_sunstone_v3.jpg',
        'gd_prefix': 'mexico-sunstone',
        'port': 3021,
        'shots': {
            'third': (0.0, 14.0, 'Math.PI', 0.14, 0.16, 4.6),
            'pan': (-3.2, 17.5, 'Math.PI', -0.18, 0.24, 8.2),
            'landmark': (5.2, 4.4, '1.55', -1.25, 0.24, 5.4),
            'gd_close': (0.0, -10.8, 'Math.PI', 0.20, 0.13, 5.2),
            'combat': (-1.4, -12.8, 'Math.PI - 0.16', 0.30, 0.16, 5.8),
        },
    },
    'egito': {
        'button': 'Areias do Egito',
        'title': 'AREIAS DO EGITO — VALE DO NILO E ESFINGE (REF 07)',
        'guardian_title': 'ESFINGE GUARDIA — SENTINELA DOURADA DO NILO (EXCLUSIVA)',
        'ref_env': Path('/home/antigravity/Screenshot_20261202_204417_ChatGPT.jpg'),
        'v3_env': ROOT / 'docs/validation/os-tvx-003/territories/03-egito.jpg',
        'v3_gd': ROOT / 'docs/validation/os-tvx-003/renders/guardian_sunstone_v3.jpg',
        'gd_prefix': 'egypt-sphinx',
        'port': 3022,
        'shots': {
            'third': (0.0, 14.0, 'Math.PI', 0.12, 0.15, 4.6),
            'pan': (-2.6, 17.8, 'Math.PI', -0.14, 0.22, 8.2),
            'landmark': (6.2, 6.2, '2.65', -0.36, 0.18, 5.0),
            'gd_close': (0.0, -10.8, 'Math.PI', 0.20, 0.13, 5.2),
            'combat': (-1.4, -12.8, 'Math.PI - 0.16', 0.30, 0.16, 5.8),
        },
    },
    'japao': {
        'button': 'Ilhas do Japão',
        'title': 'ILHAS DO JAPAO — MONTANHAS DE MOMIJI (REF 08)',
        'guardian_title': 'GUARDIAO DOS VENTOS — ESPIRITO CARMIM DOS PAGODES (EXCLUSIVO)',
        'ref_env': Path('/home/antigravity/Screenshot_20261202_204424_ChatGPT.jpg'),
        'v3_env': ROOT / 'docs/validation/os-tvx-003/territories/04-japao.jpg',
        'v3_gd': ROOT / 'docs/validation/os-tvx-003/renders/guardian_wind_v3.jpg',
        'gd_prefix': 'japan-wind',
        'port': 3023,
        'shots': {
            'third': (0.0, 14.0, 'Math.PI', 0.14, 0.15, 4.6),
            'pan': (-2.8, 17.5, 'Math.PI', -0.16, 0.23, 8.2),
            'landmark': (6.5, 6.0, '2.68', -0.36, 0.18, 5.2),
            'gd_close': (0.0, -10.8, 'Math.PI', 0.20, 0.13, 5.2),
            'combat': (-1.4, -12.8, 'Math.PI - 0.16', 0.30, 0.16, 5.8),
        },
    },
}


def start_server(port: int):
    env = os.environ.copy()
    env['NODE_ENV'] = 'production'
    env['PORT'] = str(port)
    proc = subprocess.Popen(
        ['node', 'dist/server.cjs'],
        cwd=str(ROOT),
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
    )
    base_url = f'http://127.0.0.1:{port}'
    deadline = time.time() + 25.0
    while time.time() < deadline:
        if proc.poll() is not None:
            out = proc.stdout.read().decode('utf-8', errors='replace') if proc.stdout else ''
            raise RuntimeError(f'Server exited early: {out}')
        try:
            with urllib.request.urlopen(f'{base_url}/', timeout=2) as res:
                if res.status == 200:
                    return proc, base_url
        except Exception:
            time.sleep(0.25)
    proc.terminate()
    raise RuntimeError('Server startup timeout')


def wait_frames(page, count=5, delay_ms=170):
    for _ in range(count):
        page.wait_for_timeout(delay_ms)


def enter_territory_balanced(page, base_url: str, tid: str, btn_name: str, player_name: str):
    page.goto(f'{base_url}/?qa=1', wait_until='domcontentloaded')
    page.locator('input').first.fill(player_name)
    page.get_by_role('button', name='INICIAR AVENTURA').click()
    page.wait_for_timeout(450)
    # Unlock Level 1 territories if needed via QA state or click directly (Level 1 has Brasil, Mexico, Egito, Japao!)
    # Check if button is enabled; if locked behind Brasil completion, unlock via localStorage QA seed
    btn = page.get_by_role('button', name=btn_name).first
    if btn.is_disabled():
        page.evaluate('''() => {
            const keys = Object.keys(localStorage).filter(k => k.toLowerCase().includes('terravox'));
            for (const k of keys) {
                try {
                    const obj = JSON.parse(localStorage.getItem(k) || '{}');
                    if (obj && typeof obj === 'object') {
                        obj.unlockedTerritories = Array.from(new Set([...(obj.unlockedTerritories || []), 'brasil', 'mexico', 'egito', 'japao']));
                        if (obj.profile) obj.profile.unlockedTerritories = obj.unlockedTerritories;
                        localStorage.setItem(k, JSON.stringify(obj));
                    }
                } catch {}
            }
        }''')
        page.reload(wait_until='domcontentloaded')
        page.wait_for_timeout(450)
        btn = page.get_by_role('button', name=btn_name).first

    btn.click()
    page.wait_for_function(
        f'() => Boolean(window.__terravoxV2) && window.__terravoxV2.getWorldPoints().territoryId === "{tid}"',
        timeout=60000,
    )
    wait_frames(page, 7, 170)
    cg = page.get_by_role('button', name='Fechar guia rápido')
    if cg.count() > 0 and cg.first.is_visible():
        cg.first.click()
        page.wait_for_timeout(160)
    page.keyboard.press('Escape')
    page.wait_for_timeout(260)
    page.get_by_role('button', name='Equilibrado').click()
    page.wait_for_timeout(200)
    page.get_by_role('button', name='CONTINUAR AVENTURA').click()
    page.get_by_role('button', name='CONTINUAR AVENTURA').wait_for(state='hidden', timeout=10000)
    page.evaluate('() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(() => requestAnimationFrame(r))))')
    wait_frames(page, 6, 170)


def fit_box(img: Image.Image, w: int, h: int, bg=(12, 20, 18), crop_phone=False) -> Image.Image:
    im = img.convert('RGB')
    if crop_phone:
        iw, ih = im.size
        im = im.crop((0, int(ih * 0.34), iw, int(ih * 0.66)))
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


def run_capture(tid: str):
    cfg = CONFIGS[tid]
    out = OUT_BASE / tid
    gd_dir = out / 'guardian'
    out.mkdir(parents=True, exist_ok=True)
    tmp_vid = out / '_tmp_vid'
    tmp_vid.mkdir(parents=True, exist_ok=True)

    server, base_url = start_server(cfg['port'])
    console_errors, page_errors, http_errors = [], [], []
    metrics = {'territory': tid}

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
            ctx = browser.new_context(viewport={'width': 1280, 'height': 720})
            ctx.route(
                '**/*',
                lambda r: r.continue_()
                if r.request.url.startswith(base_url) or r.request.url.startswith(('data:', 'blob:'))
                else r.abort(),
            )
            page = ctx.new_page()
            page.on('console', lambda m: console_errors.append(m.text) if m.type == 'error' else None)
            page.on('pageerror', lambda e: page_errors.append(str(e)))
            page.on('response', lambda r: http_errors.append(f'{r.status} {r.url}') if r.status >= 400 else None)

            enter_territory_balanced(page, base_url, tid, cfg['button'], f'Phase2_{tid}')

            def snap(key, fname, trigger_melee=False):
                x, z, yaw, cyaw, cpitch, cdist = cfg['shots'][key]
                melee_js = 'window.__terravoxV2.triggerAction("melee");' if trigger_melee else ''
                page.evaluate(f'''() => {{
                    window.__terravoxV2.teleportPlayer({x}, {z}, {yaw});
                    window.__terravoxV2.setCameraAngles({cyaw}, {cpitch}, {cdist});
                    {melee_js}
                }}''')
                wait_frames(page, 6 if not trigger_melee else 4, 170)
                page.screenshot(path=str(out / fname), type='jpeg', quality=93, timeout=90000)

            snap('third', '02-cenario-terceira-pessoa.jpg')
            metrics['renderInfoClearing'] = page.evaluate('() => window.__terravoxV2.rendererInfo()')
            snap('pan', '01-cenario-panoramica.jpg')
            snap('landmark', '03-marco-arquitetonico.jpg')
            snap('gd_close', '05-guardiao-encontro-close.jpg')
            snap('combat', '04-guardiao-combate.jpg', trigger_melee=True)
            metrics['renderInfoArena'] = page.evaluate('() => window.__terravoxV2.rendererInfo()')
            ctx.close()

            # Short H.264 MP4 gameplay video (exploration + movement + landmark + real combat!)
            t_vid_start = time.time()
            ctx_v = browser.new_context(
                viewport={'width': 960, 'height': 540},
                record_video_dir=str(tmp_vid),
                record_video_size={'width': 960, 'height': 540},
            )
            ctx_v.route(
                '**/*',
                lambda r: r.continue_()
                if r.request.url.startswith(base_url) or r.request.url.startswith(('data:', 'blob:'))
                else r.abort(),
            )
            pv = ctx_v.new_page()
            pv.on('console', lambda m: console_errors.append(m.text) if m.type == 'error' else None)
            pv.on('pageerror', lambda e: page_errors.append(str(e)))

            enter_territory_balanced(pv, base_url, tid, cfg['button'], f'Phase2Vid_{tid}')

            def raf_step(n=4):
                pv.evaluate(f'''() => new Promise(res => {{
                    let k = {n};
                    const tick = () => {{ if (--k <= 0) res(); else requestAnimationFrame(tick); }};
                    requestAnimationFrame(tick);
                }})''')

            x0, z0, yaw0, cy0, cp0, cd0 = cfg['shots']['third']
            pv.evaluate(f'''() => {{
                window.__terravoxV2.teleportPlayer({x0}, {z0}, {yaw0});
                window.__terravoxV2.setCameraAngles({cy0}, {cp0}, {cd0});
            }}''')
            raf_step(4)
            t_anim = time.time()
            raf_step(6)

            # Walk forward along ceremonial path
            pv.keyboard.down('KeyW')
            raf_step(16)
            pv.keyboard.up('KeyW')

            # Landmark view
            xl, zl, yawl, cyl, cpl, cdl = cfg['shots']['landmark']
            pv.evaluate(f'''() => {{
                window.__terravoxV2.teleportPlayer({xl}, {zl}, {yawl});
                window.__terravoxV2.setCameraAngles({cyl}, {cpl}, {cdl});
            }}''')
            raf_step(10)

            # Real-time Guardian combat
            xc, zc, yawc, cyc, cpc, cdc = cfg['shots']['combat']
            pv.evaluate(f'''() => {{
                window.__terravoxV2.teleportPlayer({xc}, {zc}, {yawc});
                window.__terravoxV2.setCameraAngles({cyc}, {cpc}, {cdc});
            }}''')
            raf_step(8)
            for _ in range(3):
                pv.evaluate('() => window.__terravoxV2.triggerAction("melee")')
                raf_step(6)

            t_anim_end = time.time()
            raw_webm = Path(pv.video.path())
            ctx_v.close()
            browser.close()

            mp4_out = out / '08-video-exploracao-combate.mp4'
            if raw_webm.exists() and raw_webm.stat().st_size > 1000:
                raw_dur_str = subprocess.check_output([
                    'ffprobe', '-v', 'error', '-show_entries', 'format=duration',
                    '-of', 'default=noprint_wrappers=1:nokey=1', str(raw_webm),
                ]).decode().strip()
                raw_dur = float(raw_dur_str) if raw_dur_str not in ('', 'N/A') else 0.0
                play_dur = max(6.0, t_anim_end - t_anim)
                trim = max(0.0, raw_dur - play_dur - 0.5) if raw_dur > play_dur + 1.0 else 0.0
                cmd = ['ffmpeg', '-y']
                if trim > 0.5:
                    cmd += ['-ss', f'{trim:.2f}']
                cmd += [
                    '-i', str(raw_webm),
                    '-c:v', 'libx264', '-preset', 'fast', '-crf', '24', '-pix_fmt', 'yuv420p',
                    '-movflags', '+faststart', str(mp4_out),
                ]
                subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                raw_webm.unlink(missing_ok=True)
                dur_str = subprocess.check_output([
                    'ffprobe', '-v', 'error', '-show_entries', 'format=duration',
                    '-of', 'default=noprint_wrappers=1:nokey=1', str(mp4_out),
                ]).decode().strip()
                dur = float(dur_str) if dur_str not in ('', 'N/A') else 10.0
                metrics['videoBytes'] = mp4_out.stat().st_size
                metrics['videoDurationSec'] = round(dur, 2)
    finally:
        server.terminate()
        try:
            server.wait(timeout=5)
        except Exception:
            server.kill()
        try:
            tmp_vid.rmdir()
        except OSError:
            pass

    metrics['consoleErrors'] = console_errors
    metrics['pageErrors'] = page_errors
    metrics['httpErrors'] = http_errors
    (out / 'report.json').write_text(json.dumps(metrics, indent=2, ensure_ascii=False) + '\n')

    # Build comparison boards & video contact strip!
    f_title = load_font(26)
    f_sub = load_font(16)
    f_lbl = load_font(15)
    W, H = 1920, 1080

    # Board 1: Environment Comparison (Ref Original x V3 Anterior x Fase 2 Panoramic / 3rd / Landmark)
    b1 = Image.new('RGB', (W, H), (12, 18, 20))
    d1 = ImageDraw.Draw(b1)
    d1.text((28, 16), f'TERRAVOX FASE 2 | {cfg["title"]}', fill=(246, 232, 178), font=f_title)
    d1.text((28, 52), 'Comparativo direto: Referencia Original do PO x V3 Anterior (reprovado) x Fase 2 (terreno fotogrametrico CC0 + arquitetura e atmosfera exclusivas)', fill=(185, 225, 215), font=f_sub)

    top_env = [
        (cfg['ref_env'], '1. REFERENCIA ORIGINAL DO PO', True, (242, 212, 128)),
        (cfg['v3_env'], '2. V3 ANTERIOR (BLOCADO / REPROVADO)', False, (238, 128, 128)),
        (out / '01-cenario-panoramica.jpg', '3. FASE 2 — VISTA PANORAMICA REAL IN-GAME', False, (128, 245, 185)),
    ]
    bw, bh = 608, 435
    for i, (p_img, lbl, cp, col) in enumerate(top_env):
        x = 24 + i * (bw + 24)
        y = 92
        d1.rectangle([x - 2, y - 2, x + bw + 2, y + bh + 30], outline=col, width=2)
        if p_img.exists():
            b1.paste(fit_box(Image.open(p_img), bw, bh, crop_phone=cp), (x, y))
        d1.rectangle([x, y + bh, x + bw, y + bh + 28], fill=(16, 28, 26))
        d1.text((x + 10, y + bh + 6), lbl, fill=col, font=f_lbl)

    bot_env = [
        (out / '02-cenario-terceira-pessoa.jpg', 'FASE 2 — 3A PESSOA INTEGRADA (IARA + BEIJA-LUZ)', False, (128, 245, 185)),
        (out / '03-marco-arquitetonico.jpg', 'FASE 2 — MARCO ARQUITETONICO & AGUA GLSL', False, (128, 245, 185)),
        (out / '04-guardiao-combate.jpg', 'FASE 2 — COMBATE REAL CONTRA GUARDIAO EXCLUSIVO', False, (132, 235, 250)),
    ]
    for i, (p_img, lbl, cp, col) in enumerate(bot_env):
        x = 24 + i * (bw + 24)
        y = 576
        d1.rectangle([x - 2, y - 2, x + bw + 2, y + bh + 30], outline=col, width=2)
        if p_img.exists():
            b1.paste(fit_box(Image.open(p_img), bw, bh, crop_phone=cp), (x, y))
        d1.rectangle([x, y + bh, x + bw, y + bh + 28], fill=(16, 28, 26))
        d1.text((x + 10, y + bh + 6), lbl, fill=col, font=f_lbl)
    b1.save(out / '06-comparativo-cenario.jpg', quality=93)

    # Board 2: Guardian Comparison (V3 Guardian x Fase 2 Front / 3/4 / Fullbody / In-Game)
    b2 = Image.new('RGB', (W, H), (12, 18, 20))
    d2 = ImageDraw.Draw(b2)
    d2.text((28, 16), f'TERRAVOX FASE 2 | {cfg["guardian_title"]}', fill=(246, 232, 178), font=f_title)
    d2.text((28, 52), 'Evolucao completa: V3 Anterior (blocos geometricos) -> Fase 2 (escultura anatomica continua MPFB2 CC0, 53 ossos, 14 animacoes, identidade unica)', fill=(185, 225, 215), font=f_sub)

    pref = cfg['gd_prefix']
    top_gd = [
        (cfg['v3_gd'], '1. GUARDIAO V3 ANTERIOR (REPROVADO)', False, (238, 128, 128)),
        (gd_dir / f'01-{pref}-front.jpg', '2. FASE 2 — FRENTE (CYCLES STUDIO)', False, (128, 245, 185)),
        (gd_dir / f'02-{pref}-3q.jpg', '3. FASE 2 — PERSPECTIVA 3/4', False, (128, 245, 185)),
    ]
    for i, (p_img, lbl, cp, col) in enumerate(top_gd):
        x = 24 + i * (bw + 24)
        y = 92
        d2.rectangle([x - 2, y - 2, x + bw + 2, y + bh + 30], outline=col, width=2)
        if p_img.exists():
            b2.paste(fit_box(Image.open(p_img), bw, bh, crop_phone=cp), (x, y))
        d2.rectangle([x, y + bh, x + bw, y + bh + 28], fill=(16, 28, 26))
        d2.text((x + 10, y + bh + 6), lbl, fill=col, font=f_lbl)

    bot_gd = [
        (gd_dir / f'03-{pref}-profile.jpg', 'FASE 2 — PERFIL ESCULTURAL', False, (128, 245, 185)),
        (gd_dir / f'04-{pref}-fullbody.jpg', 'FASE 2 — CORPO INTEIRO (SILHUETA UNICA)', False, (128, 245, 185)),
        (out / '05-guardiao-encontro-close.jpg', 'FASE 2 — ENCONTRO REAL IN-GAME (PBR + SOMBRAS)', False, (132, 235, 250)),
    ]
    for i, (p_img, lbl, cp, col) in enumerate(bot_gd):
        x = 24 + i * (bw + 24)
        y = 576
        d2.rectangle([x - 2, y - 2, x + bw + 2, y + bh + 30], outline=col, width=2)
        if p_img.exists():
            b2.paste(fit_box(Image.open(p_img), bw, bh, crop_phone=cp), (x, y))
        d2.rectangle([x, y + bh, x + bw, y + bh + 28], fill=(16, 28, 26))
        d2.text((x + 10, y + bh + 6), lbl, fill=col, font=f_lbl)
    b2.save(out / '07-comparativo-guardiao.jpg', quality=93)

    # Extract 4 real keyframes from MP4 for video contact sheet
    mp4_out = out / '08-video-exploracao-combate.mp4'
    if mp4_out.exists():
        dur = metrics.get('videoDurationSec', 10.0)
        strip = Image.new('RGB', (1920, 360), (12, 18, 20))
        ds = ImageDraw.Draw(strip)
        ds.text((24, 10), f'TERRAVOX FASE 2 | QUADROS REAIS DO VIDEO ({tid.upper()} | {dur:.1f}s H.264)', fill=(246, 232, 178), font=f_sub)
        labels = ['01. Entrada & Exploracao', '02. Movimentacao na Trilha', '03. Marco Arquitetonico', '04. Combate Real vs Guardiao']
        for i, (frac, lbl) in enumerate(zip([0.08, 0.34, 0.60, 0.86], labels)):
            tf = out / f'_kf_{i}.jpg'
            subprocess.run(['ffmpeg', '-y', '-ss', f'{dur * frac:.2f}', '-i', str(mp4_out), '-frames:v', '1', '-q:v', '2', str(tf)], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            im = fit_box(Image.open(tf), 456, 268)
            x = 24 + i * 472
            strip.paste(im, (x, 46))
            ds.text((x + 6, 322), lbl, fill=(175, 240, 210), font=f_lbl)
            tf.unlink(missing_ok=True)
        strip.save(out / '08-video-strip.jpg', quality=92)

    print(f'[PHASE2-{tid.upper()}] Capture + boards + MP4 done! Errors: {len(console_errors)}/{len(page_errors)}/{len(http_errors)}')


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--territory', required=True, choices=['mexico', 'egito', 'japao'])
    args = ap.parse_args()
    run_capture(args.territory)
