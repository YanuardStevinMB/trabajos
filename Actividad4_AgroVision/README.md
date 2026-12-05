# AgroVision 3.0 - Entrega final del proyecto

Versión final ampliada de **AgroVision** para la **Actividad 6 - Entrega final del proyecto** de Proyecto de Software. La implementación da continuidad a la formulación de la Actividad 2 y al prototipo funcional de la Actividad 4.

## Funcionalidades principales

- Registro e inicio de sesión por usuario.
- Dashboard con total de análisis, porcentajes por estado y puntaje promedio.
- Distribución de análisis por cultivo.
- Registro de lotes/cultivos con ubicación.
- Nuevo análisis de imagen asociado opcionalmente a un lote.
- Historial completo con filtros por cultivo y estado.
- Perfil de usuario y cierre de sesión.
- Persistencia con SQLite.
- API REST documentada con Swagger.
- Arquitectura orientada a objetos.
- Pruebas automatizadas en Python 3.12 y 3.14.

## Pantallas

1. Inicio de sesión / registro.
2. Dashboard.
3. Nuevo análisis.
4. Historial.
5. Mis cultivos.
6. Mi perfil.

## Arquitectura

```text
Interfaz web
    |
    v
FastAPI
    |
    +--> AuthService ------> usuarios / sesiones
    |
    +--> PlotService ------> lotes
    |
    +--> AnalysisService
             |
             +--> ImageAnalyzer
             |
             +--> SQLiteAnalysisRepository
```

## Instalación en Windows / PowerShell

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

La versión ampliada ejecuta **10 pruebas automatizadas**. El workflow de GitHub Actions finalizó correctamente tanto en Python 3.12 como en Python 3.14.

## Integrantes

- Jesús Santiago Castillo Moyano
- Yanuard Stevin Montialegre Bonilla
- Luis Enrique Lemus Duque

Corporación Universitaria Iberoamericana - Ingeniería de Software - 2026.
