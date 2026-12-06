from pathlib import Path
from urllib.request import Request, urlopen
from playwright.sync_api import sync_playwright

BASE = "http://127.0.0.1:8000"
ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "evidencias_v3"
OUT.mkdir(exist_ok=True)

REAL_LEAF_URL = "https://thumb.wikimedia.org/wikipedia/commons/thumb/3/3e/Hemileia_vastatrix_-_coffee_leaf_rust.jpg/960px-Hemileia_vastatrix_-_coffee_leaf_rust.jpg"
REAL_LEAF = ROOT / "demo_images" / "hoja_cafe_roya_real.jpg"
request = Request(
    REAL_LEAF_URL,
    headers={"User-Agent": "AgroVisionAcademic/3.1 (university prototype)"},
)
with urlopen(request, timeout=30) as response:
    REAL_LEAF.write_bytes(response.read())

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
    affected = REAL_LEAF.read_bytes()
    samples = [
        ("cafe", plots[0]["id"], healthy, "cafe_saludable_01.png"),
        ("cafe", plots[0]["id"], healthy, "cafe_saludable_02.png"),
        ("aguacate", plots[1]["id"], affected, "aguacate_revision.jpg"),
        ("platano", plots[2]["id"], affected, "platano_revision.jpg"),
        ("cafe", plots[0]["id"], affected, "cafe_roya_seguimiento.jpg"),
    ]
    for crop, plot_id, buffer, name in samples:
        api.post(
            BASE + "/api/analyses",
            multipart={
                "crop": crop,
                "plot_id": str(plot_id),
                "image": {"name": name, "mimeType": "image/jpeg" if name.endswith(".jpg") else "image/png", "buffer": buffer},
            },
        )

    page.reload(wait_until="networkidle")
    page.wait_for_selector("#dashboardScreen:not([hidden])")
    shot(page, "03_dashboard.png")

    page.click('[data-view="analysis"]')
    page.wait_for_selector("#analysisScreen:not([hidden])")
    page.select_option("#plotSelect", str(plots[0]["id"]))
    page.set_input_files("#imageInput", str(REAL_LEAF))
    page.click("#submitButton")
    page.wait_for_selector("#resultContent:not([hidden])")
    result_status = page.locator("#resultStatus").inner_text().strip()
    if result_status.lower() == "saludable":
        raise RuntimeError("La hoja real con roya no debe clasificarse como saludable")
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
