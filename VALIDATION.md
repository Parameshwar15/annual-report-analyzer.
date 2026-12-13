[report_comparison.csv](https://github.com/user-attachments/files/36296706/report_comparison.csv)
# Validation log

This file compares the figures produced by the Annual Report Analyzer with the figures printed in each annual report. The app's output was exported to `report_comparison.csv` (all figures for each company) and `2026-12-13T23-01_export.csv` (basis and coverage). Each figure below was checked against the printed page shown. Derived ratios were recalculated by hand from the printed figures.

All amounts are in ₹ crore unless stated.

## Reports tested

| # | Company | File in app | Basis | Pages used | Coverage |
|---|---|---|---|---|---|
| 1 | Reliance Industries | RIL IAR (Integrated Annual Report 2025-26) | Consolidated | Balance sheet p.100, P&L p.101, cash flow p.103 | 24 of 24 |
| 2 | Hindustan Unilever (HUL) | annual-report-2025-26.pdf | Consolidated | Balance sheet p.183, P&L p.184, cash flow p.186 | 24 of 24 |
| 3 | Tata Sons | Tata Sons FY26v1 | Consolidated | Balance sheet p.180, P&L p.181, cash flow p.183 | 23 of 24 (current ratio blank, expected) |

## 1. Reliance Industries, consolidated, FY 2025-26

| Indicator | Printed value | App value | Page | Result |
|---|---|---|---|---|
| Revenue from operations | 10,75,675 | 10,75,675 | 101 | Match |
| Total income | 11,04,637 | 11,04,637 | 101 | Match |
| Profit before tax | 1,23,162 | 1,23,162 | 101 | Match |
| Profit after tax | 95,610 | 95,610 | 101 | Match |
| Profit attributable to owners | 80,775 | 80,775 | 101 | Match |
| Basic EPS (₹) | 59.69 | 59.69 | 101 | Match |
| Finance costs | 27,061 | 27,061 | 101 | Match |
| Depreciation and amortisation | 57,688 | 57,688 | 101 | Match |
| Total assets | 21,78,140 | 21,78,140 | 100 | Match |
| Total liabilities | 10,92,274 | 10,92,274 | 100 | Match |
| Total equity | 10,85,866 | 10,85,866 | 100 | Match |
| Equity attributable to owners | 9,04,030 | 9,04,030 | 100 | Match (share capital 13,532 + other equity 8,90,498) |
| Equity share capital | 13,532 | 13,532 | 100 | Match |
| Current assets | 5,94,249 | 5,94,249 | 100 | Match |
| Current liabilities | 5,41,254 | 5,41,254 | 100 | Match |
| Cash and cash equivalents | 1,45,977 | 1,45,977 | 100 | Match |
| Operating cash flow | 1,92,113 | 1,92,113 | 103 | Match |

Derived ratios:

| Ratio | Recalculated by hand | App value | Result |
|---|---|---|---|
| Gross margin | 35.98% | 35.98% | Match |
| EBITDA (₹ Cr) | 2,07,911 (PBT 1,23,162 + finance 27,061 + depreciation 57,688) | 2,07,911 | Match |
| EBITDA margin | 19.33% | 19.33% | Match |
| Net profit margin | 8.89% | 8.89% | Match |
| Return on equity (owners' basis) | 8.93% (80,775 ÷ 9,04,030) | 8.935 in the export, shown as 8.93% in the app | Match |
| Liabilities to assets | 50.15% | 50.15% | Match |
| Current ratio | 1.10x | 1.10x | Match |
| Cash conversion (OCF ÷ PAT) | 2.01x | 2.01x | Match |
| Revenue growth | 9.75% | 9.75% | Match |
| PAT growth | 18.35% | 18.35% | Match |

**Result: 17 of 17 printed figures and 10 of 10 derived ratios match.**

Note: the company's own disclosed ROE is 8.5%, calculated on average net worth. The app uses year-end owners' equity, so the two differ by definition.

## 2. Hindustan Unilever (HUL), consolidated, FY 2025-26

| Indicator | Printed value | App value | Page | Result |
|---|---|---|---|---|
| Revenue from operations | 64,468 | 64,468 | 184 | Match |
| Total income | 65,219 | 65,219 | 184 | Match |
| Profit before tax (continuing operations) | 13,812 | 13,812 | 184 | Match |
| Profit for the year | 15,059 | 15,059 | 184 | Match |
| Profit attributable to owners | 15,040 | 15,040 | 184 | Match (15,040 + non-controlling interest 19 = 15,059) |
| Finance costs | 410 | 410 | 184 | Match |
| Depreciation and amortisation | 1,333 | 1,333 | 184 | Match |
| Total assets | 79,752 | 79,752 | 183 | Match |
| Total equity | 49,008 | 49,008 | 183 | Match |
| Equity share capital | 235 | 235 | 183 | Match |
| Other equity | 48,504 | 48,504 | 183 | Match |
| Non-controlling interests (in total equity) | 269 | Not shown in app | 183 | Verified (49,008 − 269 = 48,739 owners' equity, matches the app) |
| Total equity and liabilities | 79,752 | 79,752 | 183 | Match |
| Current assets | 19,021 | 19,021 | 183 | Match |
| Current liabilities | 15,549 | 15,549 | 183 | Match |
| Cash and cash equivalents | 2,583 | 2,583 | 183 | Match |
| Operating cash flow | 10,999 | 10,999 | 186 | Match |

Total liabilities: the app shows 30,744, derived as total assets − total equity. This is confirmed by the printed sub-totals: non-current liabilities 15,195 + current liabilities 15,549 = 30,744.

**EPS: two printed figures, the app shows one.** The P&L prints:
- Basic EPS from continuing operations: ₹45.25 (the app shows this figure, 45.25)
- Basic EPS for total operations, including discontinued operations: ₹64.01

The app shows the continuing figure only. The label on the app's table reads "Basic EPS" and does not say which one it is. This needs a label fix (see Issues below).

Derived ratios:

| Ratio | App value | Check | Result |
|---|---|---|---|
| Gross margin | 50.17% | Derived from cost lines; not independently checked | Not checked |
| EBITDA margin | 24.13% | 15,555 ÷ 64,468 | Match |
| Net profit margin | 23.36% | 15,059 ÷ 64,468 | Match |
| Return on equity | 30.86% | 15,040 ÷ 48,739 | Match |
| Liabilities to assets | 38.55% | 30,744 ÷ 79,752 | Match |
| Current ratio | 1.22x | 19,021 ÷ 15,549 | Match |
| Cash conversion | 0.73x | 10,999 ÷ 15,059 | Match |
| Revenue growth | 5.12% | 64,468 ÷ 61,328 − 1 | Match |
| PAT growth | 41.12% | 15,059 ÷ 10,671 − 1 | Match |

## 3. Tata Sons, consolidated, FY 2025-26

| Indicator | Printed value | App value | Page | Result |
|---|---|---|---|---|
| Total revenue from operations | 6,49,325.09 | 6,49,325.09 | 181 | Match |
| Total income | 6,61,399.21 | 6,61,399.21 | 181 | Match |
| Profit before tax (continuing operations) | 53,230.19 | 53,230.19 | 181 | Match |
| Profit for the year | 26,615.72 | 26,615.72 | 181 | Match |
| Profit attributable to owners | 17,923.42 | 17,923.42 | 181 | Match |
| Finance costs | 32,416.31 | 32,416.31 | 181 | Match |
| Depreciation, amortisation and impairment | 25,324.95 | 25,324.95 | 181 | Match |
| Basic and diluted EPS (₹) | 4,41,499 | 4,41,499 | 181 | Match |
| Total assets | 11,00,694.70 | 11,00,694.70 | 180 | Match |
| Total equity | 3,51,131.34 | 3,51,131.34 | 180 | Match |
| Equity share capital | 40.23 | 40.23 | 180 | Match |
| Other equity | 2,87,626.57 | 2,87,626.57 | 180 | Match |
| Cash and cash equivalents | 22,403.78 | 22,403.78 | 180 | Match |
| Net cash generated from operations | 24,237.22 | 24,237.22 | 183 | Match |

Checks on the derived figures:
- Equity split: owners' equity 2,87,666.80 + non-controlling interests 63,464.54 = 3,51,131.34 (total equity). Matches the printed total.
- Total liabilities: the app derives 7,49,563.36 as total assets − total equity. The report does not print this figure directly. It is consistent with the balance sheet.
- EBITDA: 53,230.19 + 32,416.31 + 25,324.95 = 1,10,971.45. Matches the app.
- Revenue growth 16.81% and PAT growth −35.06% both match the printed prior-year figures.

**Gross margin is not comparable for this company.** The app shows 68.71%. It is calculated from materials, purchases and inventory changes only. Tata Sons' expenses also include employee benefits (₹1,89,005.84 Cr) and other expenses (₹1,53,011.03 Cr), which are not in the calculation. The figure overstates the margin. Treat it as not meaningful for this company.

## Issues found in this validation

1. **HUL EPS label (fix needed).** The app shows continuing-operations EPS (₹45.25) under the heading "Basic EPS". The report also prints total EPS of ₹64.01 including discontinued operations. The label should say "Basic EPS, continuing operations", and the total should also be shown.
2. **Tata Sons gross margin (fix needed).** The derived gross margin of 68.71% excludes employee and other operating costs. It should be marked "not comparable" for companies whose cost structure differs, or removed for financial and holding companies.
3. **Current ratio for Tata Sons.** Blank, as e[2026-12-13T23-01_export.csv](https://github.com/user-attachments/files/36296708/2026-12-13T23-01_export.csv)xpected. Financial companies don't report current assets and liabilities. The app should show "not applicable" rather than a blank.
4. **HUL gross margin not independently checked.** The app's 50.17% comes from the derived formula. Its inputs should be matched to the P&L before it is relied on.
5. **Reliance ROE display.** The export holds 8.935 (rounded to 4 decimals) and the app displays 8.93%. The correct two-decimal figure is 8.93%.

## Limitations of this validation

- Three reports tested, all consolidated. Standalone figures were checked in earlier tests only for a few lines.
- Banks, NBFCs and insurers were not tested.
- Scanned PDFs are not supported.
- Derived ratios depend on the definitions in the app. Company-published ratios can differ.
