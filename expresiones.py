"""
Evaluador seguro de expresiones matemáticas escritas por el usuario.

Permite que la app no sea "de un solo uso": además del circuito LRC el
usuario puede ingresar una EDO de segundo orden cualquiera

        y'' = g(t, y, yp)

o un sistema de primer orden, escribiendo la fórmula con teclado.

Solo se exponen funciones y constantes matemáticas; no se permite acceso
a nada del intérprete (sin builtins), de modo que evaluar la cadena del
usuario es seguro.
"""

from __future__ import annotations

import math
from typing import Callable

import numpy as np

# Funciones y constantes permitidas dentro de las expresiones del usuario.
_ENTORNO_SEGURO = {
    "sin": np.sin, "cos": np.cos, "tan": np.tan,
    "asin": np.arcsin, "acos": np.arccos, "atan": np.arctan,
    "sinh": np.sinh, "cosh": np.cosh, "tanh": np.tanh,
    "exp": np.exp, "log": np.log, "log10": np.log10, "sqrt": np.sqrt,
    "abs": np.abs, "sign": np.sign,
    "pi": math.pi, "e": math.e,
    "heaviside": lambda x: np.heaviside(x, 1.0),  # escalón unitario u(x)
}


def compilar(expr: str, variables: list[str]) -> Callable:
    """Compila `expr` en una función de las `variables` dadas.

    Lanza ValueError con un mensaje claro si la expresión no es válida.
    """
    try:
        codigo = compile(expr, "<expresion>", "eval")
    except SyntaxError as exc:
        raise ValueError(f"Expresión inválida: {exc.msg}") from exc

    def funcion(*valores):
        local = dict(zip(variables, valores))
        try:
            return eval(codigo, {"__builtins__": {}}, {**_ENTORNO_SEGURO, **local})
        except Exception as exc:  # noqa: BLE001 - se reporta al usuario
            raise ValueError(f"No se pudo evaluar '{expr}': {exc}") from exc

    return funcion
