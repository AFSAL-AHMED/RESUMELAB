"""
Streamlit Admin Dashboard for PEP Certificate Management.

Run: streamlit run pep_certificate/cert_dashboard.py
"""
import sys
import os
import json
import subprocess
from pathlib import Path

import streamlit as st
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from pep_certificate.sheet_reader import get_all_students
from pep_certificate.config import OUTPUT_DIR, PROGRAM_NAME, VERIFICATION_FILE

# ── Page config ────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="PEP Certificate Dashboard",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ── CSS ────────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
    .main { background: #0f1117; }
    .block-container { padding-top: 1.5rem; }
    .metric-label { font-size: 13px !important; }
    .stDataFrame { border-radius: 10px; overflow: hidden; }
    .cert-card {
        background: #1e2130;
        border-radius: 10px;
        padding: 12px 16px;
        margin: 6px 0;
        border-left: 4px solid #C9A84C;
        font-size: 14px;
    }
    h1 { color: #C9A84C !important; }
</style>
""", unsafe_allow_html=True)

# ── Header ─────────────────────────────────────────────────────────────────────
st.title("🎓 PEP Certificate Dashboard")
st.caption(PROGRAM_NAME)
st.divider()

# ── Load data ──────────────────────────────────────────────────────────────────
@st.cache_data(ttl=30)
def load_data():
    return get_all_students()

with st.spinner("Loading student data from Google Sheet..."):
    try:
        df = load_data()
    except Exception as e:
        st.error(f"❌ Could not read Google Sheet: {e}")
        st.info("Make sure the service account has Editor access to the sheet.")
        st.stop()

if df.empty:
    st.warning("No responses found in the Google Sheet yet.")
    st.stop()

# ── Stats ──────────────────────────────────────────────────────────────────────
total     = len(df)
approved  = df["cert_type"].astype(str).str.strip().ne("").sum() if "cert_type" in df.columns else 0
sent      = df["status"].astype(str).str.contains("Certificate Sent").sum() if "status" in df.columns else 0
pending   = approved - sent

col1, col2, col3, col4 = st.columns(4)
col1.metric("📋 Total Students",     total)
col2.metric("✅ Mentor Approved",    approved)
col3.metric("📧 Certificates Sent",  sent)
col4.metric("⏳ Pending",            pending)

st.divider()

# ── Student Table ──────────────────────────────────────────────────────────────
st.subheader("📋 Student Records")

display_cols = [c for c in ["name", "email", "dept", "reg_no",
                              "cert_type", "mentor_feedback",
                              "cert_id", "status"]
                if c in df.columns]

filter_opt = st.selectbox(
    "Filter",
    ["All", "Pending (Approved, Not Sent)", "Sent", "Not Yet Approved"],
    key="filter"
)

fdf = df.copy()
if filter_opt == "Pending (Approved, Not Sent)":
    fdf = fdf[fdf["cert_type"].astype(str).str.strip().ne("") &
              ~fdf["status"].astype(str).str.contains("Certificate Sent", na=False)]
elif filter_opt == "Sent":
    fdf = fdf[fdf["status"].astype(str).str.contains("Certificate Sent", na=False)]
elif filter_opt == "Not Yet Approved":
    fdf = fdf[fdf["cert_type"].astype(str).str.strip().eq("")]

st.dataframe(fdf[display_cols], use_container_width=True, hide_index=True)

st.divider()

# ── Actions ────────────────────────────────────────────────────────────────────
st.subheader("⚙️ Actions")
col_a, col_b, col_c = st.columns(3)

PIPELINE_CMD = [sys.executable, "-m", "pep_certificate.cert_pipeline"]
CWD = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

with col_a:
    if st.button("🚀 Generate & Send All Pending", type="primary",
                 use_container_width=True):
        with st.spinner("Running pipeline... this may take a few minutes"):
            result = subprocess.run(PIPELINE_CMD, capture_output=True,
                                    text=True, cwd=CWD)
        st.success("Pipeline finished!")
        st.code(result.stdout + ("\n" + result.stderr if result.stderr else ""))
        st.cache_data.clear()
        st.rerun()

with col_b:
    if st.button("🔍 Dry Run (Preview)", use_container_width=True):
        with st.spinner("Running dry run..."):
            result = subprocess.run(PIPELINE_CMD + ["--dry-run"],
                                    capture_output=True, text=True, cwd=CWD)
        st.code(result.stdout)

with col_c:
    if st.button("🔄 Refresh Data", use_container_width=True):
        st.cache_data.clear()
        st.rerun()

st.divider()

# ── Generated Certificates ─────────────────────────────────────────────────────
st.subheader("📁 Generated Certificates")
if OUTPUT_DIR.exists():
    pdf_files = sorted(OUTPUT_DIR.glob("*.pdf"), reverse=True)
    if pdf_files:
        for f in pdf_files:
            size_kb = round(f.stat().st_size / 1024, 1)
            st.markdown(
                f'<div class="cert-card">📄 <b>{f.name}</b> &nbsp; '
                f'<span style="color:#888">{size_kb} KB</span></div>',
                unsafe_allow_html=True
            )
    else:
        st.info("No certificates generated yet.")
else:
    st.info("Output directory not created yet.")

# ── Verification Data ──────────────────────────────────────────────────────────
st.divider()
st.subheader("🔐 Verification Registry")
if VERIFICATION_FILE.exists():
    with open(VERIFICATION_FILE) as f:
        vdata = json.load(f)
    if vdata:
        vdf = pd.DataFrame(vdata).T.reset_index()
        vdf.columns = ["cert_id"] + list(vdf.columns[1:])
        st.dataframe(vdf, use_container_width=True, hide_index=True)
    else:
        st.info("No certificates issued yet.")
else:
    st.info("Verification file not created yet.")
