import plotly.graph_objects as go
import plotly.express as px
import pandas as pd

SENTIMENT_COLORS = {
    "POSITIVE": "#2ECC71",
    "NEGATIVE": "#E74C3C",
    "NEUTRAL": "#3498DB",
    "MIXED": "#F39C12",
}

SCORE_COLORS = {
    "Positive": "#2ECC71",
    "Negative": "#E74C3C",
    "Neutral": "#3498DB",
    "Mixed": "#F39C12",
}


def sentiment_gauge(sentiment: str, dominant_score: float):
    """Gauge chart showing dominant sentiment confidence."""
    color = SENTIMENT_COLORS.get(sentiment, "#888")

    fig = go.Figure(
        go.Indicator(
            mode="gauge+number+delta",
            value=round(dominant_score * 100, 1),
            title={"text": f"<b>{sentiment}</b>", "font": {"size": 20, "color": color}},
            number={"suffix": "%", "font": {"size": 36, "color": color}},
            gauge={
                "axis": {"range": [0, 100], "tickwidth": 1, "tickcolor": "#444"},
                "bar": {"color": color},
                "bgcolor": "#1a1a2e",
                "borderwidth": 2,
                "bordercolor": "#2a2a4a",
                "steps": [
                    {"range": [0, 40], "color": "#1a1a2e"},
                    {"range": [40, 70], "color": "#16213e"},
                    {"range": [70, 100], "color": "#0f3460"},
                ],
                "threshold": {
                    "line": {"color": color, "width": 4},
                    "thickness": 0.75,
                    "value": round(dominant_score * 100, 1),
                },
            },
        )
    )

    fig.update_layout(
        paper_bgcolor="#0f0f1a",
        font={"color": "#ddd", "family": "DM Sans"},
        height=280,
        margin=dict(l=20, r=20, t=40, b=20),
    )
    return fig


def score_bar_chart(scores: dict):
    """Horizontal bar chart for all four sentiment scores."""
    labels = list(SCORE_COLORS.keys())
    values = [round(scores.get(k, 0) * 100, 2) for k in labels]
    colors = list(SCORE_COLORS.values())

    fig = go.Figure(
        go.Bar(
            x=values,
            y=labels,
            orientation="h",
            marker=dict(color=colors, line=dict(color="#0f0f1a", width=1)),
            text=[f"{v:.1f}%" for v in values],
            textposition="outside",
            textfont=dict(color="#ddd", size=13),
        )
    )

    fig.update_layout(
        title=dict(text="Sentiment Score Breakdown", font=dict(size=16, color="#ddd")),
        paper_bgcolor="#0f0f1a",
        plot_bgcolor="#1a1a2e",
        font=dict(color="#ddd", family="DM Sans"),
        xaxis=dict(range=[0, 115], showgrid=False, zeroline=False, ticksuffix="%", color="#888"),
        yaxis=dict(showgrid=False, color="#ddd", tickfont=dict(size=14)),
        height=260,
        margin=dict(l=10, r=60, t=40, b=20),
    )
    return fig


def score_donut_chart(scores: dict):
    """Donut chart for sentiment score distribution."""
    labels = list(SCORE_COLORS.keys())
    values = [scores.get(k, 0) for k in labels]
    colors = list(SCORE_COLORS.values())

    fig = go.Figure(
        go.Pie(
            labels=labels,
            values=values,
            hole=0.55,
            marker=dict(colors=colors, line=dict(color="#0f0f1a", width=2)),
            textinfo="label+percent",
            textfont=dict(size=13, color="#ddd"),
            hovertemplate="<b>%{label}</b><br>Score: %{value:.4f}<br>Share: %{percent}<extra></extra>",
        )
    )

    fig.update_layout(
        paper_bgcolor="#0f0f1a",
        font=dict(color="#ddd", family="DM Sans"),
        height=300,
        margin=dict(l=10, r=10, t=10, b=10),
        showlegend=False,
    )
    return fig


def batch_sentiment_bar(results: list):
    """Stacked bar chart for batch sentiment distribution."""
    sentiments = [r.get("sentiment", "ERROR") for r in results if r.get("sentiment")]
    counts = pd.Series(sentiments).value_counts().reset_index()
    counts.columns = ["Sentiment", "Count"]
    counts["Color"] = counts["Sentiment"].map(SENTIMENT_COLORS)

    fig = px.bar(
        counts,
        x="Sentiment",
        y="Count",
        color="Sentiment",
        color_discrete_map=SENTIMENT_COLORS,
        text="Count",
    )

    fig.update_traces(textposition="outside", textfont=dict(color="#ddd", size=14))
    fig.update_layout(
        title=dict(text="Sentiment Distribution", font=dict(size=16, color="#ddd")),
        paper_bgcolor="#0f0f1a",
        plot_bgcolor="#1a1a2e",
        font=dict(color="#ddd", family="DM Sans"),
        xaxis=dict(showgrid=False, color="#ddd"),
        yaxis=dict(showgrid=True, gridcolor="#2a2a4a", color="#888"),
        showlegend=False,
        height=320,
        margin=dict(l=20, r=20, t=50, b=20),
    )
    return fig


def batch_score_heatmap(results: list):
    """Heatmap of sentiment scores across all batch texts."""
    rows = []
    for i, r in enumerate(results):
        if r.get("scores"):
            scores = r["scores"]
            rows.append({
                "Text": f"#{i+1}: {r['text'][:40]}...",
                "Positive": scores.get("positive", 0),
                "Negative": scores.get("negative", 0),
                "Neutral": scores.get("neutral", 0),
                "Mixed": scores.get("mixed", 0),
            })

    if not rows:
        return None

    df = pd.DataFrame(rows).set_index("Text")
    z = df.values.tolist()

    fig = go.Figure(
        go.Heatmap(
            z=z,
            x=["Positive", "Negative", "Neutral", "Mixed"],
            y=df.index.tolist(),
            colorscale=[
                [0, "#1a1a2e"],
                [0.25, "#0f3460"],
                [0.5, "#F39C12"],
                [1, "#2ECC71"],
            ],
            text=[[f"{v:.2f}" for v in row] for row in z],
            texttemplate="%{text}",
            textfont=dict(size=11),
            hovertemplate="<b>%{y}</b><br>%{x}: %{z:.4f}<extra></extra>",
        )
    )

    fig.update_layout(
        title=dict(text="Score Heatmap Across Texts", font=dict(size=16, color="#ddd")),
        paper_bgcolor="#0f0f1a",
        font=dict(color="#ddd", family="DM Sans"),
        height=max(300, len(rows) * 45 + 100),
        margin=dict(l=20, r=20, t=50, b=20),
        xaxis=dict(color="#ddd"),
        yaxis=dict(color="#ddd", autorange="reversed"),
    )
    return fig
