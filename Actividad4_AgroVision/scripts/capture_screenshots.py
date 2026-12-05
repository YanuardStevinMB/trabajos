from pathlib import Path
from playwright.sync_api import sync_playwright

BASE = "http://127.0.0.1:8000"
ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "evidencias_v3"
OUT.mkdir(exist_ok=True)

def shot(page, name):
    page.screenshot(path=str(OUT / name), full_page=True)

with sync_playwright() as p:
    browser = p.chromium.launch()
    context = browser.new_context(viewport={"width": 1440, "height": 1050}, device_scale_factor=1)
    page = context.new_page()
    page.goto(BASE, wait_until="networkidle")
    shot(page, "01_login.png")

    page.click('[data-auth-tab="register"]')
    shot(page, "02_registro.png")
    page.fill("#registerName", "Productor Demo")
    page.fill("#registerEmail", "demo@agrovision.local")
    page.fill("#registerPassword", "Agro123")
    page.click("#registerForm button[type=submit]")
    page.wait_for_selector("#dashboardScreen:not([hidden])")

    api = context.request
    plots = []
    for payload in [
        {"name":"Lote La Esperanza","crop":"cafe","location":"Neiva, Huila"},
        {"name":"Parcela Norte","crop":"aguacate","location":"Rivera, Huila"},
        {"name":"Lote Platanera","crop":"platano","location":"Campoalegre, Huila"},
    ]:
        response = api.post(BASE + "/api/plots", data=payload)
        plots.append(response.json())

    healthy = (ROOT / "demo_images" / "hoja_saludable.png").read_bytes()
    affected = (ROOT / "demo_images" / "hoja_afectada.png").read_bytes()
    samples = [
        ("cafe", plots[0]["id"], healthy, "cafe_saludable_01.png"),
        ("cafe", plots[0]["id"], healthy, "cafe_saludable_02.png"),
        ("aguacate", plots[1]["id"], affected, "aguacate_revision.png"),
        ("platano", plots[2]["id"], affected, "platano_revision.png"),
        ("cafe", plots[0]["id"], affected, "cafe_seguimiento.png"),
    ]
    for crop, plot_id, buffer, name in samples:
        api.post(
            BASE + "/api/analyses",
            multipart={
                "crop": crop,
                "plot_id": str(plot_id),
                "image": {"name": name, "mimeType": "image/png", "buffer": buffer},
            },
        )

    page.reload(wait_until="networkidle")
    page.wait_for_selector("#dashboardScreen:not([hidden])")
    shot(page, "03_dashboard.png")

    page.click('[data-view="analysis"]')
    page.wait_for_selector("#analysisScreen:not([hidden])")
    page.select_option("#plotSelect", str(plots[0]["id"]))
    page.set_input_files("#imageInput", str(ROOT / "demo_images" / "hoja_saludable.png"))
    page.click("#submitButton")
    page.wait_for_selector("#resultContent:not([hidden])")
    shot(page, "04_analisis_resultado.png")

    page.click('[data-view="history"]')
    page.wait_for_selector("#historyScreen:not([hidden])")
    shot(page, "05_historial.png")

    page.click('[data-view="plots"]')
    page.wait_for_selector("#plotsScreen:not([hidden])")
    shot(page, "06_cultivos.png")

    page.click('[data-view="profile"]')
    page.wait_for_selector("#profileScreen:not([hidden])")
    shot(page, "07_perfil.png")

    browser.close()

print(OUT)
