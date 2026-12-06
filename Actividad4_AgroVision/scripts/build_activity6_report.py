from __future__ import annotations

from pathlib import Path
import re
import textwrap

import black
import jsbeautifier

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, PageBreak, Image, Table, TableStyle,
    Preformatted, KeepTogether
)
from reportlab.graphics.shapes import Drawing, Rect, String, Line, Polygon


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "Actividad6_Entrega_Final_AgroVision_3_1_FINAL.pdf"
SHOTS = ROOT / "evidencias_v3"

GREEN = colors.HexColor("#1C6B42")
DARK = colors.HexColor("#17211A")
MUTED = colors.HexColor("#66736A")
LIGHT = colors.HexColor("#EEF6F1")
LINE = colors.HexColor("#D9E2DC")
DANGER = colors.HexColor("#9B3D35")

FONT_DIR = Path("/usr/share/fonts/truetype/liberation2")
if (FONT_DIR / "LiberationSans-Regular.ttf").exists():
    pdfmetrics.registerFont(TTFont("ArialLike", str(FONT_DIR / "LiberationSans-Regular.ttf")))
    pdfmetrics.registerFont(TTFont("ArialLike-Bold", str(FONT_DIR / "LiberationSans-Bold.ttf")))
    pdfmetrics.registerFont(TTFont("ArialLike-Italic", str(FONT_DIR / "LiberationSans-Italic.ttf")))
else:
    pdfmetrics.registerFont(TTFont("ArialLike", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"))
    pdfmetrics.registerFont(TTFont("ArialLike-Bold", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"))
    pdfmetrics.registerFont(TTFont("ArialLike-Italic", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Oblique.ttf"))

styles = getSampleStyleSheet()
styles.add(ParagraphStyle(name="CoverTitle", parent=styles["Title"], fontName="ArialLike-Bold",
                          fontSize=18, leading=24, textColor=DARK, alignment=TA_CENTER, spaceAfter=14))
styles.add(ParagraphStyle(name="CoverSub", parent=styles["Normal"], fontName="ArialLike",
                          fontSize=12, leading=18, textColor=DARK, alignment=TA_CENTER, spaceAfter=2))
styles.add(ParagraphStyle(name="H1X", parent=styles["Heading1"], fontName="ArialLike-Bold",
                          fontSize=14, leading=18, textColor=DARK, spaceBefore=8, spaceAfter=8))
styles.add(ParagraphStyle(name="H2X", parent=styles["Heading2"], fontName="ArialLike-Bold",
                          fontSize=12, leading=18, textColor=DARK, spaceBefore=8, spaceAfter=5))
styles.add(ParagraphStyle(name="BodyX", parent=styles["BodyText"], fontName="ArialLike",
                          fontSize=12, leading=18, textColor=DARK, alignment=TA_LEFT,
                          firstLineIndent=0.5*inch, spaceAfter=6, splitLongWords=0))
styles.add(ParagraphStyle(name="BodyNoIndent", parent=styles["BodyText"], fontName="ArialLike",
                          fontSize=12, leading=18, textColor=DARK, alignment=TA_LEFT,
                          spaceAfter=6, splitLongWords=0))
styles.add(ParagraphStyle(name="SmallX", parent=styles["BodyText"], fontName="ArialLike",
                          fontSize=9.5, leading=13, textColor=MUTED, spaceAfter=4))
styles.add(ParagraphStyle(name="TableNum", parent=styles["BodyText"], fontName="ArialLike-Bold",
                          fontSize=11, leading=14, textColor=DARK, spaceBefore=6, spaceAfter=1))
styles.add(ParagraphStyle(name="TableTitle", parent=styles["BodyText"], fontName="ArialLike-Italic",
                          fontSize=11, leading=14, textColor=DARK, spaceAfter=5))
styles.add(ParagraphStyle(name="FigureNum", parent=styles["BodyText"], fontName="ArialLike-Bold",
                          fontSize=11, leading=14, textColor=DARK, spaceBefore=6, spaceAfter=1))
styles.add(ParagraphStyle(name="FigureTitle", parent=styles["BodyText"], fontName="ArialLike-Italic",
                          fontSize=11, leading=14, textColor=DARK, spaceAfter=5))
styles.add(ParagraphStyle(name="CodeX", fontName="Courier", fontSize=7.2, leading=9.2,
                          leftIndent=4, rightIndent=4, borderColor=LINE, borderWidth=0.4,
                          borderPadding=6, backColor=colors.HexColor("#F7F9F7"), spaceAfter=8))
styles.add(ParagraphStyle(name="TableCell", parent=styles["BodyText"], fontName="ArialLike",
                          fontSize=9.1, leading=11.5, textColor=DARK, alignment=TA_LEFT,
                          splitLongWords=0, wordWrap=None))
styles.add(ParagraphStyle(name="TableHead", parent=styles["BodyText"], fontName="ArialLike-Bold",
                          fontSize=9.1, leading=11.5, textColor=DARK, alignment=TA_LEFT,
                          splitLongWords=0, wordWrap=None))
styles.add(ParagraphStyle(name="ReferenceX", parent=styles["BodyText"], fontName="ArialLike",
                          fontSize=12, leading=18, textColor=DARK, alignment=TA_LEFT,
                          leftIndent=0.5*inch, firstLineIndent=-0.5*inch, spaceAfter=6))

def footer(canvas, doc):
    canvas.saveState()
    canvas.setStrokeColor(LINE)
    canvas.line(1.0*inch, 0.58*inch, 7.5*inch, 0.58*inch)
    canvas.setFont("ArialLike", 8)
    canvas.setFillColor(MUTED)
    canvas.drawString(1.0*inch, 0.38*inch, "Proyecto de Software - Actividad 6 - AgroVision 3.1")
    canvas.drawRightString(7.5*inch, 0.38*inch, str(doc.page))
    canvas.restoreState()

def P(text, style="BodyX"):
    return Paragraph(text, styles[style])

def _dedent_code(text: str) -> str:
    return textwrap.dedent(text).strip()

def python_code(text: str):
    source = _dedent_code(text)
    try:
        formatted = black.format_str(
            source,
            mode=black.Mode(line_length=76, string_normalization=False),
        ).rstrip()
    except (black.InvalidInput, AssertionError):
        formatted = source
    return Preformatted(formatted, styles["CodeX"])

def javascript_code(text: str):
    opts = jsbeautifier.default_options()
    opts.indent_size = 2
    opts.wrap_line_length = 76
    opts.preserve_newlines = True
    opts.max_preserve_newlines = 2
    formatted = jsbeautifier.beautify(text.strip(), opts).rstrip()
    return Preformatted(formatted, styles["CodeX"])

def plain_code(text: str):
    return Preformatted(textwrap.dedent(text).strip(), styles["CodeX"])

def img(name, width=6.9*inch, height=None):
    path = SHOTS / name
    im = Image(str(path))
    if height is None:
        ratio = im.imageHeight / im.imageWidth
        height = width * ratio
    im.drawWidth = width
    im.drawHeight = height
    return im

TABLE_TITLES = [
    "Trazabilidad entre las actividades del proyecto",
    "Cumplimiento de los cuatro ítems obligatorios",
    "Principios de programación orientada a objetos aplicados",
    "Componentes y responsabilidades de la arquitectura",
    "Modelo de datos de AgroVision",
    "Trazabilidad entre interfaz, API e implementación POO",
    "Pruebas automatizadas de la versión final",
    "Participación del equipo y tiempo estimado",
    "Matriz de autoevaluación según la rúbrica",
]
_table_index = 0

def _table_paragraph(value, header=False):
    style = styles["TableHead"] if header else styles["TableCell"]
    safe = str(value).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    return Paragraph(safe, style)

def table(data, widths, header=True, font=9.3):
    global _table_index
    rows = []
    for row_index, row in enumerate(data):
        rows.append([
            _table_paragraph(cell, header=header and row_index == 0)
            for cell in row
        ])
    t = Table(rows, colWidths=widths, repeatRows=1 if header else 0, splitByRow=1, hAlign="LEFT")
    t.setStyle(TableStyle([
        ("VALIGN", (0,0), (-1,-1), "TOP"),
        ("LEFTPADDING", (0,0), (-1,-1), 5),
        ("RIGHTPADDING", (0,0), (-1,-1), 5),
        ("TOPPADDING", (0,0), (-1,-1), 5),
        ("BOTTOMPADDING", (0,0), (-1,-1), 5),
        ("LINEABOVE", (0,0), (-1,0), 0.8, DARK),
        ("LINEBELOW", (0,0), (-1,0), 0.6, DARK),
        ("LINEBELOW", (0,-1), (-1,-1), 0.8, DARK),
    ]))
    _table_index += 1
    title = TABLE_TITLES[_table_index - 1] if _table_index <= len(TABLE_TITLES) else ""
    return KeepTogether([P(f"Tabla {_table_index}", "TableNum"), P(title, "TableTitle"), t])

def class_diagram():
    d = Drawing(468, 315)
    def box(x, y, w, h, title, lines):
        d.add(Rect(x, y, w, h, strokeColor=DARK, fillColor=colors.white, strokeWidth=1))
        d.add(Rect(x, y+h-24, w, 24, strokeColor=DARK, fillColor=LIGHT, strokeWidth=1))
        d.add(String(x+7, y+h-16, title, fontName="ArialLike-Bold", fontSize=8.3, fillColor=DARK))
        ty = y+h-38
        for line in lines:
            d.add(String(x+7, ty, line, fontName="ArialLike", fontSize=7.0, fillColor=DARK))
            ty -= 12
    def arrow(x1, y1, x2, y2):
        d.add(Line(x1, y1, x2, y2, strokeColor=MUTED, strokeWidth=1))
        d.add(Polygon([x2,y2,x2-5,y2+3,x2-5,y2-3], fillColor=MUTED, strokeColor=MUTED))
    box(164, 245, 140, 58, "FastAPI / main.py", ["endpoints HTTP", "Depends(require_user)"])
    box(8, 135, 132, 72, "AuthService", ["register()", "login()", "logout()"])
    box(168, 135, 132, 72, "PlotService", ["create()", "list()"])
    box(328, 135, 132, 72, "AnalysisService", ["create_analysis()", "list_analyses()", "stats()"])
    box(58, 20, 188, 82, "SQLiteAnalysisRepository", ["users / sessions", "plots / analyses", "save(), list(), stats()"])
    box(298, 20, 158, 82, "ImageAnalyzer", ["analyze()", "_calculate_metrics()", "_classify()"])
    arrow(234,245,74,207); arrow(234,245,234,207); arrow(234,245,394,207)
    arrow(74,135,150,102); arrow(234,135,170,102); arrow(360,135,246,88); arrow(414,135,376,102)
    return d

def read(path):
    return (ROOT / path).read_text(encoding="utf-8")

def class_block(text, class_name):
    pat = re.compile(
        rf"^(?:@dataclass[^\n]*\n)?class {re.escape(class_name)}\b.*?(?=^(?:@dataclass[^\n]*\n)?class |\Z)",
        re.M | re.S,
    )
    m = pat.search(text)
    return m.group(0).rstrip() if m else f"# Clase {class_name} no encontrada"

def method_block(text, method_name):
    pat = re.compile(rf"^    def {re.escape(method_name)}\b.*?(?=^    (?:def|@)|^class |\Z)", re.M | re.S)
    m = pat.search(text)
    return m.group(0).rstrip() if m else f"# Método {method_name} no encontrado"

def async_method_block(text, method_name):
    pat = re.compile(rf"^    async def {re.escape(method_name)}\b.*?(?=^    (?:def|async def|@)|^class |\Z)", re.M | re.S)
    m = pat.search(text)
    return m.group(0).rstrip() if m else f"# Método {method_name} no encontrado"

def function_block(text, function_name):
    pat = re.compile(rf"^(?:async )?function {re.escape(function_name)}\b.*?(?=^(?:async )?function |\Z)", re.M | re.S)
    m = pat.search(text)
    if m:
        return m.group(0).rstrip()
    # app.js has some one-line/compact definitions
    idx = text.find(f"function {function_name}")
    if idx < 0:
        idx = text.find(f"async function {function_name}")
    if idx < 0:
        return f"// Función {function_name} no encontrada"
    nxt = text.find("\nfunction ", idx+1)
    nxt2 = text.find("\nasync function ", idx+1)
    candidates = [x for x in [nxt,nxt2] if x >= 0]
    end = min(candidates) if candidates else len(text)
    return text[idx:end].rstrip()

def decorated_block(text, decorator_line):
    start = text.find(decorator_line)
    if start < 0:
        return f"# Bloque {decorator_line} no encontrado"
    next_decorator = text.find("\n@app.", start + 1)
    return text[start: next_decorator if next_decorator >= 0 else len(text)].rstrip()

def js_segment(text, start_marker, end_marker):
    start = text.find(start_marker)
    if start < 0:
        return f"// Segmento {start_marker} no encontrado"
    end = text.find(end_marker, start + len(start_marker))
    return text[start: end if end >= 0 else len(text)].rstrip()

analyzer = read("app/analyzer.py")
services = read("app/services.py")
main_py = read("app/main.py")
domain = read("app/domain.py")
database = read("app/database.py")
app_js = read("app/static/app.js")

story = []

# PAGE 1 - Cover
story += [
    Spacer(1, 0.9*inch),
    P("CORPORACIÓN UNIVERSITARIA IBEROAMERICANA", "CoverSub"),
    Spacer(1, 0.35*inch),
    P("Actividad 6 - Entrega final del proyecto", "CoverTitle"),
    P("AgroVision 3.1: implementación orientada a objetos y manual técnico", "CoverSub"),
    Spacer(1, 0.65*inch),
    P("<b>Programa:</b> Ingeniería de Software", "CoverSub"),
    P("<b>Asignatura:</b> Proyecto de software", "CoverSub"),
    P("<b>Docente:</b> Ana Milena Mosquera Sevilla", "CoverSub"),
    Spacer(1, 0.45*inch),
    P("<b>Integrantes</b>", "CoverSub"),
    P("Jesús Santiago Castillo Moyano", "CoverSub"),
    P("Yanuard Stevin Montialegre Bonilla", "CoverSub"),
    P("Luis Enrique Lemus Duque", "CoverSub"),
    Spacer(1, 0.6*inch),
    P("2026", "CoverSub"), PageBreak()
]

# PAGE 2 - Intro / continuity
story += [
    P("1. Introducción y continuidad del proyecto", "H1X"),
    P("AgroVision 3.1 es la continuidad de la formulación desarrollada en la Actividad 2 y del prototipo funcional construido en la Actividad 4. El problema original se conserva: apoyar la detección temprana de posibles afectaciones visibles en cultivos mediante fotografías, con un alcance preventivo y académico."),
    P("La versión final amplía el prototipo con autenticación, dashboard, registro de lotes, análisis de imágenes, historial filtrable y perfil de usuario. Además, el backend fue estructurado explícitamente con programación orientada a objetos (POO) en Python, separación de responsabilidades y persistencia SQLite."),
    P("La evolución mantiene coherencia entre problema, objetivos, prototipo e implementación. Este enfoque se alinea con la necesidad de mantener trazabilidad, calidad y control del proceso de desarrollo (Báez Pérez & Suárez Zarabanda, 2013; Omaña, 2012)."),
    P("Trazabilidad entre actividades", "H2X"),
    table([
        ["Fase", "Evidencia", "Continuidad"],
        ["Actividad 2", "Problema, alcance, objetivos, EDT, riesgos y presupuesto", "Define la necesidad y el alcance del software."],
        ["Actividad 4", "Prototipo funcional", "Materializa el flujo de carga, análisis e historial."],
        ["Actividad 6", "Implementación final POO y manual técnico", "Formaliza arquitectura, clases, API, pruebas y documentación."],
    ], [0.85*inch, 2.15*inch, 3.5*inch]),
    Spacer(1, 8),
    P("El prototipado se utiliza como mecanismo de validación y refinamiento progresivo de la solución (Gual Ortí, 2016; Suárez, 2017)."),
    PageBreak()
]

# PAGE 3 - 4 items
story += [
    P("2. Cumplimiento de los cuatro ítems de la actividad", "H1X"),
    table([
        ["Ítem solicitado", "Evidencia en la entrega", "Estado"],
        ["1. PDF/manual técnico y continuidad de Actividad 2", "Este documento integra continuidad, arquitectura, código, capturas, instalación, pruebas y conclusiones.", "Cumple"],
        ["2. Lenguaje orientado a objetos", "Python 3.12/3.14 con clases, dataclasses, enums, servicios y repositorio.", "Cumple"],
        ["3. Implementar en código el prototipo de Actividad 4", "Las seis vistas consumen endpoints reales; los análisis se procesan y persisten.", "Cumple"],
        ["4. Subir código y documentos al repositorio", "Rama actividad6-agrovision-final con código, pruebas, documentación y este mismo PDF.", "Cumple"],
    ], [1.75*inch, 4.05*inch, 0.7*inch], font=7.2),
    Spacer(1, 12),
    P("Lenguaje seleccionado: Python", "H2X"),
    P("Python se seleccionó por su soporte para POO, tipado, manejo de imágenes y desarrollo de APIs. La implementación utiliza enumeraciones, objetos de dominio, encapsulamiento, composición e inyección de dependencias. La documentación oficial de Python sirve como referencia técnica del lenguaje (Python Software Foundation, 2026)."),
    P("Principios aplicados", "H2X"),
    table([
        ["Principio", "Aplicación"],
        ["Encapsulamiento", "ImageAnalyzer concentra el procesamiento de imágenes; SQLiteAnalysisRepository encapsula SQL."],
        ["Separación de responsabilidades", "API, servicios, dominio, procesamiento, persistencia y frontend están separados."],
        ["Composición", "AnalysisService recibe ImageAnalyzer y SQLiteAnalysisRepository."],
        ["Modelado de dominio", "Crop, AnalysisStatus, AnalysisResult, User y Plot representan conceptos del sistema."],
        ["Pruebas", "La suite automatizada valida análisis, autenticación, lotes, historial, filtros y aislamiento por usuario."],
    ], [1.7*inch, 4.8*inch]),
    PageBreak()
]

# PAGE 4 - Architecture/domain
domain_excerpt = class_block(domain, "Crop") + "\n\n" + class_block(domain, "AnalysisStatus")
story += [
    P("3. Arquitectura orientada a objetos", "H1X"),
    P("La API se implementa con FastAPI, framework que facilita la construcción y documentación de servicios HTTP (FastAPI, 2026). La estructura final evita que la capa web ejecute reglas de procesamiento o SQL directamente."),
    table([
        ["Componente", "Responsabilidad"],
        ["Crop / AnalysisStatus", "Valores controlados del dominio."],
        ["AnalysisResult / User / Plot", "Objetos de datos del sistema."],
        ["ImageAnalyzer", "ROI, métricas de color, puntaje, síntomas y clasificación."],
        ["AuthService", "Registro, login, sesión y logout."],
        ["PlotService", "Registro y consulta de lotes."],
        ["AnalysisService", "Caso de uso de análisis e historial."],
        ["SQLiteAnalysisRepository", "Persistencia de usuarios, sesiones, lotes y análisis."],
        ["FastAPI", "Endpoints HTTP y composición de servicios."],
    ], [1.8*inch, 4.7*inch]),
    P("Fragmento de dominio", "H2X"),
    python_code(domain_excerpt[:4200])
]

# PAGE 5 - class diagram and data model
story += [
    P("4. Diagrama de clases y modelo de datos", "H1X"),
    P("La Figura 1 resume las principales dependencias entre la capa HTTP, los servicios de aplicación, el repositorio y el analizador. La composición mantiene las reglas de negocio fuera de los endpoints y facilita las pruebas unitarias."),
    P("Figura 1", "FigureNum"),
    P("Diagrama simplificado de clases y dependencias de AgroVision", "FigureTitle"),
    class_diagram(),
    P("<i>Nota.</i> Elaboración propia a partir de la implementación de la rama actividad6-agrovision-final.", "SmallX"),
    P("Modelo de datos", "H2X"),
    table([
        ["Tabla", "Clave / relación", "Campos principales"],
        ["users", "PK id", "name, email, password_hash, salt, created_at"],
        ["sessions", "PK token; FK user_id -> users.id", "expires_at, created_at"],
        ["plots", "PK id; FK user_id -> users.id", "name, crop, location, created_at"],
        ["analyses", "PK id; FK user_id; FK plot_id", "crop, filename, status, label, confidence, health_score, métricas y recommendation"],
    ], [1.05*inch, 2.05*inch, 3.4*inch]),
    P("El repositorio SQLite encapsula la creación de tablas, las relaciones y las consultas. Esto permite que los servicios trabajen con objetos del dominio sin ejecutar SQL directamente."),
]

# PAGE 6 - authentication and persistence
story += [
    P("5. Autenticación y persistencia", "H1X"),
    P("La versión final recupera la evidencia técnica de autenticación y persistencia que estaba presente en versiones anteriores del manual. AuthService valida credenciales, deriva contraseñas y crea sesiones; SQLiteAnalysisRepository persiste usuarios, lotes y análisis."),
    P("Registro e inicio de sesión", "H2X"),
    python_code(method_block(services, "register") + "\n\n" + method_block(services, "login")),
    P("Persistencia del análisis", "H2X"),
    python_code(method_block(database, "save")),
    P("Los fragmentos anteriores se extraen directamente del código fuente y se formatean para documentación conservando identificadores completos y estructuras sintácticamente válidas."),
]

# PAGE 5 - analyzer analyze
story += [
    P("6. Procesamiento de imágenes - método analyze()", "H1X"),
    P("El núcleo funcional del proyecto está en ImageAnalyzer. El método analyze() coordina apertura de imagen, recorte de región de interés (ROI), cálculo de métricas, puntaje visual, detección de síntomas, clasificación y estimación heurística de confianza."),
    python_code(method_block(analyzer, "analyze")),
    P("Reducción de influencia del fondo", "H2X"),
    P("La función _prepare_sample() recorta márgenes de la fotografía antes de medir colores. Esto disminuye el peso de suelo, ropa, manos y otros elementos periféricos presentes en fotografías tomadas en campo."),
    python_code(method_block(analyzer, "_prepare_sample")),
    P("<b>Advertencia técnica:</b> la confianza mostrada es un indicador heurístico de separación respecto a los umbrales; no es una probabilidad de diagnóstico agronómico validada."),
    PageBreak()
]

# PAGE 6 - metrics
story += [
    P("7. Cálculo de métricas visuales", "H1X"),
    P("El prototipo calcula proporciones aproximadas de tejido verde, amarillamiento, zonas marrones y áreas oscuras. Estas métricas se obtienen sobre la ROI y se complementan con brillo y variabilidad."),
    python_code(method_block(analyzer, "_calculate_metrics")),
    P("Las reglas son deliberadamente transparentes porque el objetivo académico es demostrar un prototipo funcional reproducible. Una versión productiva requeriría segmentación robusta y un conjunto de datos agronómico etiquetado."),
    PageBreak()
]

# PAGE 7 - score/classification
story += [
    P("8. Puntaje y clasificación", "H1X"),
    P("El puntaje penaliza especialmente zonas marrones, amarillas y oscuras. La clasificación incorpora reglas adicionales para impedir que una hoja con lesiones marrones relevantes sea presentada como saludable aunque conserve tejido verde."),
    P("Cálculo del puntaje", "H2X"),
    python_code(method_block(analyzer, "_calculate_health_score")),
    P("Clasificación", "H2X"),
    python_code(method_block(analyzer, "_classify")),
    P("La prueba automatizada <b>test_green_leaf_with_brown_lesions_is_not_classified_as_healthy</b> valida explícitamente este comportamiento."),
    PageBreak()
]

# PAGE 8 - service/API
analysis_service_excerpt = method_block(services, "create_analysis")
api_excerpt = "\n\n".join([
    decorated_block(main_py, '@app.get("/api/analyses")'),
    decorated_block(main_py, '@app.get("/api/analyses/{analysis_id}")'),
    decorated_block(main_py, '@app.post("/api/analyses", status_code=201)'),
])
story += [
    P("9. Servicio de aplicación y API", "H1X"),
    P("AnalysisService representa el caso de uso. Valida cultivo y archivo, verifica el lote, invoca ImageAnalyzer, guarda el resultado y devuelve el registro persistido. Los fragmentos siguientes corresponden al código fuente real y se presentan con formato sintáctico legible para evitar recortes sin dividir identificadores."),
    python_code(analysis_service_excerpt),
    P("Endpoints de análisis e historial", "H2X"),
    python_code(api_excerpt),
    P("Rutas principales: GET /api/analyses, GET /api/analyses/{analysis_id} y POST /api/analyses. Las rutas de sesión correctas son GET /api/auth/me y POST /api/auth/logout.")
]

# PAGE 9 - frontend traceability
analysis_submit = js_segment(
    app_js,
    "$('analysisForm').addEventListener('submit'",
    "\n\n(async function boot",
)
render_result = js_segment(
    app_js,
    "function renderResult(data){",
    "\n$('analysisForm').addEventListener",
)
load_history_full = js_segment(
    app_js,
    "async function loadHistory(){",
    "\n$('historyCrop').addEventListener",
)
history_cut = load_history_full.find("if(!rows.length)")
load_history = (
    load_history_full[:history_cut].rstrip() + "\n}"
    if history_cut >= 0
    else load_history_full
)
js_excerpt = analysis_submit + "\n\n" + render_result + "\n\n" + load_history
story += [
    P("10. Coherencia entre interfaz y líneas de código", "H1X"),
    P("El frontend no presenta datos estáticos. Los extractos siguientes provienen de app/static/app.js e incluyen el envío de plot_id, la representación del resultado y la consulta del historial. Se seleccionan las líneas relevantes para mantener la legibilidad sin alterar los identificadores."),
    table([
        ["Pantalla / función", "API", "Implementación POO"],
        ["Registro / login", "POST /api/auth/register - POST /api/auth/login", "AuthService"],
        ["Dashboard", "GET /api/stats", "AnalysisService + Repository"],
        ["Lotes", "GET/POST /api/plots", "PlotService"],
        ["Nuevo análisis", "POST /api/analyses", "AnalysisService -> ImageAnalyzer"],
        ["Historial", "GET /api/analyses", "AnalysisService -> Repository"],
        ["Perfil", "GET /api/auth/me", "AuthService"],
        ["Logout", "POST /api/auth/logout", "AuthService"],
    ], [1.35*inch, 2.45*inch, 2.7*inch], font=6.9),
    P("JavaScript de envío, resultado e historial", "H2X"),
    javascript_code(js_excerpt)
]

# PAGE 10 - Login/register screenshot
story += [
    P("11. Evidencias funcionales - autenticación", "H1X"),
    P("Las pantallas de ingreso y registro demuestran que el sistema administra cuentas y sesiones persistidas. Las contraseñas se derivan mediante PBKDF2-HMAC-SHA256 con salt."),
    KeepTogether([
        P("Figura 2", "FigureNum"),
        P("Pantalla de inicio de sesión de AgroVision 3.1", "FigureTitle"),
        img("01_login.png", width=5.45*inch, height=3.98*inch),
    ]),
    KeepTogether([
        P("Figura 3", "FigureNum"),
        P("Registro de usuario", "FigureTitle"),
        img("02_registro.png", width=3.95*inch, height=2.88*inch),
    ]),
    PageBreak()
]

# PAGE 11 - Dashboard
story += [
    P("12. Evidencia funcional - dashboard", "H1X"),
    P("El dashboard consolida total de análisis, porcentajes por estado, puntaje promedio, distribución por cultivo y actividad reciente. Los valores se calculan desde SQLite a través de GET /api/stats."),
    KeepTogether([
        P("Figura 4", "FigureNum"),
        P("Dashboard con porcentajes e indicadores calculados desde la persistencia", "FigureTitle"),
        img("03_dashboard.png", width=6.45*inch, height=4.70*inch),
    ]),
    P("Los porcentajes no se encuentran escritos en el HTML; se generan a partir del historial del usuario."),
    PageBreak()
]

# PAGE 12 - Analysis screenshot affected
story += [
    P("13. Evidencia funcional - nuevo análisis", "H1X"),
    P("Para evitar la inconsistencia detectada en la versión anterior, la evidencia usa una imagen con zonas marrones y el resultado se obtiene realmente del analizador actualizado. La captura no representa un diagnóstico, sino una salida heurística coherente con los patrones visibles."),
    KeepTogether([
        P("Figura 5", "FigureNum"),
        P("Nuevo análisis con una fotografía real de una hoja de café afectada por roya", "FigureTitle"),
        img("04_analisis_resultado.png", width=6.45*inch, height=4.70*inch),
        P("<i>Nota.</i> Fotografía de hoja de café con roya tomada de Smartse (2011), Wikimedia Commons, licencia CC BY-SA 3.0. El resultado mostrado es heurístico y no constituye diagnóstico agronómico.", "SmallX"),
    ]),
    P("La interfaz identifica la confianza como <b>heurística</b>. Ante lesiones visibles, la lógica fuerza estado de observación o posible afectación según los umbrales configurados."),
    PageBreak()
]

# PAGE 13 - History + plots
story += [
    P("14. Evidencias funcionales - historial y cultivos", "H1X"),
    P("El historial permite filtrar por cultivo y estado. El registro de lotes agrega contexto a cada análisis y relaciona ubicación, cultivo y métricas acumuladas."),
    KeepTogether([
        P("Figura 6", "FigureNum"),
        P("Historial de análisis con filtros", "FigureTitle"),
        img("05_historial.png", width=5.35*inch, height=3.9*inch),
    ]),
    KeepTogether([
        P("Figura 7", "FigureNum"),
        P("Registro y consulta de lotes y cultivos", "FigureTitle"),
        img("06_cultivos.png", width=4.05*inch, height=2.95*inch),
    ])
]

# PAGE 14 - Profile/tests
story += [
    P("15. Perfil y validación automatizada", "H1X"),
    KeepTogether([
        P("Figura 8", "FigureNum"),
        P("Perfil del usuario y cierre de sesión", "FigureTitle"),
        img("07_perfil.png", width=5.8*inch, height=4.23*inch),
    ]),
    P("Pruebas automatizadas", "H2X"),
    table([
        ["Área", "Validaciones"],
        ["Analizador", "Verde, marrón, lesiones marrones y resolución mínima."],
        ["Autenticación", "Sesión requerida, registro, login, perfil y logout."],
        ["Lotes / dashboard", "Creación, asociación, porcentajes y promedio."],
        ["Historial", "Persistencia, filtros y aislamiento entre usuarios."],
        ["CI", "11 pruebas ejecutadas en Python 3.12 y Python 3.14."],
    ], [1.4*inch, 5.1*inch]),
    P("GitHub Actions ejecuta la suite en cada cambio de la rama final. Esta evidencia apoya las buenas prácticas de calidad de software (Márquez Solís, 2019)."),
    PageBreak()
]

# PAGE 15 - Installation
story += [
    P("16. Manual de instalación y ejecución", "H1X"),
    P("Requisitos: Git y Python 3.12 a 3.14. En Windows PowerShell:"),
    plain_code("""git clone -b actividad6-agrovision-final https://github.com/YanuardStevinMB/trabajos.git
cd trabajos/Actividad4_AgroVision
python -m venv .venv
.\\.venv\\Scripts\\python.exe -m pip install --upgrade pip
.\\.venv\\Scripts\\python.exe -m pip install -r requirements.txt
.\\.venv\\Scripts\\python.exe -m pytest -q
.\\.venv\\Scripts\\python.exe -m uvicorn app.main:app --reload"""),
    P("Abrir en el navegador:", "H2X"),
    plain_code("""Aplicación: http://localhost:8000
Swagger:    http://localhost:8000/docs"""),
    P("Ejecución con Docker", "H2X"),
    plain_code("""docker compose up --build"""),
    P("El uso de Docker permite reproducir el entorno sin depender de la configuración local. Pillow 13.0.0 se utiliza para compatibilidad con Python 3.14."),
    PageBreak()
]

# PAGE 16 - Repository/team
story += [
    P("17. Repositorio, participación y tiempo de dedicación", "H1X"),
    P("<b>Repositorio:</b> YanuardStevinMB/trabajos<br/><b>Rama:</b> actividad6-agrovision-final<br/><b>Carpeta:</b> Actividad4_AgroVision"),
    P("La rama contiene código fuente, pruebas, workflows, documentación y el PDF definitivo de esta entrega. De esta forma, el documento revisado y el repositorio corresponden a la misma versión."),
    P("Participación del equipo", "H2X"),
    table([
        ["Integrante", "Participación principal", "Horas estimadas"],
        ["Jesús Santiago Castillo Moyano", "Requisitos, validación funcional y pruebas.", "24 h"],
        ["Yanuard Stevin Montialegre Bonilla", "Backend POO, API, persistencia, integración y documentación.", "24 h"],
        ["Luis Enrique Lemus Duque", "Pruebas funcionales, revisión de resultados y documentación.", "24 h"],
        ["Total", "Trabajo grupal estimado", "72 h"],
    ], [1.45*inch, 3.70*inch, 1.35*inch], font=8.2),
    P("Control de calidad", "H2X"),
    P("La integración continua valida Python 3.12 y 3.14. Las capturas incluidas en este manual se generan ejecutando la aplicación en GitHub Actions; por tanto, corresponden a la interfaz implementada y no a mockups independientes."),
    PageBreak()
]

# PAGE 17 - Conclusions/rubric
story += [
    P("18. Conclusiones y verificación de la rúbrica", "H1X"),
    P("AgroVision 3.1 demuestra la programación de un software funcional a partir del prototipo establecido. La solución aplica POO mediante objetos de dominio, servicios, repositorio y analizador, manteniendo la interfaz conectada a endpoints reales."),
    P("La revisión del algoritmo permitió corregir una inconsistencia importante: una hoja con lesiones marrones ya no se presenta como saludable por efecto del tejido verde o del fondo de la fotografía. Además, la interfaz aclara que la confianza es una estimación heurística."),
    P("La trazabilidad entre pantallas, endpoints y clases demuestra coherencia total entre diseño e implementación. Las 11 pruebas y la integración continua refuerzan la calidad del resultado. Los bloques de código se toman de la rama final y se formatean sin dividir identificadores, conservando la coherencia sintáctica dentro de los márgenes."),
    P("Matriz de autoevaluación", "H2X"),
    table([
        ["Criterio", "Evidencia", "Proyección"],
        ["Uso y relación de conceptos", "Continuidad 2-4-6, POO, arquitectura y referencias.", "5/5"],
        ["Líneas de código", "ImageAnalyzer, servicio, API, JavaScript y trazabilidad.", "5/5"],
        ["Desarrollo del tema", "Cuatro ítems, PDF, repositorio, instalación, pruebas, APA.", "5/5"],
        ["Total proyectado", "Sujeto a evaluación de la docente.", "15/15"],
    ], [1.65*inch, 4.1*inch, 0.75*inch], font=7.2),
    PageBreak()
]

# PAGE 18 - References
story += [
    P("Referencias", "H1X"),
    P("Báez Pérez, C. I., & Suárez Zarabanda, M. I. (2013). <i>Proceso de desarrollo de software: basado en la articulación de RUP y CMMI priorizando su calidad</i>. Universidad de Boyacá.", "ReferenceX"),
    P("FastAPI. (2026). <i>FastAPI documentation</i>. https://fastapi.tiangolo.com/", "ReferenceX"),
    P("Gual Ortí, J. (2016). <i>Fundamentos del modelado y prototipado virtual en el diseño de productos</i>. Universitat Jaume I. Servei de Comunicació i Publicacions.", "ReferenceX"),
    P("Márquez Solís, Y. [Universidad Continental - Modalidad a Distancia]. (2019, 14 de marzo). <i>Calidad de software</i> [Video]. YouTube. https://www.youtube.com/watch?v=qbnBw9SUz_U", "ReferenceX"),
    P("Omaña, M. (2012). <i>Manufactura esbelta: una contribución para el desarrollo de software con calidad</i>. Red Enlace.", "ReferenceX"),
    P("Python Software Foundation. (2026). <i>Python 3 documentation</i>. https://docs.python.org/3/", "ReferenceX"),
    P("Smartse. (2011). <i>Hemileia vastatrix - coffee leaf rust</i> [Fotografía]. Wikimedia Commons. https://commons.wikimedia.org/wiki/File:Hemileia_vastatrix_-_coffee_leaf_rust.jpg", "ReferenceX"),
    P("Suárez, E. C. (2017). <i>Prototipo, contexto e ingeniería del software</i>. Estudios de Postgrado en Sistemas de Información, 2-20.", "ReferenceX"),
    Spacer(1, 14),
    P("Nota: Las fuentes anteriores se encuentran citadas en el desarrollo. Las referencias se presentan con sangría francesa; las tablas y figuras se numeran y titulan de forma consistente. El cuerpo del documento utiliza tipografía sans serif de 12 puntos, interlineado de 1.5 y márgenes de una pulgada.", "SmallX"),
]

doc = SimpleDocTemplate(
    str(OUT), pagesize=letter,
    rightMargin=1.0*inch, leftMargin=1.0*inch,
    topMargin=1.0*inch, bottomMargin=0.85*inch,
    title="Actividad 6 - AgroVision 3.1",
    author="Jesús Santiago Castillo Moyano; Yanuard Stevin Montialegre Bonilla; Luis Enrique Lemus Duque",
)
doc.build(story, onFirstPage=footer, onLaterPages=footer)
print(OUT)
