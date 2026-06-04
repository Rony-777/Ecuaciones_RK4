"""
Método numérico de Runge-Kutta de 4º orden (RK4).

Este módulo es el núcleo del proyecto: implementa RK4 para sistemas de
ecuaciones diferenciales de primer orden de la forma

        dy/dt = f(t, y)

donde y puede ser un vector. Cualquier EDO lineal de segundo orden
(como la de un circuito LRC) se resuelve reduciéndola a un sistema de
dos ecuaciones de primer orden, así que con esto basta.

Se devuelve además la tabla con los valores intermedios k1, k2, k3, k4
de cada paso, que es justo lo que se necesita para una "prueba de
escritorio" (verificación paso a paso, exportable a Excel).
"""

from __future__ import annotations

from typing import Callable

import numpy as np


def rk4(
    f: Callable[[float, np.ndarray], np.ndarray],
    y0: np.ndarray,
    t0: float,
    t_final: float,
    h: float,
):
    """Integra dy/dt = f(t, y) con RK4 de paso fijo h.

    Parámetros
    ----------
    f        : función f(t, y) que devuelve dy/dt (array del mismo tamaño que y).
    y0       : condiciones iniciales (array).
    t0       : tiempo inicial.
    t_final  : tiempo final.
    h        : tamaño de paso.

    Devuelve
    --------
    t      : array de tiempos (n+1,)
    y      : array de soluciones (n+1, dim)
    pasos  : lista de diccionarios con el detalle k1..k4 de cada paso
             (para la prueba de escritorio).
    """
    y0 = np.atleast_1d(np.asarray(y0, dtype=float))

    n_pasos = int(round((t_final - t0) / h))
    if n_pasos < 1:
        raise ValueError("El intervalo de tiempo y el paso h no generan ningún paso.")

    t = np.empty(n_pasos + 1)
    y = np.empty((n_pasos + 1, y0.size))
    t[0] = t0
    y[0] = y0

    pasos: list[dict] = []

    for n in range(n_pasos):
        tn = t[n]
        yn = y[n]

        k1 = np.asarray(f(tn, yn), dtype=float)
        k2 = np.asarray(f(tn + h / 2.0, yn + (h / 2.0) * k1), dtype=float)
        k3 = np.asarray(f(tn + h / 2.0, yn + (h / 2.0) * k2), dtype=float)
        k4 = np.asarray(f(tn + h, yn + h * k3), dtype=float)

        incremento = (h / 6.0) * (k1 + 2.0 * k2 + 2.0 * k3 + k4)
        y[n + 1] = yn + incremento
        t[n + 1] = tn + h

        pasos.append(
            {
                "n": n,
                "t_n": tn,
                "y_n": yn.copy(),
                "k1": k1.copy(),
                "k2": k2.copy(),
                "k3": k3.copy(),
                "k4": k4.copy(),
                "y_n+1": y[n + 1].copy(),
            }
        )

    return t, y, pasos


def solucion_referencia(f, y0, t_eval: np.ndarray, refinamiento: int = 50):
    """Solución de referencia de paso muy fino, muestreada en `t_eval`.

    Sirve como "valor exacto" cuando no existe fórmula analítica (p. ej.
    fuentes variables). Se integra con un paso `refinamiento` veces menor
    que el de la malla `t_eval` y se devuelve solo en esos tiempos.
    """
    t_eval = np.asarray(t_eval, dtype=float)
    if t_eval.size < 2:
        raise ValueError("Se necesitan al menos dos tiempos.")
    h_fino = (t_eval[-1] - t_eval[0]) / ((t_eval.size - 1) * refinamiento)
    t_f, y_f, _ = rk4(f, y0, t_eval[0], t_eval[-1], h_fino)
    dim = y_f.shape[1]
    y_ref = np.column_stack(
        [np.interp(t_eval, t_f, y_f[:, j]) for j in range(dim)]
    )
    return y_ref


def error_porcentual(aproximado: np.ndarray, exacto: np.ndarray) -> np.ndarray:
    """Error porcentual relativo punto a punto: |aprox - exacto| / |exacto| * 100.

    Donde el valor exacto es ~0 se usa el error absoluto para evitar
    divisiones que disparan el porcentaje a infinito.
    """
    aproximado = np.asarray(aproximado, dtype=float)
    exacto = np.asarray(exacto, dtype=float)

    denom = np.abs(exacto)
    escala = np.maximum(np.max(denom), 1e-12)
    # umbral relativo para considerar el denominador "casi cero"
    casi_cero = denom < 1e-6 * escala

    error = np.empty_like(aproximado)
    seguro = ~casi_cero
    error[seguro] = np.abs(aproximado[seguro] - exacto[seguro]) / denom[seguro] * 100.0
    # cerca de cero: error absoluto escalado por el máximo (porcentaje del fondo de escala)
    error[casi_cero] = np.abs(aproximado[casi_cero] - exacto[casi_cero]) / escala * 100.0
    return error
