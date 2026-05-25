import streamlit as st
import pandas as pd
import requests
from io import StringIO
import matplotlib.pyplot as plt

st.set_page_config(
    page_title="Constitución de Empresas Chile 2025",
    layout="wide"
)

st.title("📊 Dashboard Económico: Constitución de Empresas en Chile 2025")
st.write("Fuente oficial: datos.gob.cl | Registro de Empresas y Sociedades")

url = "https://datos.gob.cl/dataset/363edd60-4919-4ff1-b85f-f8e14d61285a/resource/71c8e355-226a-461e-809a-870c2275a178/download/2025-sociedades-por-fecha-rut-constitucion.csv"


@st.cache_data
def cargar_datos():
    response = requests.get(url)
    response.raise_for_status()

    csv_data = StringIO(response.text)

    df = pd.read_csv(
        csv_data,
        sep=";",
        encoding="utf-8-sig"
    )

    df.columns = df.columns.str.strip()

    return df


try:
    df = cargar_datos()

    mapa_regiones = {
        1: "Tarapacá",
        2: "Antofagasta",
        3: "Atacama",
        4: "Coquimbo",
        5: "Valparaíso",
        6: "O'Higgins",
        7: "Maule",
        8: "Biobío",
        9: "La Araucanía",
        10: "Los Lagos",
        11: "Aysén",
        12: "Magallanes",
        13: "Metropolitana",
        14: "Los Ríos",
        15: "Arica y Parinacota",
        16: "Ñuble"
    }

    meses_orden = [
        "Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio",
        "Julio", "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre"
    ]

    df["Region Nombre"] = df["Region Tributaria"].map(mapa_regiones)

    st.success("Datos cargados correctamente desde la fuente pública")

    st.sidebar.header("Filtros interactivos")

    regiones = sorted(df["Region Nombre"].dropna().unique())

    region_seleccionada = st.sidebar.selectbox(
        "Selecciona una región",
        ["Todas"] + regiones
    )

    meses_disponibles = [m for m in meses_orden if m in df["Mes"].unique()]

    mes_seleccionado = st.sidebar.selectbox(
        "Selecciona un mes",
        ["Todos"] + meses_disponibles
    )

    df_filtrado = df.copy()

    if region_seleccionada != "Todas":
        df_filtrado = df_filtrado[df_filtrado["Region Nombre"] == region_seleccionada]

    if mes_seleccionado != "Todos":
        df_filtrado = df_filtrado[df_filtrado["Mes"] == mes_seleccionado]

    st.subheader("Indicadores principales")

    total_empresas = len(df_filtrado)
    total_comunas = df_filtrado["Comuna Tributaria"].nunique()
    region_lider = df_filtrado["Region Nombre"].value_counts().idxmax()
    comuna_lider = df_filtrado["Comuna Tributaria"].value_counts().idxmax()

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total empresas", f"{total_empresas:,}".replace(",", "."))
    col2.metric("Total comunas", total_comunas)
    col3.metric("Región líder", region_lider)
    col4.metric("Comuna líder", comuna_lider)

    st.divider()

    # GRAFICO 1
    st.subheader("📅 Evolución mensual de constitución de empresas")

    empresas_mes = (
        df_filtrado["Mes"]
        .value_counts()
        .reindex(meses_orden)
        .dropna()
    )

    fig1, ax1 = plt.subplots(figsize=(14, 6))
    empresas_mes.plot(kind="bar", ax=ax1)
    ax1.set_title("Cantidad de empresas constituidas por mes")
    ax1.set_xlabel("Mes")
    ax1.set_ylabel("Cantidad")
    plt.xticks(rotation=45)
    plt.tight_layout()
    st.pyplot(fig1)

    # GRAFICO 2
    st.subheader("🏙️ Top 10 comunas con mayor constitución de empresas")

    top_comunas = df_filtrado["Comuna Tributaria"].value_counts().head(10)

    fig2, ax2 = plt.subplots(figsize=(12, 6))
    top_comunas.sort_values().plot(kind="barh", ax=ax2)
    ax2.set_title("Top 10 comunas con mayor creación de empresas")
    ax2.set_xlabel("Cantidad")
    plt.tight_layout()
    st.pyplot(fig2)

    # GRAFICO 3
    st.subheader("🧾 Distribución por tipo societario")

    tipos_sociedad = df_filtrado["Codigo de sociedad"].value_counts().head(10)

    fig3, ax3 = plt.subplots(figsize=(12, 6))
    tipos_sociedad.sort_values().plot(kind="barh", ax=ax3)
    ax3.set_title("Tipos societarios más utilizados")
    ax3.set_xlabel("Cantidad")
    plt.tight_layout()
    st.pyplot(fig3)

    # TEXTO ANALITICO
    st.subheader("📌 Interpretación general")

    st.write(
        f"""
        Durante el año 2025 se registraron **{len(df):,} constituciones de empresas**
        según la base oficial del Registro de Empresas y Sociedades.

        En los datos filtrados actualmente se observan **{total_empresas:,} registros**
        distribuidos en **{total_comunas} comunas del país**.

        La región con mayor actividad empresarial es **{region_lider}**, mientras que
        la comuna con mayor concentración de constituciones es **{comuna_lider}**.

        El análisis evidencia patrones territoriales, temporales y jurídicos en la
        creación de empresas en Chile durante 2025.
        """.replace(",", ".")
    )

    st.subheader("📋 Datos filtrados")
    st.dataframe(df_filtrado.head(200))

except Exception as e:
    st.error("Ocurrió un error")
    st.write(e)

