from __future__ import annotations

from pathlib import Path
import re

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, PageBreak, Image, Table, TableStyle,
    Preformatted, KeepTogether
)

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "Actividad6_Entrega_Final_AgroVision_3_1_FINAL.pdf"
SHOTS = ROOT / "evidencias_v3"

GREEN = colors.HexColor("#1C6B42")
DARK = colors.HexColor("#17211A")
MUTED = colors.HexColor("#66736A")
LIGHT = colors.HexColor("#EEF6F1")
LINE = colors.HexColor("#D9E2DC")
DANGER = colors.HexColor("#9B3D35")

styles = getSampleStyleSheet()
styles.add(ParagraphStyle(name="CoverTitle", parent=styles["Title"], fontName="Helvetica-Bold",
                          fontSize=22, leading=27, textColor=DARK, alignment=TA_CENTER, spaceAfter=14))
styles.add(ParagraphStyle(name="CoverSub", parent=styles["Normal"], fontSize=11, leading=16,
                          textColor=MUTED, alignment=TA_CENTER))
styles.add(ParagraphStyle(name="H1X", parent=styles["Heading1"], fontName="Helvetica-Bold",
                          fontSize=16, leading=20, textColor=GREEN, spaceAfter=9))
styles.add(ParagraphStyle(name="H2X", parent=styles["Heading2"], fontName="Helvetica-Bold",
                          fontSize=11.5, leading=14, textColor=DARK, spaceBefore=6, spaceAfter=5))
styles.add(ParagraphStyle(name="BodyX", parent=styles["BodyText"], fontName="Helvetica",
                          fontSize=9.3, leading=13.2, textColor=DARK, alignment=TA_LEFT, spaceAfter=6))
styles.add(ParagraphStyle(name="SmallX", parent=styles["BodyText"], fontSize=8, leading=10.5,
                          textColor=MUTED, spaceAfter=4))
styles.add(ParagraphStyle(name="CaptionX", parent=styles["BodyText"], fontSize=7.7, leading=9.5,
                          textColor=MUTED, alignment=TA_CENTER, spaceBefore=4, spaceAfter=6))
styles.add(ParagraphStyle(name="TableNum", parent=styles["BodyText"], fontName="Helvetica-Bold",
                          fontSize=9.3, leading=11, textColor=DARK, spaceBefore=5, spaceAfter=1))
styles.add(ParagraphStyle(name="TableTitle", parent=styles["BodyText"], fontName="Helvetica-Oblique",
                          fontSize=9.3, leading=11, textColor=DARK, spaceAfter=5))
styles.add(ParagraphStyle(name="FigureNum", parent=styles["BodyText"], fontName="Helvetica-Bold",
                          fontSize=9.3, leading=11, textColor=DARK, spaceBefore=5, spaceAfter=1))
styles.add(ParagraphStyle(name="FigureTitle", parent=styles["BodyText"], fontName="Helvetica-Oblique",
                          fontSize=9.3, leading=11, textColor=DARK, spaceAfter=5))
styles.add(ParagraphStyle(name="CodeX", fontName="Courier", fontSize=6.4, leading=7.7,
                          leftIndent=5, rightIndent=5, borderColor=LINE, borderWidth=0.5,
                          borderPadding=6, backColor=colors.HexColor("#F7F9F7"), spaceAfter=7))

def footer(canvas, doc):
    canvas.saveState()
    canvas.setStrokeColor(LINE)
    canvas.line(0.7*inch, 0.55*inch, 7.8*inch, 0.55*inch)
    canvas.setFont("Helvetica", 7.5)
    canvas.setFillColor(MUTED)
    canvas.drawString(0.72*inch, 0.36*inch, "Proyecto de Software - Actividad 6 - AgroVision 3.1")
    canvas.drawRightString(7.78*inch, 0.36*inch, str(doc.page))
    canvas.restoreState()

def P(text, style="BodyX"):
    return Paragraph(text, styles[style])

def code(text):
    return Preformatted(text.rstrip(), styles["CodeX"])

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
    "Trazabilidad entre interfaz, API e implementación POO",
    "Pruebas automatizadas de la versión final",
    "Participación del equipo y tiempo estimado",
    "Matriz de autoevaluación según la rúbrica",
]
_table_index = 0

def table(data, widths, header=True, font=7.5):
    global _table_index
    t = Table(data, colWidths=widths, repeatRows=1 if header else 0, splitByRow=1)
    commands = [
        ("GRID", (0,0), (-1,-1), 0.4, LINE),
        ("VALIGN", (0,0), (-1,-1), "TOP"),
        ("FONTNAME", (0,0), (-1,-1), "Helvetica"),
        ("FONTSIZE", (0,0), (-1,-1), font),
        ("LEADING", (0,0), (-1,-1), font+2),
        ("LEFTPADDING", (0,0), (-1,-1), 5),
        ("RIGHTPADDING", (0,0), (-1,-1), 5),
        ("TOPPADDING", (0,0), (-1,-1), 5),
        ("BOTTOMPADDING", (0,0), (-1,-1), 5),
    ]
    if header:
        commands += [
            ("BACKGROUND", (0,0), (-1,0), GREEN),
            ("TEXTCOLOR", (0,0), (-1,0), colors.white),
            ("FONTNAME", (0,0), (-1,0), "Helvetica-Bold"),
        ]
    t.setStyle(TableStyle(commands))
    _table_index += 1
    title = TABLE_TITLES[_table_index - 1] if _table_index <= len(TABLE_TITLES) else ""
    return KeepTogether([
        P(f"Tabla {_table_index}", "TableNum"),
        P(title, "TableTitle"),
        t,
    ])

def read(path):
    return (ROOT / path).read_text(encoding="utf-8")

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

analyzer = read("app/analyzer.py")
services = read("app/services.py")
main_py = read("app/main.py")
domain = read("app/domain.py")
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
    ], [1.05*inch, 2.5*inch, 3.35*inch]),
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
    ], [2.05*inch, 4.25*inch, 0.7*inch], font=7.2),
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
    ], [2*inch, 5*inch]),
    PageBreak()
]

# PAGE 4 - Architecture/domain
domain_excerpt = "\n".join(domain.splitlines()[:46])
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
    ], [2.1*inch, 4.9*inch]),
    P("Fragmento de dominio", "H2X"),
    code(domain_excerpt[:4200]),
    PageBreak()
]

# PAGE 5 - analyzer analyze
story += [
    P("4. Procesamiento de imágenes - método analyze()", "H1X"),
    P("El núcleo funcional del proyecto está en ImageAnalyzer. El método analyze() coordina apertura de imagen, recorte de región de interés (ROI), cálculo de métricas, puntaje visual, detección de síntomas, clasificación y estimación heurística de confianza."),
    code(method_block(analyzer, "analyze")),
    P("Reducción de influencia del fondo", "H2X"),
    P("La función _prepare_sample() recorta márgenes de la fotografía antes de medir colores. Esto disminuye el peso de suelo, ropa, manos y otros elementos periféricos presentes en fotografías tomadas en campo."),
    code(method_block(analyzer, "_prepare_sample")),
    P("<b>Advertencia técnica:</b> la confianza mostrada es un indicador heurístico de separación respecto a los umbrales; no es una probabilidad de diagnóstico agronómico validada."),
    PageBreak()
]

# PAGE 6 - metrics
story += [
    P("5. Cálculo de métricas visuales", "H1X"),
    P("El prototipo calcula proporciones aproximadas de tejido verde, amarillamiento, zonas marrones y áreas oscuras. Estas métricas se obtienen sobre la ROI y se complementan con brillo y variabilidad."),
    code(method_block(analyzer, "_calculate_metrics")),
    P("Las reglas son deliberadamente transparentes porque el objetivo académico es demostrar un prototipo funcional reproducible. Una versión productiva requeriría segmentación robusta y un conjunto de datos agronómico etiquetado."),
    PageBreak()
]

# PAGE 7 - score/classification
story += [
    P("6. Puntaje y clasificación", "H1X"),
    P("El puntaje penaliza especialmente zonas marrones, amarillas y oscuras. La clasificación incorpora reglas adicionales para impedir que una hoja con lesiones marrones relevantes sea presentada como saludable aunque conserve tejido verde."),
    P("Cálculo del puntaje", "H2X"),
    code(method_block(analyzer, "_calculate_health_score")),
    P("Clasificación", "H2X"),
    code(method_block(analyzer, "_classify")),
    P("La prueba automatizada <b>test_green_leaf_with_brown_lesions_is_not_classified_as_healthy</b> valida explícitamente este comportamiento."),
    PageBreak()
]

# PAGE 8 - service/API
analysis_service_excerpt = method_block(services, "create_analysis")
main_lines = main_py.splitlines()
api_excerpt = "\n".join([line for line in main_lines if (
    "/api/analyses" in line or "def analyses" in line or "def analysis_detail" in line or
    "async def create_analysis" in line or "return analysis_service" in line or
    "plot_id" in line or "raw =" in line
)])
story += [
    P("7. Servicio de aplicación y API", "H1X"),
    P("AnalysisService representa el caso de uso. Valida cultivo y archivo, verifica el lote, invoca ImageAnalyzer, guarda el resultado y devuelve el registro persistido."),
    code(analysis_service_excerpt),
    P("Endpoints de análisis e historial", "H2X"),
    code(api_excerpt),
    P("Rutas principales: GET /api/analyses, GET /api/analyses/{analysis_id} y POST /api/analyses. Las rutas de sesión correctas son GET /api/auth/me y POST /api/auth/logout."),
    PageBreak()
]

# PAGE 9 - frontend traceability
analysis_submit_start = app_js.find("$('analysisForm').addEventListener")
analysis_submit_end = app_js.find("\n});", analysis_submit_start)
analysis_submit = app_js[analysis_submit_start:analysis_submit_end + 4] if analysis_submit_start >= 0 and analysis_submit_end >= 0 else "// analysisForm no encontrado"
js_excerpt = analysis_submit + "\n\n" + function_block(app_js, "renderResult") + "\n\n" + function_block(app_js, "loadHistory")
story += [
    P("8. Coherencia entre interfaz y líneas de código", "H1X"),
    P("El frontend no presenta datos estáticos. El bloque siguiente se extrae directamente de app/static/app.js e incluye el envío de plot_id cuando el usuario selecciona un lote; por tanto, la documentación corresponde a la implementación real de la rama final."),
    table([
        ["Pantalla / función", "API", "Implementación POO"],
        ["Registro / login", "POST /api/auth/register - POST /api/auth/login", "AuthService"],
        ["Dashboard", "GET /api/stats", "AnalysisService + Repository"],
        ["Lotes", "GET/POST /api/plots", "PlotService"],
        ["Nuevo análisis", "POST /api/analyses", "AnalysisService -> ImageAnalyzer"],
        ["Historial", "GET /api/analyses", "AnalysisService -> Repository"],
        ["Perfil", "GET /api/auth/me", "AuthService"],
        ["Logout", "POST /api/auth/logout", "AuthService"],
    ], [1.55*inch, 2.7*inch, 2.75*inch], font=6.9),
    P("JavaScript de resultado e historial", "H2X"),
    code(js_excerpt[:4700]),
    PageBreak()
]

# PAGE 10 - Login/register screenshot
story += [
    P("9. Evidencias funcionales - autenticación", "H1X"),
    P("Las pantallas de ingreso y registro demuestran que el sistema administra cuentas y sesiones persistidas. Las contraseñas se derivan mediante PBKDF2-HMAC-SHA256 con salt."),
    P("Figura 1", "FigureNum"),
    P("Pantalla de inicio de sesión de AgroVision 3.1", "FigureTitle"),
    img("01_login.png", width=5.45*inch, height=3.98*inch),
    P("Figura 2", "FigureNum"),
    P("Registro de usuario", "FigureTitle"),
    img("02_registro.png", width=3.95*inch, height=2.88*inch),
    PageBreak()
]

# PAGE 11 - Dashboard
story += [
    P("10. Evidencia funcional - dashboard", "H1X"),
    P("El dashboard consolida total de análisis, porcentajes por estado, puntaje promedio, distribución por cultivo y actividad reciente. Los valores se calculan desde SQLite a través de GET /api/stats."),
    P("Figura 3", "FigureNum"),
    P("Dashboard con porcentajes e indicadores calculados desde la persistencia", "FigureTitle"),
    img("03_dashboard.png", width=6.75*inch, height=4.92*inch),
    P("Los porcentajes no se encuentran escritos en el HTML; se generan a partir del historial del usuario."),
    PageBreak()
]

# PAGE 12 - Analysis screenshot affected
story += [
    P("11. Evidencia funcional - nuevo análisis", "H1X"),
    P("Para evitar la inconsistencia detectada en la versión anterior, la evidencia usa una imagen con zonas marrones y el resultado se obtiene realmente del analizador actualizado. La captura no representa un diagnóstico, sino una salida heurística coherente con los patrones visibles."),
    P("Figura 4", "FigureNum"),
    P("Nuevo análisis con una fotografía real de una hoja de café afectada por roya", "FigureTitle"),
    img("04_analisis_resultado.png", width=6.8*inch, height=4.96*inch),
    P("<i>Nota.</i> Fotografía de hoja de café con roya tomada de Smartse (2011), Wikimedia Commons, licencia CC BY-SA 3.0. El resultado mostrado es heurístico y no constituye diagnóstico agronómico.", "SmallX"),
    P("La interfaz identifica la confianza como <b>heurística</b>. Ante lesiones visibles, la lógica fuerza estado de observación o posible afectación según los umbrales configurados."),
    PageBreak()
]

# PAGE 13 - History + plots
story += [
    P("12. Evidencias funcionales - historial y cultivos", "H1X"),
    P("El historial permite filtrar por cultivo y estado. El registro de lotes agrega contexto a cada análisis y relaciona ubicación, cultivo y métricas acumuladas."),
    P("Figura 5", "FigureNum"),
    P("Historial de análisis con filtros", "FigureTitle"),
    img("05_historial.png", width=5.35*inch, height=3.9*inch),
    P("Figura 6", "FigureNum"),
    P("Registro y consulta de lotes y cultivos", "FigureTitle"),
    img("06_cultivos.png", width=4.05*inch, height=2.95*inch),
    PageBreak()
]

# PAGE 14 - Profile/tests
story += [
    P("13. Perfil y validación automatizada", "H1X"),
    P("Figura 7", "FigureNum"),
    P("Perfil del usuario y cierre de sesión", "FigureTitle"),
    img("07_perfil.png", width=5.8*inch, height=4.23*inch),
    P("Pruebas automatizadas", "H2X"),
    table([
        ["Área", "Validaciones"],
        ["Analizador", "Verde, marrón, lesiones marrones y resolución mínima."],
        ["Autenticación", "Sesión requerida, registro, login, perfil y logout."],
        ["Lotes / dashboard", "Creación, asociación, porcentajes y promedio."],
        ["Historial", "Persistencia, filtros y aislamiento entre usuarios."],
        ["CI", "11 pruebas ejecutadas en Python 3.12 y Python 3.14."],
    ], [1.55*inch, 5.45*inch]),
    P("GitHub Actions ejecuta la suite en cada cambio de la rama final. Esta evidencia apoya las buenas prácticas de calidad de software (Márquez Solís, 2019)."),
    PageBreak()
]

# PAGE 15 - Installation
story += [
    P("14. Manual de instalación y ejecución", "H1X"),
    P("Requisitos: Git y Python 3.12 a 3.14. En Windows PowerShell:"),
    code("""git clone -b actividad6-agrovision-final https://github.com/YanuardStevinMB/trabajos.git
cd trabajos/Actividad4_AgroVision
python -m venv .venv
.\\.venv\\Scripts\\python.exe -m pip install --upgrade pip
.\\.venv\\Scripts\\python.exe -m pip install -r requirements.txt
.\\.venv\\Scripts\\python.exe -m pytest -q
.\\.venv\\Scripts\\python.exe -m uvicorn app.main:app --reload"""),
    P("Abrir en el navegador:", "H2X"),
    code("""Aplicación: http://localhost:8000
Swagger:    http://localhost:8000/docs"""),
    P("Ejecución con Docker", "H2X"),
    code("""docker compose up --build"""),
    P("El uso de Docker permite reproducir el entorno sin depender de la configuración local. Pillow 13.0.0 se utiliza para compatibilidad con Python 3.14."),
    PageBreak()
]

# PAGE 16 - Repository/team
story += [
    P("15. Repositorio, participación y tiempo de dedicación", "H1X"),
    P("<b>Repositorio:</b> YanuardStevinMB/trabajos<br/><b>Rama:</b> actividad6-agrovision-final<br/><b>Carpeta:</b> Actividad4_AgroVision"),
    P("La rama contiene código fuente, pruebas, workflows, documentación y el PDF definitivo de esta entrega. De esta forma, el documento revisado y el repositorio corresponden a la misma versión."),
    P("Participación del equipo", "H2X"),
    table([
        ["Integrante", "Participación principal", "Horas estimadas"],
        ["Jesús Santiago Castillo Moyano", "Requisitos, validación funcional y pruebas.", "24 h"],
        ["Yanuard Stevin Montialegre Bonilla", "Backend POO, API, persistencia, integración y documentación.", "24 h"],
        ["Luis Enrique Lemus Duque", "Pruebas funcionales, revisión de resultados y documentación.", "24 h"],
        ["Total", "Trabajo grupal estimado", "72 h"],
    ], [2*inch, 4.2*inch, 0.8*inch], font=7.2),
    P("Control de calidad", "H2X"),
    P("La integración continua valida Python 3.12 y 3.14. Las capturas incluidas en este manual se generan ejecutando la aplicación en GitHub Actions; por tanto, corresponden a la interfaz implementada y no a mockups independientes."),
    PageBreak()
]

# PAGE 17 - Conclusions/rubric
story += [
    P("16. Conclusiones y verificación de la rúbrica", "H1X"),
    P("AgroVision 3.1 demuestra la programación de un software funcional a partir del prototipo establecido. La solución aplica POO mediante objetos de dominio, servicios, repositorio y analizador, manteniendo la interfaz conectada a endpoints reales."),
    P("La revisión del algoritmo permitió corregir una inconsistencia importante: una hoja con lesiones marrones ya no se presenta como saludable por efecto del tejido verde o del fondo de la fotografía. Además, la interfaz aclara que la confianza es una estimación heurística."),
    P("La trazabilidad entre pantallas, endpoints y clases demuestra coherencia total entre diseño e implementación. Las 11 pruebas y la integración continua refuerzan la calidad del resultado."),
    P("Matriz de autoevaluación", "H2X"),
    table([
        ["Criterio", "Evidencia", "Proyección"],
        ["Uso y relación de conceptos", "Continuidad 2-4-6, POO, arquitectura y referencias.", "5/5"],
        ["Líneas de código", "ImageAnalyzer, servicio, API, JavaScript y trazabilidad.", "5/5"],
        ["Desarrollo del tema", "Cuatro ítems, PDF, repositorio, instalación, pruebas, APA.", "5/5"],
        ["Total proyectado", "Sujeto a evaluación de la docente.", "15/15"],
    ], [1.85*inch, 4.35*inch, 0.8*inch], font=7.2),
    PageBreak()
]

# PAGE 18 - References
story += [
    P("Referencias", "H1X"),
    P("Báez Pérez, C. I., & Suárez Zarabanda, M. I. (2013). <i>Proceso de desarrollo de software: basado en la articulación de RUP y CMMI priorizando su calidad</i>. Universidad de Boyacá."),
    P("FastAPI. (2026). <i>FastAPI documentation</i>. https://fastapi.tiangolo.com/"),
    P("Gual Ortí, J. (2016). <i>Fundamentos del modelado y prototipado virtual en el diseño de productos</i>. Universitat Jaume I. Servei de Comunicació i Publicacions."),
    P("Márquez Solís, Y. [Universidad Continental - Modalidad a Distancia]. (2019, 14 de marzo). <i>Calidad de software</i> [Video]. YouTube. https://www.youtube.com/watch?v=qbnBw9SUz_U"),
    P("Omaña, M. (2012). <i>Manufactura esbelta: una contribución para el desarrollo de software con calidad</i>. Red Enlace."),
    P("Python Software Foundation. (2026). <i>Python 3 documentation</i>. https://docs.python.org/3/"),
    P("Smartse. (2011). <i>Hemileia vastatrix - coffee leaf rust</i> [Fotografía]. Wikimedia Commons. https://commons.wikimedia.org/wiki/File:Hemileia_vastatrix_-_coffee_leaf_rust.jpg"),
    P("Suárez, E. C. (2017). <i>Prototipo, contexto e ingeniería del software</i>. Estudios de Postgrado en Sistemas de Información, 2-20."),
    Spacer(1, 14),
    P("Nota: Las fuentes anteriores se encuentran citadas en el desarrollo. Las referencias web corresponden a documentación técnica oficial o al recurso audiovisual recomendado para la actividad.", "SmallX"),
]

doc = SimpleDocTemplate(
    str(OUT), pagesize=letter,
    rightMargin=0.65*inch, leftMargin=0.65*inch,
    topMargin=0.62*inch, bottomMargin=0.7*inch,
    title="Actividad 6 - AgroVision 3.1",
    author="Jesús Santiago Castillo Moyano; Yanuard Stevin Montialegre Bonilla; Luis Enrique Lemus Duque",
)
doc.build(story, onFirstPage=footer, onLaterPages=footer)
print(OUT)
