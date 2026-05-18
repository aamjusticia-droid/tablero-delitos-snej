import streamlit as st
import pandas as pd
import plotly.express as px

# Configuración de la página web
st.set_page_config(page_title="Informe Dinámico SNEJ", page_icon="⚖️", layout="wide")

st.title("⚖️ Sistema Nacional de Estadísticas de Ejecución Penal")
st.write("### Informe Dinámico y Comparativa de Delitos por Provincia (2023)")
st.markdown("---")

# CAMBIO CLAVE: Ahora leemos directamente el archivo Excel (.xlsx) y la pestaña 'Hoja1'
try:
    # Usamos read_excel en lugar de read_csv, y especificamos la Hoja1
    df = pd.read_excel("prueba 2.xlsx", sheet_name="Hoja1")
    
    # Limpiamos espacios en los nombres de las columnas y filas
    df.columns = df.columns.str.strip()
    
    # La primera columna contiene los nombres de los DELITOS
    df.rename(columns={df.columns[0]: 'DELITO'}, inplace=True)
    df['DELITO'] = df['DELITO'].str.strip()
    
except Exception as e:
    st.error(f"No se pudo cargar el archivo Excel. Asegurate de que se llame exactamente 'prueba 2.xlsx' y esté en la carpeta Descargas.")
    st.stop()

# --- DETECTAMOS PROVINCIAS Y DELITOS ---
# Las provincias son las columnas (quitamos la de delitos y la columna TOTAL del final)
listado_provincias = [col for col in df.columns if col != 'DELITO' and "TOTAL" not in col.upper() and not col.startswith('Unnamed')]

# Quitamos filas vacías o de totales generales del listado de delitos
df = df.dropna(subset=['DELITO'])
df = df[~df['DELITO'].str.contains("Total|TOTAL|Nación", case=False, na=False)]
listado_delitos = df['DELITO'].unique()

# --- DISEÑO DEL TABLERO ---
st.sidebar.header("Filtros del Informe")
opcion_visualizacion = st.sidebar.radio(
    "Seleccioná el tipo de análisis:",
    ["1. Ranking de Provincias por Delito", "2. Perfil de Delitos por Provincia"]
)

# Función auxiliar para limpiar números extraños (N/A, S/D, NO INFORMADO)
def limpiar_valor(val):
    try:
        if pd.isna(val): return 0
        s = str(val).strip().upper()
        if s in ['N/A', 'S/D', 'NO INFORMADO', '']: return 0
        return float(s.replace('.','').replace(',',''))
    except:
        return 0

if opcion_visualizacion == "1. Ranking de Provincias por Delito":
    st.subheader("📊 Ranking Federal de Delitos")
    delito_seleccionado = st.sidebar.selectbox("Elegí el tipo de delito a comparar:", listado_delitos)
    
    # Extraemos la fila del delito seleccionado
    fila_delito = df[df['DELITO'] == delito_seleccionado]
    
    # Armamos los datos Provincia vs Cantidad
    valores_provincias = []
    for prov in listado_provincias:
        if not fila_delito[prov].empty:
            valores_provincias.append(limpiar_valor(fila_delito[prov].values[0]))
        else:
            valores_provincias.append(0)
            
    df_ranking = pd.DataFrame({
        "Provincia": listado_provincias,
        "Cantidad": valores_provincias
    })
    
    # Limpiamos los nombres de provincias de saltos de línea
    df_ranking['Provincia'] = df_ranking['Provincia'].str.replace('\n', ' ')
    df_ranking = df_ranking.sort_values(by="Cantidad", ascending=True)
    
    # Dibujamos el gráfico de barras horizontales
    fig = px.bar(
        df_ranking,
        x="Cantidad",
        y="Provincia",
        orientation='h',
        title=f"Distribución federal para el delito: {delito_seleccionado}",
        labels={"Cantidad": "Cantidad de Casos", "Provincia": "Jurisdicción / Provincia"},
        color="Cantidad",
        color_continuous_scale="Reds"
    )
    
    fig.update_layout(margin=dict(l=220), yaxis=dict(categoryorder="total ascending"))
    st.plotly_chart(fig, use_container_width=True)

elif opcion_visualizacion == "2. Perfil de Delitos por Provincia":
    st.subheader("🔍 Perfil Criminalístico Regional")
    provincia_seleccionada = st.sidebar.selectbox("Elegí una provincia:", listado_provincias)
    
    # Armamos los datos para la torta de esa provincia
    valores_delitos = []
    for delito in listado_delitos:
        val = df[df['DELITO'] == delito][provincia_seleccionada].values[0]
        valores_delitos.append(limpiar_valor(val))
            
    df_torta = pd.DataFrame({
        "Delito": listado_delitos,
        "Cantidad": valores_delitos
    })
    df_torta = df_torta[df_torta["Cantidad"] > 0]
    
    # Dibujamos la torta interactiva
    fig = px.pie(
        df_torta,
        values="Cantidad",
        names="Delito",
        title=f"Composición de delitos registrados en: {provincia_seleccionada.replace('\n', ' ')}",
        hole=0.4
    )
    st.plotly_chart(fig, use_container_width=True)

# Matriz completa abajo para control
st.markdown("---")
if st.checkbox("Ver matriz de datos completa (Formato Excel Original)"):
    st.dataframe(df)
