# Trazabilidad interfaz - código

| Funcionalidad visible | Interfaz | API | Implementación POO | Persistencia |
|---|---|---|---|---|
| Cargar cultivos | `loadCrops()` | `GET /api/crops` | `AnalysisService.supported_crops()` + `Crop` | No aplica |
| Analizar imagen | formulario `analysisForm` | `POST /api/analyses` | `AnalysisService.create_analysis()` -> `ImageAnalyzer.analyze()` | `SQLiteAnalysisRepository.save()` |
| Puntaje visual | `#healthScore` | respuesta JSON | `ImageAnalyzer._calculate_health_score()` | `health_score` |
| Confianza y métricas | `renderResult()` | respuesta JSON | `ImageAnalyzer._calculate_metrics()` | columnas de métricas |
| Patrones | `#symptoms` | respuesta JSON | `ImageAnalyzer._detect_symptoms()` | `symptoms` |
| Recomendación | `#recommendation` | respuesta JSON | `ImageAnalyzer._classify()` | `recommendation` |
| Estadísticas | `loadStats()` | `GET /api/stats` | `AnalysisService.stats()` | consultas `COUNT` |
| Historial | `loadHistory()` | `GET /api/analyses` | `AnalysisService.list_analyses()` | `SQLiteAnalysisRepository.list()` |

Esta tabla demuestra que cada elemento funcional mostrado en la interfaz posee una ruta completa desde el frontend hasta una clase de aplicación y, cuando corresponde, hasta SQLite.
