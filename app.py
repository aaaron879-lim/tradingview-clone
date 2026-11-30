import streamlit as st
import pandas as pd
import plotly.graph_objects as gr
from plotly.subplots import make_subplots
import requests
import time

# Import pustaka analisis teknikal baru
import ta
from ta.trend import SMAIndicator
from ta.volatility import BollingerBands
from ta.momentum import RSIIndicator
from ta.trend import MACD

# 1. Konfigurasi Tema Dark Mode Premium
st.set_page_config(layout="wide", page_title="Binance Live Charting Pro")
st.markdown("""
    <style>
    .main { background-color: #0b0e11; color: #eaecef; }
    div[data-testid="stSidebar"] { background-color: #181a20; }
    h1, h2, h3 { color: #fcd535 !important; }
    .stCheckbox label { color: #eaecef !important; }
    </style>
""", unsafe_allow_html=True)

st.title("⚡ My Personal TradingView")

# 2. Sidebar Kontrol Pasar
st.sidebar.header("🎯 Kontrol Pasar")
coin = st.sidebar.selectbox("Pilih Pasangan Kripto", ["BTCUSDT", "ETHUSDT", "BNBUSDT", "SOLUSDT", "ADAUSDT"], index=0)
interval = st.sidebar.selectbox("Timeframe Candle", ["1m", "5m", "15m", "1h", "4h", "1d"], index=2)
limit_data = st.sidebar.slider("Jumlah Bar Candle", 50, 500, 150)

# Pengaturan Auto Refresh Live
st.sidebar.subheader("🔄 Pengaturan Real-Time")
live_mode = st.sidebar.checkbox("Aktifkan Live Mode (Auto-Refresh)", value=True)
refresh_rate = st.sidebar.slider("Interval Refresh (Detik)", 2, 30, 3)

# Pilihan Indikator Lengkap
st.sidebar.subheader("📈 Indikator Overlay")
show_ma = st.sidebar.checkbox("Moving Average (MA)", value=True)
ma_period = st.sidebar.slider("Periode MA", 5, 200, 20)

show_bb = st.sidebar.checkbox("Bollinger Bands (BB)", value=False)
bb_period = st.sidebar.slider("Periode BB", 5, 50, 20)

st.sidebar.subheader("📉 Indikator Osilator")
oscillator = st.sidebar.selectbox("Pilih Osilator", ["RSI", "MACD", "None"], index=0)

# 3. Fungsi Mengambil Data Langsung dari API Binance
def fetch_binance_live(symbol, timeframe, limit):
    url = f"https://binance.com"
    params = {"symbol": symbol, "interval": timeframe, "limit": limit}
    try:
        response = requests.get(url, params=params)
        data = response.json()
        
        df = pd.DataFrame(data, columns=[
            'Open_time', 'Open', 'High', 'Low', 'Close', 'Volume',
            'Close_time', 'Quote_asset_volume', 'Number_of_trades',
            'Taker_buy_base_asset_volume', 'Taker_buy_quote_asset_volume', 'Ignore'
        ])
        
        df['Open_time'] = pd.to_datetime(df['Open_time'], unit='ms')
        for col in ['Open', 'High', 'Low', 'Close', 'Volume']:
            df[col] = df[col].astype(float)
            
        df.set_index('Open_time', inplace=True)
        return df
    except Exception as e:
        st.error(f"Gagal mengambil data dari Binance API: {e}")
        return pd.DataFrame()

# Eksekusi penarikan data live
df = fetch_binance_live(coin, interval, limit_data)

if not df.empty:
    # 4. Kalkulasi Indikator Teknikal Menggunakan Pustaka 'ta'
    if show_ma:
        df[f'MA_{ma_period}'] = SMAIndicator(close=df['Close'], window=ma_period).sma_indicator()
    if show_bb:
        indicator_bb = BollingerBands(close=df['Close'], window=bb_period, window_dev=2)
        df['BBU'] = indicator_bb.bollinger_hband()
        df['BBL'] = indicator_bb.bollinger_lband()
        
    if oscillator == "RSI":
        df['RSI'] = RSIIndicator(close=df['Close'], window=14).rsi()
    elif oscillator == "MACD":
        indicator_macd = MACD(close=df['Close'])
        df['MACD'] = indicator_macd.macd()
        df['MACD_Signal'] = indicator_macd.macd_signal()

    # 5. Visualisasi Grafik Multi-Panel Plotly
    num_rows = 2 if oscillator != "None" else 1
    row_heights = [0.75, 0.25] if num_rows == 2 else [1.0]
    
    fig = make_subplots(
        rows=num_rows, cols=1, 
        shared_xaxes=True, 
        vertical_spacing=0.03, 
        row_heights=row_heights
    )

    # Panel Atas: Candlestick Utama
    fig.add_trace(gr.Candlestick(
        x=df.index, open=df['Open'], high=df['High'], low=df['Low'], close=df['Close'],
        name=f"{coin} Price", increasing_line_color='#0ecb81', decreasing_line_color='#f6465d',
        increasing_fillcolor='#0ecb81', decreasing_fillcolor='#f6465d'
    ), row=1, col=1)

    # Tambahkan Overlay Indikator di Panel Atas
    if show_ma:
        fig.add_trace(gr.Scatter(x=df.index, y=df[f'MA_{ma_period}'], name=f'MA {ma_period}', line=dict(color='#fcd535', width=1.5)), row=1, col=1)
    if show_bb:
        fig.add_trace(gr.Scatter(x=df.index, y=df['BBU'], name='BB Upper', line=dict(color='#2196f3', width=1)), row=1, col=1)
        fig.add_trace(gr.Scatter(x=df.index, y=df['BBL'], name='BB Lower', line=dict(color='#2196f3', width=1), fill='tonexty'), row=1, col=1)

    # Panel Bawah: Osilator
    if oscillator == "RSI":
        fig.add_trace(gr.Scatter(x=df.index, y=df['RSI'], name='RSI (14)', line=dict(color='#b72ea2', width=2)), row=2, col=1)
        fig.add_hline(y=70, line_dash="dash", line_color="#f6465d", row=2, col=1)
        fig.add_hline(y=30, line_dash="dash", line_color="#0ecb81", row=2, col=1)
        fig.update_yaxes(range=[0, 100], row=2, col=1)
        
    elif oscillator == "MACD":
        fig.add_trace(gr.Scatter(x=df.index, y=df['MACD'], name='MACD', line=dict(color='#2196f3')), row=2, col=1)
        fig.add_trace(gr.Scatter(x=df.index, y=df['MACD_Signal'], name='Signal', line=dict(color='#ffa726')), row=2, col=1)

    # Konfigurasi Tampilan layout TradingView
    fig.update_layout(
        title=f"Grafik Live: {coin} ({interval}) - Terakhir Diperbarui: {time.strftime('%H:%M:%S')}",
        template="plotly_dark",
        xaxis_rangeslider_visible=False,
        height=650,
        paper_bgcolor='#0b0e11',
        plot_bgcolor='#12161a',
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0),
        margin=dict(l=50, r=50, t=80, b=50)
    )
    fig.update_xaxes(gridcolor='#1f2226', linecolor='#2b3139')
    fig.update_yaxes(gridcolor='#1f2226', linecolor='#2b3139')

    st.plotly_chart(fig, use_container_width=True)

    # Cetak Metrik Ringkasan Terkini
    harga_terakhir = df['Close'].iloc[-1]
    perubahan_harga = df['Close'].iloc[-1] - df['Open'].iloc[-1]
    persen_perubahan = (perubahan_harga / df['Open'].iloc[-1]) * 100

    col1, col2, col3 = st.columns(3)
    col1.metric("Harga Live Terakhir", f"${harga_terakhir:,.2f}")
    col2.metric("Perubahan Lilin Ini", f"${perubahan_harga:+,.2f}", f"{persen_perubahan:+.2f}%")
    col3.metric("Volume Transaksi", f"{df['Volume'].iloc[-1]:,.2f}")

# 6. Logika Mekanisme Auto-Looping Real-Time
if live_mode:
    time.sleep(refresh_rate)
    st.rerun()
