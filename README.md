# RK4 · Circuitos LRC y EDOs (app web)

Aplicación web en Python que resuelve **EDOs de 2º orden** y **sistemas de
ecuaciones diferenciales lineales** con el método numérico de
**Runge-Kutta de 4º orden (RK4)**. Pensada para circuitos **LRC en serie**,
pero general (no es de un solo uso).

## Qué hace

- **Núcleo RK4** de paso fijo para sistemas de primer orden (`rk4.py`). Toda
  EDO de 2º orden se reduce a un sistema de dos ecuaciones.
- **Gráficas** de la solución y de su derivada (Plotly).
- **Errores porcentuales**: compara contra la solución analítica exacta del
  LRC (fuente constante) o, si no hay fórmula, contra una solución RK4 de
  paso fino.
- **Entrada por teclado** de todos los datos, con interfaz gráfica intuitiva.
- **Exportación a Excel** con la solución y la **prueba de escritorio**
  (detalle paso a paso k1, k2, k3, k4 de cada iteración).

Tres modos:
1. **Circuito LRC en serie** — `L q'' + R q' + q/C = E(t)`. Fuente constante,
   senoidal o libre. Clasifica el amortiguamiento (sub / crítico / sobre).
2. **EDO de 2º orden genérica** — escribes `y'' = g(t, y, y')`.
3. **Sistema 1er orden 2×2** — escribes `dx/dt` y `dy/dt`.

## Cómo ejecutar

```bash
# con el entorno virtual del proyecto
.venv/bin/streamlit run app.py
# o, instalando dependencias:
pip install -r requirements.txt
streamlit run app.py
```

Se abre en el navegador (http://localhost:8501).

## Archivos

| Archivo           | Rol                                                        |
|-------------------|------------------------------------------------------------|
| `rk4.py`          | Núcleo: método RK4 + error porcentual + sol. de referencia |
| `lrc.py`          | Modelo del circuito LRC y su solución analítica exacta     |
| `expresiones.py`  | Evaluador seguro de fórmulas ingresadas por el usuario     |
| `exportar.py`     | Generación del Excel (solución + prueba de escritorio)     |
| `app.py`          | Interfaz web (Streamlit)                                   |
