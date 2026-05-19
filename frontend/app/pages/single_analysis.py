import streamlit as st
import requests
import os
from components.charts import sentiment_gauge, score_bar_chart, score_donut_chart
from components.history import add_to_history, render_history

BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:8000")

SENTIMENT_COLORS = {
    "POSITIVE": "#2ECC71",
    "NEGATIVE": "#E74C3C",
    "NEUTRAL": "#3498DB",
    "MIXED": "#F39C12",
}

SENTIMENT_EMOJI = {
    "POSITIVE": "😊",
    "NEGATIVE": "😞",
    "NEUTRAL": "😐",
    "MIXED": "🤔",
}

LANGUAGE_OPTIONS = {
    "English": "en",
    "Spanish": "es",
    "French": "fr",
    "German": "de",
    "Italian": "it",
    "Portuguese": "pt",
    "Japanese": "ja",
    "Chinese (Simplified)": "zh",
    "Korean": "ko",
    "Arabic": "ar",
    "Hindi": "hi",
}

EXAMPLE_TEXTS = [
    "This product is absolutely amazing! Best purchase I've made all year.",
    "Terrible experience. The item arrived broken and support was unhelpful.",
    "The package arrived on time. It does what it's supposed to do.",
    "I love some features but the battery life is disappointing.",
]


def render():
    st.markdown('<div class="main-title">🧠 Sentiment Analyzer</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="subtitle">Powered by Amazon Comprehend — no ML training required</div>',
        unsafe_allow_html=True,
    )

    # Input section
    col_input, col_config = st.columns([3, 1])

    with col_config:
        st.markdown("#### Settings")
        lang_label = st.selectbox("Language", list(LANGUAGE_OPTIONS.keys()), index=0)
        language_code = LANGUAGE_OPTIONS[lang_label]

        st.markdown("#### Quick Examples")
        for i, ex in enumerate(EXAMPLE_TEXTS):
            if st.button(f"Example {i+1}", key=f"ex_{i}", use_container_width=True):
                st.session_state["example_text"] = ex

    with col_input:
        st.markdown("#### Input Text")
        default_text = st.session_state.get("example_text", "")
        text_input = st.text_area(
            "Enter text to analyze",
            value=default_text,
            height=180,
            max_chars=5000,
            placeholder="Type or paste your text here... (product reviews, tweets, feedback, etc.)",
            label_visibility="collapsed",
        )
        char_count = len(text_input)
        st.caption(f"{char_count}/5000 characters")

        analyze_btn = st.button("Analyze Sentiment →", use_container_width=True)

    # Analysis
    if analyze_btn:
        if not text_input.strip():
            st.warning("Please enter some text to analyze.")
            return

        with st.spinner("Calling Amazon Comprehend..."):
            try:
                response = requests.post(
                    f"{BACKEND_URL}/api/v1/analyze",
                    json={"text": text_input, "language_code": language_code},
                    timeout=15,
                )
                response.raise_for_status()
                data = response.json()
            except requests.exceptions.ConnectionError:
                st.error("❌ Cannot connect to backend. Is it running?")
                return
            except requests.exceptions.HTTPError as e:
                detail = response.json().get("detail", str(e))
                st.error(f"❌ API Error: {detail}")
                return
            except Exception as e:
                st.error(f"❌ Unexpected error: {str(e)}")
                return

        sentiment = data["sentiment"]
        scores = data["scores"]
        dominant = data["dominant_score"]
        color = SENTIMENT_COLORS.get(sentiment, "#888")
        emoji = SENTIMENT_EMOJI.get(sentiment, "")

        # Result header
        st.divider()
        st.markdown(
            f"""
            <div style="background:#1a1a2e; border-left: 5px solid {color}; padding: 1rem 1.5rem;
                        border-radius: 8px; margin-bottom: 1.5rem;">
                <span style="font-size:2rem">{emoji}</span>
                <span style="font-family:'Space Mono',monospace; font-size:1.6rem;
                             font-weight:700; color:{color}; margin-left:0.5rem;">
                    {sentiment}
                </span>
                <span style="color:#888; font-size:0.95rem; margin-left:1rem;">
                    {dominant*100:.1f}% confidence
                </span>
            </div>
            """,
            unsafe_allow_html=True,
        )

        # Charts row
        c1, c2, c3 = st.columns(3)
        with c1:
            st.plotly_chart(sentiment_gauge(sentiment, dominant), use_container_width=True)
        with c2:
            st.plotly_chart(score_bar_chart(scores), use_container_width=True)
        with c3:
            st.plotly_chart(score_donut_chart(scores), use_container_width=True)

        # Raw scores
        with st.expander("📊 Raw Score Details"):
            cols = st.columns(4)
            score_map = {
                "Positive": ("🟢", scores.get("positive", 0)),
                "Negative": ("🔴", scores.get("negative", 0)),
                "Neutral": ("🔵", scores.get("neutral", 0)),
                "Mixed": ("🟡", scores.get("mixed", 0)),
            }
            for col, (label, (icon, val)) in zip(cols, score_map.items()):
                with col:
                    st.metric(f"{icon} {label}", f"{val*100:.2f}%")

        # Save to history
        add_to_history(text_input, sentiment, dominant, scores)

    # History section
    st.divider()
    render_history()
