"""
data_fetcher.py
Fetches stock price history, news headlines, and ticker info using yFinance and RSS feeds.
"""

import feedparser
import pandas as pd
import yfinance as yf
from datetime import datetime


class StockDataFetcher:
    """Fetches stock price data and news headlines for a given ticker."""

    def get_price_history(self, ticker: str, period: str = "3mo") -> pd.DataFrame:
        """
        Fetch OHLCV price history for the given ticker.

        Args:
            ticker: Stock ticker symbol (e.g. "AAPL")
            period: yfinance period string (1mo, 3mo, 6mo, 1y)

        Returns:
            DataFrame with columns: Date, Open, High, Low, Close, Volume
        """
        tk = yf.Ticker(ticker)
        df = tk.history(period=period)
        df = df.reset_index()

        # Normalise column name
        if "Datetime" in df.columns:
            df = df.rename(columns={"Datetime": "Date"})

        # Ensure Date is date only (no timezone)
        df["Date"] = pd.to_datetime(df["Date"]).dt.tz_localize(None).dt.normalize()

        return df[["Date", "Open", "High", "Low", "Close", "Volume"]].copy()

    def get_news_headlines(self, ticker: str, limit: int = 20) -> list[dict]:
        """
        Fetch news headlines for the ticker via yfinance and Yahoo Finance RSS.

        Args:
            ticker: Stock ticker symbol
            limit: Maximum number of headlines to return

        Returns:
            List of dicts with keys: title, link, published, source
        """
        headlines: list[dict] = []
        seen_titles: set[str] = set()

        # --- Primary: yfinance ticker.news ---
        try:
            tk = yf.Ticker(ticker)
            news_items = tk.news or []
            for item in news_items:
                title = item.get("title", "").strip()
                if not title or title in seen_titles:
                    continue
                seen_titles.add(title)

                # published timestamp (epoch seconds)
                pub = item.get("providerPublishTime") or item.get("publishTime") or 0
                try:
                    published = datetime.utcfromtimestamp(int(pub)).strftime(
                        "%Y-%m-%d %H:%M:%S"
                    )
                except Exception:
                    published = ""

                headlines.append(
                    {
                        "title": title,
                        "link": item.get("link", ""),
                        "published": published,
                        "source": item.get("publisher", "Yahoo Finance"),
                    }
                )
                if len(headlines) >= limit:
                    break
        except Exception:
            pass

        # --- Fallback: Yahoo Finance RSS feed ---
        if len(headlines) < limit:
            try:
                rss_url = (
                    f"https://feeds.finance.yahoo.com/rss/2.0/headline"
                    f"?s={ticker}&region=US&lang=en-US"
                )
                feed = feedparser.parse(rss_url)
                for entry in feed.entries:
                    title = entry.get("title", "").strip()
                    if not title or title in seen_titles:
                        continue
                    seen_titles.add(title)

                    published = ""
                    if hasattr(entry, "published_parsed") and entry.published_parsed:
                        published = datetime(
                            *entry.published_parsed[:6]
                        ).strftime("%Y-%m-%d %H:%M:%S")
                    elif entry.get("published"):
                        published = entry.published

                    headlines.append(
                        {
                            "title": title,
                            "link": entry.get("link", ""),
                            "published": published,
                            "source": entry.get("source", {}).get("title", "Yahoo Finance RSS"),
                        }
                    )
                    if len(headlines) >= limit:
                        break
            except Exception:
                pass

        return headlines[:limit]

    def get_ticker_info(self, ticker: str) -> dict:
        """
        Fetch company metadata for the ticker.

        Returns:
            Dict with keys: name, sector, industry, marketCap, currentPrice,
            currency, exchange, description
        """
        try:
            tk = yf.Ticker(ticker)
            info = tk.info or {}
        except Exception:
            info = {}

        def fmt_market_cap(val):
            if not val:
                return "N/A"
            if val >= 1e12:
                return f"${val / 1e12:.2f}T"
            if val >= 1e9:
                return f"${val / 1e9:.2f}B"
            if val >= 1e6:
                return f"${val / 1e6:.2f}M"
            return f"${val:,.0f}"

        return {
            "name": info.get("longName") or info.get("shortName") or ticker,
            "sector": info.get("sector", "N/A"),
            "industry": info.get("industry", "N/A"),
            "marketCap": fmt_market_cap(info.get("marketCap")),
            "currentPrice": info.get("currentPrice") or info.get("regularMarketPrice") or 0.0,
            "currency": info.get("currency", "USD"),
            "exchange": info.get("exchange", "N/A"),
            "description": info.get("longBusinessSummary", ""),
        }
