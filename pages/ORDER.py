import streamlit as st
if "logged_in" not in st.session_state or not st.session_state.logged_in:
    st.warning("Please login first")
    st.stop()
import yfinance as yf
import pandas as pd
import datetime
from pages.utils.ui_style import apply_ui
apply_ui()


st.set_page_config(page_title="Order Stock", layout="wide")
st.title("📊 Order Stock (Paper Trading)")

# ----------------------------------
# Initialize session state
# ----------------------------------
if "balance" not in st.session_state:
    st.session_state.balance = 100000.0  # Virtual balance ₹1,00,000

if "portfolio" not in st.session_state:
    # Same structure used in portfolio.py
    st.session_state.portfolio = []

if "orders" not in st.session_state:
    st.session_state.orders = []

# ----------------------------------
# Helper functions
# ----------------------------------
def add_to_portfolio(ticker, qty, price):
    ticker = ticker.upper()
    today = datetime.date.today().strftime("%Y-%m-%d")

    # If stock already exists → update average price
    for holding in st.session_state.portfolio:
        if holding["ticker"] == ticker:
            total_shares = holding["shares"] + qty
            holding["buy_price"] = (
                (holding["buy_price"] * holding["shares"]) + (price * qty)
            ) / total_shares
            holding["shares"] = total_shares
            return

    # New holding
    st.session_state.portfolio.append({
        "ticker": ticker,
        "shares": qty,
        "buy_price": price,
        "buy_date": today,
        "note": "Order Page Buy"
    })


def sell_from_portfolio(ticker, qty):
    ticker = ticker.upper()
    for holding in st.session_state.portfolio:
        if holding["ticker"] == ticker:
            if holding["shares"] >= qty:
                holding["shares"] -= qty
                if holding["shares"] == 0:
                    st.session_state.portfolio.remove(holding)
                return True
    return False

# ----------------------------------
# Order Input UI
# ----------------------------------
col1, col2, col3 = st.columns(3)

with col1:
    stock = st.text_input("Stock Symbol (RELIANCE.NS / AAPL)", "RELIANCE.NS")

with col2:
    order_type = st.selectbox("Order Type", ["BUY", "SELL"])

with col3:
    quantity = st.number_input("Quantity", min_value=1, step=1)

# ----------------------------------
# Fetch live price
# ----------------------------------
try:
    data = yf.download(stock, period="1d", progress=False)
    if data.empty:
        st.error("Invalid stock symbol")
        st.stop()
    current_price = float(data["Close"].iloc[-1])
except Exception:
    st.error("Unable to fetch stock price")
    st.stop()

st.info(f"💰 Current Market Price: ₹ {round(current_price, 2)}")

order_value = quantity * current_price

# ----------------------------------
# Place Order
# ----------------------------------
if st.button("Place Order"):
    if order_type == "BUY":
        if st.session_state.balance >= order_value:
            st.session_state.balance -= order_value
            add_to_portfolio(stock, quantity, current_price)

            st.session_state.orders.append({
                "Stock": stock.upper(),
                "Type": "BUY",
                "Quantity": quantity,
                "Price": round(current_price, 2),
                "Value": round(order_value, 2),
                "Date": datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
            })

            st.success("✅ BUY Order Placed & Portfolio Updated")
        else:
            st.error("❌ Insufficient balance")

    elif order_type == "SELL":
        if sell_from_portfolio(stock, quantity):
            st.session_state.balance += order_value

            st.session_state.orders.append({
                "Stock": stock.upper(),
                "Type": "SELL",
                "Quantity": quantity,
                "Price": round(current_price, 2),
                "Value": round(order_value, 2),
                "Date": datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
            })

            st.success("✅ SELL Order Placed & Portfolio Updated")
        else:
            st.error("❌ Not enough shares to sell")

# ----------------------------------
# Wallet Balance
# ----------------------------------
st.markdown("---")
st.subheader("💼 Wallet Balance")
st.write(f"### ₹ {round(st.session_state.balance, 2)}")

# ----------------------------------
# Order History
# ----------------------------------
st.subheader("📜 Order History")

if st.session_state.orders:
    df_orders = pd.DataFrame(st.session_state.orders)
    st.dataframe(df_orders, use_container_width=True)
else:
    st.info("No orders placed yet")
