# Actividad 6 - Entrega final del proyecto

## AgroVision 2.0: implementación orientada a objetos y manual técnico

**Corporación Universitaria Iberoamericana**  
**Ingeniería de Software**  
**Proyecto de software - Ana Milena Mosquera Sevilla**

Integrantes:
- Jesús Santiago Castillo Moyano
- Yanuard Stevin Montialegre Bonilla
- Luis Enrique Lemus Duque

## 1. Introducción

AgroVision 2.0 constituye la entrega final del proyecto iniciado en la Actividad 2 y materializado como prototipo funcional en la Actividad 4. La versión final conserva el mismo flujo de usuario —selección del cultivo, carga de fotografía, análisis, resultado e historial— y refactoriza la implementación para utilizar explícitamente programación orientada a objetos en Python.

La aplicación integra interfaz web, API REST, procesamiento de imágenes y persistencia SQLite. La solución mantiene un alcance preventivo y académico: entrega métricas y una clasificación visual orientativa, pero no reemplaza el diagnóstico de un profesional agronómico.

## 2. Cumplimiento de los cuatro ítems de la actividad

1. **Documento PDF con líneas de código y continuidad de la Actividad 2.** El manual explica arquitectura, clases, métodos, instalación, pruebas y trazabilidad con la interfaz.
2. **Lenguaje orientado a objetos.** Se seleccionó Python y se aplicaron clases, enumeraciones, objetos de dominio, encapsulamiento, composición y separación de responsabilidades.
3. **Implementación del prototipo de la Actividad 4.** La interfaz existente permanece funcional y el backend fue transcrito/refactorizado a una estructura POO.
4. **Repositorio.** El código, pruebas, documentación, manual técnico y PDF se encuentran en la rama actividad6-agrovision-final.

## 3. Arquitectura POO

El diseño final separa responsabilidades:

- **Crop:** enumera los cultivos soportados.
- **AnalysisStatus:** define los estados de resultado.
- **AnalysisResult:** representa el resultado del análisis.
- **ImageAnalyzer:** encapsula procesamiento, métricas y clasificación.
- **SQLiteAnalysisRepository:** encapsula persistencia y consultas.
- **AnalysisService:** coordina validación, análisis y almacenamiento.
- **FastAPI:** recibe las solicitudes HTTP y delega en AnalysisService.

Flujo:

Interfaz web -> API FastAPI -> AnalysisService -> ImageAnalyzer -> SQLiteAnalysisRepository -> respuesta JSON -> interfaz web.

## 4. Implementación

### 4.1 Dominio

El archivo app/domain.py define Crop, AnalysisStatus y AnalysisResult. Estos objetos eliminan cadenas dispersas y concentran conceptos fundamentales del negocio.

### 4.2 Procesamiento

ImageAnalyzer.analyze recibe los bytes de la fotografía y un objeto Crop. La clase valida tamaño, normaliza la imagen, calcula proporciones de color y brillo, genera el puntaje visual, detecta patrones y clasifica el resultado.

### 4.3 Persistencia

SQLiteAnalysisRepository administra la conexión SQLite y ofrece operaciones initialize, save, get, list y stats. La API no ejecuta SQL directamente.

### 4.4 Servicio de aplicación

AnalysisService representa el caso de uso principal. Valida cultivo, MIME y tamaño; solicita el análisis a ImageAnalyzer; persiste mediante SQLiteAnalysisRepository; y retorna el registro final.

### 4.5 API

app/main.py compone los objetos y expone los endpoints:

- GET /health
- GET /api/crops
- GET /api/stats
- GET /api/analyses
- GET /api/analyses/{id}
- POST /api/analyses

## 5. Coherencia interfaz-código

La interfaz no contiene información simulada. Cada elemento visible tiene respaldo en la API y en las clases POO:

- Selector de cultivo -> GET /api/crops -> AnalysisService.supported_crops -> Crop.
- Botón Analizar imagen -> POST /api/analyses -> AnalysisService.create_analysis -> ImageAnalyzer.analyze.
- Puntaje visual -> health_score producido por ImageAnalyzer.
- Confianza -> confidence producido por ImageAnalyzer.
- Métricas de color -> green_ratio, yellow_ratio, brown_ratio y dark_ratio.
- Patrones observados -> symptoms.
- Recomendación -> recommendation.
- Tarjetas estadísticas -> GET /api/stats -> repository.stats.
- Historial -> GET /api/analyses -> repository.list.

Esta trazabilidad demuestra que las líneas de código corresponden directamente con el diseño de la interfaz.

## 6. Instalación en Windows / PowerShell

git clone -b actividad6-agrovision-final https://github.com/YanuardStevinMB/trabajos.git  
cd trabajos/Actividad4_AgroVision  
python -m venv .venv  
.\.venv\Scripts\python.exe -m pip install --upgrade pip  
.\.venv\Scripts\python.exe -m pip install -r requirements.txt  
.\.venv\Scripts\python.exe -m pytest -q  
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload

Aplicación: http://localhost:8000  
Swagger: http://localhost:8000/docs

## 7. Ejecución con Docker

docker compose up --build

La aplicación queda disponible en http://localhost:8000.

## 8. Pruebas

La suite final contiene siete pruebas automatizadas. Evalúa análisis de imágenes verdes y marrones, rechazo de resoluciones pequeñas, flujo API con persistencia, rechazo de tipos MIME inválidos, rechazo de cultivos no soportados y persistencia/estadísticas del repositorio.

Resultado local: **7 passed**.

GitHub Actions ejecuta la suite en Python 3.12 y Python 3.14. Ambas matrices finalizaron satisfactoriamente en la rama final.

## 9. Buenas prácticas aplicadas

- Encapsulamiento mediante clases.
- Separación entre dominio, aplicación, infraestructura e interfaz.
- Composición e inyección por constructor.
- Tipado de parámetros y retornos.
- Enumeraciones para valores controlados.
- Persistencia aislada detrás de un repositorio.
- Pruebas automatizadas.
- Integración continua.
- Docker para reproducibilidad.
- Documentación Swagger.
- Validación de archivos antes del procesamiento.

## 10. Participación del equipo

Jesús Santiago Castillo Moyano participó en revisión de requisitos, validación funcional y pruebas. Yanuard Stevin Montialegre Bonilla trabajó en integración, backend POO, API, persistencia, repositorio y documentación técnica. Luis Enrique Lemus Duque participó en validación funcional, revisión de resultados y revisión documental. La integración final se revisó de manera conjunta.

## 11. Conclusiones

La entrega final mantiene coherencia con la necesidad identificada desde la formulación y demuestra un flujo de software completo. El uso de POO mejora la organización del código frente al prototipo anterior, porque cada responsabilidad está representada por una clase concreta y puede evolucionar de forma independiente.

La trazabilidad interfaz-código demuestra que las funcionalidades visibles no son decorativas: el frontend consume endpoints reales, el servicio aplica reglas, el analizador calcula los resultados y el repositorio conserva el historial.

Las pruebas y la integración continua reducen el riesgo de regresiones y permiten reproducir la aplicación en diferentes versiones de Python. AgroVision queda preparado para evolucionar posteriormente hacia un modelo de visión por computador entrenado y validado con datos agronómicos.

## Referencias

Báez Pérez, C. I., & Suárez Zarabanda, M. I. (2013). Proceso de desarrollo de software: basado en la articulación de RUP y CMMI priorizando su calidad. Universidad de Boyacá.

FastAPI. (2026). FastAPI documentation. https://fastapi.tiangolo.com/

Gual Ortí, J. (2016). Fundamentos del modelado y prototipado virtual en el diseño de productos. Universitat Jaume I.

Márquez Solís, Y. (2019). Calidad del software [Video]. Universidad Continental.

Omaña, M. (2012). Manufactura esbelta: una contribución para el desarrollo de software con calidad. Red Enlace.

Python Software Foundation. (2026). Python documentation. https://docs.python.org/3/

Suárez, E. C. (2017). Prototipo, contexto e ingeniería del software. Estudios de Postgrado en Sistemas de Información, 2-20.
