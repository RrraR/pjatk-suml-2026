"""Streamlit entrypoint for the Support Ticket Triage Assistant."""

import json
import sys
from pathlib import Path

import streamlit as st

ROOT_DIR = Path(__file__).resolve().parent.parent
SRC_DIR = ROOT_DIR / "src"
for path in (SRC_DIR, ROOT_DIR):
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))

from app.config import (
    APP_TITLE,
    AZURE_STORAGE_ACCOUNT_URL,
    LOW_CONFIDENCE_THRESHOLD,
    MAX_TICKET_CHARS,
    METRICS_PATH,
)
from triage.logging_store import load_predictions, log_prediction
from triage.predict import predict_ticket
from triage.replies import draft_reply

EXAMPLE_TICKETS: dict[str, str] = {
    "Billing issue": (
        "My latest invoice shows a duplicate charge for my monthly subscription. "                                                                                                                                                                                                                           
        "Please review my billing statement and issue a refund."
    ),
    "Service outage": (
        "Our production dashboard and API have been returning 503 errors for the past "                                                                                                                                                                                                                      
        "20 minutes. Multiple team members are completely blocked."
    ),
    "Return request": (
        "I received a damaged monitor yesterday and would like to return it for a "                                                                                                                                                                                                                          
        "replacement under warranty."
    ),
    "IT access": (
        "I cannot connect to the corporate VPN after resetting my laptop password "                                                                                                                                                                                                                          
        "this morning and need access restored."
    ),
}


@st.cache_data
def _load_metrics(metric_path_str: str) -> dict | None:
    path = Path(metric_path_str)
    if not path.exists():
        return None
    return json.loads(path.read_text(encoding="utf-8"))


st.set_page_config(page_title=APP_TITLE, page_icon="🎫", layout="wide")
st.title(APP_TITLE)

triage_tab, monitoring_tab, about_tab = st.tabs(["Triage", "Monitoring", "About"])

with triage_tab:
    st.caption("Try an example ticket or paste your own message below:")
    example_cols = st.columns(len(EXAMPLE_TICKETS))
    for col, (label, sample_text) in zip(example_cols, EXAMPLE_TICKETS.items(), strict=True):
        if col.button(label, use_container_width=True):
            st.session_state["ticket_text"] = sample_text

    ticket_text = st.text_area(
        "Customer support message",
        key="ticket_text",
        placeholder="Paste a support ticket here...",
        max_chars=MAX_TICKET_CHARS,
        height=150,
    )

    if st.button("Analyze ticket", type="primary"):
        if not ticket_text.strip():
            st.warning("Please enter a support message.")
        else:
            result = predict_ticket(ticket_text)
            is_low_conf = result.confidence < LOW_CONFIDENCE_THRESHOLD

            col1, col2, col3 = st.columns(3)
            col1.metric("Category", result.category)
            col2.metric("Urgency", f"{result.urgency.title()} ({result.urgency_confidence:.0%})")
            col3.metric("Category Confidence", f"{result.confidence:.0%}")

            if is_low_conf:
                st.warning(
                    f"Low category confidence ({result.confidence:.0%} < "
                    f"{LOW_CONFIDENCE_THRESHOLD:.0%}). Using the General Inquiry reply "
                    "template and flagging for human review."
                )
                reply_text = draft_reply("general inquiry")
            else:
                reply_text = draft_reply(result.category)

            st.subheader("Suggested Draft Reply")
            st.text_area(
                "Edit before sending",
                value=reply_text,
                height=130,
                label_visibility="collapsed",
            )

            logged = log_prediction(
                ticket_text,
                result,
                account_url=AZURE_STORAGE_ACCOUNT_URL,
                confidence_threshold=LOW_CONFIDENCE_THRESHOLD,
            )
            backend = "Azure Table Storage" if AZURE_STORAGE_ACCOUNT_URL else "local log"
            if logged:
                st.caption(f"Prediction logged to {backend}.")
            else:
                st.warning("Prediction completed, but logging failed.")


with monitoring_tab:
    recent = load_predictions(account_url=AZURE_STORAGE_ACCOUNT_URL, limit=50)
    if not recent:
        st.info("No predictions logged yet. Analyze a ticket in the Triage tab to create logs.")
    else:
        st.metric("Recent Logged Predictions", len(recent))
        st.dataframe(recent, use_container_width=True)
        st.caption("Drift indicators and volume charts will be added in Step 7.")


with about_tab:
    st.markdown(
        "SUML MLOps project: containerized Streamlit app deployed on Azure Container Apps "
        "with Terraform and GitHub Actions."
    )
    metrics = _load_metrics(str(METRICS_PATH))
    if metrics:
        meta = metrics.get("metadata", {})
        cat = metrics.get("category", {})
        urg = metrics.get("urgency", {})
        st.subheader("Trained Model Summary")
        m1, m2, m3 = st.columns(3)
        m1.metric("Training Samples", f"{meta.get('n_train', 0):,}")
        m2.metric("Category Accuracy / F1", f"{cat.get('accuracy', 0):.1%} / {cat.get('macro_f1', 0):.1%}")
        m3.metric("Urgency Accuracy / F1", f"{urg.get('accuracy', 0):.1%} / {urg.get('macro_f1', 0):.1%}")
        st.caption(f"Trained at (UTC): {meta.get('trained_at_utc', 'unknown')}")
