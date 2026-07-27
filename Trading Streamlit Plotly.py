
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
# BANNER DE ACCIONES EN TIEMPO REAL (KPIs)
# =====================================================================
# Definimos algunas empresas populares para el ticker rápido
tickers_rapidos = ["AAPL", "TSLA", "MSFT", "NVDA", "AMZN"]
columnas_kpi = st.columns(len(tickers_rapidos))

for col, ticker in zip(columnas_kpi, tickers_rapidos):
    try:
        # Extraer el precio de cierre de los últimos 2 días para calcular el cambio diario
        info_ticker = yf.Ticker(ticker)
        hist_corto = info_ticker.history(period="2d")
        precio_actual = hist_corto['Close'].iloc[-1]
        precio_anterior = hist_corto['Close'].iloc[0]
        cambio = precio_actual - precio_anterior
        porcentaje = (cambio / precio_anterior) * 100
        
        with col:
            st.metric(label=ticker, value=f"${precio_actual:.2f}", delta=f"{cambio:.2f} ({porcentaje:.2f}%)")
    except Exception:
        with col:
            st.metric(label=ticker, value="N/A", delta="Error")

st.hr()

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

# Indicadores Técnicos Avanzados (Data Cleaning y Feature Engineering)
st.sidebar.subheader("📊 Indicadores Técnicos")
calcular_media_movil_corta = st.sidebar.checkbox("Media Móvil Simple Corta (SMA 10 días)", value=True)
calcular_media_movil_larga = st.sidebar.checkbox("Media Móvil Simple Larga (SMA 30 días)", value=True)

# =====================================================================
# EXTRACCIÓN Y LIMPIEZA DE DATOS FINANCIEROS (Pipeline)
# =====================================================================
@st.cache_data(ttl=60) # Guarda los datos en caché por 1 minuto para no saturar la API
def descargar_datos_financieros(ticker, inicio, fin):
    try:
        datos = yf.download(ticker, start=inicio, end=fin)
        return datos
    except Exception as e:
        return pd.DataFrame()

# Descarga de datos
df_mercado = descargar_datos_financieros(simbolo, fecha_inicio, fecha_fin)

if not df_mercado.empty:
    # --- LIMPIEZA Y CÁLCULO DE MÉTRICAS ---
    # Eliminar posibles valores nulos que deja el mercado en días feriados
    df_mercado = df_mercado.dropna()
    
    # Feature Engineering: Calcular las Medias Móviles (SMA) para predecir tendencias de compra/venta
    if calcular_media_movil_corta:
        df_mercado['SMA_10'] = df_mercado['Close'].rolling(window=10).mean()
    if calcular_media_movil_larga:
        df_mercado['SMA_30'] = df_mercado['Close'].rolling(window=30).mean()

    # =====================================================================
    # INTERFAZ GRÁFICA PRINCIPAL
    # =====================================================================
    col_izq, col_der = st.columns([2, 1])

    with col_izq:
        st.subheader(f"📊 Gráfico de Velas Japonesas e Indicadores para {simbolo}")
        
        # Crear el gráfico interactivo de Trading con Plotly
        fig = go.Figure()
        
        # Añadir las velas (Apertura, Máximo, Mínimo, Cierre)
        fig.add_trace(go.Candlestick(
            x=df_mercado.index,
            open=df_mercado['Open'],
            high=df_mercado['High'],
            low=df_mercado['Low'],
            close=df_mercado['Close'],
            name="Precio de la Acción"
        ))
        
        # Añadir las líneas de tendencia si el usuario las seleccionó
        if calcular_media_movil_corta and 'SMA_10' in df_mercado.columns:
            fig.add_trace(go.Scatter(x=df_mercado.index, y=df_mercado['SMA_10'], name='SMA 10 días', line=dict(color='orange', width=1.5)))
        if calcular_media_movil_larga and 'SMA_30' in df_mercado.columns:
            fig.add_trace(go.Scatter(x=df_mercado.index, y=df_mercado['SMA_30'], name='SMA 30 días', line=dict(color='blue', width=1.5)))

        # Estilizar el gráfico para que parezca una plataforma profesional (estilo TradingView)
        fig.update_layout(
            template="plotly_dark",
            xaxis_rangeslider_visible=False,
            margin=dict(l=10, r=10, t=10, b=10),
            height=500
        )
        st.plotly_chart(fig, use_container_width=True)

    with col_der:
        st.subheader("📝 Datos del Último Cierre")
        
        # Extraer los datos más recientes del mercado
        ultima_fila = df_mercado.iloc[-1]
        fecha_ultima = df_mercado.index[-1].strftime('%Y-%m-%d')
        
        st.markdown(f"**Fecha de Análisis:** {fecha_ultima}")
        st.metric(label="Precio de Cierre Actual", value=f"${ultima_fila['Close']:.2f}")
        st.metric(label="Volumen de Acciones Transaccionadas", value=f"{int(ultima_fila['Volume']):,}")
        
        # Sistema automático de recomendación (Bot de Análisis)
        st.markdown("### 🤖 Señal de Trading Automatizada")
        if calcular_media_movil_corta and calcular_media_movil_larga:
            # Estrategia básica de cruce de medias móviles
            if ultima_fila['SMA_10'] > ultima_fila['SMA_30']:
                st.success("🟢 SEÑAL DE COMPRA (Tendencia Alcista)")
                st.caption("La tendencia a corto plazo cruzó por encima de la de largo plazo. Sugiere momentum positivo.")
            else:
                st.error("🔴 SEÑAL DE VENTA / ALERTA (Tendencia Bajista)")
                st.caption("La tendencia a corto plazo está por debajo de la de largo plazo. Sugiere debilidad en el precio.")
        else:
            st.info("Activa ambos indicadores técnicos en el menú de la izquierda para generar una señal automatizada.")

    # =====================================================================
    # EXPORTACIÓN AUTOMÁTICA DE DATOS LIMPIOS A EXCEL
    # =====================================================================
    st.hr()
    st.subheader("📥 Exportar Historial de Análisis")
    st.markdown("Puedes descargar los datos financieros limpios y con los indicadores técnicos calculados para auditoría externa.")
    
    # Botón de descarga directa
    csv = df_mercado.to_csv().encode('utf-8')
    st.download_button(
        label="📥 Descargar Historial de Trading (CSV)",
        data=csv,
        file_name=f"Historial_Trading_{simbolo}.csv",
        mime="text/csv",
    )

else:
    st.error(f"❌ No se pudieron encontrar datos para el símbolo '{simbolo}'. Verifica que el ticker sea correcto (ejemplo: AAPL para Apple, BTC-USD para Bitcoin).")






