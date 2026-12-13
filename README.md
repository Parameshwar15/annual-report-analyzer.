# Annual Report Analyzer

Upload an Indian annual report PDF and get the main financial figures in ₹ crore or lakh, with the exact line from the report that each figure came from. You can compare several companies side by side, look at the results in charts, search any line item, and optionally generate a short analyst note with an AI model.

I built this because pulling the same ten numbers out of many annual reports by hand is slow, and it's easy to pick the wrong line. The app does the first pass, so you can spend your time on the parts that need judgment.

**Live app:** https://annual-report-analyzer-ai.streamlit.app

---

## What it does

**Figures**
- **Extracts 24 indicators** from a text-based annual report: revenue, total income, gross profit, EBITDA, profit before tax, profit after tax, profit attributable to owners, EPS, total assets, liabilities, equity, cash, operating cash flow and more.
- **Calculates ratios:** gross margin, EBITDA margin, net margin, return on equity, liabilities to assets, current ratio, cash conversion, and revenue and profit growth.
- **Shows the source line** for every figure, with the PDF page number, so you can check it in seconds.
- **Reads the units** ("in ₹ crore", "in lakhs", and so on) and lets you override them.
- **Chooses consolidated or standalone** statements. If the requested basis isn't in the report, the app uses the other one and tells you so.
- **Runs consistency checks,** such as whether total assets equal total equity plus liabilities, and whether owners' profit is less than total profit.
- **Lets you type in any missing figure** yourself. Ratios that depend on it update straight away.
- **Searches any line item** in the full text, for example "Research and development" or "Inventories".
- **Formats money the Indian way:** ₹ 10,75,675 Cr, not ₹ 1,075,675 Cr.

**Charts**

*For a single report*, a Charts section appears under the consistency checks, with six charts:
- **Income and profit:** revenue, gross profit, EBITDA, profit before tax, profit after tax and profit to owners, as bars.
- **Balance sheet:** total assets, total liabilities, total equity and owners' equity.
- **Margins and returns:** gross, EBITDA and net margin, return on equity and liabilities to assets, as horizontal bars in percent.
- **Profit versus cash:** profit after tax, operating cash flow and cash and equivalents.
- **How total assets are funded:** a donut chart of liabilities against equity.
- **Growth:** revenue and profit growth year on year.

*For a comparison of several companies*, a Company charts section shows every company side by side:
- Scale and profit
- Balance sheet scale
- Margins and returns
- Cash generation
- Year-on-year growth
- Leverage and liquidity

*Build your own chart* lets you choose any indicators and any of seven chart types: bar, horizontal bar, line, pie, scatter (for example, revenue against profit across companies), radar (a relative profile for each company) and heatmap (a grid of indicators by company). Chart presets (Overall, Profitability, Balance sheet, Cash flow) give you a starting selection.

All amounts in the charts follow the **Display amounts in** setting (₹ crore, ₹ lakh or rupees).

**Comparing and exporting**
- **Compares several reports** in tables, grouped into tabs for profitability, balance sheet, cash flow and growth.
- **Exports CSV files** of the figures for one report and of the comparison.
- **Writes an AI analyst note** from the extracted figures, using OpenAI, DeepSeek, Google Gemini or Mistral. You bring your own API key.

## Who it's for

- Students and analysts doing a first screen of listed companies
- Finance students working through real annual reports
- Small finance teams comparing peers

## How to run it on your own computer

### What you need

- Windows (the steps below use Windows; macOS and Linux work with small changes)
- Python 3.12, 3.13 or 3.14 from python.org. When you install it, tick **"Add python.exe to PATH"**.
- A code editor such as VS Code (optional, but it makes editing files easier)

### Steps

1. **Download the project.** Clone the repository or download it as a ZIP and unzip it. You should have `app.py`, `indicators.py`, `hero_ui.py`, `requirements.txt` and a `.streamlit` folder.

2. **Open a terminal in the project folder.** In File Explorer, open the folder, click the address bar, type `cmd`, and press Enter.

3. **Create a virtual environment.** This keeps the project's libraries separate from everything else on your computer.
   ```
   python -m venv venv
   ```

4. **Activate it.**
   ```
   venv\Scripts\activate
   ```
   You should see `(venv)` at the start of the line. On macOS or Linux, use `source venv/bin/activate`.

5. **Install the libraries.** This takes a few minutes the first time.
   ```
   pip install -r requirements.txt
   ```

6. **Start the app.**
   ```
   streamlit run app.py
   ```
   Your browser opens at `http://localhost:8501`. If it doesn't, open that address yourself.

7. **Upload a report.** Click the upload box and choose a text-based PDF. Large reports can take one to three minutes. Check the green message at the top: it shows the units and basis the app used.

8. **Look at the results.** Scroll down to the figures, the consistency checks, the charts and the source-line table.

9. **Stop the app** by clicking the terminal window and pressing **Ctrl + C**.

The next time you use the app, you only need steps 2, 4 and 6.

## Using the AI analyst note (optional)

The AI note is the only part that needs an internet connection and an API key. Everything else runs on your computer.

1. Get a key from your chosen provider.
2. In the sidebar, pick the provider from **AI provider** and paste the key.
3. Click **Generate AI analyst note** below the figures.

The model only sees the extracted numbers, not the PDF. Treat the note as a draft and check its claims against the report. Keys are used for the current session only and are never saved to a file in the project.

## Getting a report to test with

- Search for "[company name] annual report 2025-26 pdf", or
- Go to bseindia.com or nseindia.com, search for the company, and open its annual report.

Use a **text-based** PDF. If you can't select any text in the PDF, it's a scanned copy, and the app can't read it.

## What has been tested

The extraction has been checked against the printed statements of three reports, with the results recorded in `VALIDATION.md`:

- Reliance Industries, Integrated Annual Report 2025-26 (consolidated)
- Hindustan Unilever, Annual Report 2025-26 (consolidated)
- Tata Sons, Annual Report FY26 (consolidated)

Standalone statements were checked only for a few lines. Banks, NBFCs and insurers have not been tested.

## Strengths

- **Quick first pass.** A report that would take twenty minutes to scan for numbers gives you a table and charts in a couple of minutes.
- **Every number can be checked.** The source-line column shows the PDF page and the line each value came from.
- **Built for Indian reports.** Indian digit grouping, ₹ crore and lakh, Ind AS line-item names, and consolidated or standalone choice.
- **Comparison built in.** Several companies can be compared in tables and charts at once.
- **Honest about gaps.** When a figure isn't found, the app says so and gives you a box to type it in yourself. It doesn't guess.
- **Free to run.** The core features need no paid service.

## Limitations

Please read these before you rely on the output.

- **Text-based PDFs only.** Scanned reports need OCR first, and the app doesn't do that.
- **It reads text patterns, not meaning.** It finds lines by their labels. If a company uses an unusual label, a figure can be missed or taken from the wrong row.
- **Some figures are calculated, not reported.** Gross margin, EBITDA, total liabilities (when not printed) and growth rates are derived. They can differ from what the company publishes, and gross margin is not comparable for every company (see the validation log for an example).
- **Financial companies show gaps.** Banks, NBFCs and insurers report in different formats. For example, a holding company may not report current assets, so the current ratio is left blank.
- **Units and basis can be misread.** Auto-detect works on most reports, but check the units message at the top of the results.
- **Limited testing.** Three reports have been checked. Results will vary with layout, so test your own reports before relying on them.
- **Large files are slow.** A 400-page report can take a few minutes on an ordinary laptop.
- **The app processes uploaded files on the server that runs it.** Files are not stored by the app, but the app is public, so don't upload confidential documents.
- **The AI note is only as good as the numbers.** It can still write confident sentences about a wrong figure.
- **Not investment advice.** This tool helps you read reports faster. It doesn't tell you what to buy or sell.

## Tips for accurate results

- Check the **Units** and **Statement basis** settings before reading the numbers.
- Compare two or three key figures with the report's balance sheet and profit and loss statement.
- If an indicator is missing, type it into the box in the "not found" section rather than guessing.
- For banks and financial companies, expect gaps. Read the bank's own financial summary alongside the app's output.

## Project structure

```
annual-report-analyzer/
├── app.py            # The web interface: upload, tables, charts, AI note
├── indicators.py     # Reads the PDF and extracts the figures
├── hero_ui.py        # The header banner
├── requirements.txt  # Libraries to install
├── VALIDATION.md     # Checks of the extracted figures against the printed reports
├── validation/       # CSV exports from the app used in the validation
└── .streamlit/
    └── config.toml   # Dark theme settings
```

## Built with

Streamlit (interface), pdfplumber (reads PDF text), pandas (tables), Plotly (charts) and the OpenAI Python client (AI notes).

## About this project

I'm a finance and accounting student with a background in accounts and operations. I built this tool to speed up a task I kept doing by hand: pulling the same financial figures from annual reports and checking them against the source.

**How the project was built:** I used an AI assistant (Claude) to help write the code. I defined what the tool should do, chose the indicators, ratios and charts, set up the environment, ran and debugged the app, tested it on real annual reports, and checked the outputs against the printed statements. I can explain how each file works and why it is structured the way it is.

### What I learned

- **Python for a real application:** organising code across several files, using functions, dictionaries and lists, and reading a file's bytes into memory.
- **Working with PDFs:** extracting text and word positions with pdfplumber, rebuilding table rows from them, and handling notes, dashes, brackets and currency symbols that PDFs print in different ways.
- **Finding the right statement:** locating the balance sheet, P&L and cash flow pages by their titles and content, and choosing consolidated or standalone figures.
- **Financial analysis:** reported versus derived figures, how units such as crore and lakh change a result, why total liabilities and ratios can differ from company-published figures, and which checks catch extraction errors.
- **Data handling:** building tables with pandas, reshaping data for comparison, and formatting numbers in Indian digit grouping.
- **Data visualisation:** choosing the right chart for each question (bars for size, lines for trends, donuts for shares, radar and heatmaps for profiles), building charts with Plotly, and keeping colours and labels consistent across charts.
- **Building a web app:** creating an interactive interface with Streamlit, managing sidebar settings and session state, caching slow work, laying out columns and tabs, and styling the interface with CSS.
- **Working with APIs safely:** calling an external AI service with a user-supplied key and keeping keys out of source code.
- **Testing and validation:** comparing software output with printed source figures, recording each mismatch with its cause, and fixing and re-checking.
- **Development tools:** using a terminal, Python virtual environments, `pip` and `requirements.txt`, Git and GitHub, and deploying to a public URL.
- **Debugging:** reading error messages, tracing them to a file and line, and fixing problems such as import errors, indentation and stray text pasted into code.

### Skills demonstrated

| Area | Evidence |
|---|---|
| Financial statement analysis | Ratio definitions, derived versus reported figures, consolidated and standalone choice, consistency checks |
| Data visualisation | Single-report and comparison charts, seven chart types, consistent colour palette, chart presets |
| Validation and critical thinking | Printed-page checks in `VALIDATION.md`, documented mismatches and their causes, exported CSVs for review |
| Python programming | Multi-file project, functions, dictionaries, regular expressions, error handling |
| Data engineering basics | PDF text and word-position parsing, row reconstruction, pattern matching, statement detection |
| Web app development | Streamlit interface, custom CSS theme, responsive cards, sidebar settings, caching |
| Software deployment | Public app on Streamlit Community Cloud, version-controlled on GitHub |

### Validation

The results are in `VALIDATION.md`. For each report I compared the app's figures with the printed statement pages, recalculated the derived ratios by hand, and recorded every mismatch with its cause. The exports used in the check are in the `validation/` folder.

### What I would improve next

- Add bank, NBFC and insurance layouts, which use different line-item names.
- Test on a larger sample of reports and measure accuracy for each indicator.
- Label the EPS figure clearly when a company reports both continuing and total EPS.
- Mark gross margin as "not comparable" for companies whose cost structure differs.
- Show "not applicable" instead of a blank for ratios that don't apply to a company.

## License

Add your preferred license here, for example MIT.
