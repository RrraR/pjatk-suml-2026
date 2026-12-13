"""Streamlit entrypoint for the Support Ticket Triage Assistant."""

import sys
from pathlib import Path

import streamlit as st

# Ensure src/ is importable when running `streamlit run app/main.py` directly
ROOT_DIR = Path(__file__).resolve().parent.parent
SRC_DIR = ROOT_DIR / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from app.config import APP_TITLE
from triage.predict import predict_ticket
from triage.replies import draft_reply

st.set_page_config(page_title=APP_TITLE, page_icon="🎫", layout="wide")
st.title(APP_TITLE)

triage_tab, monitoring_tab, about_tab = st.tabs(["Triage", "Monitoring", "About"])

with triage_tab:
    ticket_text = st.text_area(
        "Customer support message",
        placeholder="Paste a support ticket here...",
        height=150,
    )
    if st.button("Analyze ticket", type="primary"):
        if not ticket_text.strip():
            st.warning("Please enter a support message.")
        else:
            result = predict_ticket(ticket_text)
            col1, col2, col3 = st.columns(3)
            col1.metric("Category", result.category)
            col2.metric("Urgency", result.urgency)
            col3.metric("Confidence", f"{result.confidence:.0%}")
            st.subheader("Suggested Draft Reply")
            st.info(draft_reply(result.category))

with monitoring_tab:
    st.info("Monitoring dashboard placeholder — will read from prediction logs.")

with about_tab:
    st.markdown(
        "SUML MLOps project: containerized Streamlit app deployed on Azure Container Apps "
        "with Terraform and GitHub Actions."
    )
