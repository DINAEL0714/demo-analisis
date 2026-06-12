"""
Demo — Herramienta de análisis de consumo, merma y zonas calientes
Autor: [tu nombre]
Ejecutar: streamlit run app.py
"""

import io
import logging

# Silenciar advertencias "missing ScriptRunContext" (inofensivas)
logging.getLogger("streamlit.runtime.scriptrunner_utils").setLevel(logging.ERROR)

import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="Análisis de Producción", page_icon="📊", layout="wide")

DIAS = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo"]


# ----------------------------- Carga de datos ----------------------------- #
@st.cache_data
def datos_sinteticos():
    """Genera datos de demostración si el usuario no sube un archivo."""
    rng = np.random.default_rng(42)
    productos = ["Pan baguette", "Croissant", "Torta chocolate", "Empanada", "Galletas"]
    peso_dia = {0: 0.8, 1: 0.7, 2: 0.9, 3: 1.0, 4: 1.4, 5: 1.7, 6: 1.5}
    peso_hora = {h: 0.4 for h in range(7, 21)}
    for h in (8, 9, 12, 13, 17, 18):
        peso_hora[h] = 1.6

    filas = []
    for fecha in pd.date_range("2026-04-13", "2026-06-07", freq="D"):
        for hora in range(7, 21):
            for prod in productos:
                base = 6 * peso_dia[fecha.dayofweek] * peso_hora[hora]
                consumo = int(rng.poisson(base))
                merma = int(rng.binomial(consumo, 0.06)) if consumo else 0
                if consumo or merma:
                    filas.append(dict(fecha=fecha, hora=hora, producto=prod,
                                      consumo=consumo, merma=merma))
    movimientos = pd.DataFrame(filas)
    stock = pd.DataFrame({
        "producto": productos,
        "stock_actual": [120, 80, 15, 95, 200],
        "stock_minimo": [100, 60, 10, 70, 150],
        "costo_unitario": [0.8, 1.2, 6.5, 1.5, 0.5],
    })
    costos = pd.DataFrame({
        "concepto": ["Alquiler", "Salarios", "Energía", "Internet y software", "Seguros"],
        "monto_mensual": [1800, 4200, 650, 120, 230],
    })
    return movimientos, stock, costos


def cargar_excel(archivo) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    xls = pd.ExcelFile(archivo)
    mov = pd.read_excel(xls, "movimientos")
    stock = pd.read_excel(xls, "stock")
    costos = pd.read_excel(xls, "costos_fijos")
    mov["fecha"] = pd.to_datetime(mov["fecha"])
    return mov, stock, costos


# ------------------------------- Sidebar ---------------------------------- #
st.sidebar.title("📂 Carga de datos")
archivo = st.sidebar.file_uploader(
    "Sube tu Excel (hojas: movimientos, stock, costos_fijos)", type=["xlsx", "xls"]
)

if archivo:
    try:
        mov, stock, costos = cargar_excel(archivo)
        st.sidebar.success("Archivo cargado correctamente ✅")
    except Exception as e:
        st.sidebar.error(f"Error al leer el archivo: {e}")
        st.stop()
else:
    mov, stock, costos = datos_sinteticos()
    st.sidebar.info("Mostrando **datos de demostración**. Sube tu archivo para usar tus datos.")

productos_sel = st.sidebar.multiselect(
    "Filtrar productos", sorted(mov["producto"].unique()),
    default=sorted(mov["producto"].unique()),
)
mov = mov[mov["producto"].isin(productos_sel)]
if mov.empty:
    st.warning("No hay datos para los filtros seleccionados.")
    st.stop()

mov["dia"] = mov["fecha"].dt.dayofweek
mov["dia_nombre"] = mov["dia"].map(dict(enumerate(DIAS)))
n_semanas = max(1, mov["fecha"].dt.isocalendar().week.nunique())

# -------------------------------- KPIs ------------------------------------ #
st.title("📊 Análisis de Consumo, Merma y Zonas Calientes")

costo_map = stock.set_index("producto")["costo_unitario"]
mov["costo_merma"] = mov["merma"] * mov["producto"].map(costo_map).fillna(0)

total_consumo = int(mov["consumo"].sum())
total_merma = int(mov["merma"].sum())
tasa_merma = 100 * total_merma / max(1, total_consumo + total_merma)
costos_fijos_total = float(costos["monto_mensual"].sum())
valor_stock = float((stock["stock_actual"] * stock["costo_unitario"]).sum())

c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Consumo total (uds)", f"{total_consumo:,}")
c2.metric("Merma total (uds)", f"{total_merma:,}", f"-${mov['costo_merma'].sum():,.0f}",
          delta_color="inverse")
c3.metric("Tasa de merma", f"{tasa_merma:.1f}%")
c4.metric("Costos fijos / mes", f"${costos_fijos_total:,.0f}")
c5.metric("Valor del stock", f"${valor_stock:,.0f}")

tab1, tab2, tab3, tab4 = st.tabs(
    ["🔥 Zonas calientes", "📦 Stock y merma", "💰 Costos fijos", "✅ Recomendaciones"]
)

# --------------------------- Zonas calientes ------------------------------ #
with tab1:
    st.subheader("Mapa de calor: consumo promedio por día y hora")
    pivot = (mov.groupby(["dia", "hora"])["consumo"].sum() / n_semanas).reset_index()
    tabla = pivot.pivot(index="dia", columns="hora", values="consumo").reindex(range(7))
    tabla.index = DIAS
    fig = px.imshow(tabla, color_continuous_scale="YlOrRd", aspect="auto",
                    labels=dict(x="Hora del día", y="", color="Uds/semana"))
    fig.update_layout(height=420, margin=dict(l=10, r=10, t=10, b=10))
    st.plotly_chart(fig, width="stretch")

    col_a, col_b = st.columns(2)
    demanda_dia = mov.groupby("dia_nombre")["consumo"].sum().reindex(DIAS)
    with col_a:
        st.plotly_chart(px.bar(demanda_dia, labels={"value": "Consumo total", "dia_nombre": ""},
                               title="Demanda por día de la semana").update_layout(showlegend=False),
                        width="stretch")
    with col_b:
        demanda_hora = mov.groupby("hora")["consumo"].sum()
        st.plotly_chart(px.line(demanda_hora, markers=True,
                                labels={"value": "Consumo total", "hora": "Hora"},
                                title="Demanda por hora del día").update_layout(showlegend=False),
                        width="stretch")

# ---------------------------- Stock y merma ------------------------------- #
with tab2:
    col_a, col_b = st.columns(2)
    with col_a:
        st.subheader("Estado del stock")
        stock_v = stock[stock["producto"].isin(productos_sel)].copy()
        stock_v["estado"] = np.where(stock_v["stock_actual"] < stock_v["stock_minimo"],
                                     "⚠️ Bajo mínimo", "OK")
        st.dataframe(stock_v, width="stretch", hide_index=True)
    with col_b:
        st.subheader("Merma por producto ($)")
        merma_prod = mov.groupby("producto")["costo_merma"].sum().sort_values()
        st.plotly_chart(px.bar(merma_prod, orientation="h",
                               labels={"value": "Costo de merma ($)", "producto": ""})
                        .update_layout(showlegend=False), width="stretch")

    st.subheader("Evolución semanal de consumo vs. merma")
    semanal = mov.set_index("fecha").resample("W")[["consumo", "merma"]].sum()
    st.plotly_chart(px.line(semanal, markers=True,
                            labels={"value": "Unidades", "fecha": ""}),
                    width="stretch")

# ----------------------------- Costos fijos ------------------------------- #
with tab3:
    col_a, col_b = st.columns(2)
    with col_a:
        st.subheader("Desglose de costos fijos")
        st.dataframe(costos, width="stretch", hide_index=True)
    with col_b:
        st.plotly_chart(px.pie(costos, names="concepto", values="monto_mensual",
                               title="Distribución de costos fijos"),
                        width="stretch")
    consumo_mes = total_consumo / max(1, n_semanas) * 4.33
    st.info(f"💡 Costo fijo por unidad vendida estimado: "
            f"**${costos_fijos_total / max(1, consumo_mes):.2f}** "
            f"(costos fijos / ~{consumo_mes:,.0f} uds/mes)")

# ---------------------------- Recomendaciones ----------------------------- #
with tab4:
    st.subheader("Recomendaciones automáticas")
    top_dias = demanda_dia.sort_values(ascending=False)
    horas_pico = mov.groupby("hora")["consumo"].sum().nlargest(3).index.tolist()
    merma_top = mov.groupby("producto").agg(merma=("merma", "sum"), consumo=("consumo", "sum"))
    merma_top["tasa"] = 100 * merma_top["merma"] / (merma_top["consumo"] + merma_top["merma"])
    peor = merma_top["tasa"].idxmax()
    bajo_stock = stock[stock["stock_actual"] < stock["stock_minimo"]]["producto"].tolist()

    recs = [
        f"**Días óptimos de producción:** producir con anticipación para **{top_dias.index[0]}**, "
        f"**{top_dias.index[1]}** y **{top_dias.index[2]}**, que concentran el "
        f"{100 * top_dias.iloc[:3].sum() / top_dias.sum():.0f}% de la demanda semanal.",
        f"**Horas pico:** reforzar personal y stock en góndola a las "
        f"{', '.join(f'{h}:00' for h in sorted(horas_pico))} hs.",
        f"**Merma:** *{peor}* tiene la tasa de merma más alta "
        f"({merma_top.loc[peor, 'tasa']:.1f}%). Revisar lote de producción o rotación.",
        f"**Día más flojo:** {top_dias.index[-1]}. Considerar reducir producción o "
        f"lanzar promociones para mover inventario.",
    ]
    if bajo_stock:
        recs.append(f"**Reposición urgente:** {', '.join(bajo_stock)} están por debajo del stock mínimo.")
    for r in recs:
        st.markdown(f"- {r}")

    st.divider()
    csv = mov.to_csv(index=False).encode()
    st.download_button("⬇️ Descargar datos procesados (CSV)", csv, "datos_procesados.csv")

st.caption("Demo desarrollada como prueba de concepto · Streamlit + pandas + Plotly")
