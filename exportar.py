"""
Exportación a Excel de la "prueba de escritorio".

Genera un archivo .xlsx con dos hojas:
  - "Solucion": tabla t, y, derivada y error porcentual.
  - "Prueba_escritorio": el detalle paso a paso de RK4 (k1, k2, k3, k4),
    que es lo que se usa para verificar el método a mano / en Excel.
"""

from __future__ import annotations

import io

import numpy as np
import pandas as pd


def tabla_solucion(
    t: np.ndarray,
    y: np.ndarray,
    nombres: list[str],
    error: np.ndarray | None = None,
    exacta: np.ndarray | None = None,
) -> pd.DataFrame:
    """Construye el DataFrame con la solución (y opcional exacta/error)."""
    datos = {"t": t}
    for j, nombre in enumerate(nombres):
        datos[nombre] = y[:, j]
    if exacta is not None:
        for j, nombre in enumerate(nombres):
            datos[f"{nombre}_exacta"] = exacta[:, j]
    if error is not None:
        for j, nombre in enumerate(nombres):
            datos[f"error_%_{nombre}"] = error[:, j]
    return pd.DataFrame(datos)


def tabla_pasos(pasos: list[dict], nombres: list[str]) -> pd.DataFrame:
    """Aplana la lista de pasos RK4 en una tabla apta para Excel."""
    filas = []
    for p in pasos:
        fila = {"n": p["n"], "t_n": p["t_n"]}
        for j, nombre in enumerate(nombres):
            fila[f"{nombre}_n"] = p["y_n"][j]
            fila[f"k1_{nombre}"] = p["k1"][j]
            fila[f"k2_{nombre}"] = p["k2"][j]
            fila[f"k3_{nombre}"] = p["k3"][j]
            fila[f"k4_{nombre}"] = p["k4"][j]
            fila[f"{nombre}_n+1"] = p["y_n+1"][j]
        filas.append(fila)
    return pd.DataFrame(filas)


def a_excel_bytes(
    df_solucion: pd.DataFrame, df_pasos: pd.DataFrame
) -> bytes:
    """Serializa las dos tablas a un .xlsx en memoria y devuelve los bytes."""
    buffer = io.BytesIO()
    with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
        df_solucion.to_excel(writer, sheet_name="Solucion", index=False)
        df_pasos.to_excel(writer, sheet_name="Prueba_escritorio", index=False)
    return buffer.getvalue()
