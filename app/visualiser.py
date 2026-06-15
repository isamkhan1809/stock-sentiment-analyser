"""
visualiser.py
Plotly charts for stock price vs sentiment analysis.
"""

import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots


POSITIVE_COLOR = "#26a69a"   # teal-green
NEGATIVE_COLOR = "#ef5350"   # red
NEUTRAL_COLOR  = "#78909c"   # blue-grey
PRICE_COLOR    = "#42a5f5"   # blue


class StockVisualiser:
    """Generates interactive Plotly charts for stock sentiment analysis."""

    # ------------------------------------------------------------------
    # Primary chart: Price vs Sentiment
    # ------------------------------------------------------------------

    def price_vs_sentiment_chart(
        self,
        price_df: pd.DataFrame,
        sentiment_df: pd.DataFrame,
        ticker: str = "",
    ) -> go.Figure:
        """
        Dual-axis chart:
          - Left  axis: stock price (candlestick or line)
          - Right axis: daily average sentiment (bar chart, green/red)

        Args:
            price_df:    DataFrame with Date, Open, High, Low, Close, Volume
            sentiment_df: DataFrame with Date, avg_sentiment, headline_count

        Returns:
            Plotly Figure
        """
        fig = make_subplots(
            specs=[[{"secondary_y": True}]],
            subplot_titles=(f"{ticker} Price vs News Sentiment",),
        )

        # --- Price trace ---
        if not price_df.empty:
            # Candlestick if OHLC data present, else line
            has_ohlc = all(c in price_df.columns for c in ["Open", "High", "Low", "Close"])
            if has_ohlc:
                fig.add_trace(
                    go.Candlestick(
                        x=price_df["Date"],
                        open=price_df["Open"],
                        high=price_df["High"],
                        low=price_df["Low"],
                        close=price_df["Close"],
                        name="Price",
                        increasing_line_color=POSITIVE_COLOR,
                        decreasing_line_color=NEGATIVE_COLOR,
                        showlegend=True,
                    ),
                    secondary_y=False,
                )
            else:
                fig.add_trace(
                    go.Scatter(
                        x=price_df["Date"],
                        y=price_df["Close"],
                        name="Price",
                        line=dict(color=PRICE_COLOR, width=2),
                    ),
                    secondary_y=False,
                )

        # --- Sentiment bar trace ---
        if not sentiment_df.empty:
            bar_colors = [
                POSITIVE_COLOR if s >= 0 else NEGATIVE_COLOR
                for s in sentiment_df["avg_sentiment"]
            ]
            fig.add_trace(
                go.Bar(
                    x=sentiment_df["Date"],
                    y=sentiment_df["avg_sentiment"],
                    name="Avg Sentiment",
                    marker_color=bar_colors,
                    opacity=0.65,
                    customdata=sentiment_df["headline_count"],
                    hovertemplate=(
                        "<b>%{x|%Y-%m-%d}</b><br>"
                        "Sentiment: %{y:.3f}<br>"
                        "Headlines: %{customdata}<extra></extra>"
                    ),
                ),
                secondary_y=True,
            )

        # --- Layout ---
        fig.update_layout(
            template="plotly_dark",
            paper_bgcolor="#0e1117",
            plot_bgcolor="#0e1117",
            font=dict(color="#e0e0e0"),
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
            hovermode="x unified",
            xaxis=dict(
                rangeslider=dict(visible=False),
                gridcolor="#1e2130",
                showgrid=True,
            ),
            yaxis=dict(title="Price (USD)", gridcolor="#1e2130"),
            yaxis2=dict(
                title="Sentiment Score",
                range=[-1.2, 1.2],
                gridcolor="#1e2130",
                zeroline=True,
                zerolinecolor="#555",
            ),
            margin=dict(l=60, r=60, t=60, b=40),
            height=480,
        )
        return fig

    # ------------------------------------------------------------------
    # Sentiment distribution donut chart
    # ------------------------------------------------------------------

    def sentiment_distribution(self, analysed: list[dict]) -> go.Figure:
        """
        Donut chart showing Positive / Neutral / Negative headline counts.

        Args:
            analysed: output of SentimentAnalyser.analyse_headlines()

        Returns:
            Plotly Figure
        """
        if not analysed:
            return go.Figure()

        counts = {"Positive": 0, "Neutral": 0, "Negative": 0}
        for item in analysed:
            label = item.get("sentiment_label", "Neutral")
            counts[label] = counts.get(label, 0) + 1

        labels = list(counts.keys())
        values = [counts[l] for l in labels]
        colors = [POSITIVE_COLOR, NEUTRAL_COLOR, NEGATIVE_COLOR]

        fig = go.Figure(
            go.Pie(
                labels=labels,
                values=values,
                hole=0.55,
                marker=dict(colors=colors, line=dict(color="#0e1117", width=2)),
                textinfo="label+percent",
                hovertemplate="%{label}: %{value} headlines<extra></extra>",
            )
        )
        fig.update_layout(
            template="plotly_dark",
            paper_bgcolor="#0e1117",
            plot_bgcolor="#0e1117",
            font=dict(color="#e0e0e0"),
            title=dict(text="Sentiment Distribution", x=0.5, xanchor="center"),
            showlegend=True,
            legend=dict(orientation="h", yanchor="bottom", y=-0.15),
            margin=dict(l=20, r=20, t=60, b=40),
            height=380,
            annotations=[
                dict(
                    text=f"<b>{len(analysed)}</b><br>Headlines",
                    x=0.5, y=0.5,
                    font=dict(size=14, color="#e0e0e0"),
                    showarrow=False,
                )
            ],
        )
        return fig

    # ------------------------------------------------------------------
    # Headline timeline scatter
    # ------------------------------------------------------------------

    def headline_timeline(self, analysed: list[dict]) -> go.Figure:
        """
        Scatter plot of headlines over time, coloured by sentiment score.

        Args:
            analysed: output of SentimentAnalyser.analyse_headlines()

        Returns:
            Plotly Figure
        """
        if not analysed:
            return go.Figure()

        import pandas as pd

        df = pd.DataFrame(analysed)
        df["date_dt"] = pd.to_datetime(df["date"], errors="coerce")
        df = df.dropna(subset=["date_dt"]).sort_values("date_dt")

        # Truncate long titles for hover
        df["short_title"] = df["title"].str[:80] + df["title"].apply(
            lambda t: "…" if len(t) > 80 else ""
        )

        marker_colors = [
            POSITIVE_COLOR if s >= 0.1 else (NEGATIVE_COLOR if s <= -0.1 else NEUTRAL_COLOR)
            for s in df["sentiment_score"]
        ]

        fig = go.Figure(
            go.Scatter(
                x=df["date_dt"],
                y=df["sentiment_score"],
                mode="markers+lines",
                marker=dict(
                    size=10,
                    color=df["sentiment_score"],
                    colorscale=[
                        [0.0, NEGATIVE_COLOR],
                        [0.5, NEUTRAL_COLOR],
                        [1.0, POSITIVE_COLOR],
                    ],
                    cmin=-1,
                    cmax=1,
                    showscale=True,
                    colorbar=dict(title="Score", thickness=12),
                    line=dict(width=1, color="#0e1117"),
                ),
                line=dict(color="#333", width=1),
                customdata=list(zip(df["short_title"], df["source"], df["sentiment_label"])),
                hovertemplate=(
                    "<b>%{customdata[0]}</b><br>"
                    "Source: %{customdata[1]}<br>"
                    "Label: %{customdata[2]}<br>"
                    "Score: %{y:.3f}<br>"
                    "Date: %{x|%Y-%m-%d}<extra></extra>"
                ),
            )
        )

        # Zero line
        fig.add_hline(y=0, line_dash="dash", line_color="#555", line_width=1)
        fig.add_hrect(y0=0.1, y1=1.2, fillcolor=POSITIVE_COLOR, opacity=0.04, line_width=0)
        fig.add_hrect(y0=-1.2, y1=-0.1, fillcolor=NEGATIVE_COLOR, opacity=0.04, line_width=0)

        fig.update_layout(
            template="plotly_dark",
            paper_bgcolor="#0e1117",
            plot_bgcolor="#0e1117",
            font=dict(color="#e0e0e0"),
            title=dict(text="Headline Sentiment Timeline", x=0.5, xanchor="center"),
            xaxis=dict(title="Date", gridcolor="#1e2130"),
            yaxis=dict(title="Sentiment Score", range=[-1.2, 1.2], gridcolor="#1e2130"),
            hovermode="closest",
            margin=dict(l=60, r=60, t=60, b=40),
            height=400,
        )
        return fig
