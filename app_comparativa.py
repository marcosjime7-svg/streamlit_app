# ─────────── 1. IMPORTS ───────────
import streamlit as st
import pandas as pd


# ─────────── 2. CONFIGURACIÓN DE PÁGINA ───────────
st.set_page_config(
    page_title="Comparativa de Jugadores | Python 360",
    layout="wide",
    page_icon="⚽"
)

# ─────────── 3. CONSTANTES ───────────
from PIL import Image
LOGO = Image.open("logo_mj.jpg")

# ─────────── 4. FUNCIONES CON CACHÉ ───────────
@st.cache_data
def load_data(uploaded_file):
    df = pd.read_csv(uploaded_file)
    df['Position'] = df['Position'].str.split(',').str[0]
    df['Minutes_Played'] = df['Minutes_Played'].replace(',', '', regex=True).astype(int)
    return df


# ─────────── 5. SIDEBAR ───────────
with st.sidebar:
    st.image(LOGO, use_container_width=True)
    st.title("Carga de datos")
    uploaded_file = st.file_uploader("Sube el CSV de FBREF", type=['csv'])
    st.divider()
    st.caption("Powered by FBREF · Python 360 Aplicado al Fútbol")


# ─────────── 6. GUARDIA ───────────
if uploaded_file is None:
    st.title("⚽ Comparativa de Jugadores")
    st.info("👈 Sube el CSV de FBREF desde el panel lateral para comenzar.")
    st.stop()

df = load_data(uploaded_file)


# ─────────── 7. TÍTULO ───────────
st.title("⚽ Comparativa de Jugadores")
st.write(f"Dataset cargado: **{len(df)} jugadores** · **{df['Competition'].nunique()} competiciones**")
st.divider()


# ─────────── 8. FILTROS ───────────
st.subheader(" Filtros")

col1, col2, col3 = st.columns(3)

with col1:
    posiciones = ["Todas"] + sorted(df['Position'].dropna().unique().tolist())
    posicion = st.selectbox("Posición", posiciones)

with col2:
    min_minutos = st.slider("Minutos mínimos jugados", 0, int(df['Minutes_Played'].max()), 500, 100)

with col3:
    metricas_disponibles = [c for c in df.columns if df[c].dtype in ['float64', 'int64'] and c != 'Minutes_Played']
    metricas = st.multiselect(
        "Métricas para comparar",
        options=metricas_disponibles,
        default=metricas_disponibles[:5] if len(metricas_disponibles) >= 5 else metricas_disponibles
    )

st.divider()


# ─────────── 9. APLICAR FILTROS ───────────
df_filtrado = df.copy()

if posicion != "Todas":
    df_filtrado = df_filtrado[df_filtrado['Position'] == posicion]

df_filtrado = df_filtrado[df_filtrado['Minutes_Played'] >= min_minutos]


# ─────────── 10. GUARDIAS DE FILTROS ───────────
if df_filtrado.empty:
    st.warning("⚠️ Ningún jugador cumple los filtros seleccionados.")
    st.stop()

if len(metricas) == 0:
    st.warning("⚠️ Selecciona al menos una métrica.")
    st.stop()

st.write(f"Jugadores disponibles con estos filtros: **{len(df_filtrado)}**")
# ─────────── 11. SELECCIÓN DE JUGADORES ───────────
st.subheader(" Selección de Jugadores")

jugadores_disponibles = sorted(df_filtrado['Player'].dropna().unique().tolist())

col1, col2 = st.columns(2)

with col1:
    jugador_1 = st.selectbox("Jugador 1", jugadores_disponibles, index=0)

with col2:
    jugadores_j2 = [j for j in jugadores_disponibles if j != jugador_1]
    jugador_2 = st.selectbox("Jugador 2", jugadores_j2, index=0)

st.divider()


# ─────────── 12. GUARDIA DE JUGADORES ───────────
if jugador_1 == jugador_2:
    st.warning("⚠️ Selecciona dos jugadores diferentes.")
    st.stop()


# ─────────── 13. DATOS DE LOS JUGADORES ───────────
datos_j1 = df_filtrado[df_filtrado['Player'] == jugador_1][metricas].mean()
datos_j2 = df_filtrado[df_filtrado['Player'] == jugador_2][metricas].mean()

col1, col2 = st.columns(2)

with col1:
    with st.container(border=True):
        st.markdown(f"### {jugador_1}")
        equipo_j1 = df_filtrado[df_filtrado['Player'] == jugador_1]['Team'].values[0]
        posicion_j1 = df_filtrado[df_filtrado['Player'] == jugador_1]['Position'].values[0]
        st.caption(f"{equipo_j1} · {posicion_j1}")
        st.dataframe(datos_j1.rename("Valor").to_frame(), use_container_width=True)

with col2:
    with st.container(border=True):
        st.markdown(f"### {jugador_2}")
        equipo_j2 = df_filtrado[df_filtrado['Player'] == jugador_2]['Team'].values[0]
        posicion_j2 = df_filtrado[df_filtrado['Player'] == jugador_2]['Position'].values[0]
        st.caption(f"{equipo_j2} · {posicion_j2}")
        st.dataframe(datos_j2.rename("Valor").to_frame(), use_container_width=True)

st.divider()
# ─────────── 14. GRÁFICO DE RADAR ───────────
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch
from mplsoccer import Radar, FontManager

st.subheader("📡 Radar de Comparativa")

# Calcular rangos automáticamente desde el dataset filtrado
rangos_min = df_filtrado[metricas].min().tolist()
rangos_max = df_filtrado[metricas].max().tolist()

valores_j1 = datos_j1.tolist()
valores_j2 = datos_j2.tolist()

# Crear radar con mplsoccer
radar = Radar(
    params=metricas,
    min_range=rangos_min,
    max_range=rangos_max,
    round_int=[False] * len(metricas),
    num_rings=4,
    ring_width=1,
    center_circle_radius=1,
)

fig, ax = radar.setup_axis()
fig.patch.set_facecolor('#0d0f14')
ax.set_facecolor('#0d0f14')

# Anillos y polígonos
rings_inner = radar.draw_circles(ax=ax, facecolor='#161a23', edgecolor='#2a2f3d')

radar_output = radar.draw_radar_compare(
    valores_j1,
    valores_j2,
    ax=ax,
    kwargs_radar={'facecolor': '#f0c040', 'alpha': 0.4},
    kwargs_compare={'facecolor': '#00d4ff', 'alpha': 0.4},
)

radar_poly, radar_poly2, vertices1, vertices2 = radar_output

# Líneas de rango
range_labels = radar.draw_range_labels(ax=ax, fontsize=8, color='#e8e8e8')
param_labels = radar.draw_param_labels(ax=ax, fontsize=9, color='#e8e8e8')

# Leyenda
ax.scatter([], [], color='#f0c040', alpha=0.8, s=100, label=jugador_1)
ax.scatter([], [], color="#010101", alpha=0.8, s=100, label=jugador_2)
ax.legend(loc='upper right', fontsize=10, facecolor='#161a23', labelcolor='#e8e8e8', framealpha=0.8)

st.pyplot(fig)
st.divider()
# ─────────── 15. DESCARGA CSV ───────────
st.subheader(" Descarga de Datos")

df_comparativa = pd.DataFrame({
    'Métrica': metricas,
    jugador_1: datos_j1.tolist(),
    jugador_2: datos_j2.tolist(),
})

st.dataframe(df_comparativa, use_container_width=True, hide_index=True)

st.download_button(
    label=" Descargar comparativa (CSV)",
    data=df_comparativa.to_csv(index=False).encode("utf-8"),
    file_name=f"comparativa_{jugador_1}_vs_{jugador_2}.csv",
    mime="text/csv",
    use_container_width=True,
)