import streamlit as st
import yfinance as yf
import pandas as pd
import datetime
import plotly.express as px
import smtplib
from email.mime.text import MIMEText

# ----------------------------------
# LOGIN CHECK
# ----------------------------------
if "logged_in" not in st.session_state or not st.session_state.logged_in:
    st.warning("Please login first")
    st.stop()

# ----------------------------------
# EMAIL FUNCTION
# ----------------------------------
def send_email_alert(stock, price, alert_type):
    sender = "thiyagusundar13@gmail.com"
    receiver = "thiyagusundar13@gmail.com"
    password = "fyatqyajvtahgfiv"

    subject = f"Stock Alert Triggered: {stock}"
    body = f"""
    Alert Type: {alert_type}

    Stock: {stock}
    Current Price: ₹{round(price,2)}

    This alert was generated from your AI Smart Alert System.
    """

    msg = MIMEText(body)
    msg["Subject"] = subject
    msg["From"] = sender
    msg["To"] = receiver

    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(sender, password)
            server.send_message(msg)
    except Exception:
        st.error("Email sending failed")

# ----------------------------------
# PAGE CONFIG
# ----------------------------------
st.set_page_config(page_title="Smart Alerts", layout="wide")
st.title("🔔 AI Smart Price Alert System")

# ----------------------------------
# SESSION STATE
# ----------------------------------
if "alerts" not in st.session_state:
    st.session_state.alerts = []

if "watchlist" not in st.session_state:
    st.session_state.watchlist = []

# ----------------------------------
# USER INPUTS
# ----------------------------------
col1, col2, col3, col4 = st.columns(4)

with col1:
    ticker = st.text_input("Stock Symbol (AAPL / TCS.NS)", "TCS.NS")

with col2:
    target = st.number_input("Target Price", min_value=0.0)

with col3:
    stoploss = st.number_input("Stop-Loss Price", min_value=0.0)

with col4:
    percent_move = st.number_input("Alert % Move", min_value=0.0)

trailing_sl = st.number_input("Trailing Stop Loss % (Optional)", min_value=0.0)

ticker = ticker.upper().strip()

# ----------------------------------
# FETCH STOCK DATA
# ----------------------------------
try:
    data = yf.download(ticker, period="5d", progress=False)
    if data.empty:
        st.error("❌ Invalid stock symbol or no data available")
        st.stop()

    price = float(data["Close"].iloc[-1])
    prev_price = float(data["Close"].iloc[-2])
    change_pct = ((price - prev_price) / prev_price) * 100

except Exception:
    st.error("❌ Error fetching stock data")
    st.stop()

# ----------------------------------
# METRICS
# ----------------------------------
col1, col2, col3 = st.columns(3)

col1.metric("Current Price", f"₹ {round(price,2)}", f"{round(change_pct,2)}%")
col2.metric("Trend", "📈 Uptrend" if change_pct > 0 else "📉 Downtrend")
col3.metric("Volatility", "High" if abs(change_pct) > 2 else "Normal")

# ----------------------------------
# AI SIGNAL
# ----------------------------------
st.subheader("🤖 AI Signal")

if change_pct > 2:
    ai_signal = "🟢 BUY"
elif change_pct < -2:
    ai_signal = "🔴 SELL"
else:
    ai_signal = "🟡 HOLD"

st.success(f"AI Recommendation: *{ai_signal}*")

# ----------------------------------
# ADD ALERT
# ----------------------------------
if st.button("➕ Add Alert"):
    st.session_state.alerts.append({
        "Stock": ticker,
        "Target": target,
        "Stoploss": stoploss,
        "Percent": percent_move,
        "TrailingSL": trailing_sl,
        "Status": "ACTIVE",
        "Created": datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
    })
    st.success("✅ Alert Added Successfully")

# ----------------------------------
# PRICE CHART
# ----------------------------------
st.subheader("📈 Price Trend (Last 30 Days)")
chart_df = yf.download(ticker, period="1mo", progress=False)

close_series = chart_df["Close"]
if isinstance(close_series, pd.DataFrame):
    close_series = close_series.iloc[:, 0]

fig = px.line(x=chart_df.index, y=close_series, title=f"{ticker} Price Chart")
st.plotly_chart(fig, use_container_width=True)

# ----------------------------------
# ALERT MONITORING
# ----------------------------------
st.subheader("🚨 Active Alerts")

if not st.session_state.alerts:
    st.info("No alerts created yet")
else:
    st.dataframe(pd.DataFrame(st.session_state.alerts), use_container_width=True)

    for alert in st.session_state.alerts:
        if alert["Status"] == "TRIGGERED":
            continue

        # TARGET HIT
        if alert["Target"] > 0 and price >= alert["Target"]:
            alert["Status"] = "TRIGGERED"
            st.success(f"🎯 TARGET HIT → {alert['Stock']} @ ₹{round(price,2)}")
            send_email_alert(alert["Stock"], price, "TARGET HIT")

        # STOP LOSS HIT
        if alert["Stoploss"] > 0 and price <= alert["Stoploss"]:
            alert["Status"] = "TRIGGERED"
            st.error(f"⚠ STOP LOSS HIT → {alert['Stock']} @ ₹{round(price,2)}")
            send_email_alert(alert["Stock"], price, "STOP LOSS HIT")

        # PERCENT MOVE ALERT
        if alert["Percent"] > 0 and abs(change_pct) >= alert["Percent"]:
            st.warning(f"📢 {alert['Stock']} moved {round(change_pct,2)}%")

# ----------------------------------
# WATCHLIST
# ----------------------------------
st.markdown("---")
st.subheader("⭐ Watchlist")

col1, col2 = st.columns([3,1])

with col1:
    watch_stock = st.text_input("Add stock to Watchlist (AAPL / TCS.NS)", "", key="watch_input")

with col2:
    if st.button("➕ Add to Watchlist"):
        symbol = watch_stock.upper().strip()
        if symbol and symbol not in st.session_state.watchlist:
            st.session_state.watchlist.append(symbol)
            st.success(f"{symbol} added to Watchlist")

if st.session_state.watchlist:
    watch_data = []

    for sym in st.session_state.watchlist:
        try:
            df = yf.download(sym, period="2d", progress=False)
            if df.empty:
                continue

            last_price = float(df["Close"].iloc[-1])
            prev_price = float(df["Close"].iloc[-2])
            change = ((last_price - prev_price) / prev_price) * 100

            watch_data.append({
                "Stock": sym,
                "Price": round(last_price, 2),
                "Change %": round(change, 2)
            })
        except:
            pass

    watch_df = pd.DataFrame(watch_data)
    st.dataframe(watch_df, use_container_width=True)

    remove_stock = st.selectbox("Remove stock", [""] + st.session_state.watchlist)

    if st.button("❌ Remove Selected Stock") and remove_stock:
        st.session_state.watchlist.remove(remove_stock)
        st.success(f"{remove_stock} removed from Watchlist")
else:
    st.info("No stocks in Watchlist")