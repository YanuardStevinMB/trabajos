# Manual técnico - AgroVision 3.1

## Paradigma y arquitectura

La versión final usa programación orientada a objetos en Python. Las responsabilidades se separan en clases y servicios:

- `Crop` y `AnalysisStatus`: enumeraciones del dominio.
- `AnalysisResult`, `User` y `Plot`: objetos de datos.
- `AuthService`: registro, autenticación y sesión.
- `PlotService`: gestión de lotes.
- `AnalysisService`: reglas de aplicación y caso de uso de análisis.
- `ImageAnalyzer`: procesamiento visual heurístico.
- `SQLiteAnalysisRepository`: persistencia.
- FastAPI: capa HTTP que delega en los servicios.

## Flujo principal

Interfaz -> `POST /api/analyses` -> `AnalysisService.create_analysis()` -> `ImageAnalyzer.analyze()` -> `SQLiteAnalysisRepository.save()` -> respuesta JSON -> `renderResult()`.

## Procesamiento visual

`ImageAnalyzer.analyze()`:

1. abre y valida la imagen;
2. recorta una región central para reducir la influencia de suelo, manos y ropa;
3. calcula proporciones de verde, amarillo, marrón y zonas oscuras;
4. calcula un puntaje visual;
5. detecta síntomas visibles;
6. clasifica el resultado como saludable, observación o posible afectación;
7. calcula un indicador de confianza heurístico.

Métodos principales:
- `analyze()`
- `_prepare_sample()`
- `_calculate_metrics()`
- `_calculate_health_score()`
- `_detect_symptoms()`
- `_classify()`
- `_estimate_confidence()`

La confianza mostrada no representa una probabilidad diagnóstica validada; es un indicador heurístico del prototipo académico.

## Coherencia interfaz-código

Los campos visibles de la interfaz provienen directamente de la respuesta de la API y de la persistencia: `health_score`, `confidence`, `green_ratio`, `yellow_ratio`, `brown_ratio`, `dark_ratio`, `symptoms` y `recommendation`.

Rutas principales:
- `GET /api/auth/me`
- `POST /api/auth/logout`
- `GET /api/stats`
- `GET /api/plots`
- `POST /api/plots`
- `GET /api/analyses`
- `POST /api/analyses`

## Instalación

```powershell
git clone -b actividad6-agrovision-final https://github.com/YanuardStevinMB/trabajos.git
cd trabajos/Actividad4_AgroVision
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

La suite final contiene 11 pruebas automatizadas y se ejecuta en GitHub Actions con Python 3.12 y 3.14.
