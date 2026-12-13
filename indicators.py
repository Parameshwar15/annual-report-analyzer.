"""
Extraction engine for Indian annual reports (v6, layout-independent).

How it works:
  1. Finds the balance sheet, P&L and cash flow pages by their titles and content, not by fixed headings.
     If the requested basis (Consolidated or Standalone) is not in the report, the other basis is used
     and the app says so.
  2. Reads each visual row of text as label + values (for example "Revenue from operations 25 61,975 59,676").
     Works for one-column and two-column layouts.
  3. Drops note references, reads (brackets) as negatives and dashes as zero, and ignores currency markers
     such as H, ₹ or I.
  4. Matches labels with patterns, takes the first two values (current year, prior year), and records the
     PDF page and the exact row each value came from.
  5. Derives ratios, and fills in a few values from the identity equations when the report does not print them.
"""
import re
from io import BytesIO

import pdfplumber

CRORE = 1e7
LAKH = 1e5
MILLION = 1e6
THOUSAND = 1e3

UNIT_CHOICES = {
    "Auto-detect": None,
    "₹ crore": CRORE,
    "₹ lakh": LAKH,
    "₹ million": MILLION,
    "₹ thousand": THOUSAND,
    "Absolute rupees": 1.0,
}
UNIT_NAMES = {CRORE: "₹ crore", LAKH: "₹ lakh", MILLION: "₹ million",
              THOUSAND: "₹ thousand", 1.0: "Absolute rupees"}

_UNIT_PATTERNS = [
    (CRORE, re.compile(r"\bin\s+\S{0,3}\s*crores?\b|₹\s*crores?|\brs\.?\s*crores?", re.I)),
    (LAKH, re.compile(r"\bin\s+\S{0,3}\s*lakhs?\b|₹\s*lakhs?|\brs\.?\s*lakhs?", re.I)),
    (MILLION, re.compile(r"\bin\s+\S{0,3}\s*millions?\b|₹\s*millions?", re.I)),
    (THOUSAND, re.compile(r"\bin\s+\S{0,3}\s*thousands?\b|₹\s*'000", re.I)),
]

_DASHES = {"-", "–", "—"}
_CURRENCY_ONLY = re.compile(r"^(?:[H₹`I]|Rs\.?|INR)$")
_NUMCORE = re.compile(r"^\(?-?\d[\d,]*(?:\.\d+)?\)?$")
_YEAR = re.compile(r"^(?:19|20)\d{2}$")
_NOTE = re.compile(r"^\d{1,2}[A-Za-z]?$")

_TITLES = {
    "balance": ("balance sheet", "financial position"),
    "pnl": ("statement of profit", "profit and loss", "income statement"),
    "cashflow": ("cash flow",),
}
_EXCLUDE = ("notes to", "independent auditor", "auditors' report", "auditor’s report",
            "auditor's report", "annexure")

# (key, kind, statement, label patterns in priority order, skip pattern)
SPECS = [
    ("revenue", "amt", "pnl", [r"revenue from operations", r"net sales"], None),
    ("total_income", "amt", "pnl", [r"total income"], None),
    ("materials", "amt", "pnl", [r"cost of materials consumed"], None),
    ("purchases", "amt", "pnl", [r"purchases? of stock[- ]in[- ]trade"], None),
    ("inv_change", "amt", "pnl", [r"changes in inventor(?:y|ies)"], None),
    ("cost_of_sales", "amt", "pnl", [r"cost of (?:sales|revenue|goods sold|services)"], None),
    ("finance_cost", "amt", "pnl", [r"finance costs?"], None),
    ("depreciation", "amt", "pnl", [r"depreciation\s*(?:/|and|&|,)?\s*amorti[sz]ation"], None),
    ("pbt", "amt", "pnl", [r"profit before share of profit", r"profit before tax"], None),
    ("pat", "amt", "pnl", [r"profit after tax", r"profit for the year(?!\s+from)",
                           r"profit for the period(?!\s+from)"], None),
    ("pat_attrib", "amt", "pnl", [r"owners of the (?:holding )?company",
                                  r"attributable to (?:the )?(?:owners|equity holders|shareholders)",
                                  r"owners of the parent"], None),
    ("total_assets", "amt", "balance", [r"total assets"], None),
    ("total_liab", "amt", "balance", [r"total liabilities(?!\s+and)"], None),
    ("total_equity", "amt", "balance", [r"total\s*[-–]?\s*equity(?!\s+and|\s+liabilities)",
                                        r"(?:^|\s)(?:total\s*[-–]?\s*)?equity\s*\(a\)"], None),
    ("share_capital", "amt", "balance", [r"equity share capital", r"share capital"], None),
    ("other_equity", "amt", "balance", [r"other equity"], None),
    ("total_eq_liab", "amt", "balance", [r"total equity and liabilities", r"total equity & liabilities",
                                         r"total liabilities and equity"], None),
    ("current_assets", "amt", "balance", [r"^total\s*[-–]?\s*current assets",
                                          r"^(?:total\s*[-–]?\s*)?current assets\s*\(b\)"], None),
    ("current_liab", "amt", "balance", [r"^total\s*[-–]?\s*current liabilities",
                                        r"^(?:total\s*[-–]?\s*)?current liabilities\s*\(c\)"], None),
    ("cash", "amt", "balance", [r"cash and cash equivalents"],
     r"\b(?:end|beginning|opening|closing|start)\b"),
    ("ocf", "amt", "cashflow", [r"net cash.*(?:operating activities|operations)"],
     r"investing|financing|discontinu"),
]

_COMPILED = [
    (key, kind, stmt,
     [re.compile(p, re.I) for p in pats],
     re.compile(skip, re.I) if skip else None)
    for key, kind, stmt, pats, skip in SPECS
]


def _tok_value(tok):
    """Number held by a token, or None. A dash means zero. Letters and currency before the number are ignored."""
    if tok in _DASHES:
        return 0.0
    core = re.sub(r"^[^\d(\-]+", "", tok).rstrip(",")
    if not core or not _NUMCORE.match(core):
        return None
    bare = core.strip("()-")
    if _YEAR.match(bare):
        return None
    neg = core.startswith(("(", "-"))
    digits = re.sub(r"[^\d.]", "", core)
    if not digits or digits == ".":
        return None
    v = float(digits)
    return -v if neg else v


def _row_words(page):
    """Words grouped into visual rows, top to bottom, left to right within each row."""
    words = page.extract_words(x_tolerance=1.5, y_tolerance=2)
    words.sort(key=lambda w: (w["top"], w["x0"]))
    rows, cur, top = [], [], None
    for w in words:
        if top is None or abs(w["top"] - top) > 2.5:
            if cur:
                rows.append(sorted(cur, key=lambda x: x["x0"]))
            cur, top = [w], w["top"]
        else:
            cur.append(w)
    if cur:
        rows.append(sorted(cur, key=lambda x: x["x0"]))
    return rows


def _split_row(row):
    """A row can hold several label + values pairs (two-column pages). Returns [(label, items)]."""
    out = []
    label, items = [], []
    for w in row:
        t = w["text"]
        if _CURRENCY_ONLY.match(t):
            continue
        val = _tok_value(t)
        is_value = (t in _DASHES and bool(items)) or (
            t not in _DASHES and (val is not None or bool(_NOTE.match(t))))
        if is_value:
            items.append((t, val))
        else:
            if items:
                out.append((" ".join(label), items))
                label, items = [], []
            label.append(t)
    if label or items:
        out.append((" ".join(label), items))
    return out


def _finalize(label, items):
    """Drop the note reference (e.g. '25' or '9D') that sits right after the label, then keep the values."""
    if items:
        first = items[0][0]
        if _NOTE.match(first) and (len(items) >= 3 or (len(items) == 2 and not first.isdigit())):
            items = items[1:]
    values = [v for _, v in items if v is not None]
    return {"label": label, "values": values}


def _page_entries(page):
    """Every label on a page with its values, in reading order."""
    out = []
    pending = None
    for row in _row_words(page):
        raw = " ".join(w["text"] for w in row)
        row_entries = [_finalize(lbl, items) for lbl, items in _split_row(row)]
        if not row_entries:
            continue
        if all(not e["label"] for e in row_entries) and pending is not None and row_entries[0]["values"]:
            pending["values"] = [v for e in row_entries for v in e["values"]]
            pending = None
            continue
        for e in row_entries:
            e["raw"] = raw
            out.append(e)
        last = row_entries[-1]
        pending = last if (last["label"] and not last["values"]) else None
    return out


def _basis_in(head):
    if "consolidated" in head:
        return "Consolidated"
    if "standalone" in head or "separate financial" in head:
        return "Standalone"
    return None


def _find_statements(texts, requested):
    """Page index for each statement. The requested basis is preferred, then unlabelled pages, then the other basis."""
    found = {}
    for name, titles in _TITLES.items():
        best = None
        for i, txt in enumerate(texts):
            head = txt[:220].lower()
            if any(x in head for x in _EXCLUDE):
                continue
            if not any(t in head for t in titles):
                continue
            if len(re.findall(r"\d[\d,]*(?:\.\d+)?", txt)) < 25:
                continue
            if name == "balance" and not re.search(r"total\s+assets", txt, re.I):
                continue
            if name == "pnl" and not re.search(r"profit", txt, re.I):
                continue
            if name == "cashflow" and not re.search(r"operating activities|operations", txt, re.I):
                continue
            basis = _basis_in(head)
            if basis == requested:
                score = 3
            elif basis is None:
                score = 2
            else:
                score = 1
            if best is None or score > best[0]:
                best = (score, i, basis)
        if best:
            found[name] = {"index": best[1], "page": best[1] + 1, "basis": best[2]}
    return found


def read_pdf(file_bytes, basis="Consolidated"):
    """Return (all text lines, page count, statement blocks)."""
    with pdfplumber.open(BytesIO(file_bytes)) as pdf:
        pages = list(pdf.pages)
        texts = [(p.extract_text() or "") for p in pages]
        stmts = _find_statements(texts, basis)
        for name, blk in stmts.items():
            blk["entries"] = _page_entries(pages[blk["index"]])
            if name == "pnl" and blk["index"] + 1 < len(pages):
                blk["next_entries"] = _page_entries(pages[blk["index"] + 1])
    stmts["_requested"] = basis
    text = "\n".join(texts).replace("\xa0", " ")
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    return lines, len(pages), stmts


def detect_unit(lines):
    """Most frequent unit heading in the report, or None."""
    counts = {}
    for ln in lines:
        if len(ln) > 250:
            continue
        for factor, pat in _UNIT_PATTERNS:
            if pat.search(ln):
                counts[factor] = counts.get(factor, 0) + 1
                break
    if not counts:
        return None
    return max(counts, key=counts.get)


def parse_numbers(text, allow_small=False):
    """Kept for compatibility: numbers in a text fragment."""
    toks = text.split()
    vals = [v for v in (_tok_value(t) for t in toks) if v is not None]
    return vals


def _find(entries, pats, skip_re):
    """First label, in pattern priority order, that has values. Rows where every value is zero
    (usually side tables) are used only when no row has a non-zero value."""
    for pat in pats:
        hits = []
        for e in entries:
            if not e["label"] or not e["values"]:
                continue
            if skip_re and skip_re.search(e["label"]):
                continue
            if pat.search(e["label"]):
                hits.append(e)
        if hits:
            best = next((h for h in hits if any(v != 0 for v in h["values"])), hits[0])
            return best["values"], best["label"], best["raw"]
    return None


def _find_eps(blk):
    for entries in (blk.get("entries", []), blk.get("next_entries", [])):
        for e in entries:
            lab = e["label"]
            if re.search(r"(?:^|\s)(?:basic|earnings per)", lab, re.I) and re.search(r"\(\s*in", lab, re.I) and e["values"]:
                return e["values"][0], e["raw"]
    return None, None


def _extract_raw(stmts, factor, used):
    R, P, S = {}, {}, {}
    for key, kind, stmt, pats, skip_re in _COMPILED:
        blk = stmts.get(stmt)
        if not blk:
            R[key], P[key], S[key] = None, None, None
            continue
        hit = _find(blk["entries"], pats, skip_re)
        if hit is None:
            R[key], P[key], S[key] = None, None, None
            continue
        vals, _, raw = hit
        R[key] = vals[0] * factor
        P[key] = vals[1] * factor if len(vals) > 1 else None
        S[key] = f"PDF p.{blk['page']}: {raw}"

    pnl = stmts.get("pnl")
    eps, eps_raw = _find_eps(pnl) if pnl else (None, None)
    R["eps"], P["eps"] = eps, None
    S["eps"] = f"PDF p.{pnl['page']}: {eps_raw}" if eps is not None else None

    if R.get("total_assets") is None and R.get("total_eq_liab") is not None:
        R["total_assets"], P["total_assets"] = R["total_eq_liab"], None
        S["total_assets"] = "Equals total equity and liabilities (balance sheet identity)"

    if R.get("share_capital") is not None and R.get("other_equity") is not None:
        R["equity_attrib"] = R["share_capital"] + R["other_equity"]
        P["equity_attrib"] = None
        S["equity_attrib"] = "Equity share capital + other equity (balance sheet)"
    elif used == "Standalone" and R.get("total_equity") is not None:
        R["equity_attrib"], P["equity_attrib"] = R["total_equity"], None
        S["equity_attrib"] = "Standalone: total equity (no minority interest)"
    else:
        R["equity_attrib"], P["equity_attrib"], S["equity_attrib"] = None, None, None

    if R.get("pat_attrib") is None and R.get("pat") is not None and used == "Standalone":
        R["pat_attrib"], P["pat_attrib"] = R["pat"], P.get("pat")
        S["pat_attrib"] = "Standalone: total profit (no minority interest)"
    return R, P, S


def analyze_lines(lines, stmts, unit_choice="Auto-detect", basis="Consolidated"):
    detected = detect_unit(lines)
    chosen = UNIT_CHOICES.get(unit_choice)
    if chosen is not None:
        factor, unit_text = chosen, f"{unit_choice} (set manually)"
    elif detected is not None:
        factor, unit_text = detected, f"{UNIT_NAMES[detected]} (auto-detected)"
    else:
        factor, unit_text = 1.0, "Absolute rupees (no unit heading found, assumed)"

    blocks = {k: v for k, v in stmts.items() if not k.startswith("_")}
    used = None
    for name in ("balance", "pnl", "cashflow"):
        if name in blocks and blocks[name].get("basis"):
            used = blocks[name]["basis"]
            break

    R, P, S = _extract_raw(blocks, factor, used)

    where = ", ".join(f"{lbl} p.{blocks[k]['page']}"
                      for k, lbl in (("balance", "balance sheet"), ("pnl", "P&L"), ("cashflow", "cash flow"))
                      if k in blocks)
    if not blocks:
        basis_text = "No statements found in this PDF; figures will be missing"
    elif used is None:
        basis_text = f"Statement basis not labelled in the report; best match used ({where})"
    elif used == basis:
        basis_text = f"{basis} statements read from {where}"
    else:
        basis_text = f"{basis} statements not found; {used.lower()} statements used instead ({where})"
    return {"R": R, "P": P, "S": S, "factor": factor,
            "unit_text": unit_text, "basis_text": basis_text}


def _pct(a, b):
    if a is None or not b:
        return None
    return a / b * 100.0


def _div(a, b):
    if a is None or not b:
        return None
    return a / b


def _growth(cur, prior):
    if cur is None or prior is None or prior == 0:
        return None
    return (cur - prior) / abs(prior) * 100.0


def build_metrics(R, P):
    """Derived ratios added to the raw figures. Raw figures are never overwritten."""
    M = dict(R)
    rev = R.get("revenue")
    pat = R.get("pat")
    pat_a = R.get("pat_attrib")
    eq_a = R.get("equity_attrib") or R.get("total_equity")
    ta = R.get("total_assets")
    te = R.get("total_equity")

    if R.get("materials") is not None:
        gcost = R["materials"] + (R.get("purchases") or 0) + (R.get("inv_change") or 0)
    else:
        gcost = R.get("cost_of_sales")
    gp = rev - gcost if rev is not None and gcost is not None else None
    M["gross_profit"] = gp
    M["gross_margin"] = _pct(gp, rev)

    if all(R.get(k) is not None for k in ("pbt", "finance_cost", "depreciation")):
        M["ebitda"] = R["pbt"] + R["finance_cost"] + R["depreciation"]
    else:
        M["ebitda"] = None
    M["ebitda_margin"] = _pct(M["ebitda"], rev)
    M["net_margin"] = _pct(pat, rev)
    M["roe"] = _pct(pat_a, eq_a)

    if R.get("total_liab") is not None:
        M["total_liab"] = R["total_liab"]
        M["_liab_derived"] = False
    elif ta is not None and te is not None:
        M["total_liab"] = ta - te
        M["_liab_derived"] = True
    else:
        M["total_liab"] = None
        M["_liab_derived"] = False
    M["liab_asset"] = _pct(M["total_liab"], ta)
    M["current_ratio"] = _div(R.get("current_assets"), R.get("current_liab"))
    M["cash_conv"] = _div(R.get("ocf"), pat)
    M["rev_growth"] = _growth(rev, P.get("revenue"))
    M["pat_growth"] = _growth(pat, P.get("pat"))
    return M


def run_checks(R, M):
    """[(description, result text, status)]; status is ok, warn or err."""
    out = []
    ta, tel = R.get("total_assets"), R.get("total_eq_liab")
    if ta and tel:
        gap = abs(ta - tel) / ta * 100
        out.append(("Balance sheet balances (total assets = total equity & liabilities)",
                    f"gap {gap:.2f}% of assets", "ok" if gap < 0.5 else "warn" if gap < 2 else "err"))
    pat, pa = R.get("pat"), R.get("pat_attrib")
    if pat is not None and pa is not None:
        ok = pa <= pat + 1
        out.append(("Profit attributable to owners does not exceed total profit",
                    "consistent" if ok else "inconsistent", "ok" if ok else "warn"))
    gm = M.get("gross_margin")
    if gm is not None:
        out.append(("Gross margin within 0–100%", f"{gm:.2f}%", "ok" if 0 <= gm <= 100 else "err"))
    la = M.get("liab_asset")
    if la is not None:
        out.append(("Liabilities to assets within 0–100%", f"{la:.2f}%", "ok" if 0 <= la <= 100 else "err"))
    rev = R.get("revenue")
    if rev is not None and abs(rev) < 1e7:
        out.append(("Revenue is at least ₹1 crore (unit sanity check)",
                    "revenue looks very small: check the units setting", "warn"))
    if M.get("_liab_derived"):
        out.append(("Total liabilities not reported directly",
                    "derived as total assets − total equity", "ok"))
    return out