import pandas as pd
import plotly.express as px
from dash import Dash, dcc, html, Input, Output

metro = pd.read_csv("metrobus_limpio.csv")          # el archivo está junto a app.py
metro["anio"] = pd.to_numeric(metro["anio"], errors="coerce")
metro = metro.dropna(subset=["anio"]).copy()
metro["anio"] = metro["anio"].astype(int)

lineas = sorted(metro["linea"].dropna().unique())
anios = sorted(metro["anio"].unique())              # lista de enteros limpios, ej. [2024, 2025, 2026]
anio_inicial = 2025 if 2025 in anios else anios[-1]

app = Dash(__name__)
server = app.server

app.layout = html.Div([
    html.Div(html.H2("Afluencia del Metrobús de la CDMX"), className="encabezado"),
    html.Div([
        html.Div([
            html.Label("Elige un año (para el total)"),
            dcc.RadioItems(
                options=[{"label": str(a), "value": int(a)} for a in anios],
                value=int(anio_inicial),
                inline=True,
                id="radio_anio",
            ),

            html.Br(),
            html.Label("Selecciona las líneas a comparar"),
            dcc.Checklist(
                options=lineas,
                value=[lineas[0]] if lineas else [], # Inicia con la primera línea marcada
                inline=True,
                id="check_lineas"
            ),

            html.Hr(),
            html.H3(id="total"),
        ], className="tarjeta"),
        
        html.Div([
            html.Div(dcc.Graph(id="grafica_anio"), className="tarjeta"),
        ], className="fila"),
    ], className="contenido"),
])


@app.callback(
    Output("grafica_anio", "figure"),
    Output("total", "children"),
    Input("radio_anio", "value"),
    Input("check_lineas", "value"),
)
def actualizar(anio_seleccionado, lineas_seleccionadas):
    anio_elegido = int(anio_seleccionado) if anio_seleccionado is not None else int(anio_inicial)

    # Filtrar solo las líneas marcadas en los checkboxes
    if lineas_seleccionadas:
        datos_filtrados = metro[metro["linea"].isin(lineas_seleccionadas)]
    else:
        datos_filtrados = metro.iloc[0:0]

    # Agrupar por año Y por línea para tener series separadas
    por_anio = datos_filtrados.groupby(["anio", "linea"], as_index=False)["afluencia"].sum()

    # Gráfica de líneas con color diferenciado por 'linea'
    fig = px.line(
        por_anio,
        x="anio",
        y="afluencia",
        color="linea",
        markers=True,
        title="Comparativa de afluencia por año y línea",
        labels={"anio": "Año", "afluencia": "Afluencia", "linea": "Línea"}
    )
    
    # Asegurar que el eje X muestre años enteros (sin decimales como 2024.5)
    fig.update_xaxes(dtick=1)

    # Calcular el total del año seleccionado considerando todas las líneas marcadas
    datos_anio = datos_filtrados[datos_filtrados["anio"] == anio_elegido]
    total_num = int(datos_anio["afluencia"].sum())
    total = f"Afluencia total ({anio_elegido}) de líneas seleccionadas: {total_num:,} personas"
    
    return fig, total


if __name__ == "__main__":
    app.run(debug=True)