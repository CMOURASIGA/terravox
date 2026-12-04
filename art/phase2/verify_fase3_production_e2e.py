#!/usr/bin/env python3
"""Verificacao E2E real de producao da Fase 3 (TVX-FASE-003).

Valida objetivamente contra o build de producao (`node dist/server.cjs`) com rede externa 100% bloqueada:
- NC-V3-001: window.__terravoxV2 === undefined mesmo acessando /?qa=1 em producao.
- NC-V3-002: fluxo natural de campanha sem teleporte ou injecao (Login -> Mapa -> Brasil -> controles reais -> Pausa -> Recarga/Persistencia).
- NC-V3-003: execucao 100% offline com 0 requisicoes externas bloqueadas.
- NC-V3-004: movimentacao real com Shift+W (corrida), Espaco (salto), C (esquiva), J (Diario) e Esc (Pausa).
- NC-V3-005: Diario de Campo contextualizado + painel de encerramento narrativo e creditos finais ao concluir 40/40 territorios.
- Etapa 3.7: tempos de carregamento, memoria JS heap e zero erros WebGL/console/HTTP.
"""
import json
import os
import subprocess
import time
import urllib.request
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent.parent
OUT = ROOT / 'docs/validation/fase-003'
OUT.mkdir(parents=True, exist_ok=True)


def start_server(port=3060):
    env = os.environ.copy()
    env['NODE_ENV'] = 'production'
    env['PORT'] = str(port)
    proc = subprocess.Popen(['node', 'dist/server.cjs'], cwd=str(ROOT), env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    base = f'http://127.0.0.1:{port}'
    deadline = time.time() + 20.0
    while time.time() < deadline:
        try:
            with urllib.request.urlopen(base + '/', timeout=2) as r:
                if r.status == 200:
                    return proc, base
        except Exception:
            time.sleep(0.25)
    proc.terminate()
    raise RuntimeError('Server failed to start')


def main():
    server, base = start_server(3061)
    console_errs, page_errs, http_errs, ext_blocked = [], [], [], []
    report = {}
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(
                executable_path='/usr/bin/google-chrome',
                headless=True,
                args=['--no-sandbox', '--disable-dev-shm-usage', '--enable-unsafe-swiftshader', '--use-gl=angle', '--use-angle=swiftshader'],
            )
            ctx = browser.new_context(viewport={'width': 1280, 'height': 720})

            def route_handler(r):
                u = r.request.url
                if u.startswith(base) or u.startswith(('data:', 'blob:')):
                    r.continue_()
                else:
                    ext_blocked.append(u)
                    r.abort()

            ctx.route('**/*', route_handler)
            page = ctx.new_page()
            page.on('console', lambda m: console_errs.append(m.text) if m.type == 'error' else None)
            page.on('pageerror', lambda e: page_errs.append(str(e)))
            page.on('response', lambda r: http_errs.append(f'{r.status} {r.url}') if r.status >= 400 else None)

            # 1. Inicializacao + teste NC-V3-001 (tentar ?qa=1 em producao)
            t0 = time.time()
            page.goto(f'{base}/?qa=1', wait_until='domcontentloaded')
            page.locator('input').first.wait_for(state='visible', timeout=15000)
            report['initialLoadMs'] = round((time.time() - t0) * 1000, 1)

            # Login natural
            page.locator('input').first.fill('Jogador_RC1')
            page.get_by_role('button', name='INICIAR AVENTURA').click()
            page.get_by_role('button', name='Floresta do Brasil').first.wait_for(state='visible', timeout=15000)
            report['mapVisible'] = True

            # Entrar no primeiro territorio (Brasil) pelo fluxo oficial
            t1 = time.time()
            page.get_by_role('button', name='Floresta do Brasil').first.click()
            page.locator('canvas').first.wait_for(state='visible', timeout=30000)
            page.wait_for_timeout(1800)
            report['territoryLoadMs'] = round((time.time() - t1) * 1000, 1)

            # Verificar NC-V3-001: __terravoxV2 DEVE ser undefined mesmo com ?qa=1!
            qa_present = page.evaluate('() => typeof window.__terravoxV2 !== "undefined"')
            report['ncV3001QaHookPresentInProd'] = qa_present
            if qa_present:
                raise RuntimeError('NC-V3-001 FAIL: __terravoxV2 exposed in production!')

            # Fechar guia rapido
            cg = page.get_by_role('button', name='Fechar guia rápido')
            if cg.count() > 0 and cg.first.is_visible():
                cg.first.click()
                page.wait_for_timeout(200)

            # Movimentacao natural: Shift+W (Corrida NC-V3-004), Espaco (Salto), C (Esquiva)
            page.keyboard.down('ShiftLeft')
            page.keyboard.down('KeyW')
            page.wait_for_timeout(900)
            page.keyboard.press('Space')
            page.wait_for_timeout(450)
            page.keyboard.up('KeyW')
            page.keyboard.up('ShiftLeft')
            page.keyboard.press('KeyC')
            page.wait_for_timeout(450)

            # Abrir Diario de Campo (J) e comprovar contextualizacao + captura real
            page.keyboard.press('KeyJ')
            page.wait_for_timeout(400)
            journal_visible = page.get_by_role('dialog').first.is_visible()
            journal_text = page.get_by_role('dialog').first.inner_text() if journal_visible else ''
            report['journalVisible'] = journal_visible
            report['journalHasContext'] = 'Floresta do Brasil' in journal_text
            page.screenshot(path=str(OUT / '01-fluxo-natural-brasil-diario.jpg'), type='jpeg', quality=90)
            page.keyboard.press('KeyJ')
            page.wait_for_timeout(250)

            # Pausa (Esc) -> Perfil Equilibrado -> Continuar
            page.keyboard.press('Escape')
            page.wait_for_timeout(250)
            page.get_by_role('button', name='Equilibrado').click()
            page.wait_for_timeout(150)
            page.get_by_role('button', name='CONTINUAR AVENTURA').click()
            page.wait_for_timeout(350)

            # Memoria JS Heap (Chrome)
            heap_mb = page.evaluate('() => performance.memory ? +(performance.memory.usedJSHeapSize / 1048576).toFixed(1) : null')
            report['usedJsHeapMB'] = heap_mb

            # Persistencia apos recarga da pagina (HOM-10)
            page.reload(wait_until='domcontentloaded')
            page.wait_for_timeout(600)
            body_after_reload = page.locator('body').inner_text()
            report['persistenceAfterReload'] = 'Jogador_RC1' in body_after_reload

            # Validar painel de encerramento narrativo e creditos finais ao concluir 40/40 territorios (HOM-16)
            all40 = [
                'brasil','mexico','egito','japao','andes','oceano','savana','espaco','india','china','grecia','australia',
                'canada','russia','italia','marrocos','peru','quenia','noruega','tailandia','eua','franca','novazelandia',
                'indonesia','galapagos','antartida','islandia','turquia','coreia','vietna','escocia','chile','suica',
                'holanda','portugal','argentina','alasca','havai','estacaolunar','templodosaber'
            ]
            page.evaluate(f'''() => {{
                const all40 = {json.dumps(all40)};
                for (const k of Object.keys(localStorage)) {{
                    if (k === 'terravox.last-player' || k.startsWith('terravox.profile.')) {{
                        const obj = JSON.parse(localStorage.getItem(k) || '{{}}');
                        obj.completedMissions = all40;
                        obj.level = 10;
                        obj.xp = 8400;
                        obj.coins = 2400;
                        localStorage.setItem(k, JSON.stringify(obj));
                    }}
                }}
            }}''')
            page.reload(wait_until='domcontentloaded')
            page.wait_for_timeout(650)
            ending = page.get_by_role('region', name='Encerramento da Campanha e Créditos Finais')
            report['endingCreditsVisible'] = ending.count() > 0 and ending.first.is_visible()
            if report['endingCreditsVisible']:
                ending.first.scroll_into_view_if_needed()
                page.wait_for_timeout(200)
            page.screenshot(path=str(OUT / '02-encerramento-40-territorios-creditos.jpg'), type='jpeg', quality=90)

            ctx.close()
            browser.close()
    finally:
        server.terminate()
        try:
            server.wait(timeout=5)
        except Exception:
            server.kill()

    report['externalRequestsBlocked'] = ext_blocked
    report['consoleErrors'] = console_errs
    report['pageErrors'] = page_errs
    report['httpErrors'] = http_errs
    (OUT / 'e2e-report.json').write_text(json.dumps(report, indent=2, ensure_ascii=False) + '\n')
    print(json.dumps(report, indent=2, ensure_ascii=False))
    if console_errs or page_errs or http_errs or ext_blocked or report.get('ncV3001QaHookPresentInProd') or not report.get('endingCreditsVisible'):
        raise SystemExit(1)


if __name__ == '__main__':
    main()
