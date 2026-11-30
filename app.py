import streamlit as st
import pandas as pd
import plotly.graph_objects as gr
from plotly.subplots import make_subplots
import requests
import time

# Pustaka analisis teknikal
import ta
from ta.trend import SMAIndicator
from ta.volatility import BollingerBands
from ta.momentum import RSIIndicator
from ta.trend import MACD

# 1. Konfigurasi Tema Dark Mode Premium
st.set_page_config(layout="wide", page_title="Crypto Live Charting Pro")
st.markdown("""
    <style>
    .main { background-color: #0b0e11; color: #eaecef; }
    div[data-testid="stSidebar"] { background-color: #181a20; }
    h1, h2, h3 { color: #fcd535 !important; }
    .stCheckbox label { color: #eaecef !important; }
    </style>
""", unsafe_allow_html=True)

st.title("⚡ My Personal TradingView (Live 24h)")

# 2. Sidebar Kontrol Pasar
st.sidebar.header("🎯 Kontrol Pasar")
coin = st.sidebar.selectbox("Pilih Koin", ["BTC", "ETH", "BNB", "SOL", "ADA"], index=0)
interval = st.sidebar.selectbox("Timeframe Candle", ["minute", "hour", "day"], index=0)
limit_data = st.sidebar.slider("Jumlah Bar Candle", 50, 300, 150)

# Pilihan Indikator Lengkap
st.sidebar.subheader("📈 Indikator Overlay")
show_ma = st.sidebar.checkbox("Moving Average (MA)", value=True)
ma_period = st.sidebar.slider("Periode MA", 5, 200, 20)

show_bb = st.sidebar.checkbox("Bollinger Bands (BB)", value=False)
bb_period = st.sidebar.slider("Periode BB", 5, 50, 20)

st.sidebar.subheader("📉 Indikator Osilator")
oscillator = st.sidebar.selectbox("Pilih Osilator", ["RSI", "MACD", "None"], index=0)

# 3. Fungsi Mengambil Harga Detik Ini (LIVE TICKER)
def fetch_live_price(fsym):
    url = "https://cryptocompare.com"
    params = {"fsym": fsym, "tsyms": "USDT"}
    try:
        res = requests.get(url, params=params).json()
        return float(res.get("USDT", 0))
    except:
        return None

# 4. Fungsi Mengambil Data Candlestick Historis Menggunakan Endpoint v1 Publik
def fetch_crypto_live(fsym, timeframe, limit):
    # Menggunakan histominute, histohour, atau histoday versi v1 publik tanpa API Key
    url = f"https://cryptocompare.com{timeframe}"
    params = {"fsym": fsym, "tsym": "USDT", "limit": limit}
    try:
        response = requests.get(url, params=params)
        res_json = response.json()
        
        if res_json.get("Response") == "Success":
            data = res_json["Data"]
            df = pd.DataFrame(data)
            df['time'] = pd.to_datetime(df['time'], unit='s')
            df.rename(columns={'time': 'Open_time', 'open': 'Open', 'high': 'High', 'low': 'Low', 'close': 'Close', 'volumeto': 'Volume'}, inplace=True)
            df.set_index('Open_time', inplace=True)
            return df
        else:
            return pd.DataFrame()
    except:
        return pd.DataFrame()

# 5. PEMBUNGKUS FRAGMENT: Sinkronisasi data real-time berkala tanpa memicu lag halaman
@st.fragment(run_every=2)
def render_live_chart():
    df = fetch_crypto_live(coin, interval, limit_data)
    current_live_price = fetch_live_price(coin)

    # Selaraskan bar lilin terakhir dengan pergerakan harga detik ini
    if not df.empty and current_live_price:
        last_idx = df.index[-1]
        df.loc[last_idx, 'Close'] = current_live_price
        if current_live_price > df.loc[last_idx, 'High']:
            df.loc[last_idx, 'High'] = current_live_price
        if current_live_price < df.loc[last_idx, 'Low']:
            df.loc[last_idx, 'Low'] = current_live_price

    if not df.empty:
        # Kalkulasi Indikator Teknikal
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

        # Visualisasi Grafik Multi-Panel Plotly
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
            name=f"{coin}/USDT", increasing_line_color='#0ecb81', decreasing_line_color='#f6465d',
            increasing_fillcolor='#0ecb81', decreasing_fillcolor='#f6465d'
        ), row=1, col=1)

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
            title=f"Grafik Live: {coin}/USDT ({interval}) - LIVE PRICE: ${current_live_price:,.2f}",
            template="plotly_dark",
            xaxis_rangeslider_visible=False,
            height=620,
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
        col3.metric("Volume Pasar ($)", f"${df['Volume'].iloc[-1]:,.2f}")
    else:
        st.error("Terjadi kegagalan komunikasi data dengan server global. Silakan tunggu beberapa saat atau lakukan reboot.")

# Panggil fungsi grafik live
render_live_chart()
