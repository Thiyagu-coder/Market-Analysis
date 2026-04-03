import streamlit as st
if "logged_in" not in st.session_state or not st.session_state.logged_in:
    st.warning("Please login first")
    st.stop()
import pandas as pd
from pages.utils.model_train import (
    get_data,
    get_rolling_mean,
    get_differencing_order,
    scaling,
    evaluate_model,
    get_forecast,
    inverse_scaling
)
from pages.utils.plotly_figure import plotly_table, Moving_average_forecast
from pages.utils.ui_style import apply_ui
apply_ui()

# ---------------------------------
# Page config
# ---------------------------------
st.set_page_config(
    page_title="Stock Prediction",
    page_icon="📉",
    layout="wide",
)

st.title("📈 Stock Price Prediction")

# ---------------------------------
# User input
# ---------------------------------
col1, col2, col3 = st.columns(3)

with col1:
    ticker = st.text_input("Stock Ticker (AAPL / RELIANCE.NS)", "AAPL")

st.subheader(f"Predicting Next 30 Days Close Price for: {ticker}")

# ---------------------------------
# CACHE FUNCTIONS (KEY OPTIMIZATION)
# ---------------------------------
@st.cache_data(ttl=3600)
def load_data(ticker):
    return get_data(ticker)

@st.cache_data(ttl=3600)
def run_prediction(close_price):
    rolling_price = get_rolling_mean(close_price)
    differencing_order = get_differencing_order(rolling_price)
    scaled_data, scaler = scaling(rolling_price)
    rmse = evaluate_model(scaled_data, differencing_order)
    forecast = get_forecast(scaled_data, differencing_order)
    forecast["Close"] = inverse_scaling(scaler, forecast["Close"])
    return rolling_price, forecast, rmse

# ---------------------------------
# RUN PREDICTION ONLY ON BUTTON CLICK
# ---------------------------------
if st.button("🔮 Predict Stock Price"):
    with st.spinner("Running prediction model... Please wait"):
        
        close_price = load_data(ticker)
        rolling_price, forecast, rmse = run_prediction(close_price)

    # ---------------------------------
    # Output Results
    # ---------------------------------
    st.success("Prediction completed successfully ✅")

    st.write("**Model RMSE Score:**", round(rmse, 4))

    st.write("##### 📊 Forecast Data (Next 30 Days)")
    forecast_display=forecast.copy()
    forecast_display.index=forecast_display.index.strftime("%Y-%m-%d")
    fig_tail = plotly_table(forecast_display.sort_index().round(3))
    fig_tail.update_layout(height=220)
    st.plotly_chart(fig_tail, use_container_width=True)

    # Combine past + forecast for visualization
    final_df = pd.concat([rolling_price, forecast])

    st.write("##### 📈 Price Trend with Forecast")
    st.plotly_chart(
        Moving_average_forecast(final_df.iloc[-200:]),
        use_container_width=True
    )
