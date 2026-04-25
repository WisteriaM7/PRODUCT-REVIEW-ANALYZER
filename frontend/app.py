import streamlit as st
import pandas as pd
import requests
import io
import time

st.set_page_config(
    page_title="Acme Review Analyzer",
    page_icon="🛒",
    layout="wide"
)

SENTIMENT_COLORS = {
    "Positive": "🟢",
    "Neutral":  "🟡",
    "Negative": "🔴",
}

st.title("🛒 Acme Product Review Intelligence Dashboard")
st.markdown("Powered by **Mistral via Ollama** · FastAPI backend · Streamlit frontend")
st.divider()

# Sidebar
with st.sidebar:
    st.header("⚙️ Settings")
    batch_delay = st.slider(
        "Delay between reviews (seconds)",
        min_value=0.0, max_value=3.0, value=0.5, step=0.5,
        help="Adds a small pause between API calls to avoid overloading Ollama."
    )
    st.divider()
    st.subheader("📂 Sample Data")
    st.markdown("Don't have a CSV? Use the sample file included in `data/sample_reviews.csv`.")
    st.divider()
    st.markdown("**Required CSV columns:**")
    st.code("product_id, product_name, review_text")

# File upload
uploaded_file = st.file_uploader(
    "Upload a CSV file with product reviews:",
    type=["csv"],
    help="Must include columns: product_name, review_text"
)

if uploaded_file is not None:
    try:
        df = pd.read_csv(uploaded_file)
    except Exception as e:
        st.error(f"❌ Could not read CSV: {e}")
        st.stop()

    required_cols = {"product_name", "review_text"}
    if not required_cols.issubset(df.columns):
        st.error(f"❌ CSV must contain columns: {', '.join(required_cols)}")
        st.stop()

    st.success(f"✅ Loaded **{len(df)} reviews** from `{uploaded_file.name}`")

    with st.expander("👀 Preview uploaded data"):
        st.dataframe(df, use_container_width=True)

    st.divider()

    if st.button("🚀 Analyze All Reviews", type="primary", use_container_width=True):
        results = []
        errors = []

        progress_bar = st.progress(0, text="Starting analysis...")
        status_box = st.empty()
        total = len(df)

        for i, (_, row) in enumerate(df.iterrows()):
            review_text = str(row["review_text"])
            product_name = str(row.get("product_name", "Unknown"))

            status_box.markdown(f"Analyzing review **{i + 1} / {total}** — *{product_name}*")

            try:
                response = requests.post(
                    "http://localhost:8000/analyze/",
                    data={"text": review_text},
                    timeout=180
                )

                if response.status_code == 200:
                    data = response.json()
                    results.append({
                        "Product": product_name,
                        "Review": review_text,
                        "Sentiment": data.get("sentiment", "—"),
                        "Topic": data.get("topic", "—"),
                        "Summary": data.get("summary", "—"),
                    })
                else:
                    errors.append(f"Review {i + 1}: HTTP {response.status_code}")
                    results.append({
                        "Product": product_name,
                        "Review": review_text,
                        "Sentiment": "Error",
                        "Topic": "Error",
                        "Summary": "Analysis failed.",
                    })

            except requests.exceptions.ConnectionError:
                st.error("❌ Cannot reach the backend. Run `uvicorn backend.main:app --reload`.")
                st.stop()
            except Exception as e:
                errors.append(f"Review {i + 1}: {str(e)}")

            progress_bar.progress((i + 1) / total, text=f"Analyzed {i + 1} / {total} reviews")
            if batch_delay > 0:
                time.sleep(batch_delay)

        status_box.empty()
        progress_bar.empty()

        if errors:
            with st.expander(f"⚠️ {len(errors)} error(s) during analysis"):
                for err in errors:
                    st.warning(err)

        result_df = pd.DataFrame(results)

        st.success(f"✅ Analysis complete — {len(result_df)} reviews processed!")
        st.divider()

        # ── KPI Metrics ──────────────────────────────────────────
        st.subheader("📊 Overview Metrics")
        counts = result_df["Sentiment"].value_counts()
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Total Reviews", len(result_df))
        col2.metric("🟢 Positive", counts.get("Positive", 0))
        col3.metric("🟡 Neutral",  counts.get("Neutral", 0))
        col4.metric("🔴 Negative", counts.get("Negative", 0))

        st.divider()

        # ── Charts ───────────────────────────────────────────────
        chart_col1, chart_col2 = st.columns(2)

        with chart_col1:
            st.subheader("Sentiment Distribution")
            sentiment_counts = result_df["Sentiment"].value_counts().reset_index()
            sentiment_counts.columns = ["Sentiment", "Count"]
            st.bar_chart(sentiment_counts.set_index("Sentiment"))

        with chart_col2:
            st.subheader("Top Topics")
            topic_counts = result_df["Topic"].value_counts().head(8).reset_index()
            topic_counts.columns = ["Topic", "Count"]
            st.bar_chart(topic_counts.set_index("Topic"))

        st.divider()

        # ── Results Table ─────────────────────────────────────────
        st.subheader("📋 Full Analysis Results")

        # Sentiment filter
        filter_sentiment = st.multiselect(
            "Filter by Sentiment:",
            options=["Positive", "Neutral", "Negative"],
            default=["Positive", "Neutral", "Negative"]
        )
        filtered_df = result_df[result_df["Sentiment"].isin(filter_sentiment)]
        st.dataframe(filtered_df, use_container_width=True, height=400)

        st.divider()

        # ── Download ──────────────────────────────────────────────
        csv_output = result_df.to_csv(index=False).encode("utf-8")
        st.download_button(
            label="⬇️ Download Full Results as CSV",
            data=csv_output,
            file_name="acme_review_insights.csv",
            mime="text/csv",
            use_container_width=True
        )

else:
    st.info("👆 Upload a CSV file to get started. Use `data/sample_reviews.csv` to try it out.")

st.divider()
st.caption(
    "Ensure Ollama is running (`ollama serve`), Mistral is pulled (`ollama pull mistral`), "
    "and the backend is active (`uvicorn backend.main:app --reload`)."
)
