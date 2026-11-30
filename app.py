import streamlit as st
import streamlit.components.v1 as components

# 1. Konfigurasi Halaman Dasar
st.set_page_config(layout="wide", page_title="My Personal TradingView Pro")

st.markdown("""
    <style>
    .main { background-color: #131722; color: #ffffff; }
    h1 { color: #fcd535 !important; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; }
    </style>
""", unsafe_allow_html=True)

st.title("📊 My Personal TradingView Pro (Cloud Native)")
st.write("Grafik profesional terhubung langsung ke data pasar global tanpa batas kuota server cloud.")

# 2. Pilihan Aset oleh Pengguna melalui Sidebar Streamlit
st.sidebar.header("🎯 Pengaturan Aset")
asset = st.sidebar.selectbox(
    "Pilih Pasangan Aset",
    ["BINANCE:BTCUSDT", "BINANCE:ETHUSDT", "BINANCE:SOLUSDT", "BINANCE:BNBUSDT", "FX:EURUSD"],
    index=0
)
timeframe = st.sidebar.selectbox("Timeframe", ["1", "5", "15", "60", "D", "W"], index=4)
theme = st.sidebar.selectbox("Tema Visual", ["dark", "light"], index=0)

# 3. Struktur HTML5 Web Component Resmi Terbaru (Anti-Blokir Cloud)
tradingview_widget_html = f"""
<!DOCTYPE html>
<html>
<head>
    <style>
        html, body {{ margin: 0; padding: 0; height: 100%; width: 100%; background-color: #131722; overflow: hidden; }}
    </style>
    <!-- Memuat Script Web Component Terbaru dari TradingView -->
    <script type="module" src="https://widgets.tradingview-widget.com/w/en/tv-advanced-chart.js"></script>
</head>
<body>
    <!-- Menyuntikkan Tag Grafik Lintas Batas Aman -->
    <tv-advanced-chart 
        symbol="{asset}" 
        interval="{timeframe}" 
        theme="{theme}" 
        timezone="Etc/UTC"
        locale="en"
        allow-symbol-change="true"
        style="height: 100%; width: 100%;">
    </tv-advanced-chart>
</body>
</html>
"""

# 4. Jalankan Komponen HTML ke Dalam Aplikasi Cloud Streamlit dengan sandbox aman
components.html(tradingview_widget_html, height=650, scrolling=False)

st.info("💡 Grafik di atas mendukung penuh drag-and-drop, zoom in/out, penggantian indikator teknikal, serta penggantian simbol aset langsung di dalam layar.")
