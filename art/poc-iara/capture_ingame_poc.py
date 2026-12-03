#!/usr/bin/env python3
"""Captura real dentro do jogo TerraVox (servidor offline `node dist/server.cjs`, perfil Equilibrado PBR+Sombras)
e gera prancha comparativa oficial da Prova de Conceito da Iara (`docs/validation/poc-iara/iara-poc-sheet.jpg`)."""
import json
import os
import subprocess
import time
import urllib.request
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent.parent
OUT = ROOT / 'docs/validation/poc-iara'
OUT.mkdir(parents=True, exist_ok=True)
REF01 = Path('/home/antigravity/Screenshot_20261202_203128_ChatGPT.jpg')

PORT = 3014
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


def capture_ingame():
    server = start_server()
    console_errors = []
    page_errors = []
    http_errors = []
    metrics = {}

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
            ctx.route('**/*', lambda r: r.continue_() if r.request.url.startswith(BASE_URL) or r.request.url.startswith(('data:', 'blob:')) else r.abort())
            page = ctx.new_page()
            page.on('console', lambda msg: console_errors.append(msg.text) if msg.type == 'error' else None)
            page.on('pageerror', lambda err: page_errors.append(str(err)))
            page.on('response', lambda res: http_errors.append(f'{res.status} {res.url}') if res.status >= 400 else None)

            page.goto(f'{BASE_URL}/?qa=1', wait_until='domcontentloaded')
            page.locator('input').first.fill('IaraPoC')
            page.get_by_role('button', name='INICIAR AVENTURA').click()
            page.wait_for_timeout(500)

            # Entra na Floresta do Brasil e aguarda cena 3D real carregada
            page.get_by_role('button', name='Floresta do Brasil').first.click()
            page.wait_for_function(
                '() => Boolean(window.__terravoxV2) && window.__terravoxV2.getWorldPoints().territoryId === "brasil"',
                timeout=45000,
            )
            for _ in range(8):
                page.wait_for_timeout(180)

            close_guide = page.get_by_role('button', name='Fechar guia rápido')
            if close_guide.count() > 0 and close_guide.first.is_visible():
                close_guide.first.click()
                page.wait_for_timeout(200)

            # Ativa perfil Equilibrado (PBR + Sombras reais) via menu de Pausa real do jogo
            page.keyboard.press('Escape')
            page.wait_for_timeout(350)
            page.get_by_role('button', name='Equilibrado').click()
            page.wait_for_timeout(300)
            page.get_by_role('button', name='CONTINUAR AVENTURA').click()
            for _ in range(8):
                page.wait_for_timeout(180)

            metrics['initialState'] = page.evaluate('() => window.__terravoxV2.getState()')

            # 1. Captura 3a pessoa oficial dentro do jogo (Floresta do Brasil em Equilibrado PBR + Sombras!)
            page.evaluate('''() => {
                window.__terravoxV2.teleportPlayer(0.0, 16.0, Math.PI);
                window.__terravoxV2.setCameraAngles(0.28, 0.22, 4.1);
            }''')
            for _ in range(8):
                page.wait_for_timeout(180)
            page.screenshot(path=str(OUT / '05-iara-poc-ingame.jpg'), type='jpeg', quality=92)

            # 2. Captura frontal/3/4 aproximada dentro do motor WebGL2 (Iara voltada para a camera com a floresta iluminada ao fundo!)
            page.evaluate('''() => {
                window.__terravoxV2.teleportPlayer(0.0, 14.5, 0.28);
                window.__terravoxV2.setCameraAngles(0.0, 0.14, 2.35);
            }''')
            for _ in range(8):
                page.wait_for_timeout(180)
            page.screenshot(path=str(OUT / '06-iara-poc-ingame-front.jpg'), type='jpeg', quality=92)

            metrics['renderInfo'] = page.evaluate('() => window.__terravoxV2.rendererInfo()')
            metrics['consoleErrors'] = console_errors
            metrics['pageErrors'] = page_errors
            metrics['httpErrors'] = http_errors
            browser.close()
    finally:
        server.terminate()
        try:
            server.wait(timeout=5)
        except Exception:
            server.kill()

    (OUT / 'ingame-capture-report.json').write_text(json.dumps(metrics, indent=2, ensure_ascii=False) + '\n')
    print('[POC] In-game captures saved. Errors:', len(console_errors), len(page_errors), len(http_errors))


def fit_box(img: Image.Image, w: int, h: int, bg=(18, 26, 22)) -> Image.Image:
    canvas = Image.new('RGB', (w, h), bg)
    im = img.convert('RGB')
    scale = min(w / im.width, h / im.height)
    nw, nh = max(1, int(im.width * scale)), max(1, int(im.height * scale))
    im = im.resize((nw, nh), Image.Resampling.LANCZOS)
    canvas.paste(im, ((w - nw) // 2, (h - nh) // 2))
    return canvas


def build_proof_sheet():
    panels = [
        ('REF 01 — Objetivo Visual (PO)', REF01, True),
        ('1. Frente (Render Real 3D)', OUT / '01-iara-poc-front-face.jpg', False),
        ('2. Perspectiva 3/4 (Render Real 3D)', OUT / '02-iara-poc-3q-perspective.jpg', False),
        ('3. Perfil (Render Real 3D)', OUT / '03-iara-poc-profile.jpg', False),
        ('4. Corpo Inteiro (Render Real 3D)', OUT / '04-iara-poc-fullbody.jpg', False),
        ('5. In-Game 3a Pessoa (WebGL2)', OUT / '05-iara-poc-ingame.jpg', False),
    ]
    pw, ph = 520, 440
    header_h = 34
    pad = 16
    cols, rows = 3, 2
    W = cols * pw + (cols + 1) * pad
    H = 60 + rows * (ph + header_h) + (rows + 1) * pad
    sheet = Image.new('RGB', (W, H), (14, 20, 17))
    draw = ImageDraw.Draw(sheet)

    try:
        font_title = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 22)
        font_lbl = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 15)
    except Exception:
        font_title = ImageFont.load_default()
        font_lbl = ImageFont.load_default()

    draw.text((pad, 16), 'TERRAVOX — PROVA DE CONCEITO IARA (MODELO 3D REAL CC0 + GLB NO JOGO)', fill=(235, 245, 232), font=font_title)

    for idx, (label, path, crop_ref) in enumerate(panels):
        c = idx % cols
        r = idx // cols
        x0 = pad + c * (pw + pad)
        y0 = 60 + pad + r * (ph + header_h + pad)
        draw.rectangle([x0, y0, x0 + pw, y0 + header_h], fill=(26, 46, 36))
        draw.text((x0 + 10, y0 + 8), label, fill=(242, 238, 215), font=font_lbl)
        if path.exists():
            src = Image.open(path)
            if crop_ref:
                # Remove barras do celular na captura Ref 01 para comparacao limpa lado a lado
                src = src.crop((0, int(src.height * 0.28), src.width, int(src.height * 0.78)))
            im = fit_box(src, pw, ph)
            sheet.paste(im, (x0, y0 + header_h))
        draw.rectangle([x0, y0, x0 + pw, y0 + header_h + ph], outline=(78, 124, 96), width=2)

    out_sheet = OUT / 'iara-poc-sheet.jpg'
    sheet.save(out_sheet, quality=92)
    print('[POC] Saved comparison sheet:', out_sheet)


if __name__ == '__main__':
    capture_ingame()
    build_proof_sheet()
