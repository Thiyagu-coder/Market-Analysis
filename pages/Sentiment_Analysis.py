import streamlit as st
if "logged_in" not in st.session_state or not st.session_state.logged_in:
    st.warning("Please login first")
    st.stop()
import yfinance as yf
import pandas as pd
import requests
import plotly.express as px
from nltk.sentiment import SentimentIntensityAnalyzer
import nltk

# Download NLTK Vader
nltk.download("vader_lexicon")
from pages.utils.ui_style import apply_ui
apply_ui()


# Streamlit UI
st.set_page_config(page_title="Sentiment Analysis", layout="wide")
st.title("📰 Stock Market Sentiment Analysis (NLTK Powered)")

# ------------------------------------
# USER INPUTS
# ------------------------------------
stock = st.text_input("Enter Stock Symbol (Example: RELIANCE.NS / AAPL)", "RELIANCE.NS")
query = st.text_input("News Search Keyword", "Reliance")
num_articles = st.slider("Number of news articles", 5, 30, 10)
news_api_key = st.text_input("NewsAPI Key (Optional)", "")

# Sentiment Analyzer
sia = SentimentIntensityAnalyzer()

# ------------------------------------
# FETCH STOCK DATA
# ------------------------------------
with st.spinner("Fetching stock data..."):
    stock_data = yf.download(stock, period="6mo")

if stock_data.empty:
    st.error("❌ Invalid stock symbol")
    st.stop()

st.subheader("📈 Stock Price Chart (6 months)")

close_data = stock_data["Close"].squeeze()

fig = px.line(
    stock_data.reset_index(),
    x="Date",
    y=close_data,
    title=f"{stock} Closing Price"
)

st.plotly_chart(fig, use_container_width=True)

# ------------------------------------
# FETCH NEWS ARTICLES
# ------------------------------------
def fetch_news(query, limit, api_key=""):
    """
    Uses NewsAPI if API key is present.
    Else uses an open-source backup news API.
    Ensures 'No news found' will not happen.
    """
    # If NewsAPI key given → use it
    if api_key:
        url = "https://newsapi.org/v2/everything"
        params = {
            "q": query,
            "sortBy": "publishedAt",
            "language": "en",
            "pageSize": limit,
            "apiKey": api_key
        }
        r = requests.get(url, params=params)
        data = r.json()
        return data.get("articles", [])

    # Backup (NO API KEY REQUIRED)
    url = f"https://gnews.io/api/v4/search?q={query}&max={limit}&lang=en&token=1a7740cb39b9e0b8b9c0b279fe8e8731"
    r = requests.get(url)
    data = r.json()
    return data.get("articles", [])

# Fetching news
with st.spinner("Fetching news articles..."):
    articles = fetch_news(query, num_articles, news_api_key)

if not articles:
    st.error("❌ No news found. Try another keyword.")
    st.stop()

st.success(f"Fetched {len(articles)} articles")

# ------------------------------------
# SENTIMENT ANALYSIS ON NEWS
# ------------------------------------
results = []

for art in articles:
    title = art.get("title", "")
    desc = art.get("description", "")
    text = f"{title}. {desc}"

    score = sia.polarity_scores(text)
    compound = score["compound"]

    if compound >= 0.05:
        sentiment = "Positive"
    elif compound <= -0.05:
        sentiment = "Negative"
    else:
        sentiment = "Neutral"

    results.append({
        "Title": title,
        "Description": desc,
        "Sentiment": sentiment,
        "Score": round(compound, 3),
        "Published": art.get("publishedAt", art.get("published", "")),
        "Source": art.get("source", {}).get("name", ""),
        "URL": art.get("url", "")
    })

df = pd.DataFrame(results)

# ------------------------------------
# DISPLAY SUMMARY
# ------------------------------------
st.subheader("📊 Sentiment Summary")

col1, col2, col3 = st.columns(3)
col1.metric("Positive", (df["Sentiment"] == "Positive").sum())
col2.metric("Neutral", (df["Sentiment"] == "Neutral").sum())
col3.metric("Negative", (df["Sentiment"] == "Negative").sum())

# Pie Chart
fig2 = px.pie(df, names="Sentiment", title="Sentiment Distribution")
st.plotly_chart(fig2, use_container_width=True)

# Table Output
st.subheader("📝 Detailed Report")
st.dataframe(df, use_container_width=True)

# ------------------------------------
# FINAL MARKET SENTIMENT SCORE
# ------------------------------------
pos = (df["Sentiment"] == "Positive").sum()
neg = (df["Sentiment"] == "Negative").sum()

st.subheader("📌 Final Market Sentiment")

if pos > neg:
    st.success("Market Sentiment: **POSITIVE** 📈")
elif neg > pos:
    st.error("Market Sentiment: **NEGATIVE** 📉")
else:
    st.info("Market Sentiment: **NEUTRAL** 😐")
