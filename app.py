import re

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from openai import OpenAI

from hero_ui import render_hero
from indicators import (CRORE, LAKH, UNIT_CHOICES, analyze_lines, build_metrics,
                        read_pdf, run_checks)

st.set_page_config(page_title="Annual Report Analyzer · India", page_icon="📊", layout="wide")

BLUE, TEAL, EMERALD, VIOLET, AMBER, PINK, CORAL, SKY = (
    "#4F8CFF", "#2DD4BF", "#34D399", "#A78BFA", "#F59E0B", "#F472B6", "#FB7185", "#38BDF8")
PALETTE = [BLUE, TEAL, AMBER, PINK, VIOLET, EMERALD, CORAL, SKY]

APP_CSS = """
<style>
#MainMenu, footer, .stDeployButton, [data-testid="stToolbar"] {display: none !important;}
[data-testid="stHeader"] {background: transparent;}
.stApp {background:
  radial-gradient(1100px 500px at 8% -10%, rgba(79,140,255,.16), transparent 60%),
  radial-gradient(900px 480px at 100% 0%, rgba(167,139,250,.13), transparent 60%),
  radial-gradient(800px 500px at 50% 110%, rgba(45,212,191,.10), transparent 60%),
  #0A0E1A;}
.block-container {max-width: 1280px; padding-top: 1.2rem; padding-bottom: 3rem;}
html, body, [class*="css"] {font-family: "Segoe UI", -apple-system, BlinkMacSystemFont, "Helvetica Neue", Arial, sans-serif;}

.sec {display: flex; align-items: baseline; gap: 12px; margin: 2px 0 14px 0; padding-left: 12px;
  border-left: 4px solid; border-image: linear-gradient(180deg,#4F8CFF,#A78BFA) 1;}
.sec-t {font-size: 1.08rem; font-weight: 700; letter-spacing: -0.01em;
  background: linear-gradient(90deg,#E0EAFF,#C4B5FD 60%,#99F6E4); -webkit-background-clip: text;
  background-clip: text; color: transparent;}
.sec-s {font-size: .82rem; color: rgba(255,255,255,.55);}

.kpi-grid {display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 14px; margin: 6px 0 18px 0;}
.kpi {position: relative; overflow: hidden; padding: 18px 18px 16px 18px; border-radius: 16px;
  background: linear-gradient(150deg, color-mix(in srgb, var(--accent) 22%, transparent), rgba(255,255,255,.02) 70%);
  border: 1px solid color-mix(in srgb, var(--accent) 35%, transparent);
  box-shadow: 0 10px 30px -14px var(--accent);}
.kpi::after {content: ""; position: absolute; right: -30px; top: -30px; width: 110px; height: 110px; border-radius: 50%;
  background: radial-gradient(circle, color-mix(in srgb, var(--accent) 45%, transparent), transparent 70%);}
.kpi-label {font-size: .74rem; text-transform: uppercase; letter-spacing: .08em; color: var(--accent); font-weight: 600;}
.kpi-value {margin-top: 8px; font-size: 1.45rem; font-weight: 750; color: #FFFFFF; font-variant-numeric: tabular-nums;
  white-space: nowrap; overflow: hidden; text-overflow: ellipsis;}
.kpi-note {margin-top: 4px; font-size: .75rem; color: rgba(255,255,255,.6);}

.pill {display: inline-block; padding: 3px 11px; border-radius: 999px; font-size: .72rem; font-weight: 700;
  letter-spacing: .04em; margin-right: 10px; vertical-align: middle;}
.pill-ok {background: linear-gradient(90deg,rgba(52,211,153,.25),rgba(45,212,191,.18)); color: #6EE7B7;
  border: 1px solid rgba(52,211,153,.5);}
.pill-warn {background: linear-gradient(90deg,rgba(245,158,11,.25),rgba(251,191,36,.15)); color: #FCD34D;
  border: 1px solid rgba(245,158,11,.5);}
.pill-err {background: linear-gradient(90deg,rgba(251,113,133,.25),rgba(244,114,182,.15)); color: #FDA4AF;
  border: 1px solid rgba(251,113,133,.5);}
.check-row {padding: 9px 10px; margin: 4px 0; border-radius: 10px; background: rgba(255,255,255,.025);
  border: 1px solid rgba(255,255,255,.05); color: rgba(255,255,255,.88); font-size: .92rem;}

.banner {padding: 13px 18px; border-radius: 14px; margin: 4px 0 18px 0; font-size: .88rem; line-height: 1.6;
  background: linear-gradient(90deg, rgba(79,140,255,.16), rgba(167,139,250,.12), rgba(45,212,191,.10));
  border: 1px solid rgba(139,160,255,.35); color: rgba(255,255,255,.9);}
.banner b {color: #7DD3FC;}

section[data-testid="stSidebar"] {background: linear-gradient(180deg,#0F1530 0%,#0B1022 100%);
  border-right: 1px solid rgba(139,160,255,.15);}
.side-brand {display: flex; align-items: center; gap: 12px; padding: 4px 0 16px 0; margin-bottom: 8px;
  border-bottom: 1px solid rgba(139,160,255,.18);}
.side-logo {width: 38px; height: 38px; border-radius: 12px; display: flex; align-items: center; justify-content: center;
  background: linear-gradient(135deg,#4F8CFF,#A78BFA 55%,#2DD4BF); color: #fff; font-weight: 800; font-size: 1.05rem;
  box-shadow: 0 6px 18px -6px #A78BFA;}
.side-name {font-size: .98rem; font-weight: 700; color: #FFFFFF;}
.side-sub {font-size: .72rem; color: #7DD3FC;}
.side-group {font-size: .7rem; text-transform: uppercase; letter-spacing: .1em; font-weight: 700;
  margin: 16px 0 6px 0; background: linear-gradient(90deg,#7DD3FC,#C4B5FD); -webkit-background-clip: text;
  background-clip: text; color: transparent;}
.side-note {font-size: .72rem; color: rgba(255,255,255,.5); line-height: 1.55; margin-top: 14px;}

.stButton > button, .stDownloadButton > button {border-radius: 11px !important; font-weight: 600 !important;
  border: 1px solid rgba(139,160,255,.35) !important; color: #E0E7FF !important;
  background: rgba(79,140,255,.10) !important;}
.stButton > button:hover, .stDownloadButton > button:hover {border-color: #A78BFA !important; color: #FFFFFF !important;}
.stButton > button[kind="primary"] {background: linear-gradient(135deg,#4F8CFF,#A78BFA) !important; border: none !important;
  color: #FFFFFF !important; box-shadow: 0 8px 22px -8px #A78BFA;}
[data-testid="stFileUploaderDropzone"] {border-radius: 16px !important; border: 1.5px dashed #7C9CFF !important;
  background: linear-gradient(135deg, rgba(79,140,255,.08), rgba(167,139,250,.06)) !important;}
[data-baseweb="tab"][aria-selected="true"] {color: #7DD3FC !important;}
[data-baseweb="tab-highlight"] {background: linear-gradient(90deg,#4F8CFF,#2DD4BF) !important;}

.steps {display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 14px; margin: 8px 0 22px 0;}
.step {padding: 20px; border-radius: 16px; background: linear-gradient(160deg, color-mix(in srgb, var(--accent) 18%, transparent), rgba(255,255,255,.02));
  border: 1px solid color-mix(in srgb, var(--accent) 35%, transparent);}
.step-n {display: inline-block; font-size: .7rem; font-weight: 800; color: #0A0E1A; letter-spacing: .08em;
  background: var(--accent); padding: 3px 10px; border-radius: 999px;}
.step-t {margin-top: 10px; font-size: 1.02rem; font-weight: 700; color: #FFFFFF;}
.step-d {margin-top: 6px; font-size: .84rem; color: rgba(255,255,255,.65); line-height: 1.55;}
.hint {text-align: center; color: #A5B4FC; font-size: .85rem; margin: 4px 0 10px 0;}

.legal-footer {border-top: 1px solid rgba(139,160,255,.18); margin-top: 2rem; padding-top: 1rem;
  text-align: center; color: rgba(255,255,255,.5); font-size: .76rem; line-height: 1.6;}

@media (max-width: 900px) {
  .kpi-grid {grid-template-columns: repeat(2, minmax(0, 1fr));}
  .steps {grid-template-columns: 1fr;}
}
</style>
"""
st.markdown(APP_CSS, unsafe_allow_html=True)

render_hero()

PROVIDERS = {
    "OpenAI": {"base_url": "https://api.openai.com/v1", "model": "gpt-4o-mini"},
    "DeepSeek": {"base_url": "https://api.deepseek.com", "model": "deepseek-chat"},
    "Google Gemini": {"base_url": "https://generativelanguage.googleapis.com/v1beta/openai/",
                      "model": "gemini-2.0-flash"},
    "Mistral": {"base_url": "https://api.mistral.ai/v1", "model": "mistral-small-latest"},
}

DISPLAY_UNITS = {"₹ crore": (CRORE, "Cr"), "₹ lakh": (LAKH, "L"), "₹ rupees": (1.0, "")}

METRICS = [
    ("revenue", "Revenue from operations", "Profitability", "amt"),
    ("total_income", "Total income", "Profitability", "amt"),
    ("gross_profit", "Gross profit (derived)", "Profitability", "amt"),
    ("ebitda", "EBITDA (derived)", "Profitability", "amt"),
    ("pbt", "Profit before tax", "Profitability", "amt"),
    ("pat", "Profit after tax", "Profitability", "amt"),
    ("pat_attrib", "Profit attributable to owners", "Profitability", "amt"),
    ("eps", "Basic EPS", "Profitability", "eps"),
    ("gross_margin", "Gross margin %", "Profitability", "pct"),
    ("ebitda_margin", "EBITDA margin %", "Profitability", "pct"),
    ("net_margin", "Net profit margin %", "Profitability", "pct"),
    ("roe", "Return on equity % (ROE)", "Profitability", "pct"),
    ("total_assets", "Total assets", "Balance sheet", "amt"),
    ("total_liab", "Total liabilities", "Balance sheet", "amt"),
    ("total_equity", "Total equity", "Balance sheet", "amt"),
    ("equity_attrib", "Equity attributable to owners", "Balance sheet", "amt"),
    ("share_capital", "Equity share capital", "Balance sheet", "amt"),
    ("liab_asset", "Liabilities to assets %", "Balance sheet", "pct"),
    ("current_ratio", "Current ratio", "Balance sheet", "x"),
    ("cash", "Cash and cash equivalents", "Cash flow", "amt"),
    ("ocf", "Operating cash flow", "Cash flow", "amt"),
    ("cash_conv", "Cash conversion (OCF ÷ PAT)", "Cash flow", "x"),
    ("rev_growth", "Revenue growth % (YoY)", "Growth", "pct"),
    ("pat_growth", "PAT growth % (YoY)", "Growth", "pct"),
]
ALL_KEYS = [m[0] for m in METRICS]
KIND = {k: kind for k, _, _, kind in METRICS}
GROUPS = {}
for _k, _lbl, _g, _kind in METRICS:
    GROUPS.setdefault(_g, []).append(_k)

LABEL = {k: lbl for k, lbl, _, _ in METRICS}
LABEL.update({"finance_cost": "Finance costs", "depreciation": "Depreciation and amortisation",
              "current_assets": "Current assets", "current_liab": "Current liabilities"})

MANUAL_KEYS = ["revenue", "total_income", "pbt", "finance_cost", "depreciation", "pat", "pat_attrib",
               "total_assets", "total_equity", "equity_attrib", "share_capital", "current_assets",
               "current_liab", "cash", "ocf"]

FORMULAS = {
    "gross_profit": "Revenue − (materials + purchases + inventory change), or revenue − cost of sales",
    "gross_margin": "Gross profit ÷ revenue",
    "ebitda": "PBT + finance costs + depreciation and amortisation",
    "ebitda_margin": "EBITDA ÷ revenue",
    "net_margin": "Profit after tax ÷ revenue",
    "roe": "Profit attributable to owners ÷ equity attributable to owners",
    "total_liab": "Total assets − total equity (not reported directly)",
    "liab_asset": "Total liabilities ÷ total assets",
    "current_ratio": "Current assets ÷ current liabilities",
    "cash_conv": "Operating cash flow ÷ profit after tax",
    "rev_growth": "(Current year − prior year) ÷ prior year",
    "pat_growth": "(Current year − prior year) ÷ prior year",
}

PRESETS = {
    "Overall": ["revenue", "pat", "gross_margin", "roe", "liab_asset"],
    "Profitability": ["revenue", "pat", "ebitda_margin", "net_margin", "roe"],
    "Balance sheet": ["total_assets", "total_equity", "liab_asset", "current_ratio"],
    "Cash flow": ["ocf", "pat", "cash_conv"],
}


def indian_format(x, decimals=2):
    """1234567.8 -> 12,34,567.80 (Indian digit grouping)."""
    neg = x < 0
    s = f"{abs(x):.{decimals}f}"
    whole, _, frac = s.partition(".")
    if len(whole) > 3:
        head, tail = whole[:-3], whole[-3:]
        parts = []
        while len(head) > 2:
            parts.insert(0, head[-2:])
            head = head[:-2]
        if head:
            parts.insert(0, head)
        whole = ",".join(parts) + "," + tail
    out = whole + (f".{frac}" if decimals and frac else "")
    return ("-" if neg else "") + out


def is_missing(v):
    return v is None or (isinstance(v, float) and pd.isna(v))


def fmt(kind, v, factor, suffix):
    if is_missing(v):
        return "—"
    if kind == "amt":
        return f"₹ {indian_format(v / factor)} {suffix}".rstrip()
    if kind == "pct":
        return f"{v:.2f}%"
    if kind == "x":
        return f"{v:.2f}x"
    return f"₹ {v:.2f}"


def to_num(kind, v, factor):
    if is_missing(v):
        return float("nan")
    return v / factor if kind == "amt" else float(v)


def unit_label(kind, suffix):
    if kind == "amt":
        return f"(₹ {suffix})" if suffix else "(₹)"
    return {"pct": "(%)", "x": "(x)", "eps": "(₹ per share)"}[kind]


def dark(fig, height=340):
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="rgba(255,255,255,.85)", family="Segoe UI, Arial, sans-serif"),
        title=dict(font=dict(size=15, color="#F1F5FF")),
        margin=dict(l=10, r=10, t=50, b=10), height=height,
        legend=dict(orientation="h", y=1.08, x=1, xanchor="right", font=dict(color="rgba(255,255,255,.8)")))
    fig.update_xaxes(gridcolor="rgba(139,160,255,.12)", zerolinecolor="rgba(139,160,255,.2)")
    fig.update_yaxes(gridcolor="rgba(139,160,255,.12)", zerolinecolor="rgba(139,160,255,.2)")
    return fig


def clean_name(fname):
    name = re.sub(r"\.pdf$", "", fname, flags=re.I)
    name = re.sub(r"\d{4}[-–/]?\d{0,4}|annual report|annual|report|integrated", "", name, flags=re.I)
    name = re.sub(r"[_\-]+", " ", name)
    name = re.sub(r"\s+", " ", name).strip()
    return name or fname


def section(title, sub=""):
    sub_html = f'<span class="sec-s">{sub}</span>' if sub else ""
    st.markdown(f'<div class="sec"><span class="sec-t">{title}</span>{sub_html}</div>', unsafe_allow_html=True)


def kpi_cards(items):
    """items: list of (label, value, note, accent colour)."""
    cards = "".join(
        f'<div class="kpi" style="--accent:{accent}">'
        f'<div class="kpi-label">{label}</div>'
        f'<div class="kpi-value">{value}</div>'
        f'<div class="kpi-note">{note}</div></div>'
        for label, value, note, accent in items)
    st.markdown(f'<div class="kpi-grid">{cards}</div>', unsafe_allow_html=True)


def status_pill(status):
    text = {"ok": "PASS", "warn": "CHECK", "err": "FAIL"}[status]
    return f'<span class="pill pill-{status}">{text}</span>'


def banner(html):
    st.markdown(f'<div class="banner">{html}</div>', unsafe_allow_html=True)


def bar_chart(labels, values, title, horizontal=False):
    """Single-company bar chart. Returns None when there is no data to plot."""
    d = pd.DataFrame({"Item": labels, "Value": values}).dropna(subset=["Value"])
    if d.empty:
        return None
    if horizontal:
        fig = px.bar(d, x="Value", y="Item", orientation="h", color="Item", text="Value",
                     title=title, color_discrete_sequence=PALETTE)
        fig.update_yaxes(autorange="reversed")
    else:
        fig = px.bar(d, x="Item", y="Value", color="Item", text="Value",
                     title=title, color_discrete_sequence=PALETTE)
    fig.update_traces(texttemplate="%{text:,.2f}", textposition="outside", cliponaxis=False)
    fig.update_layout(showlegend=False, xaxis_title="", yaxis_title="")
    return dark(fig, 330)


def donut_chart(labels, values, title):
    d = pd.DataFrame({"Item": labels, "Value": values}).dropna(subset=["Value"])
    d = d[d["Value"] > 0]
    if len(d) < 2:
        return None
    fig = px.pie(d, names="Item", values="Value", hole=0.55, title=title,
                 color_discrete_sequence=[BLUE, PINK])
    fig.update_traces(textinfo="label+percent", textposition="inside")
    return dark(fig, 330)


def show_grid(figs, empty_msg="No figures available to chart for this report."):
    figs = [f for f in figs if f is not None]
    if not figs:
        st.caption(empty_msg)
        return
    for i in range(0, len(figs), 2):
        row = st.columns(2)
        for j, fig in enumerate(figs[i:i + 2]):
            row[j].plotly_chart(fig, use_container_width=True, config={"displaylogo": False})


@st.cache_data(show_spinner=False)
def cached_read(file_bytes: bytes, basis: str):
    return read_pdf(file_bytes, basis)


with st.sidebar:
    st.markdown(
        '<div class="side-brand"><div class="side-logo">₹</div>'
        '<div><div class="side-name">Annual Report Analyzer</div>'
        '<div class="side-sub">Indian listed companies · Ind AS</div></div></div>',
        unsafe_allow_html=True)

    st.markdown('<div class="side-group">AI analyst note</div>', unsafe_allow_html=True)
    provider_name = st.selectbox("AI provider", list(PROVIDERS), key="provider")
    provider = PROVIDERS[provider_name]
    api_key = st.text_input(f"{provider_name} API key", type="password",
                            help="Used only for this session. Not stored; refresh the page to clear it.")
    model_name = st.text_input("Model name", value=provider["model"], key=f"model_{provider_name}")

    st.markdown('<div class="side-group">Report reading</div>', unsafe_allow_html=True)
    unit_choice = st.selectbox("Units used in the report", list(UNIT_CHOICES),
                               help="Auto-detect reads headings such as 'in ₹ crore' or 'in lakhs'. "
                                    "Override it if the figures look wrong.")
    basis = st.radio("Statement basis", ["Consolidated", "Standalone"],
                     help="Listed groups usually report consolidated figures. If the chosen basis is "
                          "not labelled in the report, the best available match is used.")

    st.markdown('<div class="side-group">Display</div>', unsafe_allow_html=True)
    display_unit = st.selectbox("Display amounts in", list(DISPLAY_UNITS), index=0)
    DISP_FACTOR, DISP_SUFFIX = DISPLAY_UNITS[display_unit]
    preset = st.selectbox("Chart preset", list(PRESETS))

    st.markdown(
        '<div class="side-note">Figures come from the uploaded report. AI output is a draft: '
        'verify before use. Keys are held for this session only.</div>',
        unsafe_allow_html=True)

uploaded = st.file_uploader("Upload annual report PDF(s): select two or more to compare",
                            type=["pdf"], accept_multiple_files=True)

if not uploaded:
    section("How it works", "Three steps from a PDF to a usable table")
    st.markdown(
        '<div class="steps">'
        '<div class="step" style="--accent:#4F8CFF"><div class="step-n">STEP 1</div>'
        '<div class="step-t">Upload a report</div>'
        '<div class="step-d">Drop in an Indian annual report PDF. Text-based files work best; scanned copies cannot be read.</div></div>'
        '<div class="step" style="--accent:#2DD4BF"><div class="step-n">STEP 2</div>'
        '<div class="step-t">Review the figures</div>'
        '<div class="step-d">Every figure shows the report line it came from, with consistency checks, charts and a keyword search.</div></div>'
        '<div class="step" style="--accent:#F59E0B"><div class="step-n">STEP 3</div>'
        '<div class="step-t">Compare and export</div>'
        '<div class="step-d">Compare several companies in tables and charts, then download CSV files or an AI analyst note.</div></div>'
        '</div>',
        unsafe_allow_html=True)
    st.markdown('<div class="hint">One file gives a single-report analysis. Two or more files give a side-by-side comparison.</div>',
                unsafe_allow_html=True)
    st.stop()

if len(uploaded) == 1:
    f = uploaded[0]
    try:
        with st.spinner("Reading the PDF… large annual reports can take a minute or two"):
            lines, pages, stmts = cached_read(f.getvalue(), basis)
    except Exception as e:
        st.error(f"Could not read this PDF: {e}")
        st.stop()
    if not lines:
        st.error("No text found in this PDF. It looks scanned; run OCR first, then upload again.")
        st.stop()

    res = analyze_lines(lines, stmts, unit_choice, basis)
    R = dict(res["R"])
    S = res["S"]

    missing = [k for k in MANUAL_KEYS if R.get(k) is None]
    banner(f"<b>Extraction complete</b> · {pages} pages · Units: {res['unit_text']} · "
           f"Basis: {res['basis_text']}. Verify key figures against the report.")

    if missing:
        with st.expander(f"{len(missing)} indicator(s) not found: enter them manually (in {display_unit})"):
            st.caption("Enter the figure as it appears in the report, converted to the display unit above.")
            for k in missing:
                raw = st.text_input(f"{LABEL.get(k, k)} ({display_unit})", key=f"manual_{k}",
                                    placeholder="e.g. 1234.56")
                if raw.strip():
                    try:
                        R[k] = float(raw.replace(",", "")) * DISP_FACTOR
                    except ValueError:
                        st.warning(f"{LABEL.get(k, k)}: '{raw}' is not a number and was ignored")

    M = build_metrics(R, res["P"])
    checks = run_checks(R, M)

    kpi_cards([
        ("Revenue from operations", fmt("amt", M.get("revenue"), DISP_FACTOR, DISP_SUFFIX),
         "Top line, current year", BLUE),
        ("Profit after tax", fmt("amt", M.get("pat"), DISP_FACTOR, DISP_SUFFIX),
         "Bottom line, current year", TEAL),
        ("Gross margin", fmt("pct", M.get("gross_margin"), 1, ""),
         "Derived from cost lines", EMERALD),
        ("Return on equity", fmt("pct", M.get("roe"), 1, ""),
         "Owners' profit ÷ owners' equity", VIOLET),
    ])

    with st.container(border=True):
        section("Consistency checks", "Automatic tests on the extracted figures")
        if not checks:
            st.caption("Not enough figures to run the checks.")
        for desc, text, status in checks:
            st.markdown(f'<div class="check-row">{status_pill(status)}<b>{desc}</b>: {text}</div>',
                        unsafe_allow_html=True)

    def v(k):
        """Figure in the display unit (amounts) or as-is (percentages and multiples)."""
        x = M.get(k)
        if is_missing(x):
            return None
        return x / DISP_FACTOR if KIND.get(k) == "amt" else float(x)

    with st.container(border=True):
        section("Charts", f"Figures in {display_unit} unless marked %")
        show_grid([
            bar_chart(["Revenue", "Gross profit", "EBITDA", "PBT", "PAT", "PAT to owners"],
                      [v("revenue"), v("gross_profit"), v("ebitda"), v("pbt"), v("pat"), v("pat_attrib")],
                      f"Income and profit ({display_unit})"),
            bar_chart(["Total assets", "Total liabilities", "Total equity", "Owners' equity"],
                      [v("total_assets"), v("total_liab"), v("total_equity"), v("equity_attrib")],
                      f"Balance sheet ({display_unit})"),
            bar_chart(["Gross margin", "EBITDA margin", "Net margin", "ROE", "Liabilities to assets"],
                      [v("gross_margin"), v("ebitda_margin"), v("net_margin"), v("roe"), v("liab_asset")],
                      "Margins and returns (%)", horizontal=True),
            bar_chart(["Profit after tax", "Operating cash flow", "Cash & equivalents"],
                      [v("pat"), v("ocf"), v("cash")],
                      f"Profit versus cash ({display_unit})"),
            donut_chart(["Liabilities", "Equity (incl. minority)"],
                        [v("total_liab"), v("total_equity")],
                        "How total assets are funded"),
            bar_chart(["Revenue growth", "PAT growth"],
                      [v("rev_growth"), v("pat_growth")],
                      "Year-on-year growth (%)"),
        ])

    def source_text(k):
        if R.get(k) != res["R"].get(k):
            return "Entered manually"
        if S.get(k):
            return S[k][:160]
        if k in FORMULAS and not is_missing(M.get(k)):
            return "Derived: " + FORMULAS[k]
        return "Not found in report"

    rows = [{"Indicator": lbl,
             "Value": fmt(kind, M.get(k), DISP_FACTOR, DISP_SUFFIX),
             "Source line in report": source_text(k)}
            for k, lbl, _, kind in METRICS]
    found = sum(1 for k in ALL_KEYS if not is_missing(M.get(k)))

    with st.container(border=True):
        section("Indicator detail", f"{found} of {len(ALL_KEYS)} indicators extracted")
        st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)
        st.caption("Derived ratios are calculated from the figures above and can differ from company-published ratios.")
        export = pd.DataFrame([{"Indicator": lbl, "Unit": unit_label(kind, DISP_SUFFIX),
                                "Value": to_num(kind, M.get(k), DISP_FACTOR)}
                               for k, lbl, _, kind in METRICS])
        st.download_button("Download indicators (CSV)", export.to_csv(index=False).encode("utf-8-sig"),
                           file_name="indicators.csv", mime="text/csv")

    with st.container(border=True):
        section("Search any line item", "Type the term as it appears in the report")
        kw = st.text_input("Keyword", placeholder="e.g. Research and development", key="kw")
        if kw.strip():
            needle = kw.strip().lower()
            hits = [(i + 1, ln) for i, ln in enumerate(lines) if needle in ln.lower()]
            if hits:
                st.success(f"Found {len(hits)} line(s) containing “{kw.strip()}”. Check units against the report.")
                st.dataframe(pd.DataFrame([{"Line #": n, "Text": t[:220]} for n, t in hits[:200]]),
                             use_container_width=True, hide_index=True)
            else:
                st.warning(f"No line contains “{kw.strip()}”. Try a shorter keyword.")

    with st.container(border=True):
        section("AI analyst note", "Drafted from the figures above only")
        ai_key = f"ai_report_{f.name}"
        if st.button("Generate AI analyst note", type="primary", use_container_width=True):
            if not api_key:
                st.warning(f"Enter your {provider_name} API key in the sidebar first.")
            else:
                bullets = "\n".join(f"- {LABEL.get(k, k)}: {fmt(KIND.get(k, 'amt'), M.get(k), DISP_FACTOR, DISP_SUFFIX)}"
                                    for k in ALL_KEYS if not is_missing(M.get(k)))
                prompt = (
                    "You are a senior equity research analyst covering Indian listed companies.\n"
                    f"Analyse the figures below from an annual report (Ind AS, {basis.lower()} basis). "
                    "Amounts are in Indian rupees: 1 crore = 10 million, 1 lakh = 100,000.\n\n"
                    f"[Key figures]\n{bullets}\n\n"
                    "[Structure]\n"
                    "1. Operating performance: revenue scale and growth, and whether profit growth keeps pace.\n"
                    "2. Profitability: gross, EBITDA and net margins, ROE, and earnings quality (cash conversion).\n"
                    "3. Balance sheet and liquidity: liabilities to assets, current ratio, equity base.\n"
                    "4. Risks and questions for management: concrete risks visible in the figures.\n\n"
                    "[Rules]\n"
                    "- Base every statement strictly on the figures above. Do not invent or assume any figure.\n"
                    "- Write amounts with the ₹ symbol and Indian units, e.g. ₹ 1,234.50 Cr.\n"
                    "- Say when a metric is derived rather than reported by the company.\n"
                    "- Avoid generic filler; every paragraph needs a specific judgement.\n"
                    "- Use Markdown with bold sub-headings."
                )
                client = OpenAI(api_key=api_key, base_url=provider["base_url"])
                with st.spinner(f"Writing the note with {provider_name}…"):
                    try:
                        resp = client.chat.completions.create(
                            model=model_name.strip(),
                            messages=[
                                {"role": "system", "content": "You are a senior financial analyst specialising in Indian listed companies."},
                                {"role": "user", "content": prompt},
                            ])
                        st.session_state[ai_key] = resp.choices[0].message.content
                    except Exception as e:
                        st.error(f"AI call failed: {e}")
        if ai_key in st.session_state:
            st.markdown(st.session_state[ai_key])
            st.download_button("Download note (Markdown)", st.session_state[ai_key],
                               file_name="analyst_note.md", mime="text/markdown")

else:
    records = []
    progress = st.progress(0.0, text="Reading reports…")
    for i, f in enumerate(uploaded):
        progress.progress(i / len(uploaded), text=f"Reading {f.name} ({i + 1}/{len(uploaded)})…")
        try:
            lines, _, stmts = cached_read(f.getvalue(), basis)
            if not lines:
                st.warning(f"{f.name}: no text layer (scanned PDF). Skipped.")
                continue
            res = analyze_lines(lines, stmts, unit_choice, basis)
            M = build_metrics(res["R"], res["P"])
            records.append({"file": f.name, "res": res, "M": M, "checks": run_checks(res["R"], M)})
        except Exception as e:
            st.error(f"{f.name} failed: {e}")
    progress.empty()
    if not records:
        st.warning("No report could be read. Check that the files are text-based PDFs.")
        st.stop()

    names = []
    for r in records:
        base = clean_name(r["file"])
        name, n = base, 2
        while name in names:
            name = f"{base} ({n})"
            n += 1
        names.append(name)
        r["name"] = name

    with st.container(border=True):
        section("Extraction coverage", f"{len(records)} reports read")
        st.dataframe(pd.DataFrame([{
            "Company": r["name"],
            "Units": r["res"]["unit_text"],
            "Basis": r["res"]["basis_text"],
            "Found": f"{sum(not is_missing(r['M'].get(k)) for k in ALL_KEYS)}/{len(ALL_KEYS)}",
            "Missing": ", ".join(LABEL.get(k, k) for k in ALL_KEYS if is_missing(r["M"].get(k))) or "None",
        } for r in records]), use_container_width=True, hide_index=True)

    cols = [f"{LABEL.get(k, k)} {unit_label(KIND.get(k, 'amt'), DISP_SUFFIX)}" for k in ALL_KEYS]
    COL = dict(zip(ALL_KEYS, cols))
    num = pd.DataFrame(
        [[to_num(KIND.get(k, "amt"), r["M"].get(k), DISP_FACTOR) for k in ALL_KEYS] for r in records],
        index=names, columns=cols)
    num.index.name = "Company"
    fmt_df = pd.DataFrame(
        [[fmt(KIND.get(k, "amt"), r["M"].get(k), DISP_FACTOR, DISP_SUFFIX) for k in ALL_KEYS] for r in records],
        index=names, columns=[LABEL.get(k, k) for k in ALL_KEYS])
    cmap = {n: PALETTE[i % len(PALETTE)] for i, n in enumerate(names)}

    with st.container(border=True):
        section("Indicator comparison", "Grouped by financial dimension")
        tabs = st.tabs(list(GROUPS))
        for tab, (gname, keys) in zip(tabs, GROUPS.items()):
            with tab:
                st.dataframe(fmt_df[[LABEL.get(k, k) for k in keys]], use_container_width=True)
        st.download_button("Download comparison (CSV)", num.round(4).to_csv().encode("utf-8-sig"),
                           file_name="report_comparison.csv", mime="text/csv")

    def group_chart(keys, title):
        """Companies side by side for a set of indicators. Returns None if nothing to plot."""
        use = [COL[k] for k in keys if COL[k] in num.columns]
        long = (num[use].reset_index()
                .melt(id_vars="Company", var_name="Metric", value_name="Value")
                .dropna(subset=["Value"]))
        if long.empty:
            return None
        fig = px.bar(long, x="Metric", y="Value", color="Company", barmode="group",
                     text="Value", title=title, color_discrete_map=cmap)
        fig.update_traces(texttemplate="%{text:,.2f}", textposition="outside", cliponaxis=False)
        fig.update_layout(xaxis_title="", yaxis_title="", xaxis_tickangle=-15)
        return dark(fig, 390)

    with st.container(border=True):
        section("Company charts", "Every company side by side, figures in the display unit")
        show_grid([
            group_chart(["revenue", "pat", "pat_attrib"], "Scale and profit"),
            group_chart(["total_assets", "total_liab", "equity_attrib"], "Balance sheet scale"),
            group_chart(["gross_margin", "ebitda_margin", "net_margin", "roe"], "Margins and returns (%)"),
            group_chart(["ocf", "pat", "cash"], "Cash generation"),
            group_chart(["rev_growth", "pat_growth"], "Year-on-year growth (%)"),
            group_chart(["liab_asset", "current_ratio"], "Leverage and liquidity"),
        ], empty_msg="No company has enough figures to chart.")

    with st.container(border=True):
        section("Build your own chart", "Pick metrics and a chart type")
        default = [COL[k] for k in PRESETS[preset] if COL[k] in cols]
        sel = st.multiselect("Metrics to chart", cols, default=default, key=f"sel_{preset}")
        mode = st.selectbox("Chart type", ["Bar", "Horizontal bar", "Line", "Pie", "Scatter",
                                           "Radar", "Heatmap"], key="mode")
        plot_df = num.reset_index()

        if mode in ("Bar", "Horizontal bar", "Line"):
            if not sel:
                st.info("Select at least one metric.")
            grid = st.columns(3)
            for i, col in enumerate(sel):
                with grid[i % 3]:
                    d = plot_df[["Company", col]].dropna()
                    if d.empty:
                        st.caption(f"{col}: no company has this figure")
                        continue
                    if mode == "Line":
                        fig = px.line(d, x="Company", y=col, markers=True, title=col)
                        fig.update_traces(line_color=TEAL, marker=dict(color=[cmap[n] for n in d["Company"]], size=10))
                    elif mode == "Horizontal bar":
                        fig = px.bar(d, x=col, y="Company", orientation="h", color="Company",
                                     color_discrete_map=cmap, title=col)
                    else:
                        fig = px.bar(d, x="Company", y=col, color="Company", color_discrete_map=cmap,
                                     title=col, text_auto=".2f")
                    fig.update_layout(showlegend=False)
                    st.plotly_chart(dark(fig), use_container_width=True)

        elif mode == "Pie":
            if not sel:
                st.info("Select at least one metric (the first one is charted).")
            else:
                col = sel[0]
                d = plot_df[["Company", col]].dropna()
                d = d[d[col] > 0]
                if d.empty:
                    st.info(f"No company has a positive value for {col}.")
                else:
                    fig = px.pie(d, names="Company", values=col, color="Company",
                                 color_discrete_map=cmap, title=f"{col}: share by company")
                    st.plotly_chart(dark(fig), use_container_width=True)

        elif mode == "Scatter":
            c1, c2 = st.columns(2)
            xc = c1.selectbox("X axis", cols, index=cols.index(COL["revenue"]), key="sx")
            yc = c2.selectbox("Y axis", cols, index=cols.index(COL["pat"]), key="sy")
            d = plot_df[["Company", xc, yc]].dropna()
            if d.empty:
                st.info("No company has both figures.")
            else:
                fig = px.scatter(d, x=xc, y=yc, color="Company", text="Company",
                                 color_discrete_map=cmap, title=f"{xc} vs {yc}")
                fig.update_traces(textposition="top center", marker=dict(size=14))
                st.plotly_chart(dark(fig, 420), use_container_width=True)

        elif mode == "Radar":
            axes = st.multiselect("Axes (3 to 6 metrics)", cols,
                                  default=[COL[k] for k in ["gross_margin", "net_margin", "roe",
                                                            "liab_asset", "rev_growth"]],
                                  key="radar_axes")
            if len(axes) < 3:
                st.info("Pick at least three metrics.")
            else:
                st.caption("Each axis is scaled 0–100 across companies, so this shows relative standing.")
                fig = go.Figure()
                for name in num.index:
                    vals = []
                    for c in axes:
                        val = num.loc[name, c]
                        mn, mx = num[c].min(), num[c].max()
                        if pd.isna(val):
                            vals.append(0)
                        elif pd.isna(mn) or mx == mn:
                            vals.append(100)
                        else:
                            vals.append((val - mn) / (mx - mn) * 100)
                    fig.add_trace(go.Scatterpolar(r=vals + vals[:1], theta=axes + axes[:1], fill="toself",
                                                  name=name, opacity=0.55, line_color=cmap[name]))
                fig.update_layout(polar=dict(radialaxis=dict(visible=True, range=[0, 100],
                                                             gridcolor="rgba(139,160,255,.2)"),
                                             bgcolor="rgba(0,0,0,0)"),
                                  title="Relative financial profile")
                st.plotly_chart(dark(fig, 460), use_container_width=True)

        elif mode == "Heatmap":
            m = num.copy()
            spread = (m.max() - m.min()).replace(0, float("nan"))
            norm = (m - m.min()) / spread
            fig = px.imshow(norm.values, x=list(m.columns), y=list(m.index), aspect="auto",
                            zmin=0, zmax=1,
                            color_continuous_scale=["#1E1B4B", "#4F46E5", "#2DD4BF", "#FDE68A"],
                            title="Metric heatmap (each column scaled 0–1 across companies)")
            st.plotly_chart(dark(fig, 420), use_container_width=True)

st.markdown('<div class="legal-footer">Data processed locally · AI output is a draft and needs human review · '
            'Verify figures against the original annual report</div>', unsafe_allow_html=True)