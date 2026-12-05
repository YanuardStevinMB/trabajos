# Actividad 6 - Entrega final del proyecto

## AgroVision 3.1: implementación orientada a objetos y manual técnico

**Corporación Universitaria Iberoamericana**  
**Ingeniería de Software**  
**Proyecto de software - Ana Milena Mosquera Sevilla**

Integrantes:
- Jesús Santiago Castillo Moyano
- Yanuard Stevin Montialegre Bonilla
- Luis Enrique Lemus Duque

## 1. Introducción

AgroVision 3.1 constituye la entrega final del proyecto iniciado en la Actividad 2 y materializado como prototipo funcional en la Actividad 4. La versión final amplía el flujo con autenticación, dashboard, registro de lotes, análisis de imágenes, filtros de historial y perfil de usuario, manteniendo Python como lenguaje orientado a objetos.

## 2. Cumplimiento de los cuatro ítems de la actividad

1. **Documento PDF con líneas de código y continuidad de la Actividad 2.**
2. **Lenguaje orientado a objetos:** Python con clases, dataclasses, enumeraciones y servicios.
3. **Implementación del prototipo de la Actividad 4:** el flujo original se conserva y se amplía.
4. **Repositorio:** código, pruebas, documentación y PDF definitivo en la rama `actividad6-agrovision-final`.

## 3. Arquitectura POO

- `Crop` y `AnalysisStatus`: dominio.
- `AnalysisResult`, `User` y `Plot`: objetos de datos.
- `AuthService`: autenticación.
- `PlotService`: gestión de lotes.
- `AnalysisService`: caso de uso de análisis.
- `ImageAnalyzer`: procesamiento visual.
- `SQLiteAnalysisRepository`: persistencia.
- FastAPI: capa HTTP.

## 4. Procesamiento visual

`ImageAnalyzer.analyze()` abre la imagen, recorta una región central para disminuir la influencia del fondo, calcula métricas de color, obtiene un puntaje visual, detecta síntomas y clasifica el resultado.

Métodos principales:

- `analyze()`
- `_prepare_sample()`
- `_calculate_metrics()`
- `_calculate_health_score()`
- `_detect_symptoms()`
- `_classify()`
- `_estimate_confidence()`

La confianza mostrada es **heurística**: no es una probabilidad diagnóstica validada con un conjunto agronómico etiquetado.

## 5. Endpoints principales

- `POST /api/auth/register`
- `POST /api/auth/login`
- `POST /api/auth/logout`
- `GET /api/auth/me`
- `GET /api/stats`
- `GET /api/plots`
- `POST /api/plots`
- `GET /api/analyses`
- `GET /api/analyses/{analysis_id}`
- `POST /api/analyses`

## 6. Trazabilidad frontend - API

- `analysisForm` -> `POST /api/analyses` -> `AnalysisService.create_analysis()` -> `ImageAnalyzer.analyze()`.
- `renderResult()` presenta `health_score`, `confidence`, métricas, síntomas y recomendación de la respuesta JSON.
- `historyScreen` -> `GET /api/analyses`.
- `profileScreen` -> `GET /api/auth/me`.
- `logoutButton` -> `POST /api/auth/logout`.

## 7. Pruebas

La suite final contiene **11 pruebas automatizadas**, incluida una prueba para asegurar que una hoja verde con lesiones marrones no sea clasificada como saludable.

GitHub Actions ejecuta la suite en Python 3.12 y Python 3.14.

## 8. Instalación

```powershell
git clone -b actividad6-agrovision-final https://github.com/YanuardStevinMB/trabajos.git
cd trabajos/Actividad4_AgroVision
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

## 9. Referencias

Báez Pérez, C. I., & Suárez Zarabanda, M. I. (2013). *Proceso de desarrollo de software: basado en la articulación de RUP y CMMI priorizando su calidad*. Universidad de Boyacá.

FastAPI. (2026). *FastAPI documentation*. https://fastapi.tiangolo.com/

Gual Ortí, J. (2016). *Fundamentos del modelado y prototipado virtual en el diseño de productos*. Universitat Jaume I. Servei de Comunicació i Publicacions.

Márquez Solís, Y. [Universidad Continental - Modalidad a Distancia]. (2019, 14 de marzo). *Calidad de software* [Video]. YouTube. https://www.youtube.com/watch?v=qbnBw9SUz_U

Omaña, M. (2012). *Manufactura esbelta: una contribución para el desarrollo de software con calidad*. Red Enlace.

Python Software Foundation. (2026). *Python 3 documentation*. https://docs.python.org/3/

Suárez, E. C. (2017). *Prototipo, contexto e ingeniería del software*. Estudios de Postgrado en Sistemas de Información, 2-20.
