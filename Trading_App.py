import streamlit as st
import streamlit.components.v1 as components
import yfinance as yf
import pandas as pd

# ----------------------------------
# PAGE CONFIG
# ----------------------------------
st.set_page_config(
    page_title="Trading App",
    page_icon="📈",
    layout="wide"
)

# ----------------------------------
# SESSION STATE
# ----------------------------------
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

# ==================================
# LOGIN PAGE
# ==================================
if not st.session_state.logged_in:

    st.title("🔐 Stock Market App Login")

    username = st.text_input("Username")
    password = st.text_input("Password", type="password")

    if st.button("Login"):
        if username == "admin" and password == "admin123":
            st.session_state.logged_in = True
            st.success("Login successful 🎉")
            st.rerun()
        else:
            st.error("Invalid username or password")

    st.warning("Please login to continue")
    st.stop()

# ==================================
# AFTER LOGIN DASHBOARD
# ==================================
st.success("✅ Logged in successfully")
st.info("Use the sidebar to navigate pages")

# ----------------------------------
# MARKET DASHBOARD
# ----------------------------------
st.subheader("📊 Market Overview")

col1, col2, col3 = st.columns(3)

try:
    nifty = yf.Ticker("^NSEI").history(period="1d")["Close"].iloc[-1]
    sensex = yf.Ticker("^BSESN").history(period="1d")["Close"].iloc[-1]
    banknifty = yf.Ticker("^NSEBANK").history(period="1d")["Close"].iloc[-1]

    col1.metric("NIFTY 50", round(nifty,2))
    col2.metric("SENSEX", round(sensex,2))
    col3.metric("BANK NIFTY", round(banknifty,2))

except:
    st.warning("Market data unavailable")

# ----------------------------------
# TRENDING STOCKS
# ----------------------------------
st.subheader("🔥 Trending Stocks")

stocks = ["RELIANCE.NS","TCS.NS","INFY.NS","HDFCBANK.NS","ICICIBANK.NS"]

data = []

for s in stocks:
    try:
        df = yf.download(s, period="2d", progress=False)
        price = float(df["Close"].iloc[-1])
        prev = float(df["Close"].iloc[-2])
        change = ((price-prev)/prev)*100

        data.append({
            "Stock": s,
            "Price": round(price,2),
            "Change %": round(change,2)
        })
    except:
        pass

st.dataframe(pd.DataFrame(data), use_container_width=True)

# ----------------------------------
# HOMEPAGE HTML UI
# ----------------------------------
html_code = """
<!DOCTYPE html>
<html>
<head>
<style>

body{
font-family:Arial;
background:#f4f6f9;
}

.service-cards{
display:grid;
grid-template-columns:repeat(auto-fit,minmax(250px,1fr));
gap:20px;
padding:20px;
}

.service-card{
background:white;
padding:25px;
border-radius:12px;
box-shadow:0 4px 15px rgba(0,0,0,0.1);
transition: transform 0.3s ease, box-shadow 0.3s ease;
}

.service-card:hover{
transform:scale(1.05);
box-shadow:0 10px 25px rgba(0,0,0,0.2);
}

h2{
text-align:center;
}

</style>
</head>

<body>

<h2>🚀 Trading Platform Features</h2>

<div class="service-cards">

<div class="service-card">
<h4>📊 Stock Information</h4>
<p>View real-time stock prices and company details.</p>
</div>

<div class="service-card">
<h4>🔮 Stock Prediction</h4>
<p>Predict next 30 days stock price using ML model.</p>
</div>

<div class="service-card">
<h4>📈 CAPM Beta</h4>
<p>Calculate volatility of stock compared to market.</p>
</div>

<div class="service-card">
<h4>💰 CAPM Return</h4>
<p>Estimate expected return using CAPM model.</p>
</div>

<div class="service-card">
<h4>📂 Portfolio Management</h4>
<p>Track investments, holdings and profit/loss.</p>
</div>

<div class="service-card">
<h4>🧠 Sentiment Analysis</h4>
<p>Analyze financial news using NLP.</p>
</div>

<div class="service-card">
<h4>🔔 Smart Alerts</h4>
<p>Get alerts for target price, stop loss and volatility.</p>
</div>

<div class="service-card">
<h4>🛒 Paper Trading</h4>
<p>Simulate buying and selling stocks with virtual money.</p>
</div>

</div>

</body>
</html>
"""

components.html(html_code, height=600)