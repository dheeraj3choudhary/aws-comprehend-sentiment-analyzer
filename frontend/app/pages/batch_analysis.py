import streamlit as st
import requests
import os
import pandas as pd
import io
from components.charts import batch_sentiment_bar, batch_score_heatmap

BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:8000")

SENTIMENT_COLORS = {
    "POSITIVE": "#2ECC71",
    "NEGATIVE": "#E74C3C",
    "NEUTRAL": "#3498DB",
    "MIXED": "#F39C12",
}

SENTIMENT_EMOJI = {
    "POSITIVE": "🟢",
    "NEGATIVE": "🔴",
    "NEUTRAL": "🔵",
    "MIXED": "🟡",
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

SAMPLE_CSV = """text
This laptop is incredible, super fast and the battery lasts all day!
Very disappointed with the quality. It broke after one week.
The package arrived as expected. Nothing special, does the job.
I love the design but the software is a bit buggy.
Outstanding customer service! They resolved my issue in minutes.
Average product, not worth the premium price tag.
Absolutely love it, would recommend to everyone!
The item was damaged on arrival. Very frustrating experience.
"""


def render():
    st.markdown('<div class="main-title">📦 Batch Sentiment Analysis</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="subtitle">Analyze up to 25 texts at once via CSV upload or manual entry</div>',
        unsafe_allow_html=True,
    )

    tab_csv, tab_manual = st.tabs(["📂 CSV Upload", "✏️ Manual Entry"])

    # --- CSV Upload Tab ---
    with tab_csv:
        col_upload, col_sample = st.columns([2, 1])

        with col_sample:
            st.markdown("#### Sample CSV Format")
            st.code("text\nGreat product!\nTerrible service.\nIt was okay.", language="csv")
            st.download_button(
                "⬇️ Download Sample CSV",
                data=SAMPLE_CSV,
                file_name="sample_reviews.csv",
                mime="text/csv",
                use_container_width=True,
            )

        with col_upload:
            st.markdown("#### Upload Your CSV")
            st.markdown("CSV must contain a **`text`** column. Max 25 rows processed.")

            lang_label = st.selectbox("Language", list(LANGUAGE_OPTIONS.keys()), key="csv_lang")
            language_code = LANGUAGE_OPTIONS[lang_label]

            uploaded_file = st.file_uploader("Choose a CSV file", type=["csv"], label_visibility="collapsed")

            if uploaded_file:
                try:
                    preview_df = pd.read_csv(uploaded_file)
                    uploaded_file.seek(0)
                    st.success(f"✅ Loaded {len(preview_df)} rows")
                    with st.expander("Preview CSV"):
                        st.dataframe(preview_df.head(5), use_container_width=True)
                except Exception:
                    st.error("Could not read CSV. Ensure it's a valid CSV file.")

                if st.button("Analyze CSV →", use_container_width=True, key="csv_btn"):
                    _run_csv_analysis(uploaded_file, language_code)

    # --- Manual Entry Tab ---
    with tab_manual:
        st.markdown("#### Enter Texts (one per line, max 25)")

        lang_label_m = st.selectbox("Language", list(LANGUAGE_OPTIONS.keys()), key="manual_lang")
        language_code_m = LANGUAGE_OPTIONS[lang_label_m]

        manual_text = st.text_area(
            "Texts",
            height=220,
            placeholder="Great product!\nTerrible service.\nIt was okay.\n...",
            label_visibility="collapsed",
        )

        lines = [l.strip() for l in manual_text.splitlines() if l.strip()]
        st.caption(f"{len(lines)}/25 texts entered")

        if st.button("Analyze Batch →", use_container_width=True, key="manual_btn"):
            if not lines:
                st.warning("Please enter at least one text.")
            elif len(lines) > 25:
                st.warning("Maximum 25 texts allowed. Only first 25 will be processed.")
                _run_batch_analysis(lines[:25], language_code_m)
            else:
                _run_batch_analysis(lines, language_code_m)


def _run_csv_analysis(uploaded_file, language_code: str):
    with st.spinner("Uploading and analyzing..."):
        try:
            response = requests.post(
                f"{BACKEND_URL}/api/v1/analyze-csv",
                files={"file": (uploaded_file.name, uploaded_file, "text/csv")},
                params={"language_code": language_code},
                timeout=30,
            )
            response.raise_for_status()
            _render_results(response.json())
        except requests.exceptions.ConnectionError:
            st.error("❌ Cannot connect to backend.")
        except requests.exceptions.HTTPError as e:
            st.error(f"❌ API Error: {response.json().get('detail', str(e))}")
        except Exception as e:
            st.error(f"❌ Error: {str(e)}")


def _run_batch_analysis(texts: list, language_code: str):
    with st.spinner("Analyzing batch..."):
        try:
            response = requests.post(
                f"{BACKEND_URL}/api/v1/batch-analyze",
                json={"texts": texts, "language_code": language_code},
                timeout=30,
            )
            response.raise_for_status()
            _render_results(response.json())
        except requests.exceptions.ConnectionError:
            st.error("❌ Cannot connect to backend.")
        except requests.exceptions.HTTPError as e:
            st.error(f"❌ API Error: {response.json().get('detail', str(e))}")
        except Exception as e:
            st.error(f"❌ Error: {str(e)}")


def _render_results(data: dict):
    results = data["results"]
    successful = data["successful"]
    failed = data["failed"]
    total = data["total"]

    st.divider()

    # Summary metrics
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Total", total)
    m2.metric("✅ Successful", successful)
    m3.metric("❌ Failed", failed)

    sentiments = [r["sentiment"] for r in results if r.get("sentiment")]
    if sentiments:
        most_common = max(set(sentiments), key=sentiments.count)
        m4.metric("Top Sentiment", f"{SENTIMENT_EMOJI.get(most_common,'')} {most_common}")

    # Charts
    if successful > 0:
        c1, c2 = st.columns(2)
        with c1:
            fig_bar = batch_sentiment_bar(results)
            if fig_bar:
                st.plotly_chart(fig_bar, use_container_width=True)
        with c2:
            fig_heat = batch_score_heatmap(results)
            if fig_heat:
                st.plotly_chart(fig_heat, use_container_width=True)

    # Results table
    st.markdown("#### Detailed Results")
    rows = []
    for r in results:
        if r.get("sentiment"):
            scores = r.get("scores", {})
            rows.append({
                "#": r["index"] + 1,
                "Text": r["text"][:80] + ("..." if len(r["text"]) > 80 else ""),
                "Sentiment": f"{SENTIMENT_EMOJI.get(r['sentiment'],'')} {r['sentiment']}",
                "Confidence": f"{r['dominant_score']*100:.1f}%",
                "Positive": f"{scores.get('positive',0)*100:.1f}%",
                "Negative": f"{scores.get('negative',0)*100:.1f}%",
                "Neutral": f"{scores.get('neutral',0)*100:.1f}%",
                "Mixed": f"{scores.get('mixed',0)*100:.1f}%",
            })
        else:
            rows.append({
                "#": r["index"] + 1,
                "Text": r["text"][:80],
                "Sentiment": "❌ ERROR",
                "Confidence": "—",
                "Positive": "—",
                "Negative": "—",
                "Neutral": "—",
                "Mixed": "—",
            })

    df = pd.DataFrame(rows)
    st.dataframe(df, use_container_width=True, hide_index=True)

    # Download results
    csv_out = df.to_csv(index=False)
    st.download_button(
        "⬇️ Download Results CSV",
        data=csv_out,
        file_name="sentiment_results.csv",
        mime="text/csv",
    )
