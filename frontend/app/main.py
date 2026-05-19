import streamlit as st

st.set_page_config(
    page_title="AWS Comprehend Sentiment Analyzer",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Custom CSS
st.markdown(
    """
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Space+Mono:wght@400;700&family=DM+Sans:wght@300;400;500;600&display=swap');

        html, body, [class*="css"] {
            font-family: 'DM Sans', sans-serif;
        }

        .main-title {
            font-family: 'Space Mono', monospace;
            font-size: 2.2rem;
            font-weight: 700;
            letter-spacing: -1px;
            color: #FF6B35;
        }

        .subtitle {
            font-size: 1rem;
            color: #888;
            margin-top: -0.5rem;
            margin-bottom: 2rem;
        }

        .sentiment-badge {
            display: inline-block;
            padding: 0.3rem 0.9rem;
            border-radius: 20px;
            font-weight: 600;
            font-size: 0.95rem;
            letter-spacing: 0.5px;
        }

        .stButton>button {
            background-color: #FF6B35;
            color: white;
            border: none;
            border-radius: 6px;
            padding: 0.5rem 2rem;
            font-family: 'Space Mono', monospace;
            font-weight: 700;
            letter-spacing: 0.5px;
            transition: background 0.2s;
        }

        .stButton>button:hover {
            background-color: #e55a26;
            color: white;
        }

        .metric-card {
            background: #1a1a2e;
            border-radius: 12px;
            padding: 1.2rem;
            text-align: center;
            border: 1px solid #2a2a4a;
        }

        [data-testid="stSidebar"] {
            background-color: #0f0f1a;
        }

        [data-testid="stSidebar"] * {
            color: #ddd !important;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

# Sidebar navigation
with st.sidebar:
    st.markdown("## 🧠 Sentiment Analyzer")
    st.markdown("*Powered by Amazon Comprehend*")
    st.divider()

    page = st.radio(
        "Navigate",
        ["Single Analysis", "Batch Analysis"],
        label_visibility="collapsed",
    )

    st.divider()
    st.markdown("**Supported Languages**")
    st.markdown("en · es · fr · de · it · pt · ja · zh · ko · ar · hi")
    st.divider()
    st.markdown(
        "<small>Uses AWS Comprehend API.<br/>Free tier: 50K units/month.</small>",
        unsafe_allow_html=True,
    )

# Route to page
if page == "Single Analysis":
    from pages.single_analysis import render
    render()
elif page == "Batch Analysis":
    from pages.batch_analysis import render
    render()
