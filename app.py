import streamlit as st
import streamlit.components.v1 as components

# Konfigurasi Halaman Dashboard
st.set_page_config(layout="wide", page_title="My Personal TradingView Pro")

st.markdown("""
    <style>
    .main { background-color: #131722; color: #ffffff; }
    h1 { color: #fcd535 !important; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif; }
    </style>
""", unsafe_allow_html=True)

st.title("📊 My Personal TradingView Pro (Cloud Version)")
st.write("Grafik charting profesional multi-aset terhubung langsung ke data pasar global tanpa menggunakan kuota server.")

# Pilihan Aset oleh Pengguna melalui Sidebar Streamlit
st.sidebar.header("🎯 Pengaturan Aset")
asset = st.sidebar.selectbox(
    "Pilih Pasangan Aset",
    ["BINANCE:BTCUSDT", "BINANCE:ETHUSDT", "BINANCE:SOLUSDT", "FX:EURUSD", "COINBASE:ETHUSD"],
    index=0
)
timeframe = st.sidebar.selectbox("Timeframe Dasar", ["1", "3", "5", "15", "30", "60", "D", "W"], index=6)
theme = st.sidebar.selectbox("Tema Visual", ["dark", "light"], index=0)

# Widget Integrasi Mesin TradingView Resmi (Advanced Chart Widget)
tradingview_widget_html = f"""
<div class="tradingview-widget-container" style="height:100%;width:100%">
  <div id="tradingview_advanced_chart" style="height:calc(100% - 20px);width:100%"></div>
  <script type="text/javascript" src="https://tradingview.com"></script>
  <script type="text/javascript">
  new TradingView.widget({{
    "width": "100%",
    "height": 610,
    "symbol": "{asset}",
    "interval": "{timeframe}",
    "timezone": "Etc/UTC",
    "theme": "{theme}",
    "style": "1",
    "locale": "id",
    "enable_publishing": false,
    "hide_side_toolbar": false,
    "allow_symbol_change": true,
    "calendar": true,
    "studies": [
      "MASimple@tv-basicstudies",
      "RSI@tv-basicstudies",
      "StochasticRSI@tv-basicstudies"
    ],
    "container_id": "tradingview_advanced_chart"
  }});
  </script>
</div>
"""

# Jalankan Komponen HTML ke Dalam Aplikasi Cloud Streamlit
components.html(tradingview_widget_html, height=620, scrolling=False)

st.info("💡 Hubungkan perangkat Anda ke jaringan internet yang stabil untuk visualisasi pergerakan harga per milidetik yang lancar.")
