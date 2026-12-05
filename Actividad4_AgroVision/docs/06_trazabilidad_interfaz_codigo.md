# Trazabilidad interfaz - código

La versión 3.0 amplía la interfaz y mantiene una ruta técnica completa para cada funcionalidad.

| Pantalla / funcionalidad | Interfaz | API | Implementación POO | Persistencia |
|---|---|---|---|---|
| Registro | `registerForm` | `POST /api/auth/register` | `AuthService.register()` | `users`, `sessions` |
| Inicio de sesión | `loginForm` | `POST /api/auth/login` | `AuthService.login()` | `users`, `sessions` |
| Perfil | `profileScreen` | `GET /api/auth/me` | `AuthService.current_user()` | `sessions` |
| Dashboard | tarjetas y gráfico | `GET /api/stats` | `AnalysisService.stats()` | agregaciones sobre `analyses` |
| Registrar lote | `plotForm` | `POST /api/plots` | `PlotService.create()` | `plots` |
| Listar lotes | `plotsList` | `GET /api/plots` | `PlotService.list()` | `plots` + análisis |
| Analizar imagen | `analysisForm` | `POST /api/analyses` | `AnalysisService.create_analysis()` -> `ImageAnalyzer.analyze()` | `analyses` |
| Resultado | `renderResult()` | respuesta JSON | `ImageAnalyzer` | campos de `analyses` |
| Historial | `historyScreen` | `GET /api/analyses` | `AnalysisService.list_analyses()` | `analyses` |
| Filtros | `historyCrop/historyStatus` | parámetros `crop/status` | validación en `AnalysisService` | consulta SQL filtrada |
| Cierre de sesión | `logoutButton` | `POST /api/auth/logout` | `AuthService.logout()` | eliminación de `sessions` |

## Indicadores del dashboard

El backend calcula:

- total de análisis;
- porcentaje saludable;
- porcentaje en observación;
- porcentaje con posible afectación;
- puntaje promedio;
- cantidad de análisis por cultivo.

Estos valores no están escritos de forma estática en la interfaz: se consultan desde `GET /api/stats` y se actualizan después de cada análisis.
