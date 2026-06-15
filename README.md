<div align="center">

<img src="https://capsule-render.vercel.app/api?type=waving&color=gradient&customColorList=12,14,24&height=200&section=header&text=Stock%20Sentiment%20Analyser&fontSize=42&fontColor=ffffff&animation=fadeIn&desc=News%20Headlines%20%7C%20Claude%20AI%20Sentiment%20%7C%20Price%20Correlation&descSize=16&descAlignY=75" width="100%" />

<br />

<a href="https://github.com/isamkhan1809/stock-sentiment-analyser">
  <img src="https://readme-typing-svg.demolab.com?font=Fira+Code&size=22&duration=3000&pause=1000&color=42A5F5&center=true&vCenter=true&multiline=true&repeat=true&width=600&height=120&lines=Stock+Sentiment+Analyser;yFinance+%7C+Claude+API+%7C+Plotly;Price+vs+Sentiment+Correlation;Streamlit+Dashboard+%7C+Real-Time+Analysis" alt="Typing SVG" />
</a>

<br /><br />

![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-1.39.0-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)
![Plotly](https://img.shields.io/badge/Plotly-5.24.1-3F4F75?style=for-the-badge&logo=plotly&logoColor=white)
![Anthropic](https://img.shields.io/badge/Claude_AI-Haiku_3.5-D97706?style=for-the-badge&logo=anthropic&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-22c55e?style=for-the-badge)

</div>

---

## ✨ Features

- 📰 **Real-time news headlines** fetched via yFinance and Yahoo Finance RSS
- 🤖 **AI-powered sentiment analysis** using Claude 3.5 Haiku — fast, accurate, cost-efficient
- 📊 **Dual-axis price vs sentiment chart** — candlestick price + sentiment bars on one canvas
- 🍩 **Sentiment distribution donut chart** — quick Positive / Neutral / Negative breakdown
- 🗺️ **Headline timeline scatter** — every headline plotted and colour-coded by sentiment score
- 🏢 **Company overview cards** — name, sector, market cap, current price at a glance
- 🌑 **Dark-theme Streamlit dashboard** — polished dark UI with colour-coded sentiment badges
- ⚡ **Batched Claude calls** — up to 10 headlines per API call for efficiency

---

## 🚀 Quick Start

### 1. Clone the repo

```bash
git clone https://github.com/isamkhan1809/stock-sentiment-analyser.git
cd stock-sentiment-analyser
```

### 2. Create & activate a virtual environment

```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure your API key

```bash
cp .env.example .env
# Edit .env and paste your Anthropic API key
```

```env
ANTHROPIC_API_KEY=sk-ant-your-key-here
```

### 5. Run the app

```bash
streamlit run streamlit_app.py
```

Open [http://localhost:8501](http://localhost:8501) in your browser.

---

## 🔎 Usage

1. Enter a **ticker symbol** (e.g. `AAPL`, `TSLA`, `NVDA`, `MSFT`) in the sidebar
2. Choose a **price history period** (1 month → 1 year)
3. Set the **number of headlines** to analyse (5 – 30)
4. Click **🔍 Analyse**
5. Explore the charts!

---

## 🛠️ How It Works

```
User Input (Ticker)
       │
       ▼
┌─────────────────────────┐
│   StockDataFetcher      │
│  • yFinance OHLCV data  │
│  • yfinance .news API   │
│  • Yahoo Finance RSS    │
└──────────┬──────────────┘
           │  headlines + price data
           ▼
┌─────────────────────────┐
│   SentimentAnalyser     │
│  • Batch headlines      │
│  • Claude 3.5 Haiku     │
│  • Returns JSON scores  │
└──────────┬──────────────┘
           │  analysed sentiment
           ▼
┌─────────────────────────┐
│   StockVisualiser       │
│  • Dual-axis price chart│
│  • Donut distribution   │
│  • Timeline scatter     │
└──────────┬──────────────┘
           │  Plotly figures
           ▼
    Streamlit Dashboard
```

---

## 📁 Project Structure

```
stock-sentiment-analyser/
├── app/
│   ├── __init__.py
│   ├── data_fetcher.py   # yFinance + RSS news fetching
│   ├── sentiment.py      # Claude API sentiment analysis
│   └── visualiser.py     # Plotly charts (dual-axis, donut, scatter)
├── streamlit_app.py      # Streamlit UI entry point
├── requirements.txt
├── .env.example
└── README.md
```

---

## ⚙️ Configuration

| Variable | Description |
|---|---|
| `ANTHROPIC_API_KEY` | Your Anthropic API key (required) |

---

## 📦 Dependencies

| Package | Version | Purpose |
|---|---|---|
| streamlit | 1.39.0 | Web dashboard |
| yfinance | 0.2.44 | Stock price & news data |
| anthropic | 0.34.0 | Claude AI sentiment analysis |
| plotly | 5.24.1 | Interactive charts |
| pandas | 2.2.3 | Data manipulation |
| feedparser | 6.0.11 | RSS feed parsing |
| python-dotenv | 1.0.1 | Environment variable management |

---

## ⚠️ Disclaimer

This tool is for **informational and educational purposes only**. It is not financial advice. Always do your own research before making investment decisions.

---

<div align="center">

<img src="https://capsule-render.vercel.app/api?type=waving&color=gradient&customColorList=12,14,24&height=100&section=footer" width="100%" />

<p>Built with ❤️ using <strong>Streamlit</strong>, <strong>Claude AI</strong>, <strong>yFinance</strong> & <strong>Plotly</strong></p>

</div>
