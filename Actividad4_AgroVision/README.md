# AgroVision 3.1 - Entrega final del proyecto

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
- Procesamiento heurístico de imagen con región central para reducir influencia del fondo.
- Pruebas automatizadas en Python 3.12 y 3.14.

> La clasificación y la confianza son **heurísticas académicas**. No constituyen una probabilidad diagnóstica validada ni reemplazan el concepto de un profesional agronómico.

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

## Procesamiento de imágenes

`ImageAnalyzer`:

1. valida formato y resolución;
2. recorta una región central de la fotografía para reducir suelo, manos y otros elementos del borde;
3. calcula proporciones de verde, amarillo, marrón y zonas oscuras;
4. calcula un puntaje visual;
5. aplica reglas de clasificación que obligan a prestar atención cuando existen proporciones relevantes de zonas marrones;
6. devuelve síntomas, recomendación y una confianza heurística.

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

La versión final ejecuta **11 pruebas automatizadas**, incluyendo una prueba específica para verificar que una hoja verde con lesiones marrones no sea clasificada como saludable. GitHub Actions valida la rama en Python 3.12 y Python 3.14.

## Integrantes

- Jesús Santiago Castillo Moyano
- Yanuard Stevin Montialegre Bonilla
- Luis Enrique Lemus Duque

Corporación Universitaria Iberoamericana - Ingeniería de Software - 2026.


## PDF final

La documentación definitiva de la Actividad 6 se publica en:

`docs/Actividad6_Entrega_Final_AgroVision_3_1_FINAL.pdf`

El documento corresponde a la versión 3.1 y se regenera desde la documentación versionada de la rama final.
