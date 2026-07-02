# Plan: CLI comparador de temperatura (Fase 1)

TL;DR
Crear una CLI en Python que pida 3 ciudades por ejecución, consulte OpenWeather (API key en variable de entorno), use `feels_like` para comparar (ºC, % humedad) y devuelva la ciudad más calurosa. Incluir caching temporal, reintentos, pruebas básicas y CI.

## Alcance y decisiones iniciales
- Idioma de la CLI: español.
- Identificación de ciudad: nombre simple (ej. "Madrid"). Nota: puede haber ambigüedad con homónimos.
- Comparación: usar `feels_like` (si no existe, usar `temp`).
- API key: variable de entorno `OPENWEATHER_API_KEY`.
- SO objetivo: Windows (CI: `windows-latest`).
- Formato de salida por defecto: texto legible en español.

## Requisitos funcionales
1. La CLI debe pedir 3 ciudades por prompt si no se proporcionan como argumentos.
2. Para cada ciudad, obtener temperatura actual y humedad desde la API de OpenWeather.
3. Comparar por `feels_like` para determinar la ciudad más calurosa.
4. En caso de empate, mostrar todas las ciudades empatadas con sus valores.
5. Validar la entrada y permitir reintentos en caso de ciudad inválida (hasta 3 intentos por ciudad).
6. Implementar caching temporal por ciudad (TTL por defecto 5 minutos).
7. Implementar reintentos automáticos en llamadas HTTP (3 intentos).
8. Manejar y mostrar errores legibles (API key ausente, límite de rate, ciudad no encontrada).

## Requisitos no funcionales
- Tiempo máximo de respuesta objetivo: 60 segundos para la ejecución completa.
- Compatibilidad: Windows (soporte multiplataforma opcional en futuras fases).
- Seguridad: API key en variable de entorno; no guardarla en repositorios.

## Diseño técnico propuesto
- Lenguaje: Python 3.10+
- Dependencias: `requests`, `typer` (CLI), `tenacity` (reintentos), `cachecontrol` o caché simple en disco, `pytest` (tests).
- Estructura de proyecto:
  - `src/cli.py` — entrada CLI
  - `src/openweather_client.py` — interacción con OpenWeather y reintentos
  - `src/cache.py` — implementación TTL en disco
  - `tests/` — pruebas unitarias
  - `spec/plan-comparadorTemperatura.md` — este documento
  - `requirements.txt` o `pyproject.toml`

## Flujo de la CLI
1. Iniciar CLI: pedir o leer 3 ciudades.
2. Para cada ciudad:
   - Comprobar caché; si válido, usarlo.
   - Si no, solicitar datos a OpenWeather con `lang=es` y `units=metric`.
   - Reintentar hasta 3 veces en errores transitorios.
   - Si ciudad inválida, informar y pedir reintento.
3. Calcular `feels_like` (si no disponible, `temp`).
4. Mostrar resultado: ciudad más calurosa con valores de temperatura y humedad.

## Casos límite y preguntas abiertas
- Ciudades homónimas: ¿pedimos país cuando haya ambigüedad? Recomendado.
- TTL de cache: propuesto por defecto 5 minutos (ajustable con `--cache-ttl`).
- Formato de salida alternativo: `--json` para salida estructurada.

## Pruebas y validación
- Tests unitarios: mock de respuestas de la API, testar lógica de comparación y caché.
- CI: GitHub Actions con `windows-latest` que ejecute `pytest`.
- Criterios de aceptación:
  - Ejecutar correctamente con 3 ciudades válidas en <60s.
  - Manejar ciudad inválida según política de reintentos.
  - Pasar tests unitarios en CI.

## Entregables de la Fase 1
- Código fuente de la CLI en `src/`.
- `requirements.txt` o `pyproject.toml`.
- `tests/` con cobertura básica.
- `spec/plan-comparadorTemperatura.md` (este archivo).
- `README.md` con instrucciones de uso y variables de entorno.

---

Si quieres, puedo ahora: ajustar el TTL por defecto, cambiar la identificación de ciudad a `"nombre,PA"` para reducir ambigüedad, o generar la plantilla inicial del proyecto con archivos básicos y tests. Indica qué prefieres.

## Fase 2 (propuesta)

Objetivo: proporcionar una interfaz web sencilla con Streamlit para permitir a usuarios no técnicos comparar ciudades, visualizar datos y compartir resultados.

Componentes propuestos:
- `web/streamlit_app.py` — aplicación Streamlit que permite introducir 3 o más ciudades, muestra la ciudad más calurosa, y ofrece visualizaciones (tabla, gráficos de barras, mapa).
- Reutilizar `src/openweather_client.py` y `src/cache.py` para obtener datos.
- Visualizaciones: tabla resumen, gráfico comparativo de `feels_like`, mapa con marcadores (opcional, usando `pydeck` o `folium`).
- Opciones: selector de unidades, TTL de cache, y botón para refrescar datos.

Requisitos y consideraciones:
- Dependencias adicionales: `streamlit`, `pydeck` o `folium` para mapas.
- Despliegue: Streamlit Cloud o Docker para despliegue sencillo.
- Autenticación: no esencial en fase 2, pero planificar si se desea compartir resultados.

Entregables Fase 2:
- `web/streamlit_app.py` con UX básica en español.
- `requirements.txt` actualizado.
- Instrucciones de despliegue en `README.md`.

Prioridad: fase 1 funcional primero; fase 2 enfocada en experiencia de usuario y visualización.

### Plan de trabajo detallado - Fase 2

1. Objetivo
  - Entregar una aplicación web simple en Streamlit que permita al usuario introducir 3 o más ciudades, visualizar comparaciones de temperatura/feels_like/humedad, y destacar la ciudad más calurosa.

2. Tareas principales
  - Crear estructura `web/` y añadir `web/streamlit_app.py`.
  - Reutilizar `src/openweather_client.py` y `src/cache.py` para obtener y cachear datos.
  - Implementar UI en Streamlit:
    - Formulario para introducir ciudades (entrada libre y posibilidad de carga CSV).
    - Botón "Comparar" que lanza las peticiones y muestra resultados.
    - Tabla con columnas: Ciudad, Temperatura (°C), Sensación (°C), Humedad (%).
    - Gráfico de barras comparativo de `feels_like`.
    - Mapa opcional con marcadores si se facilita lat/lon (usar `pydeck` o `folium`).
  - Añadir controles: selector de unidades, TTL cache, y botón de refresco forzado.
  - Añadir manejo de errores y mensajes claros (API key ausente, ciudad no encontrada, límites de API).

3. Dependencias
  - Añadir a `requirements.txt`: `streamlit`, `pydeck` (opcional), `pandas` (para tablas y CSV), `folium` (opcional).

4. Diseño UX mínimo
  - Layout de una sola columna con cabecera en español.
  - Panel lateral con opciones (unidades, TTL, botón de refresh).
  - Zona principal: formulario, tabla de resultados, gráfico.

5. Pruebas y QA
  - Tests unitarios para la lógica de datos (se reutilizan los tests del cliente y cache).
  - Tests manuales de la UI: casos con ciudad válida, inválida, empate, y cache activo.

6. Despliegue
  - Instrucciones para ejecutar localmente: `streamlit run web/streamlit_app.py`.
  - Despliegue en Streamlit Cloud o empaquetado con Docker (opcional). Añadir `Dockerfile` si se elige Docker.

7. Criterios de aceptación Fase 2
  - La app web permite introducir entre 1 y 8 ciudades y muestra la tabla y gráfico correctamente.
  - La ciudad más calurosa aparece claramente destacada.
  - Manejo de errores y mensajes son claros en español.
  - La app funciona con la misma `OPENWEATHER_API_KEY` configurada en `.env`.
  - Las ciudades añadidas manualmente se incorporan al catálogo de opciones para reutilizarlas en comparaciones posteriores.
  - Las cards muestran etiquetas discretas y valores numéricos destacados, con un fondo oscuro que mejora la legibilidad.
  - El gráfico de barras pinta en azul las barras normales y en rojo la correspondiente a la ciudad más calurosa.

### Cambios realizados en la implementación
- Se añadió validación de límites de ciudades: mínimo 1 y máximo 8.
- Las ciudades escritas manualmente se añaden al selector múltiple para reutilizarlas en próximas comparaciones.
- Se rediseñaron las cards con fondo oscuro, etiquetas discretas y valores numéricos destacados.
- El gráfico de barras ahora resalta en rojo la ciudad más calurosa y deja el resto en azul.

8. Estimación y priorización (sugerida)
  - Días: 3-5 días de trabajo (1 día estructura + UI básico, 1 día integrar cache y client, 1 día visualizaciones y pruebas, + opcional 1-2 días para mapa y despliegue).
  - Priorizar: formulario -> tabla -> gráfico -> mapa -> despliegue.

9. Entregables Fase 2
  - `web/streamlit_app.py` funcional.
  - `requirements.txt` actualizado.
  - `README.md` con instrucciones de ejecución y despliegue.
  - (Opcional) `Dockerfile` para despliegue.

Si confirmas, empiezo creando `web/streamlit_app.py` con la UI básica, añado `pandas` y `streamlit` a `requirements.txt`, y preparo un `README` corto para ejecutar la app.