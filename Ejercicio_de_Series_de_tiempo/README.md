# Series de Tiempo — Temperatura de Guatemala (1950-2026)

Análisis de series de tiempo sobre la temperatura promedio de la tierra en Guatemala, con datos mensuales de 1950 a 2026.

## Qué pedía la hoja de ejercicios

El dataset trae la temperatura promedio por mes de varias capas de la tierra (aire, superficie y 4 profundidades de suelo). Sobre esos datos se pedía:

1. Cargar y explorar el dataset: extremos de temperatura (global y por capa) y tendencia general.
2. Dividir el conjunto en entrenamiento y prueba, dejando los últimos 36 meses como prueba.
3. Convertir la serie a un objeto de serie de tiempo y analizarla: descomponerla en tendencia/estacionalidad/residuo, confirmar si tiene tendencia, y determinar si es estacionaria en media y en varianza.
4. Transformar la serie hasta volverla estacionaria, estimar los parámetros con ACF/PACF, y entrenar 3 modelos ARIMA/SARIMA.
5. Validar el modelo elegido: significancia de coeficientes, ausencia de raíces comunes, diagnóstico de residuos, y comparación de AIC/BIC contra los modelos alternativos.
6. Predecir el conjunto de prueba con el mejor modelo y medir el error.
7. Comparar esa predicción contra Holt-Winters, suavizamiento exponencial simple y seasonal naive.
8. Determinar si el modelo predice bien los valores más actuales (no solo el promedio general del conjunto de prueba).

El detalle completo del enunciado está en `Instrucciones/` (no se sube al repositorio, ver `.gitignore`).

## Qué se hizo

Todo el desarrollo está en `notebooks/series_de_tiempo_Guatemala2.ipynb`, en orden, ejercicio por ejercicio. En resumen:

- Se trabajó con `temperature_2m_c` (temperatura del aire a 2m) como serie representativa, ya que las 7 variables de temperatura del dataset están fuertemente correlacionadas entre sí y se mueven de forma casi idéntica (ver `codebook.md` para el detalle de cada columna).
- Se dividió la serie en entrenamiento (1950-01 a 2023-06, 882 meses) y prueba (2023-07 a 2026-06, 36 meses).
- Se identificó que la serie tiene tendencia al alza y estacionalidad anual marcada, y que necesita una diferencia regular (d=1) y una diferencia estacional (D=1, periodo 12) para volverse estacionaria.
- Se entrenaron 3 modelos SARIMA con distintos órdenes (elegidos a mano a partir de la lectura de ACF/PACF, sin usar buscadores automáticos), y se seleccionó el de mejor AIC/BIC.
- Se validó ese modelo (coeficientes, raíces, residuos) y se comparó su predicción contra Holt-Winters, suavizamiento exponencial simple y seasonal naive.
- Se revisó específicamente si el modelo predice bien los meses más recientes del conjunto de prueba (los más cercanos a la fecha actual).

## Resultados y hallazgos principales

**Exploración (Ejercicio 1).** La temperatura mínima registrada en todo el dataset es 14.20 °C (punto de rocío) y la máxima 30.29 °C (suelo capa 1, la más superficial). Las 7 variables muestran una tendencia sostenida al alza, entre 0.08 °C/década (punto de rocío) y 0.17 °C/década (temperatura del aire y suelo capa 1). A mayor profundidad de suelo, menor variabilidad mes a mes — efecto de inercia térmica.

**Estacionariedad (Ejercicio 3).** La serie en nivel no es estacionaria en media (tiene tendencia) pero sí en varianza. Las pruebas ADF y KPSS dieron resultados contradictorios sobre la media en este caso particular (la tendencia es muy suave frente al vaivén estacional), por lo que la decisión final se apoyó en la evidencia visual de la descomposición, no solo en el p-valor de una prueba.

**Transformación y modelos (Ejercicio 4).** Con una diferencia regular (d=1) la serie ya pasa las pruebas de estacionariedad, pero el ACF seguía mostrando picos fuertes cada 12 meses, así que se aplicó también una diferencia estacional (D=1). Se entrenaron 3 modelos SARIMA:

| Modelo | Orden | AIC | BIC |
|---|---|---|---|
| 1 | SARIMA(0,1,1)(0,1,1)[12] | 1460.4 | 1474.7 |
| 2 | SARIMA(1,1,1)(0,1,1)[12] | 1436.7 | 1455.7 |
| 3 | SARIMA(0,1,1)(1,1,0)[12] | 1760.2 | 1774.4 |

El Modelo 2 ganó en ambos criterios.

**Validación (Ejercicio 5).** Los 3 coeficientes del Modelo 2 son significativos (p < 0.001) y no hay raíces AR/MA repetidas. La limitación encontrada: los residuos todavía muestran algo de autocorrelación según Ljung-Box (p ≈ 0), es decir, no es un modelo perfecto, aunque sigue siendo claramente el mejor de los tres entrenados.

**Predicción y comparación (Ejercicios 6-7).** Sobre los 36 meses de prueba, el Modelo 2 obtuvo RMSE = 0.84 °C, MAE = 0.59 °C y MAPE = 2.42%. Comparado contra otros métodos:

| Método | RMSE | MAPE |
|---|---|---|
| SARIMA (Modelo 2) | 0.84 | 2.42% |
| Holt-Winters | 0.94 | 3.10% |
| Seasonal naive | 0.99 | 3.28% |
| Suavizamiento exponencial simple | 3.21 | 12.12% |

El SARIMA fue el más preciso, aunque la ventaja sobre Holt-Winters y el seasonal naive fue moderada — señal de que la estacionalidad es la parte más fácil de capturar en esta serie. El suavizamiento exponencial simple (sin tendencia ni estacionalidad) quedó muy por detrás, confirmando que ambos componentes son necesarios para modelar bien esta serie.

**Valores actuales (Ejercicio 8).** El error no crece con el horizonte de predicción: el tramo más lejano de la prueba tuvo más error (MAE 0.81 °C) que el más cercano al presente (MAE 0.58 °C en los últimos 12 meses, hasta junio de 2026). El modelo predice los valores más actuales con la misma precisión que el resto del conjunto de prueba.

## Conclusión general

La temperatura en Guatemala muestra un calentamiento sostenido y consistente entre 1950 y 2026 en las 7 variables medidas. Un SARIMA(1,1,1)(0,1,1)[12], construido a mano identificando los órdenes con ACF/PACF, predice esa serie con un error típico menor a un grado Celsius (MAPE 2.42%), superando a los métodos de comparación (Holt-Winters, suavizamiento exponencial simple y seasonal naive) y manteniendo esa precisión incluso en los meses más recientes disponibles.

## Estructura del proyecto

```
Ejercicio_de_Series_de_tiempo/
├── codebook.md              # Diccionario de variables del dataset
├── data/
│   ├── raw/                 # Dataset original, sin modificar
│   └── processed/           # Dataset limpio, generado por src/limpieza.py
├── notebooks/
│   └── series_de_tiempo_Guatemala2.ipynb   # Desarrollo completo, ejercicio por ejercicio
├── src/
│   ├── limpieza.py          # Carga y limpieza del dataset
│   └── ts_utils.py          # Pruebas de estacionariedad, diagnóstico de residuos, métricas
└── requirements.txt
```

## Cómo correrlo

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
jupyter lab notebooks/series_de_tiempo_Guatemala2.ipynb
```
