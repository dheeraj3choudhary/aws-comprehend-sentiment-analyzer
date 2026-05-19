import streamlit as st
import pandas as pd
from datetime import datetime

SENTIMENT_EMOJI = {
    "POSITIVE": "🟢",
    "NEGATIVE": "🔴",
    "NEUTRAL": "🔵",
    "MIXED": "🟡",
}


def init_history():
    """Initialize session state history."""
    if "analysis_history" not in st.session_state:
        st.session_state.analysis_history = []


def add_to_history(text: str, sentiment: str, dominant_score: float, scores: dict):
    """Add a single analysis result to session history."""
    init_history()
    st.session_state.analysis_history.insert(
        0,
        {
            "timestamp": datetime.now().strftime("%H:%M:%S"),
            "text_preview": text[:60] + ("..." if len(text) > 60 else ""),
            "sentiment": sentiment,
            "dominant_score": f"{dominant_score * 100:.1f}%",
            "positive": f"{scores.get('positive', 0) * 100:.1f}%",
            "negative": f"{scores.get('negative', 0) * 100:.1f}%",
            "neutral": f"{scores.get('neutral', 0) * 100:.1f}%",
            "mixed": f"{scores.get('mixed', 0) * 100:.1f}%",
        },
    )
    # Keep last 20 entries
    st.session_state.analysis_history = st.session_state.analysis_history[:20]


def render_history():
    """Render the analysis history table."""
    init_history()

    if not st.session_state.analysis_history:
        st.info("No analysis history yet. Run an analysis to see results here.")
        return

    col1, col2 = st.columns([6, 1])
    with col1:
        st.markdown("#### 🕓 Session History")
    with col2:
        if st.button("Clear", key="clear_history"):
            st.session_state.analysis_history = []
            st.rerun()

    df = pd.DataFrame(st.session_state.analysis_history)

    # Add emoji to sentiment
    df["sentiment"] = df["sentiment"].apply(
        lambda s: f"{SENTIMENT_EMOJI.get(s, '')} {s}"
    )

    df.columns = [c.replace("_", " ").title() for c in df.columns]

    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True,
        column_config={
            "Text Preview": st.column_config.TextColumn(width="large"),
            "Sentiment": st.column_config.TextColumn(width="medium"),
        },
    )
