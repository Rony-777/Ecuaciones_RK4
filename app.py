"""
Solucionador de EDOs con Runge-Kutta de 4º orden — Interfaz web (Streamlit).

Enfocado en circuitos LRC, pero general (no es de un solo uso): también
resuelve EDOs de 2º orden y sistemas de 1er orden arbitrarios ingresados
por teclado.

Cumple los requisitos del proyecto:
  * Núcleo: RK4 de 4º orden para sistemas / EDO de 2º orden  (rk4.py).
  * Gráficas de la solución y de la derivada                  (plotly).
  * Errores porcentuales respecto a la solución exacta/referencia.
  * Entrada de datos por teclado, interfaz gráfica intuitiva.
  * Exportación a Excel para la prueba de escritorio.

Ejecutar:  streamlit run app.py
"""

from __future__ import annotations

import numpy as np
import plotly.graph_objects as go
import streamlit as st

import exportar
import lrc
from rk4 import error_porcentual, rk4, solucion_referencia

st.set_page_config(
    page_title="RK4 · Circuitos LRC y EDOs",
    page_icon="〰️",
    layout="wide",
    initial_sidebar_state="collapsed",
)


# --------------------------------------------------------------------------
# Utilidades de presentación
# --------------------------------------------------------------------------
def grafica_lineas(t, series: dict[str, np.ndarray], titulo: str, ytitulo: str):
    """Gráfica de líneas con plotly para una o varias series sobre t."""
    fig = go.Figure()
    for nombre, valores in series.items():
        fig.add_trace(go.Scatter(x=t, y=valores, mode="lines", name=nombre))
    fig.update_layout(
        title=titulo,
        xaxis_title="t",
        yaxis_title=ytitulo,
        margin=dict(l=10, r=10, t=40, b=10),
        height=380,
        legend=dict(orientation="h", y=1.12, x=0),
    )
    return fig


def resolver_y_mostrar(f, y0, t0, t_final, h, nombres, exacta_fn=None):
    """Integra con RK4, calcula errores, dibuja y ofrece descarga Excel.

    `nombres` rotula las componentes del estado (p. ej. ["q (carga)", "i (corriente)"]).
    `exacta_fn(t)` devuelve la solución exacta (mismo shape que y) o None
    para usar una solución de referencia de paso fino.
    """
    try:
        t, y, pasos = rk4(f, y0, t0, t_final, h)
    except Exception as exc:  # noqa: BLE001
        st.error(f"No se pudo integrar: {exc}")
        return

    # Solución exacta o de referencia para el error porcentual.
    if exacta_fn is not None:
        exacta = exacta_fn(t)
    else:
        try:
            exacta = solucion_referencia(f, y0, t)
        except Exception:  # noqa: BLE001
            exacta = None

    error = None
    if exacta is not None:
        error = np.column_stack(
            [error_porcentual(y[:, j], exacta[:, j]) for j in range(y.shape[1])]
        )

    # --- Gráficas: solución (1ª componente) y derivada (2ª componente) ---
    col1, col2 = st.columns(2)
    with col1:
        series = {nombres[0]: y[:, 0]}
        if exacta is not None:
            series[f"{nombres[0]} (exacta)"] = exacta[:, 0]
        st.plotly_chart(
            grafica_lineas(t, series, f"Solución: {nombres[0]}", nombres[0]),
            use_container_width=True,
        )
    with col2:
        if y.shape[1] > 1:
            series = {nombres[1]: y[:, 1]}
            if exacta is not None:
                series[f"{nombres[1]} (exacta)"] = exacta[:, 1]
            st.plotly_chart(
                grafica_lineas(t, series, f"Derivada: {nombres[1]}", nombres[1]),
                use_container_width=True,
            )
        else:
            st.info("El sistema tiene una sola componente; no hay derivada separada.")

    # --- Errores porcentuales ---
    if error is not None:
        st.subheader("Errores porcentuales (qué tanto se desvía RK4)")
        cols = st.columns(error.shape[1])
        for j in range(error.shape[1]):
            err_med = float(np.nanmean(error[:, j]))
            err_max = float(np.nanmax(error[:, j]))
            cols[j].metric(
                f"{nombres[j]}",
                f"medio {err_med:.4f} %",
                f"máx {err_max:.4f} %",
                delta_color="off",
            )
        st.plotly_chart(
            grafica_lineas(
                t,
                {nombres[j]: error[:, j] for j in range(error.shape[1])},
                "Error porcentual a lo largo del tiempo",
                "error (%)",
            ),
            use_container_width=True,
        )
        ref = "fórmula analítica exacta" if exacta_fn else "solución RK4 de paso fino (referencia)"
        st.caption(f"El error se mide contra la {ref}.")

    # --- Tabla y descarga Excel ---
    st.subheader("Tabla de resultados y prueba de escritorio")
    df_sol = exportar.tabla_solucion(t, y, nombres, error, exacta)
    df_pasos = exportar.tabla_pasos(pasos, nombres)
    st.dataframe(df_sol, use_container_width=True, height=260)

    with st.expander("Ver detalle paso a paso de RK4 (k1, k2, k3, k4)"):
        st.dataframe(df_pasos, use_container_width=True, height=260)

    xlsx = exportar.a_excel_bytes(df_sol, df_pasos)
    st.download_button(
        "⬇️ Descargar Excel (solución + prueba de escritorio)",
        data=xlsx,
        file_name="prueba_escritorio_rk4.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )


# --------------------------------------------------------------------------
# Cabecera
# --------------------------------------------------------------------------
st.title("Runge-Kutta 4º orden · Circuitos LRC y EDOs")
st.markdown(
    "Resuelve numéricamente **EDOs de 2º orden** y **sistemas de 1er orden** "
    "con el método **RK4**. Ingresa tus datos, observa la solución y su "
    "derivada, mide el **error porcentual** y exporta la **prueba de "
    "escritorio** a Excel."
)

st.sidebar.subheader("Intervalo de integración")
t0 = st.sidebar.number_input("Tiempo inicial t₀", value=0.0, step=0.1, format="%.4f")
t_final = st.sidebar.number_input("Tiempo final t_f", value=2.0, step=0.1, format="%.4f")
h = st.sidebar.number_input(
    "Paso h", value=0.01, min_value=1e-6, step=0.001, format="%.5f"
)
if t_final > t0 and h > 0:
    st.sidebar.caption(f"Número de pasos: {int(round((t_final - t0) / h))}")


# --------------------------------------------------------------------------
# Circuito LRC
# --------------------------------------------------------------------------
st.header("Circuito LRC en serie")
st.latex(r"L\,\frac{d^2q}{dt^2} + R\,\frac{dq}{dt} + \frac{1}{C}\,q = E(t)")
st.markdown(
    "Estado: **q** = carga del capacitor, **i = dq/dt** = corriente. "
    "Se reduce a un sistema de primer orden y se integra con RK4."
)

c1, c2, c3 = st.columns(3)
L = c1.number_input("Inductancia L (H)", value=1.0, min_value=1e-9, format="%.4f")
R = c2.number_input("Resistencia R (Ω)", value=4.0, min_value=0.0, format="%.4f")
C = c3.number_input("Capacitancia C (F)", value=0.25, min_value=1e-12, format="%.6f")

st.markdown("**Fuente E(t)**")
f1, f2, f3 = st.columns(3)
tipo_fuente = f1.selectbox(
    "Tipo de fuente", ["Constante (DC)", "Senoidal (AC)", "Cero (libre)"]
)
if tipo_fuente == "Constante (DC)":
    E0 = f2.number_input("E₀ (V)", value=12.0, format="%.4f")
    fuente = lambda t: E0
    constante = True
elif tipo_fuente == "Senoidal (AC)":
    Em = f2.number_input("Amplitud Eₘ (V)", value=10.0, format="%.4f")
    w = f3.number_input("Frecuencia ω (rad/s)", value=2.0, format="%.4f")
    fuente = lambda t: Em * np.sin(w * t)
    constante = False
else:
    fuente = lambda t: 0.0
    E0 = 0.0
    constante = True

st.markdown("**Condiciones iniciales**")
i1, i2 = st.columns(2)
q0 = i1.number_input("Carga inicial q(0) (C)", value=0.0, format="%.4f")
i0 = i2.number_input("Corriente inicial i(0) (A)", value=0.0, format="%.4f")

st.info(f"Tipo de circuito: **{lrc.clasificar_amortiguamiento(L, R, C)}**")

if st.button("Resolver circuito", type="primary"):
    f = lrc.construir_sistema(L, R, C, fuente)
    y0 = np.array([q0, i0])
    if constante:
        E0_val = E0 if tipo_fuente == "Constante (DC)" else 0.0
        exacta_fn = lambda t: np.column_stack(
            lrc.solucion_exacta_fuente_constante(L, R, C, E0_val, q0, i0, t)
        )
    else:
        exacta_fn = None
    resolver_y_mostrar(
        f, y0, t0, t_final, h,
        ["q (carga)", "i (corriente)"],
        exacta_fn=exacta_fn,
    )
