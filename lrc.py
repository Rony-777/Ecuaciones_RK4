"""
Modelo del circuito LRC en serie y su solución analítica exacta.

Circuito LRC en serie con fuente E(t):

        L q'' + R q' + (1/C) q = E(t)

donde q(t) es la carga en el capacitor e i(t) = q'(t) es la corriente.

Para resolverlo con RK4 (que trabaja con sistemas de primer orden) se
reduce a un sistema de dos ecuaciones:

        dq/dt = i
        di/dt = ( E(t) - R i - q/C ) / L

Cuando la fuente es constante (E(t) = E0) existe una solución analítica
cerrada; se usa como "valor exacto" para calcular el error porcentual del
método numérico. Para fuentes variables no siempre hay fórmula cerrada,
así que en ese caso se compara contra una solución RK4 de paso muy fino
(solución de referencia).
"""

from __future__ import annotations

import math
from typing import Callable

import numpy as np


def construir_sistema(
    L: float, R: float, C: float, fuente: Callable[[float], float]
) -> Callable[[float, np.ndarray], np.ndarray]:
    """Devuelve f(t, y) del sistema de primer orden para el circuito LRC.

    El estado es y = [q, i] (carga y corriente).
    """
    if L == 0:
        raise ValueError("La inductancia L no puede ser cero.")
    if C == 0:
        raise ValueError("La capacitancia C no puede ser cero.")

    def f(t: float, y: np.ndarray) -> np.ndarray:
        q, i = y[0], y[1]
        dq = i
        di = (fuente(t) - R * i - q / C) / L
        return np.array([dq, di])

    return f


def clasificar_amortiguamiento(L: float, R: float, C: float) -> str:
    """Clasifica el circuito según el discriminante R^2 - 4L/C."""
    disc = R * R - 4.0 * L / C
    if abs(disc) < 1e-12 * max(R * R, 4.0 * L / C, 1.0):
        return "críticamente amortiguado"
    if disc > 0:
        return "sobreamortiguado"
    return "subamortiguado (oscilatorio)"


def solucion_exacta_fuente_constante(
    L: float,
    R: float,
    C: float,
    E0: float,
    q0: float,
    i0: float,
    t: np.ndarray,
):
    """Solución analítica exacta de L q'' + R q' + q/C = E0 (constante).

    Devuelve (q_exacta, i_exacta) evaluadas en los tiempos `t`.

    Cubre los tres casos de amortiguamiento. La solución particular de
    régimen permanente es q_p = C * E0 (el capacitor se carga a la fuente).
    """
    t = np.asarray(t, dtype=float)

    qp = C * E0  # solución particular (estado estable)
    alpha = R / (2.0 * L)
    w0_2 = 1.0 / (L * C)
    disc = R * R - 4.0 * L / C

    # Condiciones iniciales sobre la parte homogénea: x = q - qp
    x0 = q0 - qp
    xp0 = i0  # derivada de q en t=0 es la corriente

    if abs(disc) < 1e-12 * max(R * R, 4.0 * L / C, 1.0):
        # Críticamente amortiguado: x = (A + B t) e^{-alpha t}
        A = x0
        B = xp0 + alpha * x0
        e = np.exp(-alpha * t)
        q = qp + (A + B * t) * e
        i = (B - alpha * (A + B * t)) * e
        return q, i

    if disc > 0:
        # Sobreamortiguado: dos raíces reales distintas
        s = math.sqrt(disc) / (2.0 * L)
        r1 = -alpha + s
        r2 = -alpha - s
        # A + B = x0 ;  r1 A + r2 B = xp0
        B = (xp0 - r1 * x0) / (r2 - r1)
        A = x0 - B
        q = qp + A * np.exp(r1 * t) + B * np.exp(r2 * t)
        i = A * r1 * np.exp(r1 * t) + B * r2 * np.exp(r2 * t)
        return q, i

    # Subamortiguado: raíces complejas, solución oscilatoria amortiguada
    wd = math.sqrt(w0_2 - alpha * alpha)
    A = x0
    B = (xp0 + alpha * x0) / wd
    e = np.exp(-alpha * t)
    cos = np.cos(wd * t)
    sin = np.sin(wd * t)
    q = qp + e * (A * cos + B * sin)
    # i = q' = -alpha e (A cos + B sin) + e (-A wd sin + B wd cos)
    i = -alpha * e * (A * cos + B * sin) + e * (-A * wd * sin + B * wd * cos)
    return q, i
