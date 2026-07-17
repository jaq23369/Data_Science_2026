"""
Funciones reutilizables para el análisis de series de tiempo del ejercicio.

Agrupa aquí lo repetitivo: pruebas de estacionariedad, diagnóstico de
residuos de modelos ARIMA/SARIMAX y métricas de error de pronóstico.
"""

import numpy as np
import pandas as pd
from scipy import stats
from statsmodels.stats.diagnostic import acorr_ljungbox
from statsmodels.tsa.stattools import adfuller, kpss


def test_adf(serie: pd.Series, nombre: str = "serie") -> dict:
    #Prueba Aumentada de Dickey-Fuller. H0: la serie tiene raíz unitaria (no estacionaria).
    resultado = adfuller(serie.dropna(), autolag="AIC")
    salida = {
        "estadistico": resultado[0],
        "p_valor": resultado[1],
        "n_lags": resultado[2],
        "estacionaria_al_5%": resultado[1] < 0.05,
    }
    print(f"[ADF] {nombre}: estadístico={salida['estadistico']:.4f}, "
          f"p={salida['p_valor']:.4f} -> "
          f"{'ESTACIONARIA' if salida['estacionaria_al_5%'] else 'NO estacionaria'} (alpha=0.05)")
    return salida


def test_kpss(serie: pd.Series, nombre: str = "serie", regression: str = "c") -> dict:
    #Prueba KPSS. H0: la serie ES estacionaria (en torno a nivel si regression='c').
    estadistico, p_valor, n_lags, _ = kpss(serie.dropna(), regression=regression, nlags="auto")
    estacionaria = p_valor > 0.05
    print(f"[KPSS] {nombre}: estadístico={estadistico:.4f}, "
          f"p={p_valor:.4f} -> "
          f"{'ESTACIONARIA' if estacionaria else 'NO estacionaria'} (alpha=0.05)")
    return {"estadistico": estadistico, "p_valor": p_valor, "n_lags": n_lags, "estacionaria_al_5%": estacionaria}


def test_varianza_constante(serie: pd.Series, n_grupos: int = 4, nombre: str = "serie") -> dict:
    #Divide la serie en n_grupos tramos y aplica el test de Levene sobre sus varianzas.
    #H0: las varianzas de los tramos son iguales (varianza constante).
    tramos = np.array_split(serie.dropna().values, n_grupos)
    estadistico, p_valor = stats.levene(*tramos)
    constante = p_valor > 0.05
    print(f"[Levene] {nombre}: estadístico={estadistico:.4f}, "
          f"p={p_valor:.4f} -> "
          f"varianza {'CONSTANTE' if constante else 'NO constante'} entre {n_grupos} tramos (alpha=0.05)")
    return {"estadistico": estadistico, "p_valor": p_valor, "varianza_constante_al_5%": constante}


def diagnostico_estacionariedad(serie: pd.Series, nombre: str = "serie", n_grupos_varianza: int = 4) -> dict:
    #Corre ADF + KPSS (media) y Levene (varianza) y resume el veredicto conjunto.
    print(f"--- Diagnóstico de estacionariedad: {nombre} ---")
    adf = test_adf(serie, nombre)
    kpss_r = test_kpss(serie, nombre)
    var_r = test_varianza_constante(serie, n_grupos_varianza, nombre)
    estacionaria_media = adf["estacionaria_al_5%"] and kpss_r["estacionaria_al_5%"]
    print(f"Veredicto -> estacionaria en media: {estacionaria_media}, "
          f"estacionaria en varianza: {var_r['varianza_constante_al_5%']}")
    return {"adf": adf, "kpss": kpss_r, "levene": var_r, "estacionaria_en_media": estacionaria_media}


def diagnostico_residuos(resultado_modelo, nombre: str = "modelo", lags: int = 24) -> pd.DataFrame:
    #Test de Ljung-Box sobre los residuos de un modelo SARIMAX/ARIMA ajustado.
    #H0: no hay autocorrelación en los residuos hasta el lag indicado.
    residuos = resultado_modelo.resid
    lb = acorr_ljungbox(residuos, lags=[lags], return_df=True)
    p_valor = lb["lb_pvalue"].iloc[0]
    sin_autocorrelacion = p_valor > 0.05
    print(f"[Ljung-Box] {nombre} (lag={lags}): p={p_valor:.4f} -> "
          f"residuos {'SIN' if sin_autocorrelacion else 'CON'} autocorrelación significativa (alpha=0.05)")
    return lb


def metricas_forecast(y_real: pd.Series, y_pred: pd.Series, nombre: str = "modelo") -> dict:
    #RMSE, MAE y MAPE entre valores reales y predichos.
    y_real, y_pred = np.asarray(y_real), np.asarray(y_pred)
    rmse = float(np.sqrt(np.mean((y_real - y_pred) ** 2)))
    mae = float(np.mean(np.abs(y_real - y_pred)))
    mape = float(np.mean(np.abs((y_real - y_pred) / y_real)) * 100)
    print(f"[{nombre}] RMSE={rmse:.4f}  MAE={mae:.4f}  MAPE={mape:.2f}%")
    return {"modelo": nombre, "RMSE": rmse, "MAE": mae, "MAPE": mape}


def raices_ar_ma(resultado_modelo, nombre: str = "modelo", tolerancia: float = 0.05) -> dict:
    #Módulo de las raíces de los polinomios AR y MA.

    #Para estacionariedad/invertibilidad, todas las raíces deben quedar FUERA del
    #círculo unitario (módulo > 1). Si además una raíz AR y una MA tienen módulos a
    #una distancia menor que `tolerancia`, se reporta como posible raíz común
    #(el par se cancela y el modelo estaría sobreparametrizado).
    
    ar_roots = getattr(resultado_modelo, "arroots", np.array([]))
    ma_roots = getattr(resultado_modelo, "maroots", np.array([]))
    ar_mod = np.round(np.abs(ar_roots), 4)
    ma_mod = np.round(np.abs(ma_roots), 4)
    print(f"[{nombre}] módulo raíces AR: {ar_mod} ({'todas fuera' if (ar_mod > 1).all() else 'ALGUNA dentro'} del círculo unitario)")
    print(f"[{nombre}] módulo raíces MA: {ma_mod} ({'todas fuera' if (ma_mod > 1).all() else 'ALGUNA dentro'} del círculo unitario)")

    pares_cercanos = [
        (a, m, abs(a - m))
        for a in ar_mod for m in ma_mod
        if abs(a - m) < tolerancia
    ]
    if pares_cercanos:
        print(f"[{nombre}] posibles raíces comunes (|AR-MA| < {tolerancia}): {pares_cercanos}")
    else:
        print(f"[{nombre}] sin pares AR/MA con módulos a distancia < {tolerancia}: no hay evidencia de raíces comunes")

    return {"ar_roots": ar_roots, "ma_roots": ma_roots, "pares_cercanos": pares_cercanos}
