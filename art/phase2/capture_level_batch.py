#!/usr/bin/env python3
"""Captura enxuta por nivel (OS-TVX-004 — Opcao 2: Niveis 2 a 5).

Economia de creditos:
- 1 unico servidor offline (`node dist/server.cjs`) e 1 navegador Playwright compartilhado pelos 4 territorios do nivel.
- 3 capturas reais WebGL2 (perfil Equilibrado PBR+Sombras) por territorio:
  01-panoramica.jpg, 02-terceira-pessoa.jpg, 03-guardiao.jpg + report.json.
- 1 prancha consolidada por nivel: docs/validation/os-tvx-004-phase2/nivel-0X/prancha-nivel-0X.jpg.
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

LEVELS = {
    2: [
        ('andes', 'Cordilheira dos Andes', 'Guardião dos Picos (Colosso Glacial)'),
        ('oceano', 'Recifes do Pacífico', 'Titã dos Corais (Caranguejo-Recife)'),
        ('savana', 'Savanas da África', 'Guardião dos Baobás (Fera-Baobá Solar)'),
        ('espaco', 'Estação Estelar', 'Arconte Orbital (Astrolábio Celeste)'),
    ],
    3: [
        ('india', 'Templos da Índia', 'Guardião do Lótus (Naga de 3 Cabeças)'),
        ('china', 'Muralhas da China', 'Guardião da Muralha (Dragão de Jade)'),
        ('grecia', 'Ruínas da Grécia', 'Guardião da Ágora (Autômato Clássico)'),
        ('australia', 'Outback da Austrália', 'Guardião de Uluru (Titã de Arenito)'),
    ],
    4: [
        ('canada', 'Florestas do Canadá', 'Guardião da Aurora (Colosso Glacial)'),
        ('russia', 'Estepes da Rússia', 'Sentinela da Estepe (Colosso Glacial)'),
        ('italia', 'Ateliês da Itália', 'Guardião do Afresco (Autômato Clássico)'),
        ('marrocos', 'Desertos de Marrocos', 'Guardião das Dunas (Titã de Arenito)'),
    ],
    5: [
        ('peru', 'Trilhas do Peru', 'Guardião Inti (Colosso Solar)'),
        ('quenia', 'Savana do Quênia', 'Guardião da Savana (Fera-Baobá)'),
        ('noruega', 'Fiordes da Noruega', 'Guardião do Fiorde (Dragão Nórdico)'),
        ('tailandia', 'Templos da Tailândia', 'Guardião do Lótus Branco (Naga Real)'),
    ],
    6: [
        ('eua', 'Inovação dos EUA', 'Guardião da Inovação (Arconte Cibernético)'),
        ('franca', 'Museus da França', 'Guardião das Artes (Fênix Dourada)'),
        ('novazelandia', 'Ilhas da Nova Zelândia', 'Guardião das Ilhas (Tartaruga-Ilha)'),
        ('indonesia', 'Arquipélago da Indonésia', 'Guardião do Arquipélago (Titã de Magma)'),
    ],
    7: [
        ('galapagos', 'Ilhas Galápagos', 'Guardião de Darwin (Tartaruga-Ilha)'),
        ('antartida', 'Gelo da Antártida', 'Guardião Polar (Colosso Glacial)'),
        ('islandia', 'Vulcões da Islândia', 'Guardião Geotérmico (Titã de Magma)'),
        ('turquia', 'Encruzilhada da Turquia', 'Guardião do Bósforo (Fênix Solar)'),
    ],
    8: [
        ('coreia', 'Tecnologia da Coreia do Sul', 'Guardião Cibernético (Astrolábio)'),
        ('vietna', 'Rios do Vietnã', 'Guardião do Delta (Dragão Esmeralda)'),
        ('escocia', 'Castelos da Escócia', 'Guardião das Terras Altas (Autômato)'),
        ('chile', 'Deserto do Chile', 'Guardião do Atacama (Astrolábio Solar)'),
    ],
    9: [
        ('suica', 'Alpes da Suíça', 'Guardião Alpino (Colosso Glacial)'),
        ('holanda', 'Canais da Holanda', 'Guardião dos Moinhos (Fênix Celeste)'),
        ('portugal', 'Caravelas de Portugal', 'Guardião dos Mares (Tartaruga Atlântica)'),
        ('argentina', 'Pampas da Argentina', 'Guardião dos Pampas (Fera-Baobá Solar)'),
    ],
    10: [
        ('alasca', 'Gelo do Alasca', 'Guardião Ártico (Colosso Aurora)'),
        ('havai', 'Vulcões do Havaí', 'Guardião de Magma (Titã de Kilauea)'),
        ('estacaolunar', 'Base Lunar', 'Guardião Lunar (Astrolábio Lunar)'),
        ('templodosaber', 'Templo Final do Saber', 'Arconte Supremo do Saber (Chefe Final #40)'),
    ],
}

SHOTS = {
    'pan': (-3.2, 17.6, 'Math.PI', -0.18, 0.24, 8.2),
    'third': (0.0, 14.0, 'Math.PI', 0.14, 0.16, 4.6),
    'guardian': (-1.4, -12.6, 'Math.PI - 0.16', 0.28, 0.15, 5.6),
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


def wait_frames(page, count=5, delay_ms=160):
    for _ in range(count):
        page.wait_for_timeout(delay_ms)


def load_font(size):
    for fp in (
        '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',
        '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf',
    ):
        if Path(fp).exists():
            return ImageFont.truetype(fp, size)
    return ImageFont.load_default()


def fit_box(img: Image.Image, w: int, h: int, bg=(12, 18, 20)) -> Image.Image:
    im = img.convert('RGB')
    im.thumbnail((w, h), Image.Resampling.LANCZOS)
    canvas = Image.new('RGB', (w, h), bg)
    canvas.paste(im, ((w - im.width) // 2, (h - im.height) // 2))
    return canvas


PRIOR_MISSIONS = {
    2: ['brasil', 'mexico', 'egito', 'japao'],
    3: ['brasil', 'mexico', 'egito', 'japao', 'andes', 'oceano', 'savana', 'espaco'],
    4: ['brasil', 'mexico', 'egito', 'japao', 'andes', 'oceano', 'savana', 'espaco', 'india', 'china', 'grecia', 'australia'],
    5: ['brasil', 'mexico', 'egito', 'japao', 'andes', 'oceano', 'savana', 'espaco', 'india', 'china', 'grecia', 'australia', 'canada', 'russia', 'italia', 'marrocos'],
    6: ['brasil','mexico','egito','japao','andes','oceano','savana','espaco','india','china','grecia','australia','canada','russia','italia','marrocos','peru','quenia','noruega','tailandia'],
    7: ['brasil','mexico','egito','japao','andes','oceano','savana','espaco','india','china','grecia','australia','canada','russia','italia','marrocos','peru','quenia','noruega','tailandia'] + ['eua','franca','novazelandia','indonesia'],
    8: ['brasil','mexico','egito','japao','andes','oceano','savana','espaco','india','china','grecia','australia','canada','russia','italia','marrocos','peru','quenia','noruega','tailandia'] + ['eua','franca','novazelandia','indonesia','galapagos','antartida','islandia','turquia'],
    9: ['brasil','mexico','egito','japao','andes','oceano','savana','espaco','india','china','grecia','australia','canada','russia','italia','marrocos','peru','quenia','noruega','tailandia'] + ['eua','franca','novazelandia','indonesia','galapagos','antartida','islandia','turquia','coreia','vietna','escocia','chile'],
    10: ['brasil','mexico','egito','japao','andes','oceano','savana','espaco','india','china','grecia','australia','canada','russia','italia','marrocos','peru','quenia','noruega','tailandia'] + ['eua','franca','novazelandia','indonesia','galapagos','antartida','islandia','turquia','coreia','vietna','escocia','chile','suica','holanda','portugal','argentina'],
}


def unlock_level_in_storage(page, level: int, player_name: str):
    """Popula completedMissions dos niveis anteriores no perfil QA local para liberar o capitulo alvo no MapScreen."""
    missions_json = json.dumps(PRIOR_MISSIONS.get(level, []))
    page.evaluate(f'''() => {{
        const completed = {missions_json};
        for (const k of Object.keys(localStorage)) {{
            if (k === 'terravox.last-player' || k.startsWith('terravox.profile.')) {{
                try {{
                    const obj = JSON.parse(localStorage.getItem(k) || '{{}}');
                    if (obj && typeof obj === 'object' && 'level' in obj) {{
                        obj.completedMissions = completed;
                        obj.level = Math.max(obj.level || 1, {level});
                        localStorage.setItem(k, JSON.stringify(obj));
                    }}
                }} catch {{}}
            }}
        }}
    }}''')


def capture_territory(browser, base_url: str, level: int, tid: str, btn_name: str, out_dir: Path):
    out_dir.mkdir(parents=True, exist_ok=True)
    console_errors, page_errors, http_errors = [], [], []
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

    player_name = f'QA_Nv{level}_{tid}'
    page.goto(f'{base_url}/?qa=1', wait_until='domcontentloaded')
    page.locator('input').first.fill(player_name)
    page.get_by_role('button', name='INICIAR AVENTURA').click()
    page.wait_for_timeout(400)

    unlock_level_in_storage(page, level, player_name)
    page.reload(wait_until='domcontentloaded')
    page.wait_for_timeout(450)

    # Seleciona capitulo Nv X
    lvl_btn = page.get_by_role('button', name=f'Nv {level}', exact=True)
    if lvl_btn.count() > 0:
        lvl_btn.first.click()
        page.wait_for_timeout(250)

    page.get_by_role('button', name=btn_name).first.click()
    page.wait_for_function(
        f'() => Boolean(window.__terravoxV2) && window.__terravoxV2.getWorldPoints().territoryId === "{tid}"',
        timeout=70000,
    )
    wait_frames(page, 6, 170)

    cg = page.get_by_role('button', name='Fechar guia rápido')
    if cg.count() > 0 and cg.first.is_visible():
        cg.first.click()
        page.wait_for_timeout(150)

    # Perfil Equilibrado (PBR + Sombras)
    page.keyboard.press('Escape')
    page.wait_for_timeout(220)
    page.get_by_role('button', name='Equilibrado').click()
    page.wait_for_timeout(180)
    page.get_by_role('button', name='CONTINUAR AVENTURA').click()
    page.get_by_role('button', name='CONTINUAR AVENTURA').wait_for(state='hidden', timeout=10000)
    page.evaluate('() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(() => requestAnimationFrame(r))))')
    wait_frames(page, 5, 160)

    def snap(key, fname):
        x, z, yaw, cyaw, cpitch, cdist = SHOTS[key]
        page.evaluate(f'''() => {{
            window.__terravoxV2.teleportPlayer({x}, {z}, {yaw});
            window.__terravoxV2.setCameraAngles({cyaw}, {cpitch}, {cdist});
        }}''')
        wait_frames(page, 5, 160)
        page.screenshot(path=str(out_dir / fname), type='jpeg', quality=92, timeout=90000)

    snap('third', '02-terceira-pessoa.jpg')
    r_clear = page.evaluate('() => window.__terravoxV2.rendererInfo()')
    snap('pan', '01-panoramica.jpg')
    snap('guardian', '03-guardiao.jpg')
    r_arena = page.evaluate('() => window.__terravoxV2.rendererInfo()')
    ctx.close()

    report = {
        'territory': tid,
        'level': level,
        'renderInfoClearing': r_clear,
        'renderInfoArena': r_arena,
        'consoleErrors': console_errors,
        'pageErrors': page_errors,
        'httpErrors': http_errors,
    }
    (out_dir / 'report.json').write_text(json.dumps(report, indent=2, ensure_ascii=False) + '\n')
    print(f'[NV{level}-{tid.upper()}] 3 shots + telemetry OK | draws={r_clear.get("calls")}/{r_arena.get("calls")} | errs={len(console_errors)}/{len(page_errors)}/{len(http_errors)}')
    return report


def build_level_board(level: int, items, lvl_dir: Path):
    f_title = load_font(28)
    f_sub = load_font(16)
    f_lbl = load_font(15)
    W, H = 1920, 1480
    board = Image.new('RGB', (W, H), (10, 16, 19))
    d = ImageDraw.Draw(board)
    d.text((28, 16), f'TERRAVOX FASE 2 — PRANCHA CONSOLIDADA DO NIVEL {level}', fill=(246, 232, 178), font=f_title)
    d.text((28, 52), 'Capturas reais in-game WebGL2 (perfil Equilibrado PBR+Sombras) | 4 territorios com arquitetura, atmosfera e Guardioes diferenciados', fill=(176, 224, 214), font=f_sub)

    cw, ch = 604, 304
    cols = [('01-panoramica.jpg', 'PANORAMICA'), ('02-terceira-pessoa.jpg', '3A PESSOA'), ('03-guardiao.jpg', 'GUARDIAO INTEGRADO')]
    for r, (tid, name, gtitle) in enumerate(items):
        y = 92 + r * 342
        d.text((28, y), f'{r + 1}. {name.upper()}  —  {gtitle}', fill=(138, 242, 196), font=f_lbl)
        tdir = lvl_dir / tid
        for c, (fname, clbl) in enumerate(cols):
            x = 24 + c * (cw + 24)
            iy = y + 22
            d.rectangle([x - 1, iy - 1, x + cw + 1, iy + ch + 1], outline=(70, 118, 112), width=1)
            p_img = tdir / fname
            if p_img.exists():
                board.paste(fit_box(Image.open(p_img), cw, ch), (x, iy))
            d.rectangle([x, iy + ch - 22, x + 165, iy + ch], fill=(10, 18, 22))
            d.text((x + 6, iy + ch - 19), clbl, fill=(230, 240, 235), font=f_lbl)

    out_board = lvl_dir / f'prancha-nivel-{level:02d}.jpg'
    board.save(out_board, quality=92)
    print(f'[NV{level}] Consolidated board saved -> {out_board}')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--level', type=int, required=True, choices=[2, 3, 4, 5, 6, 7, 8, 9, 10])
    ap.add_argument('--port', type=int, default=3040)
    args = ap.parse_args()

    items = LEVELS[args.level]
    lvl_dir = OUT_BASE / f'nivel-{args.level:02d}'
    lvl_dir.mkdir(parents=True, exist_ok=True)
    server, base_url = start_server(args.port + args.level)
    reports = []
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
            for tid, btn_name, _ in items:
                reports.append(capture_territory(browser, base_url, args.level, tid, btn_name, lvl_dir / tid))
            browser.close()
    finally:
        server.terminate()
        try:
            server.wait(timeout=5)
        except Exception:
            server.kill()

    build_level_board(args.level, items, lvl_dir)
    total_errs = sum(len(r['consoleErrors']) + len(r['pageErrors']) + len(r['httpErrors']) for r in reports)
    print(f'[NV{args.level}] DONE! Total errors across 4 territories: {total_errs}')
    if total_errs > 0:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
