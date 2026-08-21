# 📊 Dashboard Google Sheets

Un dashboard interactivo creado con Streamlit que se conecta a un archivo de Google Sheets para visualizar y analizar datos en tiempo real.

## Características ✨

- 📊 Visualización de datos en múltiples formatos (gráficos, tablas, estadísticas)
- 📈 Gráficos interactivos con Plotly
- 🔍 Filtros personalizables
- 📥 Descargar datos en CSV
- 🔄 Caché de datos para mejor rendimiento
- 💾 Soporte para múltiples tipos de datos

## Requisitos previos

Instalar `uv` si no lo tienes:

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

## Instalación y uso

1. **Sincronizar dependencias:**

   ```bash
   uv sync
   ```

2. **Compartir tu Google Sheet:**
   - Abre tu Google Sheets
   - Click en "Compartir"
   - Haz clic en "Cambiar" en la esquina inferior derecha
   - Selecciona "Cualquiera que tenga el enlace"
   - Copia el ID del Sheet desde la URL

3. **Configurar el ID del Sheet:**
   - Edita `streamlit_app.py`
   - Busca la línea: `SHEET_ID = "..."`
   - Reemplaza con tu ID de Google Sheet
   - Si es necesario, cambia `SHEET_NAME` al nombre de tu hoja

4. **Ejecutar la aplicación:**

   ```bash
   streamlit run streamlit_app.py
   ```

## Estructura de datos esperada

El Google Sheet debe tener:
- **Primera fila**: Encabezados/nombres de columnas
- **Filas siguientes**: Datos

Ejemplo:
| Fecha | Producto | Ventas | Región |
|-------|----------|--------|--------|
| 2024-01-01 | Producto A | 100 | Norte |
| 2024-01-02 | Producto B | 150 | Sur |

## Funcionalidades principales

### 📊 Pestaña "Datos"
- Vista interactiva de todos los datos
- Búsqueda y ordenamiento
- Selecciona qué columnas ver

### 📈 Pestaña "Gráficos"
- Distribución de valores
- Relación entre variables
- Análisis por categoría

### 📋 Pestaña "Estadísticas"
- Estadísticas descriptivas
- Matriz de correlaciones
- Análisis de relaciones

### 🔧 Pestaña "Configuración"
- Información del Sheet conectado
- Botón para actualizar datos manualmente
- Instrucciones de uso

## Descargar datos

Usa el botón "Descargar como CSV" en el panel lateral para exportar los datos con los filtros aplicados.

## Solución de problemas

- **Error al cargar datos**: Verifica que el Google Sheet esté compartido públicamente o con "Cualquiera que tenga el enlace"
- **Datos no se actualizan**: Usa el botón "Actualizar datos" en la pestaña Configuración
- **Gráficos no aparecen**: Asegúrate de que tu Sheet tenga columnas numéricas y categóricas

2. Run the app

   ```
   $ uv run streamlit run streamlit_app.py
   ```
