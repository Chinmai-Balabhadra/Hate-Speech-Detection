"""
Streamlit interface for the hate speech detection model.
"""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

APP_DIR = Path(__file__).resolve().parent
BASE_DIR = APP_DIR.parent
sys.path.insert(0, str(BASE_DIR))

from predict import COLOR_MAP, MODEL_ALIASES, predict, predict_batch  # noqa: E402

st.set_page_config(page_title="Hate Speech Detection", layout="wide")

st.markdown(
    """
    <style>
    html, body, [class*="css"] { font-family: Inter, system-ui, sans-serif; }
    .block-container { padding-top: 2rem; }
    .header { background:#ffffff; border:1px solid #dbe3ef; border-radius:8px; padding:1.4rem 1.6rem; box-shadow:0 18px 45px rgba(15,23,42,.08); }
    .header h1 { margin:0; font-size:2rem; color:#111827; }
    .header p { margin:.35rem 0 0; color:#64748b; }
    .result { border:1px solid #dbe3ef; border-radius:8px; padding:1rem 1.2rem; background:#fff; }
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="header">
      <h1>Hate Speech Detection</h1>
      <p>Three-class NLP classifier with calibrated confidence scoring.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

with st.sidebar:
    st.subheader("Settings")
    model_choice = st.selectbox("Model", list(MODEL_ALIASES.keys()), index=list(MODEL_ALIASES.keys()).index("best_model"))
    results_path = BASE_DIR / "models" / "results.json"
    if results_path.exists():
        with open(results_path, encoding="utf-8") as f:
            results_data = json.load(f)
        st.caption(f"Selected during training: {results_data.get('best_model', 'N/A')}")
    else:
        st.info("Run python train_model.py before using the app.")

tab_single, tab_batch, tab_dash = st.tabs(["Single Prediction", "Batch Analysis", "Model Dashboard"])

with tab_single:
    examples = {
        "Normal Speech": "I love spending time with my family on weekends.",
        "Offensive Language": "You are such a complete idiot and nobody likes you.",
        "Hate Speech": "All immigrants should be deported immediately, they are vermin.",
    }
    col_main, col_examples = st.columns([2, 1])
    with col_examples:
        st.subheader("Examples")
        for label, sample in examples.items():
            if st.button(label, width="stretch"):
                st.session_state["single_text"] = sample
    with col_main:
        user_input = st.text_area("Text", value=st.session_state.get("single_text", ""), height=170, max_chars=5000)
        if st.button("Analyze", type="primary", width="stretch"):
            if not user_input.strip():
                st.warning("Please enter text first.")
            else:
                result = predict(user_input, model_choice)
                st.markdown(
                    f"<div class='result'><h2 style='color:{result['color']};margin:0'>{result['label']}</h2>"
                    f"<p>{result['confidence']*100:.1f}% confidence · {result['confidence_level']}</p>"
                    f"<p>{result['explanation']}</p></div>",
                    unsafe_allow_html=True,
                )
                proba = result["probabilities"]
                fig = go.Figure(go.Bar(
                    x=list(proba.keys()),
                    y=[v * 100 for v in proba.values()],
                    marker_color=[COLOR_MAP[k] for k in proba],
                    text=[f"{v*100:.1f}%" for v in proba.values()],
                    textposition="outside",
                ))
                fig.update_layout(height=320, yaxis_range=[0, 110], yaxis_title="Probability (%)", plot_bgcolor="white", paper_bgcolor="white")
                st.plotly_chart(fig, width="stretch")
                with st.expander("NLP trace"):
                    st.write("Original:", result["text"])
                    st.write("Cleaned:", result["cleaned_text"])
                    st.write("Confidence:", result["confidence_description"])

with tab_batch:
    batch_input = st.text_area("One text per line", height=180)
    uploaded = st.file_uploader("Or upload CSV with a text column", type=["csv"])
    texts: list[str] = []
    if uploaded is not None:
        df_upload = pd.read_csv(uploaded)
        if "text" in df_upload.columns:
            texts = [str(x).strip() for x in df_upload["text"].dropna().tolist() if str(x).strip()]
        else:
            st.error("CSV must include a text column.")
    elif batch_input.strip():
        texts = [line.strip() for line in batch_input.splitlines() if line.strip()]
    if st.button("Analyze Batch", type="primary"):
        if not texts:
            st.warning("Provide at least one text.")
        else:
            rows = predict_batch(texts[:200], model_choice)
            df = pd.DataFrame(rows)
            st.dataframe(df[["text", "label", "confidence", "confidence_level"]], width="stretch", hide_index=True)
            counts = df["label"].value_counts().reset_index()
            counts.columns = ["Label", "Count"]
            st.plotly_chart(px.pie(counts, names="Label", values="Count", color="Label", color_discrete_map=COLOR_MAP), width="stretch")
            st.download_button("Download CSV", df.to_csv(index=False), "batch_predictions.csv", "text/csv")

with tab_dash:
    results_path = BASE_DIR / "models" / "results.json"
    if results_path.exists():
        with open(results_path, encoding="utf-8") as f:
            rd = json.load(f)
        rows = []
        for name, metrics in rd["models"].items():
            rows.append({
                "Model": name,
                "Accuracy": metrics.get("accuracy"),
                "Balanced Accuracy": metrics.get("balanced_accuracy"),
                "Macro F1": metrics.get("f1_macro"),
                "Weighted F1": metrics.get("f1_weighted"),
                "ROC-AUC": metrics.get("roc_auc_ovr_weighted"),
            })
        st.dataframe(pd.DataFrame(rows), width="stretch", hide_index=True)
    for image in ["model_comparison.png", "class_distribution.png", "wordclouds_combined.png", "svm_cm.png"]:
        path = BASE_DIR / "static" / image
        if path.exists():
            st.image(str(path), width="stretch")
