import streamlit as st
import yfinance as yf
import pandas as pd
import plotly.graph_objects as go
from datetime import datetime, timedelta

# 1. Configuración de la página web del Dashboard
st.set_page_config(page_title="Crypto & Stock Trading Dashboard", page_icon="📈", layout="wide")

st.title("📈 Dashboard Automatizado de Trading y Análisis de Acciones")
st.markdown("Monitorea el mercado financiero, analiza tendencias históricas y calcula indicadores técnicos en tiempo real.")
st.divider() 

# =====================================================================
# BANNER DE ACCIONES EN TIEMPO REAL (KPIs CORREGIDO)
# =====================================================================
tickers_rapidos = ["AAPL", "TSLA", "MSFT", "NVDA", "AMZN"]
columnas_kpi = st.columns(len(tickers_rapidos))

for col, ticker in zip(columnas_kpi, tickers_rapidos):
    try:
        # Descargamos los últimos 5 días para asegurar datos de cierre válidos
        df_kpi = yf.download(ticker, period="5d", progress=False)
        
        # Extracción segura de flotantes puros para APIs modernas
        precio_actual = float(df_kpi['Close'].iloc[-1])
        precio_anterior = float(df_kpi['Close'].iloc[-2])
        
        cambio = precio_actual - precio_anterior
        porcentaje = (cambio / precio_anterior) * 100
        
        with col:
            st.metric(
                label=ticker, 
                value=f"${precio_actual:.2f}", 
                delta=f"{cambio:.2f} ({porcentaje:.2f}%)"
            )
    except Exception as e:
        with col:
            st.metric(label=ticker, value="N/A", delta="Mantenimiento")

st.divider() 

# =====================================================================
# PANEL DE CONFIGURACIÓN LATERAL (Sidebar)
# =====================================================================
st.sidebar.header("⚙️ Configuración del Análisis")

# Selección del activo financiero
simbolo = st.sidebar.text_input("Introduce el Ticker de la Empresa (Ej: AAPL, TSLA, MSFT, BTC-USD):", "AAPL").upper()

# Selección del rango de fechas
dias_atras = st.sidebar.slider("Días de historial a analizar:", min_value=10, max_value=365, value=90)
fecha_fin = datetime.today()
fecha_inicio = fecha_fin - timedelta(days=dias_atras)

# Indicadores Técnicos Avanzados
st.sidebar.subheader("📊 Indicadores Técnicos")
calcular_media_movil_corta = st.sidebar.checkbox("Media Móvil Simple Corta (SMA 10 días)", value=True)
calcular_media_movil_larga = st.sidebar.checkbox("Media Móvil Simple Larga (SMA 30 días)", value=True)

# =====================================================================
# EXTRACCIÓN Y LIMPIEZA DE DATOS FINANCIEROS (Pipeline)
# =====================================================================
@st.cache_data(ttl=60)
def descargar_datos_financieros(ticker, inicio, fin):
    try:
        datos = yf.download(ticker, start=inicio, end=fin, progress=False)
        return datos
    except Exception as e:
        return pd.DataFrame()

# Descarga de datos
df_mercado = descargar_datos_financieros(simbolo, fecha_inicio, fecha_fin)

if not df_mercado.empty:
    # Eliminar posibles valores nulos que deja el mercado en días feriados
    df_mercado = df_mercado.dropna()
    
    # Feature Engineering: Calcular las Medias Móviles (SMA)
    if calcular_media_movil_corta:
        df_mercado['SMA_10'] = df_mercado['Close'].rolling(window=10).mean()
    if calcular_media_movil_larga:
        df_mercado['SMA_30'] = df_mercado['Close'].rolling(window=30).mean()

    # =====================================================================
    # INTERFAZ GRÁFICA PRINCIPAL
    # =====================================================================
    col_izq, col_der = st.columns([3, 1]) # 3 partes para el gráfico, 1 para las métricas

    with col_izq:
        st.subheader(f"📊 Gráfico de Velas Japonesas e Indicadores para {simbolo}")
        
        # Crear el gráfico interactivo de Trading con Plotly
        fig = go.Figure()
        
        # Añadir las velas
        fig.add_trace(go.Candlestick(
            x=df_mercado.index,
            open=df_mercado['Open'].squeeze(),
            high=df_mercado['High'].squeeze(),
            low=df_mercado['Low'].squeeze(),
            close=df_mercado['Close'].squeeze(),
            name="Precio de la Acción"
        ))
        
        # Añadir las líneas de tendencia si el usuario las seleccionó
        if calcular_media_movil_corta and 'SMA_10' in df_mercado.columns:
            fig.add_trace(go.Scatter(x=df_mercado.index, y=df_mercado['SMA_10'].squeeze(), name='SMA 10 días', line=dict(color='orange', width=1.5)))
        if calcular_media_movil_larga and 'SMA_30' in df_mercado.columns:
            fig.add_trace(go.Scatter(x=df_mercado.index, y=df_mercado['SMA_30'].squeeze(), name='SMA 30 días', line=dict(color='blue', width=1.5)))

        # Estilizar el gráfico en modo oscuro profesional
        fig.update_layout(
            template="plotly_dark",
            xaxis_rangeslider_visible=False,
            margin=dict(l=10, r=10, t=10, b=10),
            height=500
        )
        st.plotly_chart(fig, use_container_width=True)

    with col_der:
        st.subheader("📝 Último Cierre")
        
        # Extraer los datos más recientes del mercado de forma segura
        ultima_fila = df_mercado.iloc[-1]
        fecha_ultima = df_mercado.index[-1].strftime('%Y-%m-%d')
        
        st.markdown(f"**Fecha:** {fecha_ultima}")
        st.metric(label="Cierre Actual", value=f"${float(ultima_fila['Close'].iloc[0] if isinstance(ultima_fila['Close'], pd.Series) else ultima_fila['Close']):.2f}")
        st.metric(label="Volumen Tranzado", value=f"{int(ultima_fila['Volume'].iloc[0] if isinstance(ultima_fila['Volume'], pd.Series) else ultima_fila['Volume']):,}")
        
        # Sistema automático de recomendación (Bot de Análisis)
        st.markdown("### 🤖 Señal de Trading")
        if calcular_media_movil_corta and calcular_media_movil_larga:
            val_sma10 = float(ultima_fila['SMA_10'].iloc[0] if isinstance(ultima_fila['SMA_10'], pd.Series) else ultima_fila['SMA_10'])
            val_sma30 = float(ultima_fila['SMA_30'].iloc[0] if isinstance(ultima_fila['SMA_30'], pd.Series) else ultima_fila['SMA_30'])
            
            if val_sma10 > val_sma30:
                st.success("🟢 SEÑAL DE COMPRA")
                st.caption("Tendencia Alcista detectada.")
            else:
                st.error("🔴 SEÑAL DE VENTA")
                st.caption("Tendencia Bajista detectada.")
        else:
            st.info("Activa ambos indicadores.")

    # =====================================================================
    # EXPORTACIÓN AUTOMÁTICA DE DATOS
    # =====================================================================
    st.divider()
    st.subheader("📥 Exportar Historial de Análisis")
    
    # Botón de descarga directa
    csv = df_mercado.to_csv().encode('utf-8')
    st.download_button(
        label="📥 Descargar Historial de Trading (CSV)",
        data=csv,
        file_name=f"Historial_Trading_{simbolo}.csv",
        mime="text/csv",
    )

else:
    st.error(f"❌ No se pudieron encontrar datos para el símbolo '{simbolo}'.")











