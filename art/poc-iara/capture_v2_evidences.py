#!/usr/bin/env python3
"""Captura real dentro do jogo TerraVox (servidor offline `node dist/server.cjs`, perfil Equilibrado PBR+Sombras)
para o refinamento da Iara (PoC v2):
  - 05-iara-v2-ingame.jpg: Captura real 3a pessoa na Floresta do Brasil
  - 06-iara-v2-ingame-close.jpg: Captura real aproximada (rosto, cabelo, traje e cajado em WebGL2)
  - 07-iara-comparison-poc1-vs-poc2-vs-ref01.jpg: Comparativo Ref 01 x PoC v1 x PoC v2 Refinada
  - 08-iara-animations-walk-run-attack.mp4 + 08-iara-animations-strip.jpg: Video curto real + quadros-chave
    das animacoes de Caminhada (Walk), Corrida (Run) e Ataque (AttackBasic) dentro do motor!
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
OUT_V1 = ROOT / 'docs/validation/poc-iara'
OUT_V2 = ROOT / 'docs/validation/poc-iara-v2'
OUT_V2.mkdir(parents=True, exist_ok=True)
REF01 = Path('/home/antigravity/Screenshot_20261202_203128_ChatGPT.jpg')

PORT = 3016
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


def capture_ingame_and_video():
    server = start_server()
    console_errors = []
    page_errors = []
    http_errors = []
    metrics = {'statesObserved': []}
    tmp_vid_dir = OUT_V2 / '_tmp_video'
    tmp_vid_dir.mkdir(parents=True, exist_ok=True)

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
            # 1. Contexto estatico de alta nitidez para capturas 05 e 06 (1280x720, Equilibrado PBR+Sombras)
            ctx = browser.new_context(viewport={'width': 1280, 'height': 720})
            ctx.route('**/*', lambda r: r.continue_() if r.request.url.startswith(BASE_URL) or r.request.url.startswith(('data:', 'blob:')) else r.abort())
            page = ctx.new_page()
            page.on('console', lambda msg: console_errors.append(msg.text) if msg.type == 'error' else None)
            page.on('pageerror', lambda err: page_errors.append(str(err)))
            page.on('response', lambda res: http_errors.append(f'{res.status} {res.url}') if res.status >= 400 else None)

            page.goto(f'{BASE_URL}/?qa=1', wait_until='domcontentloaded')
            page.locator('input').first.fill('IaraPoCV2')
            page.get_by_role('button', name='INICIAR AVENTURA').click()
            page.wait_for_timeout(450)

            page.get_by_role('button', name='Floresta do Brasil').first.click()
            page.wait_for_function(
                '() => Boolean(window.__terravoxV2) && window.__terravoxV2.getWorldPoints().territoryId === "brasil"',
                timeout=45000,
            )
            wait_frames(page, 6, 170)

            close_guide = page.get_by_role('button', name='Fechar guia rápido')
            if close_guide.count() > 0 and close_guide.first.is_visible():
                close_guide.first.click()
                page.wait_for_timeout(200)

            # Ativa perfil Equilibrado (PBR + Sombras reais!)
            page.keyboard.press('Escape')
            page.wait_for_timeout(350)
            page.get_by_role('button', name='Equilibrado').click()
            page.wait_for_timeout(300)
            page.get_by_role('button', name='CONTINUAR AVENTURA').click()
            wait_frames(page, 8, 170)

            # 05: Captura real 3a pessoa na Floresta do Brasil
            page.evaluate('''() => {
                window.__terravoxV2.teleportPlayer(0.0, 16.0, Math.PI);
                window.__terravoxV2.setCameraAngles(0.28, 0.22, 4.1);
            }''')
            wait_frames(page, 8, 170)
            page.screenshot(path=str(OUT_V2 / '05-iara-v2-ingame.jpg'), type='jpeg', quality=92)

            # 06: Captura real aproximada dentro do jogo (rosto, cabelo, traje e cajado Agua-da-Mata iluminados pela floresta!)
            page.evaluate('''() => {
                window.__terravoxV2.teleportPlayer(0.0, 14.5, 0.28);
                window.__terravoxV2.setCameraAngles(0.0, 0.14, 2.25);
            }''')
            wait_frames(page, 8, 170)
            page.screenshot(path=str(OUT_V2 / '06-iara-v2-ingame-close.jpg'), type='jpeg', quality=92)
            metrics['renderInfo'] = page.evaluate('() => window.__terravoxV2.rendererInfo()')
            ctx.close()

            # 2. Contexto com gravacao de video curto (960x540 -> H.264 MP4) demonstrando Walk, Run e AttackBasic!
            t_vid_created = time.time()
            ctx_v = browser.new_context(
                viewport={'width': 960, 'height': 540},
                record_video_dir=str(tmp_vid_dir),
                record_video_size={'width': 960, 'height': 540},
            )
            ctx_v.route('**/*', lambda r: r.continue_() if r.request.url.startswith(BASE_URL) or r.request.url.startswith(('data:', 'blob:')) else r.abort())
            pv = ctx_v.new_page()
            pv.on('console', lambda msg: console_errors.append(msg.text) if msg.type == 'error' else None)
            pv.on('pageerror', lambda err: page_errors.append(str(err)))

            pv.goto(f'{BASE_URL}/?qa=1', wait_until='domcontentloaded')
            pv.locator('input').first.fill('IaraAnimV2')
            pv.get_by_role('button', name='INICIAR AVENTURA').click()
            pv.wait_for_timeout(400)
            pv.get_by_role('button', name='Floresta do Brasil').first.click()
            pv.wait_for_function(
                '() => Boolean(window.__terravoxV2) && window.__terravoxV2.getWorldPoints().territoryId === "brasil"',
                timeout=45000,
            )
            wait_frames(pv, 5, 150)
            cg = pv.get_by_role('button', name='Fechar guia rápido')
            if cg.count() > 0 and cg.first.is_visible():
                cg.first.click()
                pv.wait_for_timeout(150)

            # Mantem Equilibrado (PBR + Sombras) durante a demonstracao de animacoes!
            pv.keyboard.press('Escape')
            pv.wait_for_timeout(250)
            pv.get_by_role('button', name='Equilibrado').click()
            pv.wait_for_timeout(200)
            pv.get_by_role('button', name='CONTINUAR AVENTURA').click()
            wait_frames(pv, 5, 150)

            # Posicao inicial na clareira aberta (camera lateral-3/4 para ver pernas, capa, cabelo e cajado!)
            pv.evaluate('''() => {
                window.__terravoxV2.teleportPlayer(0.0, 17.5, Math.PI);
                window.__terravoxV2.setCameraAngles(0.95, 0.16, 3.8);
            }''')
            wait_frames(pv, 4, 150)
            t_anim_start = time.time()
            pv.screenshot(path=str(tmp_vid_dir / 'frame_idle.jpg'), type='jpeg', quality=90)
            wait_frames(pv, 4, 140)

            # A. Caminhada (Walk): segura KeyW
            pv.keyboard.down('KeyW')
            walk_shot_taken = False
            for step in range(12):
                pv.wait_for_timeout(170)
                st = pv.evaluate('() => window.__terravoxV2.getState().player.state')
                metrics['statesObserved'].append(st)
                if not walk_shot_taken and st == 'Walk' and step >= 3:
                    pv.screenshot(path=str(tmp_vid_dir / 'frame_walk.jpg'), type='jpeg', quality=90)
                    walk_shot_taken = True
            if not walk_shot_taken:
                pv.screenshot(path=str(tmp_vid_dir / 'frame_walk.jpg'), type='jpeg', quality=90)
            pv.keyboard.up('KeyW')
            wait_frames(pv, 3, 140)

            # B. Ataque com Cajado (AttackBasic — stamina 100%, combo 3 golpes em angulo 3/4 frontal!)
            pv.evaluate('''() => {
                window.__terravoxV2.teleportPlayer(0.0, 14.5, 0.35);
                window.__terravoxV2.setCameraAngles(0.0, 0.16, 3.15);
            }''')
            wait_frames(pv, 3, 140)
            atk_shot_taken = False
            for atk_i in range(3):
                pv.evaluate('() => window.__terravoxV2.triggerAction("melee")')
                for k in range(5):
                    pv.wait_for_timeout(160)
                    st = pv.evaluate('() => window.__terravoxV2.getState().player.state')
                    metrics['statesObserved'].append(st)
                    if not atk_shot_taken and st == 'AttackBasic':
                        pv.screenshot(path=str(tmp_vid_dir / 'frame_attack.jpg'), type='jpeg', quality=90)
                        atk_shot_taken = True
            if not atk_shot_taken:
                pv.screenshot(path=str(tmp_vid_dir / 'frame_attack.jpg'), type='jpeg', quality=90)
            wait_frames(pv, 3, 140)

            # C. Corrida (Run): segura ShiftLeft + KeyW (apos esquiva breve inicial de 0.30s entra em sprint Run!)
            pv.evaluate('''() => {
                window.__terravoxV2.teleportPlayer(0.0, 17.8, Math.PI);
                window.__terravoxV2.setCameraAngles(1.05, 0.16, 4.1);
            }''')
            wait_frames(pv, 3, 140)
            pv.keyboard.down('ShiftLeft')
            pv.keyboard.down('KeyW')
            run_shot_taken = False
            run_frames = 0
            for step in range(48):
                pv.wait_for_timeout(170)
                st = pv.evaluate('() => window.__terravoxV2.getState().player.state')
                metrics['statesObserved'].append(st)
                if st == 'Run':
                    run_frames += 1
                    if not run_shot_taken and run_frames >= 3:
                        pv.screenshot(path=str(tmp_vid_dir / 'frame_run.jpg'), type='jpeg', quality=90)
                        run_shot_taken = True
                    if run_frames >= 7:
                        break
            if not run_shot_taken:
                pv.screenshot(path=str(tmp_vid_dir / 'frame_run.jpg'), type='jpeg', quality=90)
            pv.keyboard.up('KeyW')
            pv.keyboard.up('ShiftLeft')
            wait_frames(pv, 4, 150)
            raw_webm = Path(pv.video.path())
            ctx_v.close()
            browser.close()

            # Converte para H.264 MP4 enxuto e compativel, iniciando exatamente na demonstracao 3D
            final_mp4 = OUT_V2 / '08-iara-animations-walk-run-attack.mp4'
            trim_start = max(0.0, t_anim_start - t_vid_created - 0.5)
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

    metrics['statesUnique'] = sorted(set(metrics['statesObserved']))
    metrics['consoleErrors'] = console_errors
    metrics['pageErrors'] = page_errors
    metrics['httpErrors'] = http_errors
    (OUT_V2 / 'ingame-v2-report.json').write_text(json.dumps(metrics, indent=2, ensure_ascii=False) + '\n')
    print('[POC-V2] Captures & video done! Unique states:', metrics['statesUnique'], 'Errors:', len(console_errors), len(page_errors), len(http_errors))


def fit_box(img: Image.Image, w: int, h: int, bg=(18, 26, 22)) -> Image.Image:
    canvas = Image.new('RGB', (w, h), bg)
    im = img.convert('RGB')
    scale = min(w / im.width, h / im.height)
    nw, nh = max(1, int(im.width * scale)), max(1, int(im.height * scale))
    im = im.resize((nw, nh), Image.Resampling.LANCZOS)
    canvas.paste(im, ((w - nw) // 2, (h - nh) // 2))
    return canvas


def build_comparison_and_strip():
    try:
        font_title = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 22)
        font_lbl = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 15)
    except Exception:
        font_title = ImageFont.load_default()
        font_lbl = ImageFont.load_default()

    # 1. Prancha Comparativa Oficial: Ref 01 x PoC v1 x PoC v2 Refinada (Rosto + Corpo/In-Game)
    panels = [
        ('REFERÊNCIA ORIGINAL (PO — Ref 01)', REF01, True),
        ('POC v1 ANTERIOR — Rosto Frontal', OUT_V1 / '01-iara-poc-front-face.jpg', False),
        ('POC v2 REFINADA — Rosto Frontal', OUT_V2 / '01-iara-v2-front-face.jpg', False),
        ('POC v1 ANTERIOR — Corpo Inteiro', OUT_V1 / '04-iara-poc-fullbody.jpg', False),
        ('POC v2 REFINADA — Corpo Inteiro', OUT_V2 / '04-iara-v2-fullbody.jpg', False),
        ('POC v2 REFINADA — In-Game WebGL2', OUT_V2 / '06-iara-v2-ingame-close.jpg', False),
    ]
    pw, ph = 520, 460
    header_h = 34
    pad = 16
    cols, rows = 3, 2
    W = cols * pw + (cols + 1) * pad
    H = 62 + rows * (ph + header_h) + (rows + 1) * pad
    sheet = Image.new('RGB', (W, H), (14, 20, 17))
    draw = ImageDraw.Draw(sheet)
    draw.text((pad, 16), 'TERRAVOX — COMPARATIVO IARA: REFERÊNCIA ORIGINAL × POC v1 × POC v2 REFINADA', fill=(235, 245, 232), font=font_title)

    for idx, (label, path, crop_ref) in enumerate(panels):
        c = idx % cols
        r = idx // cols
        x0 = pad + c * (pw + pad)
        y0 = 62 + pad + r * (ph + header_h + pad)
        hdr_col = (28, 64, 46) if 'REFINADA' in label else (26, 44, 36)
        draw.rectangle([x0, y0, x0 + pw, y0 + header_h], fill=hdr_col)
        draw.text((x0 + 10, y0 + 8), label, fill=(244, 240, 218), font=font_lbl)
        if path.exists():
            src = Image.open(path)
            if crop_ref:
                src = src.crop((0, int(src.height * 0.28), src.width, int(src.height * 0.78)))
            sheet.paste(fit_box(src, pw, ph), (x0, y0 + header_h))
        outline_col = (110, 190, 145) if 'REFINADA' in label else (74, 118, 92)
        draw.rectangle([x0, y0, x0 + pw, y0 + header_h + ph], outline=outline_col, width=2)

    out_cmp = OUT_V2 / '07-iara-comparison-poc1-vs-poc2-vs-ref01.jpg'
    sheet.save(out_cmp, quality=92)
    print('[POC-V2] Saved comparison board:', out_cmp)

    # 2. Prancha de Quadros-Chave das Animacoes (Idle / Walk / Run / AttackBasic)
    tmp_dir = OUT_V2 / '_tmp_video'
    anim_panels = [
        ('1. Postura Base (Idle)', tmp_dir / 'frame_idle.jpg'),
        ('2. Caminhada (Walk)', tmp_dir / 'frame_walk.jpg'),
        ('3. Corrida (Run)', tmp_dir / 'frame_run.jpg'),
        ('4. Ataque com Cajado (AttackBasic)', tmp_dir / 'frame_attack.jpg'),
    ]
    aw, ah = 600, 340
    W2 = 2 * aw + 3 * pad
    H2 = 60 + 2 * (ah + header_h) + 3 * pad
    strip = Image.new('RGB', (W2, H2), (14, 20, 17))
    d2 = ImageDraw.Draw(strip)
    d2.text((pad, 16), 'TERRAVOX — ANIMAÇÕES EM TEMPO REAL NO JOGO (WEBGL2 · EQUILIBRADO PBR+SOMBRAS)', fill=(235, 245, 232), font=font_title)
    for idx, (label, path) in enumerate(anim_panels):
        c = idx % 2
        r = idx // 2
        x0 = pad + c * (aw + pad)
        y0 = 60 + pad + r * (ah + header_h + pad)
        d2.rectangle([x0, y0, x0 + aw, y0 + header_h], fill=(28, 60, 44))
        d2.text((x0 + 10, y0 + 8), label, fill=(244, 240, 218), font=font_lbl)
        if path.exists():
            strip.paste(fit_box(Image.open(path), aw, ah), (x0, y0 + header_h))
        d2.rectangle([x0, y0, x0 + aw, y0 + header_h + ah], outline=(96, 168, 128), width=2)
    out_strip = OUT_V2 / '08-iara-animations-strip.jpg'
    strip.save(out_strip, quality=92)
    print('[POC-V2] Saved animation strip:', out_strip)

    # Limpa diretorio temporario de frames brutos
    for fp in tmp_dir.glob('*'):
        fp.unlink(missing_ok=True)
    tmp_dir.rmdir()


if __name__ == '__main__':
    capture_ingame_and_video()
    build_comparison_and_strip()
