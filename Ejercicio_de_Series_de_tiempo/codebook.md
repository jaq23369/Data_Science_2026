# Codebook — Temperatura promedio de la tierra en Guatemala (1950-2026)

## Origen y alcance

- **Archivo crudo:** `data/raw/guatemala_temperatura.csv`
- **Archivo procesado:** `data/processed/guatemala_temperatura_limpio.csv` (generado por `src/limpieza.py`, no se edita a mano)
- **Unidad de observación:** un registro por mes.
- **Cobertura:** enero de 1950 a junio de 2026 — 918 filas, sin fechas duplicadas ni valores nulos.
- **Región:** Guatemala.
- **Contenido:** temperatura promedio mensual del aire, la superficie y el suelo a distintas profundidades.

## Variables

| Columna | Tipo | Unidad | Descripción |
|---|---|---|---|
| `month` | fecha (`YYYY-MM-01`) | — | Primer día del mes que representa el registro. En el archivo procesado pasa a ser el índice de la serie de tiempo y se renombra a `fecha`. |
| `year` | entero | año | Año del registro (1950–2026). Redundante con `month`, queda como columna auxiliar para agrupar/filtrar por año. |
| `month_num` | entero | mes (1–12) | Número de mes dentro del año. Redundante con `month`, útil para analizar estacionalidad (agrupar por mes calendario). |
| `dewpoint_2m_c` | flotante | °C | Punto de rocío del aire a 2 metros de altura: la temperatura a la que el aire se satura de humedad y empieza a condensarse. Es la variable con los valores más bajos y la que menos sube con el tiempo (~0.08 °C/década). |
| `temperature_2m_c` | flotante | °C | Temperatura del aire a 2 metros de altura — la temperatura "ambiente" estándar. Es la variable principal usada en el análisis de series de tiempo del notebook. |
| `skin_temperature_c` | flotante | °C | Temperatura superficial: la del punto de contacto entre el suelo/vegetación y la atmósfera (capa más externa, sin profundidad). |
| `soil_temperature_layer_1_c` | flotante | °C | Temperatura del suelo entre 0 y 7 cm de profundidad. La capa de suelo más superficial y con más variabilidad (registra el valor máximo absoluto del dataset: 30.29 °C). |
| `soil_temperature_layer_2_c` | flotante | °C | Temperatura del suelo entre 7 y 28 cm de profundidad. |
| `soil_temperature_layer_3_c` | flotante | °C | Temperatura del suelo entre 28 y 100 cm de profundidad. |
| `soil_temperature_layer_4_c` | flotante | °C | Temperatura del suelo entre 100 y 289 cm de profundidad. La capa más profunda del dataset: la de menor variabilidad (desviación estándar 0.97 °C) porque tarda más en reaccionar a los cambios de temperatura de la superficie (inercia térmica).

## Notas sobre las 7 variables de temperatura

- Las 7 están fuertemente correlacionadas entre sí: comparten la misma señal estacional y de tendencia, y solo difieren en su nivel promedio y en cuánto varían.
- A mayor profundidad de suelo, **menor variabilidad** (la desviación estándar baja de 1.71 °C en la capa 1 a 0.97 °C en la capa 4) — efecto de inercia térmica.
- Todas muestran una tendencia al alza sostenida entre 1950 y 2026 (entre 0.08 y 0.17 °C por década, según la variable).
- El notebook de análisis (`notebooks/series_de_tiempo_Guatemala2.ipynb`) usa `temperature_2m_c` como serie representativa para el modelado, ya que es la variable estándar de "temperatura del aire" y el resto se mueve de forma muy similar.

## Transformación cruda → procesada (`src/limpieza.py`)

1. Lee `data/raw/guatemala_temperatura.csv` y convierte `month` a fecha.
2. Ordena por fecha y valida integridad: sin fechas duplicadas, sin valores nulos, sin huecos en la secuencia mensual.
3. Indexa el DataFrame por fecha (columna `fecha`, frecuencia mensual `"MS"`).
4. Guarda el resultado en `data/processed/guatemala_temperatura_limpio.csv`.

## Diccionario rápido de columnas auxiliares en `src/limpieza.py`

- `COLUMNAS_CAPAS`: lista con los nombres de las 7 columnas de temperatura (excluye `year` y `month_num`).
- `NOMBRES_CAPAS`: diccionario que traduce cada nombre de columna a una etiqueta legible en español (usada en gráficos y tablas del notebook), por ejemplo `"soil_temperature_layer_1_c" → "Suelo capa 1 (0-7cm)"`.
