import streamlit as st


def render_hero():
    st.markdown(
        "<div style='padding:18px 22px;border-radius:16px;"
        "background:linear-gradient(135deg,rgba(74,158,255,.18),rgba(19,194,194,.08));"
        "border:1px solid rgba(255,255,255,.08);margin-bottom:18px;'>"
        "<div style='font-size:12px;letter-spacing:.12em;color:#13C2C2;text-transform:uppercase;'>"
        "AI-powered financial analysis · India</div>"
        "<div style='font-size:30px;font-weight:600;margin:6px 0;color:#E8EAED;'>Annual Report Analyzer</div>"
        "<div style='color:rgba(255,255,255,.7);font-size:15px;'>Upload Indian annual report PDFs to extract "
        "key Ind AS figures in ₹ crore and lakh, run consistency checks, search any line item, compare "
        "companies, and generate an AI analyst note.</div>"
        "</div>",
        unsafe_allow_html=True,
    )