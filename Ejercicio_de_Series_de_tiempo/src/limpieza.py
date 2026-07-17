
#Carga y limpieza del dataset de temperatura de Guatemala.
#Uso:
    #from limpieza import cargar_y_limpiar
    #df = cargar_y_limpiar()


from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parent.parent
RUTA_CRUDA = RAIZ / "data" / "raw" / "guatemala_temperatura.csv"
RUTA_PROCESADA = RAIZ / "data" / "processed" / "guatemala_temperatura_limpio.csv"

COLUMNAS_CAPAS = [
    "dewpoint_2m_c",
    "temperature_2m_c",
    "skin_temperature_c",
    "soil_temperature_layer_1_c",
    "soil_temperature_layer_2_c",
    "soil_temperature_layer_3_c",
    "soil_temperature_layer_4_c",
]

NOMBRES_CAPAS = {
    "dewpoint_2m_c": "Punto de rocío (2m)",
    "temperature_2m_c": "Temperatura del aire (2m)",
    "skin_temperature_c": "Temperatura superficial",
    "soil_temperature_layer_1_c": "Suelo capa 1 (0-7cm)",
    "soil_temperature_layer_2_c": "Suelo capa 2 (7-28cm)",
    "soil_temperature_layer_3_c": "Suelo capa 3 (28-100cm)",
    "soil_temperature_layer_4_c": "Suelo capa 4 (100-289cm)",
}


def cargar_y_limpiar(guardar: bool = True) -> pd.DataFrame:
    #Carga el CSV crudo, valida su integridad y devuelve un DataFrame indexado por fecha mensual.

    #No modifica el archivo en data/raw. Si guardar=True, escribe la versión
    #limpia en data/processed/guatemala_temperatura_limpio.csv.
    
    df = pd.read_csv(RUTA_CRUDA, parse_dates=["month"])
    df = df.sort_values("month").reset_index(drop=True)

    duplicados = df["month"].duplicated().sum()
    if duplicados:
        raise ValueError(f"Se encontraron {duplicados} fechas duplicadas en el crudo")

    faltantes = df[COLUMNAS_CAPAS].isna().sum()
    if faltantes.any():
        raise ValueError(f"Valores faltantes detectados:\n{faltantes[faltantes > 0]}")

    rango_esperado = pd.date_range(df["month"].min(), df["month"].max(), freq="MS")
    if len(rango_esperado) != len(df):
        faltan = rango_esperado.difference(df["month"])
        raise ValueError(f"La serie mensual tiene huecos: {list(faltan)}")

    df = df.set_index("month")
    df.index.name = "fecha"
    df.index.freq = "MS"

    if guardar:
        RUTA_PROCESADA.parent.mkdir(parents=True, exist_ok=True)
        df.to_csv(RUTA_PROCESADA)

    return df


if __name__ == "__main__":
    datos = cargar_y_limpiar()
    print(f"Filas: {len(datos)} | Rango: {datos.index.min().date()} -> {datos.index.max().date()}")
    print(f"Guardado en: {RUTA_PROCESADA}")
