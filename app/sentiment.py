"""
sentiment.py
Sentiment analysis of stock news headlines using the Anthropic Claude API.
"""

import json
import os
import re
from datetime import datetime

import anthropic
import pandas as pd
from dotenv import load_dotenv

load_dotenv()

SYSTEM_PROMPT = """You are a financial news sentiment analyser.
Your task is to analyse stock-related news headlines and return structured JSON.

For each headline assign:
- sentiment_score: float from -1.0 (very negative) to 1.0 (very positive), 0.0 is neutral
- sentiment_label: "Positive" | "Neutral" | "Negative"
- reasoning: one concise sentence explaining the score

Return ONLY a valid JSON array — no markdown fences, no extra text."""

USER_TEMPLATE = """Analyse the sentiment of the following {n} news headlines related to stock ticker {ticker}.

Headlines (JSON array):
{headlines_json}

Return a JSON array with exactly {n} objects, each with keys:
  "title", "sentiment_score", "sentiment_label", "reasoning"

Preserve the original "title" text exactly."""


class SentimentAnalyser:
    """Runs Claude-powered sentiment analysis on stock news headlines."""

    def __init__(self, api_key: str | None = None):
        key = api_key or os.getenv("ANTHROPIC_API_KEY")
        if not key:
            raise ValueError(
                "ANTHROPIC_API_KEY not set. Add it to your .env file or environment."
            )
        self.client = anthropic.Anthropic(api_key=key)
        self.model = "claude-3-5-haiku-20241022"

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _call_claude(self, ticker: str, batch: list[dict]) -> list[dict]:
        """Send a batch of headlines to Claude and parse the JSON response."""
        headlines_json = json.dumps(
            [{"title": h["title"]} for h in batch], indent=2
        )
        user_msg = USER_TEMPLATE.format(
            n=len(batch), ticker=ticker, headlines_json=headlines_json
        )
        response = self.client.messages.create(
            model=self.model,
            max_tokens=2048,
            system=SYSTEM_PROMPT,
            messages=[{"role": "user", "content": user_msg}],
        )
        raw = response.content[0].text.strip()

        # Strip markdown code fences if present
        raw = re.sub(r"^```[a-z]*\n?", "", raw)
        raw = re.sub(r"\n?```$", "", raw)

        try:
            parsed = json.loads(raw)
        except json.JSONDecodeError:
            # Best-effort: try to extract a JSON array
            match = re.search(r"\[.*\]", raw, re.DOTALL)
            if match:
                parsed = json.loads(match.group())
            else:
                # Return neutral results for the whole batch on failure
                parsed = [
                    {
                        "title": h["title"],
                        "sentiment_score": 0.0,
                        "sentiment_label": "Neutral",
                        "reasoning": "Unable to parse response.",
                    }
                    for h in batch
                ]

        return parsed

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def analyse_headlines(self, headlines: list[dict], ticker: str = "") -> list[dict]:
        """
        Analyse sentiment for a list of headline dicts.

        Args:
            headlines: list of dicts with at least {"title", "published", ...}
            ticker: ticker symbol for context

        Returns:
            List of dicts: {title, sentiment_score, sentiment_label, reasoning, date}
        """
        if not headlines:
            return []

        batch_size = 10
        results: list[dict] = []

        for i in range(0, len(headlines), batch_size):
            batch = headlines[i : i + batch_size]
            try:
                analysed = self._call_claude(ticker, batch)
            except Exception as e:
                # Fallback: neutral for this batch
                analysed = [
                    {
                        "title": h["title"],
                        "sentiment_score": 0.0,
                        "sentiment_label": "Neutral",
                        "reasoning": f"API error: {e}",
                    }
                    for h in batch
                ]

            # Merge back with original headline metadata
            for j, item in enumerate(analysed):
                original = batch[j] if j < len(batch) else {}
                # Parse date from published string
                pub = original.get("published", "")
                date = _parse_date(pub)

                results.append(
                    {
                        "title": item.get("title", original.get("title", "")),
                        "link": original.get("link", ""),
                        "published": pub,
                        "source": original.get("source", ""),
                        "date": date,
                        "sentiment_score": float(
                            item.get("sentiment_score", 0.0)
                        ),
                        "sentiment_label": item.get("sentiment_label", "Neutral"),
                        "reasoning": item.get("reasoning", ""),
                    }
                )

        return results

    def get_daily_sentiment(self, analysed: list[dict]) -> pd.DataFrame:
        """
        Aggregate analysed headlines into a daily sentiment DataFrame.

        Args:
            analysed: output of analyse_headlines()

        Returns:
            DataFrame with columns: Date, avg_sentiment, headline_count
        """
        if not analysed:
            return pd.DataFrame(columns=["Date", "avg_sentiment", "headline_count"])

        df = pd.DataFrame(analysed)
        df["Date"] = pd.to_datetime(df["date"], errors="coerce")
        df = df.dropna(subset=["Date"])
        df["Date"] = df["Date"].dt.normalize()

        daily = (
            df.groupby("Date")
            .agg(avg_sentiment=("sentiment_score", "mean"), headline_count=("title", "count"))
            .reset_index()
            .sort_values("Date")
        )
        return daily


# ------------------------------------------------------------------
# Helpers
# ------------------------------------------------------------------

def _parse_date(pub: str) -> str:
    """Try to extract YYYY-MM-DD from various date string formats."""
    if not pub:
        return datetime.utcnow().strftime("%Y-%m-%d")
    for fmt in (
        "%Y-%m-%d %H:%M:%S",
        "%Y-%m-%dT%H:%M:%S",
        "%a, %d %b %Y %H:%M:%S %z",
        "%a, %d %b %Y %H:%M:%S +0000",
        "%Y-%m-%d",
    ):
        try:
            return datetime.strptime(pub[:25], fmt).strftime("%Y-%m-%d")
        except ValueError:
            continue
    # Last resort: just take the first 10 chars if they look like a date
    if len(pub) >= 10 and pub[4] == "-" and pub[7] == "-":
        return pub[:10]
    return datetime.utcnow().strftime("%Y-%m-%d")
