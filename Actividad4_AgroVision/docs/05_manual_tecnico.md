# Manual técnico - AgroVision 2.0

## Paradigma
La versión final usa programación orientada a objetos en Python. Las responsabilidades se separan en clases:

- `Crop` y `AnalysisStatus`: enumeraciones del dominio.
- `AnalysisResult`: objeto de resultado.
- `ImageAnalyzer`: procesamiento visual.
- `SQLiteAnalysisRepository`: persistencia.
- `AnalysisService`: reglas de aplicación y caso de uso.
- `FastAPI`: capa de entrada HTTP que delega en `AnalysisService`.

## Flujo
Interfaz -> endpoint `/api/analyses` -> `AnalysisService` -> `ImageAnalyzer` -> `SQLiteAnalysisRepository` -> respuesta JSON -> interfaz.

## Coherencia interfaz-código
Los campos visibles de la interfaz provienen directamente de la respuesta persistida: `health_score`, `confidence`, `green_ratio`, `yellow_ratio`, `brown_ratio`, `dark_ratio`, `symptoms` y `recommendation`.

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
