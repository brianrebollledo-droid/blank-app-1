import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
import requests
from pathlib import Path
from io import StringIO

# Configuración de la página
st.set_page_config(
    page_title="Control Horario",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

logo_path = Path(__file__).with_name("Ingegrales.png")
if logo_path.exists():
    st.image(str(logo_path), width=560)

st.title("Control Horario")
st.markdown("---")

# URL del Google Sheet compartido
SHEET_ID = "1OmNAf2FTc9y-8WmUS7BjMfca9wFmdVtn1rWJOujPilI"
SHEET_NAME = "Sheet1"  # Cambia esto al nombre de tu hoja

# Función para obtener datos del Google Sheet
@st.cache_data(ttl=300)  # Cache por 5 minutos
def load_data():
    """
    Carga datos desde Google Sheets usando la URL de exportación CSV
    """
    try:
        # URL de exportación CSV del Google Sheet
        csv_url = f"https://docs.google.com/spreadsheets/d/{SHEET_ID}/export?format=csv&gid=0"
        
        response = requests.get(csv_url)
        response.raise_for_status()
        
        df = pd.read_csv(StringIO(response.text))
        return df
    except Exception as e:
        st.error(f"❌ Error al cargar los datos: {str(e)}")
        return None

# Cargar datos
df = load_data()

if df is not None and not df.empty:
    # Información de los datos
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("📈 Total de filas", len(df))
    with col2:
        st.metric("📋 Columnas", len(df.columns))
    with col3:
        st.metric("🔄 Última actualización", datetime.now().strftime("%H:%M:%S"))
    with col4:
        st.metric("✅ Estado", "Conectado")
    
    st.markdown("---")
    
    # Sidebar para filtros y opciones
    with st.sidebar:
        st.header("⚙️ Opciones")

        st.subheader("🔍 Filtros")
        
        # Seleccionar columnas a visualizar
        st.subheader("Selecciona columnas")
        columns = st.multiselect(
            "Columnas para análisis:",
            df.columns.tolist(),
            default=df.columns.tolist()
        )
        
        # Filtro por rango de fechas
        # Intentar detectar columnas de fecha
        date_cols = []
        for col in df.columns:
            try:
                if pd.api.types.is_numeric_dtype(df[col]):
                    continue
                non_null_values = df[col].dropna().astype("string")
                if non_null_values.empty:
                    continue
                date_like = non_null_values.str.match(
                    r"^\s*\d{1,4}[-/]\d{1,2}[-/]\d{1,4}\s*$", na=False
                ).mean() > 0.8
                if not date_like:
                    continue
                parsed_dates = pd.to_datetime(
                    non_null_values, errors='coerce', dayfirst=True, format='mixed'
                )
                if parsed_dates.notna().mean() > 0.8:
                    date_cols.append(col)
            except:
                pass
        
        if date_cols:
            selected_date_col = st.selectbox("Selecciona columna de fecha:", date_cols)
            
            # Convertir a datetime si no lo es
            df[selected_date_col] = pd.to_datetime(df[selected_date_col], errors='coerce')
            
            min_date = df[selected_date_col].min()
            max_date = df[selected_date_col].max()
            
            if pd.notna(min_date) and pd.notna(max_date):
                date_range = st.date_input(
                    f"Rango de {selected_date_col}:",
                    value=(min_date.date(), max_date.date()),
                    min_value=min_date.date(),
                    max_value=max_date.date()
                )
                
                if len(date_range) == 2:
                    start_date, end_date = date_range
                    df_filtered = df[
                        (df[selected_date_col].dt.date >= start_date) & 
                        (df[selected_date_col].dt.date <= end_date)
                    ]
                else:
                    df_filtered = df
            else:
                df_filtered = df
        else:
            df_filtered = df
        
        # Opción de descargar datos
        st.subheader("📥 Descargar")
        csv = df_filtered.to_csv(index=False)
        st.download_button(
            label="Descargar como CSV",
            data=csv,
            file_name="datos_dashboard.csv",
            mime="text/csv"
        )
    
    # Pestaña 1: Vista de datos
    tab1, tab2, tab3, tab4 = st.tabs(["📊 Datos", "📈 Gráficos", "📋 Estadísticas", "🔧 Configuración"])
    
    with tab1:
        st.subheader("Vista de Datos")
        st.dataframe(df_filtered[columns] if columns else df_filtered, use_container_width=True)
    
    with tab2:
        st.subheader("Visualizaciones")
        
        # Detectar columnas numéricas y categóricas
        numeric_cols = df.select_dtypes(include=['number']).columns.tolist()
        categorical_cols = df.select_dtypes(include=['object']).columns.tolist()

        # Gráfico 1: Horas tarde por empleado, mostrando solo valores positivos
        if "Nombre" in df_filtered.columns and "Horas_Tarde" in df_filtered.columns:
            st.subheader("Horas Tarde por Nombre")
            df_tarde = (
                df_filtered.groupby("Nombre", as_index=False)["Horas_Tarde"]
                .sum()
                .query("Horas_Tarde > 0")
                .sort_values("Horas_Tarde", ascending=True)
            )
            fig = px.bar(
                df_tarde,
                x="Horas_Tarde",
                y="Nombre",
                orientation="h",
                title="Cantidad de Horas Tarde por Nombre",
                labels={"Nombre": "Nombre", "Horas_Tarde": "Cantidad de Horas Tarde"},
                text="Horas_Tarde"
            )
            fig.update_traces(
                texttemplate="%{x:.1f}",
                textposition="inside",
                textangle=0,
                insidetextanchor="middle"
            )
            st.plotly_chart(fig, use_container_width=True)

        # Gráfico 2: Horas extra por empleado
        if "Nombre" in df_filtered.columns and "Horas Extra" in df_filtered.columns:
            st.subheader("Horas Extra por Nombre")
            df_grouped = (
                df_filtered.groupby("Nombre", as_index=False)["Horas Extra"]
                .sum()
                .sort_values("Horas Extra", ascending=True)
            )
            fig = px.bar(
                df_grouped,
                x="Horas Extra",
                y="Nombre",
                orientation="h",
                title="Horas Extra por Nombre",
                labels={"Nombre": "Nombre", "Horas Extra": "Cantidad de Horas Extra"},
                text="Horas Extra"
            )
            fig.update_traces(texttemplate="%{x:.1f}", textposition="inside")
            st.plotly_chart(fig, use_container_width=True)
        
        # Gráfico 4: Cantidad de Empleados por Ubicación
        if "Nombre" in df_filtered.columns and "Ubicacion" in df_filtered.columns:
            st.subheader("Cantidad de Empleados por Ubicación")
            df_empleados = df_filtered.groupby("Ubicacion").size().reset_index(name="Cantidad de Empleados")
            fig = px.bar(df_empleados, x="Ubicacion", y="Cantidad de Empleados", 
                         title="Cantidad de Empleados por Ubicación",
                         labels={"Ubicacion": "Ubicación", "Cantidad de Empleados": "Cantidad"},
                         text="Cantidad de Empleados")
            fig.update_traces(
                texttemplate="%{y:d}",
                textposition="inside",
                textangle=0,
                insidetextanchor="middle"
            )
            st.plotly_chart(fig, use_container_width=True)
    
    with tab3:
        st.subheader("Estadísticas Descriptivas")
        
        if numeric_cols:
            st.write(df[numeric_cols].describe())
            
            # Correlaciones
            st.subheader("Matriz de Correlaciones")
            corr_matrix = df[numeric_cols].corr()
            fig = px.imshow(corr_matrix, text_auto=True, title="Correlación entre variables")
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No hay columnas numéricas para estadísticas")
    
    with tab4:
        st.subheader("Configuración del Dashboard")
        st.write("**Google Sheet vinculado:**")
        st.code(f"Sheet ID: {SHEET_ID}")
        st.write("**Hoja activa:**")
        st.code(SHEET_NAME)
        
        if st.button("🔄 Actualizar datos"):
            st.cache_data.clear()
            st.rerun()
        
        st.info("💡 Para cambiar de Google Sheet, edita las variables SHEET_ID y SHEET_NAME en el código.")

else:
    st.warning("⚠️ No se pudieron cargar los datos. Verifica que el Google Sheet esté compartido correctamente.")
