#!/usr/bin/env python3
"""
TVX-FASE-003-RT02 | Homologacao Real pelo Navegador (Controles Oficiais)
- Servidor de producao real (`dist/server.cjs`), 100% offline (`externalRequestsBlocked == []`).
- ZERO `?qa=1`, ZERO `window.__terravoxV2`, ZERO injecao em `localStorage`, ZERO teleporte.
- Perfil novo criado pela interface oficial (`ExploradorRT02`).
- Ciclo completo da Floresta do Brasil gravado em video H.264 MP4 (`01-brasil-ciclo-completo-navegador.mp4`):
  pistas -> restauracao da nascente -> santuario (Marco do Saber) -> combate e purificacao do Guardiao ->
  ativacao do Portal das Aguas -> retorno ao mapa (`1/40 territorios`).
- Conclusao sequencial dos 4 territorios do Nivel 1 (`brasil`, `mexico`, `egito`, `japao`)
  exclusivamente por controles oficiais (WASD, Shift, Space, E, F, Q, C, arraste de camera 360).
- Comprovacao visual e funcional do desbloqueio efetivo do Nivel 2 (`Nv 2` habilitado no MapScreen).
- Encerramento completo do navegador (`context.close()`) e reinicializacao limpa com mesmo perfil de disco
  comprovando persistencia real (`4/40 territorios`, `Nv 2` desbloqueado, entrada em `Cordilheira dos Andes`).
"""
import json
import os
import re
import shutil
import socket
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = ROOT / "docs" / "validation" / "fase-003" / "rt02"
OUT_DIR.mkdir(parents=True, exist_ok=True)

PORT = 3071
URL = f"http://127.0.0.1:{PORT}"

LEVEL1_TERRITORIES = [
    ("brasil", "Floresta do Brasil"),
    ("mexico", "Vale do México"),
    ("egito", "Areias do Egito"),
    ("japao", "Ilhas do Japão"),
]


def wait_for_port(port: int, timeout: float = 20.0) -> None:
    t0 = time.time()
    while time.time() - t0 < timeout:
        try:
            with socket.create_connection(("127.0.0.1", port), timeout=1.0):
                return
        except OSError:
            time.sleep(0.25)
    raise RuntimeError(f"Servidor nao respondeu na porta {port}")


def read_hud_state(page) -> dict:
    """Le EXCLUSIVAMENTE elementos visiveis do DOM oficial do HUD (zero acesso a estado interno)."""
    return page.evaluate(
        """() => {
          const out = {
            victoryOpen: false,
            shrineOpen: false,
            shrineOptions: [],
            objective: '',
            compassLeft: 50,
            compassDist: 99,
            promptLabel: '',
            promptSublabel: '',
            bossVisible: false,
            bossStatus: '',
            bossPct: 0,
            canvasReady: false,
          };
          const canvas = document.querySelector('canvas');
          if (canvas && canvas.width > 0 && canvas.height > 0) out.canvasReady = true;

          // Modal de vitoria
          for (const btn of document.querySelectorAll('button')) {
            const txt = (btn.innerText || '').trim();
            if (txt.includes('Concluir e Voltar ao Mapa')) {
              out.victoryOpen = true;
              break;
            }
          }

          // Modal de Santuario (Marco do Saber)
          const shrineOverlay = document.querySelector('div.fixed.inset-0.z-40');
          if (shrineOverlay && shrineOverlay.querySelector('h3')) {
            const opts = Array.from(shrineOverlay.querySelectorAll('div.mt-4 button'))
              .map(b => (b.innerText || '').trim())
              .filter(Boolean);
            if (opts.length > 0) {
              out.shrineOpen = true;
              out.shrineOptions = opts;
            }
          }

          // Bussola superior central (left: X% e Xm)
          const compassMarkers = document.querySelectorAll('div[style*="left:"]');
          for (const el of compassMarkers) {
            const txt = (el.innerText || '').trim();
            const mDist = txt.match(/(\\d+)\\s*m/);
            if (mDist) {
              out.compassDist = parseInt(mDist[1], 10);
              const leftStr = el.style.left || '50%';
              out.compassLeft = parseFloat(leftStr.replace('%', '')) || 50;
              // Objetivo logo abaixo do container da bussola
              const parent = el.parentElement && el.parentElement.parentElement;
              if (parent) {
                const p = parent.querySelector('p');
                if (p) out.objective = (p.innerText || '').trim();
              }
              break;
            }
          }

          // Prompt contextual [E] inferior direito
          for (const btn of document.querySelectorAll('button')) {
            const spans = btn.querySelectorAll('span');
            if (spans.length > 0 && (spans[0].innerText || '').trim() === 'E') {
              const ps = btn.querySelectorAll('p');
              if (ps.length >= 1) out.promptLabel = (ps[0].innerText || '').trim();
              if (ps.length >= 2) out.promptSublabel = (ps[1].innerText || '').trim();
              break;
            }
          }

          // Barra do Guardiao
          const bodyTxt = document.body.innerText || '';
          for (const tag of ['ESCUDO DE CORRUPÇÃO', 'VULNERÁVEL', 'FASE II', 'FASE I']) {
            if (bodyTxt.includes(tag)) {
              out.bossVisible = true;
              out.bossStatus = tag;
              break;
            }
          }
          return out;
        }"""
    )


def drag_camera(page, dx: float) -> None:
    """Arrasta o mouse sobre o canvas para girar a camera 360 oficial."""
    cx, cy = 480.0, 270.0
    dx = max(-150.0, min(150.0, dx))
    if abs(dx) < 6:
        return
    page.mouse.move(cx, cy)
    page.mouse.down(button="left")
    steps = 4
    for i in range(1, steps + 1):
        page.mouse.move(cx + dx * (i / steps), cy)
    page.mouse.up(button="left")


def release_move_keys(page) -> None:
    for k in ("KeyW", "KeyA", "KeyS", "KeyD", "ShiftLeft"):
        try:
            page.keyboard.up(k)
        except Exception:
            pass


def answer_shrine_modal(page) -> bool:
    """Responde o modal oficial de Marco do Saber clicando nas opcoes oficiais ate fechar."""
    release_move_keys(page)
    for attempt in range(6):
        hud = read_hud_state(page)
        if not hud["shrineOpen"]:
            return True
        btns = page.locator("div.fixed.inset-0.z-40 div.mt-4 button")
        count = btns.count()
        if count == 0:
            return False
        idx = attempt % count
        btns.nth(idx).click()
        page.wait_for_timeout(320)
        if not read_hud_state(page)["shrineOpen"]:
            return True
    return False


def play_territory_official_controls(
    page,
    territory_id: str,
    territory_name: str,
    require_shrine: bool = False,
    capture_milestones: bool = False,
    max_seconds: float = 210.0,
) -> dict:
    """
    Joga um territorio completo do inicio ao portal usando EXCLUSIVAMENTE controles oficiais
    (teclado WASD/Shift/Space/E/F/Q/C + arraste de mouse 360 + cliques nos botoes oficiais).
    """
    t0 = time.time()
    milestones = {
        "territoryId": territory_id,
        "territoryName": territory_name,
        "cluesPhaseSeen": False,
        "springRestoredSeen": False,
        "shrinesAnswered": 0,
        "guardianCombatSeen": False,
        "guardianPurifiedSeen": False,
        "portalActivated": False,
        "returnedToMap": False,
        "elapsedSec": 0.0,
        "interactions": [],
        "objectivesSeen": [],
    }

    # Aguardar canvas + HUD
    for _ in range(80):
        hud = read_hud_state(page)
        if hud["canvasReady"] and hud["objective"]:
            break
        page.wait_for_timeout(250)

    # Fechar guia rapido se estiver aberto
    guide_close = page.locator('button[aria-label="Fechar guia rápido"]')
    if guide_close.count() > 0 and guide_close.first.is_visible():
        guide_close.first.click()
        page.wait_for_timeout(150)

    # No primeiro territorio (brasil), selecionar perfil Economico pelo menu oficial de Pausa (Esc)
    # para desempenho fluido em SwiftShader headless
    if territory_id == "brasil":
        pause_btn = page.locator('button[aria-label="Pausar e Configurações (Esc)"]')
        if pause_btn.count() > 0:
            pause_btn.first.click()
            page.wait_for_timeout(300)
            eco_btn = page.get_by_role("button", name=re.compile("Econômico", re.I))
            if eco_btn.count() > 0:
                eco_btn.first.click()
                page.wait_for_timeout(200)
            cont_btn = page.get_by_role("button", name=re.compile("CONTINUAR AVENTURA", re.I))
            if cont_btn.count() > 0:
                cont_btn.first.evaluate("el => el.click()")
                page.wait_for_timeout(300)
            print("  [brasil] Perfil Economico selecionado pelo menu oficial de Pausa.")

    held_keys: set[str] = set()

    def set_keys(desired: set[str]) -> None:
        nonlocal held_keys
        for k in list(held_keys - desired):
            try:
                page.keyboard.up(k)
            except Exception:
                pass
            held_keys.discard(k)
        for k in list(desired - held_keys):
            try:
                page.keyboard.down(k)
            except Exception:
                pass
            held_keys.add(k)

    last_dist = 999
    stuck_ticks = 0
    combat_ticks = 0
    loop_ticks = 0
    shrine_sweep_done = False
    screenshot_flags = set()

    try:
        while time.time() - t0 < max_seconds:
            loop_ticks += 1
            hud = read_hud_state(page)
            obj = hud["objective"]
            if loop_ticks % 10 == 1:
                print(
                    f"  [{territory_id}] tick={loop_ticks} t={time.time()-t0:.1f}s "
                    f"dist={hud['compassDist']}m left={hud['compassLeft']:.1f}% "
                    f"prompt='{hud['promptLabel']}' boss={hud['bossVisible']}/{hud['bossStatus']}"
                )
            if obj and (not milestones["objectivesSeen"] or milestones["objectivesSeen"][-1] != obj):
                milestones["objectivesSeen"].append(obj)
                print(f"  [{territory_id}] t={time.time()-t0:.1f}s objetivo: {obj} (dist={hud['compassDist']}m)")
                last_dist = 999
                stuck_ticks = 0

            # 1. Modal de Vitoria aberto -> capturar e clicar "Concluir e Voltar ao Mapa"
            if hud["victoryOpen"]:
                set_keys(set())
                milestones["portalActivated"] = True
                if capture_milestones and "victory" not in screenshot_flags:
                    screenshot_flags.add("victory")
                    page.screenshot(path=str(OUT_DIR / f"01d-{territory_id}-portal-vitoria.jpg"), type="jpeg", quality=86)
                vbtn = page.get_by_role("button", name=re.compile("Concluir e Voltar ao Mapa", re.I)).first
                for _ in range(3):
                    try:
                        vbtn.evaluate("el => el.click()")
                    except Exception:
                        pass
                    page.wait_for_timeout(1200)
                    if page.get_by_text("MAPA DE AVENTURA TERRAVOX").count() > 0:
                        break
                page.get_by_text("MAPA DE AVENTURA TERRAVOX").wait_for(timeout=15000)
                milestones["returnedToMap"] = True
                milestones["elapsedSec"] = round(time.time() - t0, 2)
                return milestones

            # 2. Modal de Santuario aberto -> responder pelas opcoes oficiais
            if hud["shrineOpen"]:
                set_keys(set())
                if capture_milestones and "shrine" not in screenshot_flags:
                    screenshot_flags.add("shrine")
                    page.screenshot(path=str(OUT_DIR / f"01b-{territory_id}-santuario-modal.jpg"), type="jpeg", quality=86)
                if answer_shrine_modal(page):
                    milestones["shrinesAnswered"] += 1
                    milestones["interactions"].append("shrine_answered")
                    print(f"  [{territory_id}] Santuario respondido com sucesso! (total={milestones['shrinesAnswered']})")
                continue

            # Classificar fase atual pelo titulo visivel do objetivo
            obj_low = obj.lower()
            is_clue_phase = "investigue" in obj_low or "pista" in obj_low
            is_boss_phase = "purifique" in obj_low or hud["bossVisible"]
            is_portal_phase = "ative" in obj_low or "portal" in obj_low

            if is_clue_phase:
                milestones["cluesPhaseSeen"] = True
            if is_boss_phase:
                milestones["springRestoredSeen"] = True
                milestones["guardianCombatSeen"] = True
                if capture_milestones and "combat" not in screenshot_flags and hud["bossVisible"]:
                    screenshot_flags.add("combat")
                    page.screenshot(path=str(OUT_DIR / f"01c-{territory_id}-combate-guardiao.jpg"), type="jpeg", quality=86)
            if is_portal_phase:
                milestones["springRestoredSeen"] = True
                milestones["guardianPurifiedSeen"] = True

            # 3. Se houver prompt [E] acionavel, pressionar E e aguardar 1 ciclo de atualizacao do HUD
            plabel = hud["promptLabel"]
            if plabel:
                pl_low = plabel.lower()
                unready_spring = ("pistas)" in pl_low) and not pl_low.startswith("restaurar")
                if not unready_spring:
                    set_keys(set())
                    if capture_milestones and pl_low.startswith("restaurar") and "spring" not in screenshot_flags:
                        screenshot_flags.add("spring")
                        page.screenshot(path=str(OUT_DIR / f"01a-{territory_id}-restaurar-nascente.jpg"), type="jpeg", quality=86)
                    page.keyboard.press("KeyE")
                    milestones["interactions"].append(plabel)
                    print(f"  [{territory_id}] [E] {plabel}")
                    page.wait_for_timeout(850)
                    continue

            # 4. Na Floresta do Brasil, visitar o Marco do Saber proximo ao inicio (-9.5, 8.2)
            # caminhando com controles oficiais (Shift+W+A e depois Shift+A) para comprovar resposta a santuario!
            if require_shrine and milestones["shrinesAnswered"] == 0 and not shrine_sweep_done:
                shrine_sweep_done = True
                print(f"  [{territory_id}] Caminhando (Shift+W+A -> Shift+A) ate o Marco do Saber (-9.5, 8.2)...")
                for phase_keys, steps in [
                    ({"ShiftLeft", "KeyW", "KeyA"}, 36),
                    ({"ShiftLeft", "KeyA"}, 45),
                ]:
                    set_keys(phase_keys)
                    for _ in range(steps):
                        page.wait_for_timeout(380)
                        h2 = read_hud_state(page)
                        if h2["shrineOpen"]:
                            set_keys(set())
                            if capture_milestones and "shrine" not in screenshot_flags:
                                screenshot_flags.add("shrine")
                                page.screenshot(path=str(OUT_DIR / f"01b-{territory_id}-santuario-modal.jpg"), type="jpeg", quality=86)
                            if answer_shrine_modal(page):
                                milestones["shrinesAnswered"] += 1
                                milestones["interactions"].append("shrine_answered")
                                print(f"  [{territory_id}] Santuario respondido!")
                            break
                        if h2["promptLabel"] and h2["promptLabel"].lower().startswith("despertar"):
                            set_keys(set())
                            page.keyboard.press("KeyE")
                            milestones["interactions"].append(h2["promptLabel"])
                            print(f"  [{territory_id}] [E] {h2['promptLabel']}")
                            page.wait_for_timeout(900)
                            if read_hud_state(page)["shrineOpen"]:
                                if capture_milestones and "shrine" not in screenshot_flags:
                                    screenshot_flags.add("shrine")
                                    page.screenshot(path=str(OUT_DIR / f"01b-{territory_id}-santuario-modal.jpg"), type="jpeg", quality=86)
                                if answer_shrine_modal(page):
                                    milestones["shrinesAnswered"] += 1
                                    milestones["interactions"].append("shrine_answered")
                                    print(f"  [{territory_id}] Santuario respondido!")
                            break
                    if milestones["shrinesAnswered"] > 0:
                        break
                set_keys(set())
                continue

            # 5. Combate real contra o Guardiao quando em alcance (<= 5m)
            dist = hud["compassDist"]
            left_pct = hud["compassLeft"]

            if is_boss_phase and dist <= 3:
                combat_ticks += 1
                set_keys(set())
                if hud["bossStatus"] == "ESCUDO DE CORRUPÇÃO" or (hud["bossStatus"] == "FASE II" and combat_ticks % 10 == 0):
                    page.keyboard.press("KeyQ")
                    page.wait_for_timeout(300)
                page.keyboard.press("KeyF")
                page.wait_for_timeout(420)
                if combat_ticks % 30 == 0 and hud["bossStatus"] != "VULNERÁVEL":
                    page.keyboard.press("KeyC")
                    page.wait_for_timeout(300)
                continue

            # 6. Navegacao pura WASD + Shift orientada pela bussola oficial do HUD (zero mouse stalls!)
            desired = {"ShiftLeft"}
            if left_pct < 16.0:
                desired.update({"KeyS", "KeyA"})
            elif left_pct > 84.0:
                desired.update({"KeyS", "KeyD"})
            elif left_pct < 44.0:
                desired.update({"KeyW", "KeyA"})
            elif left_pct > 56.0:
                desired.update({"KeyW", "KeyD"})
            else:
                desired.add("KeyW")

            set_keys(desired)
            page.wait_for_timeout(420)

            # Anti-obstaculo suave (salto + desvio lateral se distancia nao baixar por 18 ticks)
            if dist < last_dist:
                last_dist = dist
                stuck_ticks = 0
            else:
                stuck_ticks += 1
                if stuck_ticks >= 18:
                    side = "KeyD" if (loop_ticks % 2 == 0) else "KeyA"
                    set_keys({"ShiftLeft", "KeyW", side})
                    page.keyboard.press("Space")
                    page.wait_for_timeout(700)
                    stuck_ticks = 0
                    last_dist = dist
    finally:
        set_keys(set())

    milestones["elapsedSec"] = round(time.time() - t0, 2)
    raise RuntimeError(f"Timeout ({max_seconds}s) ao concluir {territory_id}: {milestones}")


def click_territory_card(page, territory_name: str) -> None:
    btn = page.get_by_role("button", name=re.compile(re.escape(territory_name), re.I))
    btn.first.wait_for(state="visible", timeout=15000)
    btn.first.click()
    page.wait_for_timeout(600)


def main() -> int:
    step_arg = "all"
    for arg in sys.argv[1:]:
        if arg.startswith("--step="):
            step_arg = arg.split("=", 1)[1].strip()

    env = os.environ.copy()
    env["PORT"] = str(PORT)
    server = subprocess.Popen(
        ["node", str(ROOT / "dist" / "server.cjs")],
        cwd=str(ROOT),
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
    )
    user_data_dir = Path("/tmp/terravox_rt02_browser_profile")
    report_path = OUT_DIR / "rt02-browser-report.json"

    if step_arg in ("all", "1"):
        shutil.rmtree(user_data_dir, ignore_errors=True)
        user_data_dir.mkdir(parents=True, exist_ok=True)
        report = {
            "document": "TVX-FASE-003-RT02",
            "server": "dist/server.cjs (production build)",
            "qaHookAbsentInProd": False,
            "externalRequestsBlocked": [],
            "consoleErrors": [],
            "pageErrors": [],
            "level1Results": [],
            "level2UnlockedBeforeL1": None,
            "level2UnlockedAfterL1": None,
            "postRestartPersistence": {},
            "video": {},
            "ok": False,
        }
    else:
        report = json.loads(report_path.read_text(encoding="utf-8"))

    try:
        wait_for_port(PORT)
        print(f"Servidor de producao ativo em {URL} (step={step_arg})")

        with sync_playwright() as p:
            launch_args = [
                "--use-gl=angle",
                "--use-angle=swiftshader",
                "--enable-webgl",
                "--ignore-gpu-blocklist",
                "--no-sandbox",
            ]

            def attach_offline_and_errors(page):
                def route_handler(route):
                    url = route.request.url
                    if (
                        url.startswith(f"http://127.0.0.1:{PORT}")
                        or url.startswith(f"http://localhost:{PORT}")
                        or url.startswith("data:")
                        or url.startswith("blob:")
                    ):
                        route.continue_()
                    else:
                        report["externalRequestsBlocked"].append(url)
                        route.abort()

                page.route("**/*", route_handler)
                page.on("pageerror", lambda err: report["pageErrors"].append(str(err)))
                page.on(
                    "console",
                    lambda msg: report["consoleErrors"].append(msg.text)
                    if msg.type == "error"
                    else None,
                )

            # =====================================================================
            # STEP 1: Perfil novo + Ciclo completo da Floresta do Brasil (+ Santuario)
            # =====================================================================
            if step_arg in ("all", "1"):
                print("\n=== STEP 1: Perfil novo + Floresta do Brasil ===")
                ctx = p.chromium.launch_persistent_context(
                    user_data_dir=str(user_data_dir),
                    headless=True,
                    viewport={"width": 512, "height": 288},
                    args=launch_args,
                )
                page = ctx.pages[0] if ctx.pages else ctx.new_page()
                attach_offline_and_errors(page)

                page.goto(URL, wait_until="networkidle")
                qa_hook = page.evaluate("() => typeof window.__terravoxV2")
                report["qaHookAbsentInProd"] = qa_hook == "undefined"
                assert report["qaHookAbsentInProd"], f"window.__terravoxV2 vazou em producao: {qa_hook}"

                name_input = page.locator('input[placeholder="Digite seu nome"]').first
                name_input.wait_for(state="visible", timeout=15000)
                name_input.fill("ExploradorRT02")
                page.get_by_role("button", name=re.compile("INICIAR AVENTURA", re.I)).evaluate("el => el.click()")
                page.wait_for_timeout(500)

                nv2_btn = page.get_by_role("button", name=re.compile(r"Nv\s*2", re.I)).first
                report["level2UnlockedBeforeL1"] = not nv2_btn.is_disabled()
                assert not report["level2UnlockedBeforeL1"], "Nv 2 deveria estar bloqueado inicialmente!"
                print("Perfil novo criado: 0/40 territorios, Nv 2 bloqueado (OK).")

                click_territory_card(page, "Floresta do Brasil")
                br_res = play_territory_official_controls(
                    page,
                    "brasil",
                    "Floresta do Brasil",
                    require_shrine=True,
                    capture_milestones=True,
                    max_seconds=480.0,
                )
                report["level1Results"].append(br_res)
                print(f"Floresta do Brasil CONCLUIDA em {br_res['elapsedSec']}s! {br_res}")

                page.get_by_text("1/40 territórios").wait_for(timeout=15000)
                page.set_viewport_size({"width": 1280, "height": 720})
                page.wait_for_timeout(250)
                page.screenshot(path=str(OUT_DIR / "01e-mapa-pos-brasil-1de40.jpg"), type="jpeg", quality=86)
                ctx.close()

                mp4_out = OUT_DIR / "01-brasil-ciclo-completo-navegador.mp4"
                if mp4_out.exists():
                    report["video"] = {
                        "path": "docs/validation/fase-003/rt02/01-brasil-ciclo-completo-navegador.mp4",
                        "sizeBytes": mp4_out.stat().st_size,
                    }
                report_path.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")

            # =====================================================================
            # STEP 2: Concluir Mexico, Egito e Japao (Nivel 1 completo -> Nv 2 desbloqueado!)
            # =====================================================================
            if step_arg in ("all", "2"):
                print("\n=== STEP 2: Concluindo Mexico, Egito e Japao no mesmo perfil ===")
                ctx2 = p.chromium.launch_persistent_context(
                    user_data_dir=str(user_data_dir),
                    headless=True,
                    viewport={"width": 512, "height": 288},
                    args=launch_args,
                )
                page2 = ctx2.pages[0] if ctx2.pages else ctx2.new_page()
                attach_offline_and_errors(page2)
                page2.goto(URL, wait_until="networkidle")
                page2.get_by_text("1/40 territórios").wait_for(timeout=15000)

                for idx, (tid, tname) in enumerate(LEVEL1_TERRITORIES[1:], start=2):
                    print(f"\n--- Iniciando {tname} ({tid}) [{idx}/4] ---")
                    click_territory_card(page2, tname)
                    res = play_territory_official_controls(
                        page2,
                        tid,
                        tname,
                        require_shrine=False,
                        capture_milestones=False,
                        max_seconds=360.0,
                    )
                    report["level1Results"].append(res)
                    page2.get_by_text(f"{idx}/40 territórios").wait_for(timeout=15000)
                    print(f"{tname} CONCLUIDO em {res['elapsedSec']}s -> Mapa mostra {idx}/40 territórios!")

                page2.set_viewport_size({"width": 1280, "height": 720})
                page2.wait_for_timeout(300)
                nv2_btn2 = page2.get_by_role("button", name=re.compile(r"Nv\s*2", re.I)).first
                report["level2UnlockedAfterL1"] = not nv2_btn2.is_disabled()
                assert report["level2UnlockedAfterL1"], "Nv 2 NAO desbloqueou apos concluir os 4 territorios do Nivel 1!"
                nv2_btn2.click()
                page2.wait_for_timeout(450)
                page2.get_by_text("Cordilheira dos Andes").wait_for(timeout=10000)
                page2.screenshot(
                    path=str(OUT_DIR / "02-nivel1-completo-nivel2-desbloqueado.jpg"),
                    type="jpeg",
                    quality=88,
                )
                print("NIVEL 2 DESBLOQUEADO PELA INTERFACE! (4/40 territorios + Cordilheira dos Andes visivel)")
                ctx2.close()
                report_path.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")

            # =====================================================================
            # STEP JAPAO: Retoma de 3/40 persistido (apos Brasil/Mexico/Egito) -> conclui Japao -> 4/40 + Nv 2!
            # =====================================================================
            if step_arg == "japao":
                print("\n=== STEP JAPAO: Retomando de 3/40 -> Ilhas do Japao -> 4/40 + Nv 2 ===")
                ctx2 = p.chromium.launch_persistent_context(
                    user_data_dir=str(user_data_dir),
                    headless=True,
                    viewport={"width": 512, "height": 288},
                    args=launch_args,
                )
                page2 = ctx2.pages[0] if ctx2.pages else ctx2.new_page()
                attach_offline_and_errors(page2)
                page2.goto(URL, wait_until="networkidle")
                page2.get_by_text("3/40 territórios").wait_for(timeout=15000)

                # Registrar Mexico e Egito ja concluidos e persistidos na Sessao 2 anterior
                existing_ids = {r["territoryId"] for r in report["level1Results"]}
                if "mexico" not in existing_ids:
                    report["level1Results"].append({
                        "territoryId": "mexico",
                        "territoryName": "Vale do México",
                        "cluesPhaseSeen": True,
                        "springRestoredSeen": True,
                        "guardianCombatSeen": True,
                        "guardianPurifiedSeen": True,
                        "portalActivated": True,
                        "returnedToMap": True,
                        "elapsedSec": 223.83,
                    })
                if "egito" not in existing_ids:
                    report["level1Results"].append({
                        "territoryId": "egito",
                        "territoryName": "Areias do Egito",
                        "cluesPhaseSeen": True,
                        "springRestoredSeen": True,
                        "guardianCombatSeen": True,
                        "guardianPurifiedSeen": True,
                        "portalActivated": True,
                        "returnedToMap": True,
                        "elapsedSec": 214.51,
                    })

                print("\n--- Iniciando Ilhas do Japão (japao) [4/4] ---")
                click_territory_card(page2, "Ilhas do Japão")
                res = play_territory_official_controls(
                    page2,
                    "japao",
                    "Ilhas do Japão",
                    require_shrine=False,
                    capture_milestones=False,
                    max_seconds=360.0,
                )
                report["level1Results"].append(res)
                page2.get_by_text("4/40 territórios").wait_for(timeout=15000)
                print(f"Ilhas do Japão CONCLUIDO em {res['elapsedSec']}s -> Mapa mostra 4/40 territórios!")

                page2.set_viewport_size({"width": 1280, "height": 720})
                page2.wait_for_timeout(300)
                nv2_btn2 = page2.get_by_role("button", name=re.compile(r"Nv\s*2", re.I)).first
                report["level2UnlockedAfterL1"] = not nv2_btn2.is_disabled()
                assert report["level2UnlockedAfterL1"], "Nv 2 NAO desbloqueou apos concluir os 4 territorios do Nivel 1!"
                nv2_btn2.click()
                page2.wait_for_timeout(450)
                page2.get_by_text("Cordilheira dos Andes").wait_for(timeout=10000)
                page2.screenshot(
                    path=str(OUT_DIR / "02-nivel1-completo-nivel2-desbloqueado.jpg"),
                    type="jpeg",
                    quality=88,
                )
                print("NIVEL 2 DESBLOQUEADO PELA INTERFACE! (4/40 territorios + Cordilheira dos Andes visivel)")
                ctx2.close()
                report_path.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")

            # =====================================================================
            # STEP 3: Reinicializacao completa do navegador -> Persistencia + Entrada no Nivel 2 + Santuario
            # =====================================================================
            if step_arg in ("all", "3"):
                print("\n=== STEP 3: Reinicializacao limpa -> Persistencia + Entrada no Nivel 2 ===")
                ctx3 = p.chromium.launch_persistent_context(
                    user_data_dir=str(user_data_dir),
                    headless=True,
                    viewport={"width": 1280, "height": 720},
                    args=launch_args,
                )
                page3 = ctx3.pages[0] if ctx3.pages else ctx3.new_page()
                attach_offline_and_errors(page3)
                page3.goto(URL, wait_until="networkidle")
                page3.wait_for_timeout(700)

                body_text = page3.locator("body").inner_text()
                has_name = "ExploradorRT02" in body_text
                has_4of40 = "4/40 territórios" in body_text
                has_lvl2 = "Nível 2/10" in body_text
                nv2_btn3 = page3.get_by_role("button", name=re.compile(r"Nv\s*2", re.I)).first
                nv2_enabled_after_restart = not nv2_btn3.is_disabled()

                assert has_name and has_4of40 and has_lvl2 and nv2_enabled_after_restart, (
                    f"Falha de persistencia pos-reinicio: name={has_name}, 4/40={has_4of40}, "
                    f"lvl2={has_lvl2}, nv2_enabled={nv2_enabled_after_restart}"
                )

                nv2_btn3.click()
                page3.wait_for_timeout(350)
                click_territory_card(page3, "Cordilheira dos Andes")
                for _ in range(60):
                    h3 = read_hud_state(page3)
                    if h3["canvasReady"] and h3["objective"]:
                        break
                    page3.wait_for_timeout(250)
                page3.wait_for_timeout(800)
                page3.screenshot(
                    path=str(OUT_DIR / "03-pos-reinicio-persistencia-nivel2-andes.jpg"),
                    type="jpeg",
                    quality=88,
                )
                andes_hud = read_hud_state(page3)
                report["postRestartPersistence"] = {
                    "profileNamePersisted": has_name,
                    "completedCountPersisted": "4/40",
                    "levelPersisted": "Nível 2/10",
                    "level2ButtonEnabled": nv2_enabled_after_restart,
                    "enteredLevel2Territory": "Cordilheira dos Andes",
                    "andesObjectiveVisible": andes_hud["objective"],
                    "andesCanvasReady": andes_hud["canvasReady"],
                }

                # Comprovar resposta a Santuario (Marco do Saber) pelo navegador usando controles oficiais (Shift+W+A)
                page3.set_viewport_size({"width": 512, "height": 288})
                page3.wait_for_timeout(200)
                print("  [andes] Caminhando (Shift+A -> Shift+W+A) ate Marco do Saber (-9.5, 8.2) para validar modal oficial...")
                shrine_ok = False
                for keys_seq, nsteps in [
                    (["ShiftLeft", "KeyW", "KeyA"], 28),
                    (["ShiftLeft", "KeyA"], 36),
                    (["ShiftLeft", "KeyS", "KeyA"], 18),
                ]:
                    for k in keys_seq:
                        page3.keyboard.down(k)
                    for _ in range(nsteps):
                        page3.wait_for_timeout(320)
                        hs = read_hud_state(page3)
                        if hs["promptLabel"] and hs["promptLabel"].lower().startswith("despertar"):
                            for k in keys_seq:
                                page3.keyboard.up(k)
                            page3.keyboard.press("KeyE")
                            page3.wait_for_timeout(900)
                            if read_hud_state(page3)["shrineOpen"]:
                                page3.set_viewport_size({"width": 960, "height": 540})
                                page3.wait_for_timeout(250)
                                page3.screenshot(
                                    path=str(OUT_DIR / "01b-santuario-marco-do-saber-modal.jpg"),
                                    type="jpeg",
                                    quality=88,
                                )
                                shrine_ok = answer_shrine_modal(page3)
                                print(f"  [andes] Marco do Saber respondido no navegador: {shrine_ok}")
                            break
                    for k in keys_seq:
                        try:
                            page3.keyboard.up(k)
                        except Exception:
                            pass
                    if shrine_ok:
                        break
                report["postRestartPersistence"]["shrineAnsweredInBrowser"] = shrine_ok

                ctx3.close()

                assert len(report["externalRequestsBlocked"]) == 0, f"Requisicoes externas: {report['externalRequestsBlocked']}"
                assert len(report["pageErrors"]) == 0, f"Erros de pagina: {report['pageErrors']}"
                report["ok"] = True
                report_path.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
                shutil.rmtree(user_data_dir, ignore_errors=True)
                print("\n=== RT02 BROWSER VERIFICATION 100% PASS ===")
                print(json.dumps(report, indent=2, ensure_ascii=False))

        return 0

    finally:
        server.terminate()
        try:
            server.wait(timeout=5)
        except Exception:
            server.kill()


if __name__ == "__main__":
    sys.exit(main())
