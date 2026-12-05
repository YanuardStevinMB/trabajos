# AgroVision 2.0 - Entrega final del proyecto

Versión final de **AgroVision** para la **Actividad 6 - Entrega final del proyecto** de Proyecto de Software. La implementación da continuidad a la formulación de la Actividad 2 y al prototipo funcional de la Actividad 4.

## Qué cambió en la entrega final

- Backend refactorizado a **programación orientada a objetos (POO)**.
- Modelo de dominio con `Crop`, `AnalysisStatus` y `AnalysisResult`.
- Procesamiento encapsulado en `ImageAnalyzer`.
- Persistencia encapsulada en `SQLiteAnalysisRepository`.
- Caso de uso centralizado en `AnalysisService`.
- API FastAPI 2.0 que delega responsabilidades en las clases anteriores.
- Trazabilidad explícita entre interfaz, endpoints, clases y campos JSON.
- Suite ampliada a **7 pruebas automatizadas**.
- Manual técnico y documentación de la entrega final en `docs/`.

## Arquitectura final

```text
Interfaz web (HTML/CSS/JS)
          |
          v
     FastAPI / API
          |
          v
   AnalysisService
      /       \
     v         v
ImageAnalyzer  SQLiteAnalysisRepository
     |                  |
     v                  v
AnalysisResult       SQLite
```

## Instalación recomendada en Windows / PowerShell

```powershell
git clone -b actividad6-agrovision-final https://github.com/YanuardStevinMB/trabajos.git
cd trabajos/Actividad4_AgroVision
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

Abrir:
- Aplicación: http://localhost:8000
- Swagger: http://localhost:8000/docs

## Pruebas

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

Resultado de validación de la versión final: **7 passed**.

## Docker

```bash
docker compose up --build
```

## Estructura principal

```text
app/
  domain.py       objetos y enumeraciones del dominio
  analyzer.py     clase ImageAnalyzer
  database.py     clase SQLiteAnalysisRepository
  services.py     clase AnalysisService
  main.py         endpoints HTTP / FastAPI
  static/         interfaz web
tests/            pruebas automatizadas
docs/             manual técnico y trazabilidad
```

## Integrantes
- Jesús Santiago Castillo Moyano
- Yanuard Stevin Montialegre Bonilla
- Luis Enrique Lemus Duque

Corporación Universitaria Iberoamericana - Ingeniería de Software - 2026.
