# pages/portfolio.py
import streamlit as st
if "logged_in" not in st.session_state or not st.session_state.logged_in:
    st.warning("Please login first")
    st.stop()
import pandas as pd
import yfinance as yf
import datetime
import io
import plotly.express as px
from pages.utils.ui_style import apply_ui
apply_ui()


st.set_page_config(page_title="Portfolio Management", layout="wide")

# -------------------------
# Helper functions
# -------------------------
def init_session():
    if "portfolio" not in st.session_state:
        # portfolio as list of dicts: {ticker, shares, buy_price, buy_date, note}
        st.session_state.portfolio = []

def add_holding(ticker: str, shares: float, buy_price: float, buy_date: str, note: str = ""):
    ticker = ticker.upper().strip()
    st.session_state.portfolio.append({
        "ticker": ticker,
        "shares": float(shares),
        "buy_price": float(buy_price),
        "buy_date": buy_date,
        "note": note
    })

def remove_holding(index: int):
    st.session_state.portfolio.pop(index)

def portfolio_df():
    return pd.DataFrame(st.session_state.portfolio)

def fetch_current_prices(tickers):
    # fetch latest close price for each ticker
    # using yfinance.download in one call is more efficient
    if not tickers:
        return {}
    try:
        data = yf.download(tickers, period="5d", progress=False, threads=True, group_by='ticker')
    except Exception:
        # fallback: single ticker fetch loop
        data = None
    prices = {}
    if data is None:
        for t in tickers:
            try:
                hist = yf.Ticker(t).history(period="5d")
                prices[t] = hist['Close'].dropna().iloc[-1]
            except Exception:
                prices[t] = None
    else:
        # data can be either DataFrame with multiindex columns (if multiple) or a simple DataFrame (single)
        if isinstance(data.columns, pd.MultiIndex):
            for t in tickers:
                try:
                    prices[t] = data[t]['Close'].dropna().iloc[-1]
                except Exception:
                    prices[t] = None
        else:
            # single ticker
            last = data['Close'].dropna().iloc[-1]
            prices[tickers[0]] = last
    return prices

def compute_portfolio_snapshot(df_portfolio):
    """Return DataFrame with ticker, shares, buy_price, current_price, market_value, cost, pl, pl_percent"""
    if df_portfolio.empty:
        return pd.DataFrame()
    tickers = df_portfolio['ticker'].unique().tolist()
    prices = fetch_current_prices(tickers)
    rows = []
    for _, row in df_portfolio.iterrows():
        t = row['ticker']
        shares = row['shares']
        buy_price = row['buy_price']
        current_price = prices.get(t, None)
        cost = shares * buy_price
        market_value = shares * current_price if current_price is not None else None
        pl = (market_value - cost) if (market_value is not None) else None
        pl_percent = (pl / cost * 100) if (pl is not None and cost != 0) else None
        rows.append({
            "Ticker": t,
            "Shares": shares,
            "Buy Price": buy_price,
            "Buy Date": row.get("buy_date", ""),
            "Current Price": round(current_price, 2) if current_price is not None else None,
            "Cost": round(cost, 2),
            "Market Value": round(market_value, 2) if market_value is not None else None,
            "P/L": round(pl, 2) if pl is not None else None,
            "P/L %": round(pl_percent, 2) if pl_percent is not None else None,
            "Note": row.get("note","")
        })
    return pd.DataFrame(rows)

def get_portfolio_history(df_portfolio, start_date=None):
    """
    Returns daily portfolio value time series by fetching historical close prices for all tickers
    start_date: string 'YYYY-MM-DD' or None (defaults to 1y)
    """
    if df_portfolio.empty:
        return pd.DataFrame()
    tickers = df_portfolio['ticker'].unique().tolist()
    # determine start date
    if not start_date:
        start_dt = datetime.date.today() - datetime.timedelta(days=365)
    else:
        start_dt = pd.to_datetime(start_date).date()
    try:
        raw = yf.download(tickers, start=start_dt, end=datetime.date.today()+datetime.timedelta(days=1), progress=False, threads=True)
    except Exception:
        return pd.DataFrame()

    # raw may be multi-index columns when multiple tickers
    if isinstance(raw.columns, pd.MultiIndex):
        close = raw['Close'].fillna(method='ffill').dropna(how='all')
        # Build value series
        value = pd.Series(0.0, index=close.index)
        for _, r in df_portfolio.iterrows():
            t = r['ticker']
            shares = r['shares']
            if t in close.columns:
                value = value + close[t] * shares
        return pd.DataFrame({"Portfolio Value": value})
    else:
        # single ticker
        close = raw['Close'].fillna(method='ffill')
        total_shares = df_portfolio['shares'].sum()
        value = close * total_shares
        return pd.DataFrame({"Portfolio Value": value})

def df_to_csv_bytes(df: pd.DataFrame):
    buf = io.StringIO()
    df.to_csv(buf, index=False)
    return buf.getvalue().encode()

# -------------------------
# UI
# -------------------------
init_session()
st.title("Portfolio Management")

col1, col2 = st.columns([2,1])

with col1:
    st.subheader("Add / Upload Holdings")
    with st.form("add_form", clear_on_submit=True):
        c1, c2, c3 = st.columns(3)
        ticker = c1.text_input("Ticker (eg. AAPL)")
        shares = c2.number_input("Shares", min_value=0.0, format="%.4f")
        buy_price = c3.number_input("Buy Price (per share)", min_value=0.0, format="%.2f")
        buy_date = st.date_input("Buy Date", value=datetime.date.today())
        note = st.text_input("Note (optional)")
        submitted = st.form_submit_button("Add Holding")
        if submitted:
            if not ticker:
                st.warning("Enter ticker symbol.")
            elif shares <= 0 or buy_price <= 0:
                st.warning("Shares and Buy Price must be greater than 0.")
            else:
                add_holding(ticker, shares, buy_price, buy_date.strftime("%Y-%m-%d"), note)
                st.success(f"Added {ticker.upper()} - {shares} shares.")

    st.markdown("---")
    st.subheader("Upload holdings CSV")
    st.write("CSV columns: ticker,shares,buy_price,buy_date,note (buy_date format YYYY-MM-DD)")
    uploaded = st.file_uploader("Upload CSV file", type=["csv"])
    if uploaded:
        try:
            df_up = pd.read_csv(uploaded)
            expected = {"ticker","shares","buy_price"}
            if not expected.issubset(set(df_up.columns.str.lower())):
                st.error("CSV must contain at least columns: ticker, shares, buy_price")
            else:
                # normalize column names
                df_up.columns = [c.lower() for c in df_up.columns]
                for _, r in df_up.iterrows():
                    add_holding(r['ticker'], r['shares'], r['buy_price'], r.get('buy_date', datetime.date.today().strftime("%Y-%m-%d")), r.get('note', ""))
                st.success("CSV uploaded and holdings added.")
        except Exception as e:
            st.error("Error reading CSV: " + str(e))

with col2:
    st.subheader("Export / Clear")
    df_port = portfolio_df()
    if not df_port.empty:
        csv_bytes = df_to_csv_bytes(df_port)
        st.download_button("Download Holdings CSV", data=csv_bytes, file_name="holdings.csv", mime="text/csv")
    if st.button("Clear All Holdings"):
        st.session_state.portfolio = []
        st.experimental_rerun()

st.markdown("---")
st.subheader("Current Portfolio")

df_port = portfolio_df()
if df_port.empty:
    st.info("No holdings yet. Add holdings to view portfolio details.")
else:
    snap = compute_portfolio_snapshot(df_port)
    # summary metrics
    total_cost = snap['Cost'].sum()
    total_market = snap['Market Value'].sum()
    total_pl = snap['P/L'].sum()
    avg_return = (total_pl / total_cost * 100) if total_cost != 0 else 0

    st.metric("Total Cost", f"${total_cost:,.2f}")
    st.metric("Total Market Value", f"${total_market:,.2f}", delta=f"${total_pl:,.2f}")
    st.metric("Overall P/L %", f"{avg_return:.2f}%")

    st.dataframe(snap.fillna("-"), use_container_width=True)

    # Allocation pie chart
    alloc_df = snap[['Ticker','Market Value']].dropna()
    if not alloc_df.empty and alloc_df['Market Value'].sum() > 0:
        fig_pie = px.pie(alloc_df, names='Ticker', values='Market Value', title="Portfolio Allocation")
        st.plotly_chart(fig_pie, use_container_width=True)

    # Historical portfolio value
    st.subheader("Portfolio Value Over Time")
    c1, c2 = st.columns([3,1])
    with c2:
        start_date = st.date_input("Start Date", value=(datetime.date.today() - datetime.timedelta(days=365)))
    hist = get_portfolio_history(df_port, start_date=start_date.strftime("%Y-%m-%d"))
    if hist.empty:
        st.info("Not enough historical data to build portfolio history (maybe single ticker or missing data).")
    else:
        fig_line = px.line(hist.reset_index(), x=hist.index, y='Portfolio Value', title="Portfolio Value Over Time")
        st.plotly_chart(fig_line, use_container_width=True)

    # Allow user to remove holdings
    st.subheader("Manage Holdings")
    for i, row in df_port.iterrows():
        cols = st.columns([3,1,1,1,1,1])
        cols[0].write(f"{row['ticker'].upper()}** — Shares: {row['shares']} — Buy Price: ${row['buy_price']}")
        if cols[-1].button("Remove", key=f"remove_{i}"):
            remove_holding(i)
            st.experimental_rerun()