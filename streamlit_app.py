"""
streamlit_app.py
Stock Sentiment Analyser — Streamlit entry point.
"""

import os
import time

import pandas as pd
import streamlit as st
from dotenv import load_dotenv

from app.data_fetcher import StockDataFetcher
from app.sentiment import SentimentAnalyser
from app.visualiser import StockVisualiser

load_dotenv()

# ---------------------------------------------------------------------------
# Page config
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="Stock Sentiment Analyser",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------------------------------------------------------------------
# Custom CSS — dark theme polish
# ---------------------------------------------------------------------------
st.markdown(
    """
    <style>
    /* Main background */
    .stApp { background-color: #0e1117; color: #e0e0e0; }

    /* Metric cards */
    div[data-testid="metric-container"] {
        background: #1a1d27;
        border: 1px solid #2a2d3e;
        border-radius: 10px;
        padding: 14px 18px;
    }
    div[data-testid="metric-container"] label { color: #9e9e9e !important; font-size: 0.78rem; }
    div[data-testid="metric-container"] div[data-testid="stMetricValue"] {
        color: #42a5f5 !important; font-size: 1.45rem; font-weight: 700;
    }

    /* Sidebar */
    section[data-testid="stSidebar"] { background-color: #12151f; }

    /* Headline table */
    .sentiment-table th { background: #1a1d27; color: #9e9e9e; font-size: 0.75rem; }
    .sentiment-table td { font-size: 0.82rem; padding: 6px 8px; border-bottom: 1px solid #1e2130; }

    /* Section headers */
    .section-header {
        font-size: 1.05rem; font-weight: 600; color: #90caf9;
        border-left: 3px solid #42a5f5; padding-left: 10px;
        margin: 20px 0 10px 0;
    }

    /* Divider */
    hr { border-color: #1e2130; }

    /* Spinner */
    div[data-testid="stSpinner"] { color: #42a5f5; }
    </style>
    """,
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# Sidebar
# ---------------------------------------------------------------------------
with st.sidebar:
    st.markdown("## 📈 Stock Sentiment Analyser")
    st.markdown("*Powered by Claude AI + yFinance*")
    st.markdown("---")

    ticker_input = st.text_input(
        "Ticker Symbol",
        value="AAPL",
        placeholder="e.g. TSLA, MSFT, NVDA",
        help="Enter a valid US stock ticker symbol.",
    ).upper().strip()

    period_map = {
        "1 Month": "1mo",
        "3 Months": "3mo",
        "6 Months": "6mo",
        "1 Year": "1y",
    }
    period_label = st.selectbox("Price History Period", list(period_map.keys()), index=1)
    period = period_map[period_label]

    headline_limit = st.slider("Max Headlines to Analyse", min_value=5, max_value=30, value=15, step=5)

    st.markdown("---")
    analyse_btn = st.button("🔍 Analyse", use_container_width=True, type="primary")

    st.markdown("---")
    st.markdown(
        "<small style='color:#555;'>Set your <code>ANTHROPIC_API_KEY</code> in <code>.env</code></small>",
        unsafe_allow_html=True,
    )

# ---------------------------------------------------------------------------
# Helper utilities
# ---------------------------------------------------------------------------

def _sentiment_badge(label: str) -> str:
    """Return an HTML badge for a sentiment label."""
    colors = {"Positive": "#26a69a", "Negative": "#ef5350", "Neutral": "#78909c"}
    color = colors.get(label, "#78909c")
    return f'<span style="background:{color};color:#fff;padding:2px 8px;border-radius:12px;font-size:0.72rem;font-weight:600;">{label}</span>'


def _score_bar(score: float) -> str:
    """Return a small inline HTML bar representing sentiment score [-1, 1]."""
    pct = int((score + 1) / 2 * 100)
    color = "#26a69a" if score >= 0 else "#ef5350"
    return (
        f'<div style="background:#1e2130;border-radius:4px;height:6px;width:80px;display:inline-block;">'
        f'<div style="background:{color};border-radius:4px;height:6px;width:{pct}%;"></div></div>'
    )


# ---------------------------------------------------------------------------
# Main layout
# ---------------------------------------------------------------------------
st.markdown(
    "<h1 style='text-align:center;color:#42a5f5;margin-bottom:4px;'>📈 Stock Sentiment Analyser</h1>",
    unsafe_allow_html=True,
)
st.markdown(
    "<p style='text-align:center;color:#9e9e9e;font-size:0.9rem;margin-top:0;'>"
    "News Headlines · Claude AI Sentiment · Price Correlation</p>",
    unsafe_allow_html=True,
)
st.markdown("---")

# Placeholder shown before first run
if not analyse_btn:
    st.markdown(
        """
        <div style='text-align:center;padding:60px 0;color:#555;'>
            <div style='font-size:3rem;'>📊</div>
            <div style='font-size:1.1rem;margin-top:12px;'>
                Enter a ticker symbol and click <b style='color:#42a5f5;'>Analyse</b> to get started.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.stop()

# ---------------------------------------------------------------------------
# Run analysis
# ---------------------------------------------------------------------------
fetcher   = StockDataFetcher()
visualiser = StockVisualiser()

# Check API key
api_key = os.getenv("ANTHROPIC_API_KEY", "")
if not api_key:
    st.error(
        "**ANTHROPIC_API_KEY not found.** Please add it to your `.env` file:\n\n"
        "```\nANTHROPIC_API_KEY=sk-ant-...\n```"
    )
    st.stop()

try:
    analyser = SentimentAnalyser(api_key=api_key)
except ValueError as e:
    st.error(str(e))
    st.stop()

# --- Fetch data ---
with st.spinner(f"Fetching data for **{ticker_input}**…"):
    try:
        ticker_info  = fetcher.get_ticker_info(ticker_input)
        price_df     = fetcher.get_price_history(ticker_input, period=period)
        headlines    = fetcher.get_news_headlines(ticker_input, limit=headline_limit)
    except Exception as e:
        st.error(f"Failed to fetch data for **{ticker_input}**: {e}")
        st.stop()

if price_df.empty:
    st.warning(f"No price data found for **{ticker_input}**. Check the ticker symbol.")
    st.stop()

if not headlines:
    st.warning(f"No news headlines found for **{ticker_input}**.")
    headlines = []

# --- Sentiment analysis ---
analysed: list[dict] = []
if headlines:
    with st.spinner(f"Analysing {len(headlines)} headlines with Claude AI…"):
        try:
            analysed = analyser.analyse_headlines(headlines, ticker=ticker_input)
        except Exception as e:
            st.error(f"Sentiment analysis failed: {e}")

daily_sentiment = analyser.get_daily_sentiment(analysed) if analysed else pd.DataFrame(
    columns=["Date", "avg_sentiment", "headline_count"]
)

# ===========================================================================
# ROW 1 — Company info metrics
# ===========================================================================
st.markdown(f"<div class='section-header'>Company Overview — {ticker_info['name']}</div>", unsafe_allow_html=True)

col1, col2, col3, col4 = st.columns(4)
price_val = ticker_info["currentPrice"]
price_str = f"${price_val:,.2f}" if price_val else "N/A"

col1.metric("Company", ticker_info["name"])
col2.metric("Sector", ticker_info["sector"])
col3.metric("Market Cap", ticker_info["marketCap"])
col4.metric("Current Price", price_str)

# ===========================================================================
# ROW 2 — Price vs Sentiment chart
# ===========================================================================
st.markdown("<div class='section-header'>Price vs News Sentiment</div>", unsafe_allow_html=True)

fig_price_sentiment = visualiser.price_vs_sentiment_chart(
    price_df, daily_sentiment, ticker=ticker_input
)
st.plotly_chart(fig_price_sentiment, use_container_width=True)

# ===========================================================================
# ROW 3 — Sentiment distribution + Headlines table
# ===========================================================================
if analysed:
    st.markdown("<div class='section-header'>Sentiment Breakdown & Headlines</div>", unsafe_allow_html=True)
    col_pie, col_table = st.columns([1, 2])

    with col_pie:
        fig_dist = visualiser.sentiment_distribution(analysed)
        st.plotly_chart(fig_dist, use_container_width=True)

    with col_table:
        st.markdown("**Recent Headlines**")
        rows_html = ""
        for item in analysed[:15]:
            badge = _sentiment_badge(item["sentiment_label"])
            bar   = _score_bar(item["sentiment_score"])
            title = item["title"][:90] + ("…" if len(item["title"]) > 90 else "")
            link  = item.get("link", "")
            title_cell = f'<a href="{link}" target="_blank" style="color:#90caf9;text-decoration:none;">{title}</a>' if link else title
            rows_html += (
                f"<tr>"
                f"<td>{title_cell}</td>"
                f"<td style='white-space:nowrap;'>{badge}</td>"
                f"<td style='white-space:nowrap;'>{bar} <small style='color:#9e9e9e;'>{item['sentiment_score']:+.2f}</small></td>"
                f"<td style='color:#555;font-size:0.72rem;white-space:nowrap;'>{item.get('date','')}</td>"
                f"</tr>"
            )

        table_html = f"""
        <table class='sentiment-table' style='width:100%;border-collapse:collapse;'>
          <thead>
            <tr>
              <th style='text-align:left;padding:6px 8px;'>Headline</th>
              <th>Label</th>
              <th>Score</th>
              <th>Date</th>
            </tr>
          </thead>
          <tbody>
            {rows_html}
          </tbody>
        </table>
        """
        st.markdown(table_html, unsafe_allow_html=True)

# ===========================================================================
# ROW 4 — Headline timeline scatter
# ===========================================================================
if analysed:
    st.markdown("<div class='section-header'>Headline Sentiment Timeline</div>", unsafe_allow_html=True)
    fig_timeline = visualiser.headline_timeline(analysed)
    st.plotly_chart(fig_timeline, use_container_width=True)

# ===========================================================================
# Footer
# ===========================================================================
st.markdown("---")
st.markdown(
    "<p style='text-align:center;color:#555;font-size:0.78rem;'>"
    "Stock Sentiment Analyser · Built with Streamlit, Claude AI, yFinance & Plotly · "
    "Data is for informational purposes only and not financial advice."
    "</p>",
    unsafe_allow_html=True,
)
