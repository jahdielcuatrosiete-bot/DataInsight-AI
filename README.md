# DataInsight AI — ventas e inventario

Aplicación web educativa para registrar ventas y existencias, consultar SQLite, crear cuatro gráficas, estimar ventas con regresión lineal y consultar seis herramientas de un servidor MCP. El dataset incluido es sintético y sirve como demostración, no representa ventas reales. La clave de Gemini es opcional para ejecutar el modo demo; para tener respuestas redactadas por un LLM se necesita una clave API propia.

## Requisitos

- Python 3.11 o posterior.
- Conexión a internet la primera vez, para instalar dependencias.
- Opcional: clave de Gemini API para la parte de LLM.

## Instalar y ejecutar en Windows PowerShell

1. Descomprime la carpeta y ábrela en VS Code.
2. En Terminal, confirma que la ruta actual termina en `DataInsight_AI`.
3. Ejecuta:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
py -m pip install -r requirements.txt
py -m streamlit run app.py
```

Si PowerShell bloquea la activación, prueba sin activar el entorno:

```powershell
py -m pip install -r requirements.txt
py -m streamlit run app.py
```

El navegador abrirá la aplicación. La base `data/datainsight.db` se inicializa automáticamente desde `data/ventas.csv` la primera vez.

## Activar Gemini (opcional)

En PowerShell, antes de ejecutar Streamlit:

```powershell
$env:GEMINI_API_KEY="PEGA_AQUI_TU_CLAVE"
py -m streamlit run app.py
```

También se puede escribir la clave temporalmente en el campo de la pestaña Chatbot. No la subas a GitHub ni la compartas. Sin clave, el modo demostración reconoce preguntas comunes y aun así realiza llamadas MCP reales.

## Cómo mostrarlo en la defensa

1. En **Resumen**, muestra los 120 registros de ventas.
2. En **Administración**, busca, filtra, registra, modifica y elimina una venta.
3. En **Análisis y predicción**, explica las barras, el histograma, la dispersión y la recta de regresión.
4. En **Chatbot MCP**, pregunta “¿Qué productos tienen poco stock?” y abre “Ver llamadas reales al servidor MCP”. Prueba también ventas totales, estadísticas, búsqueda y predicción.
5. En **Acerca del proyecto**, señala las tecnologías. Abre `analytics.py` para ubicar map, filter, reduce, lambda, funciones puras, generadores, next, llamadas anidadas y las clases.

Preguntas fáciles para mostrar: “¿Qué productos tienen poco stock?”, “¿Cuánto se ha vendido en total?”, “Busca arroz”, “Dame las estadísticas” y “Estima las ventas del próximo mes”.

## Conceptos de programación incluidos

`analytics.py` contiene dos clases (`Sale`, `SalesAnalytics`), métodos y atributos; `map()` y `filter()` aparecen varias veces; `reduce()` acumula importes y unidades; `lambda` define transformaciones cortas; `total_puro()` y `es_stock_bajo()` son funciones puras; dos generadores usan `yield` y `muestra_perezosa()` consume valores con `next()`; `total_ventas()` y `resumen_anidado()` muestran llamadas anidadas. El estilo imperativo aparece en el flujo de la interfaz y el declarativo en las consultas y transformaciones de datos.

## Archivos

- `app.py`: interfaz, CRUD, gráficas, regresión y chatbot.
- `chatbot.py`: conexión opcional con Gemini y selección de la herramienta MCP.
- `database.py`: creación y operaciones SQLite.
- `analytics.py`: clases y conceptos funcionales.
- `mcp_server.py`: seis herramientas MCP con el SDK 1.x fijado en `requirements.txt` para conservar la API usada en este ejemplo.
- `mcp_bridge.py`: cliente MCP usado por la aplicación.
- `data/ventas.csv`: dataset original (120 registros).
- `data/datainsight.db`: base SQLite creada desde el dataset incluido.

## Subirlo a GitHub

La carpeta queda lista para que la subas a un repositorio nuevo desde GitHub o con Git. No incluyas la clave de Gemini. El `.gitignore` excluye archivos temporales y secretos.
