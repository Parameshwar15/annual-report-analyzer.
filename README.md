# Annual Report Analyzer

Upload an Indian annual report PDF and get the main financial numbers in ₹ crore or lakh within a minute or two, with the exact line from the report each number came from. You can compare several companies side by side, search any line item, and optionally generate a short analyst note with an AI model.

I built this because pulling the same ten numbers out of forty annual reports by hand is slow, and it's easy to pick the wrong line. The app does the first pass so you can spend your time on the parts that need judgment.

**Live app:** (https://annual-report-analyzer-15.streamlit.app/)*

---

## What it does

- **Extracts 24 indicators** from a text-based annual report: revenue, operating costs, profit before tax, profit after tax, profit attributable to owners, total assets, liabilities, equity, cash, operating cash flow, EPS and more.
- **Calculates ratios:** gross margin, EBITDA margin, net margin, ROE, liabilities to assets, current ratio, cash conversion, and revenue and profit growth.
- **Shows the source line** for every extracted figure, so you can check it against the report in a few seconds.
- **Reads the units** from the report ("in ₹ crore", "in lakhs", and so on) and lets you override them if the detection is wrong.
- **Lets you choose consolidated or standalone** figures.
- **Runs consistency checks,** such as whether total assets match total equity plus liabilities.
- **Searches any line item** in the full text, such as "Research and development" or "Inventories".
- **Compares multiple reports** in tables, with grouped tabs for profitability, solvency, cash flow and growth.
- **Draws charts:** bar, horizontal bar, line, pie, scatter, radar and heatmap.
- **Exports CSV files** of the figures and comparisons.
- **Writes an AI analyst note** from the extracted figures, using OpenAI, DeepSeek, Google Gemini or Mistral. You bring your own API key.
- **Formats money the Indian way:** ₹ 12,34,567.80, not ₹ 1,234,567.80.

## Who it's for

- Equity research analysts doing a first screen of companies
- Finance students working through real annual reports
- Small finance teams comparing peers
- Anyone who wants the headline numbers without reading 300 pages first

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

7. **Upload a report.** Click the upload box, choose a text-based PDF, and wait. Large reports can take one to three minutes.

8. **Stop the app** by clicking the terminal window and pressing **Ctrl + C**.

The next time you use the app, you only need steps 2, 4 and 6.

## Using the AI analyst note (optional)

The AI note is the only part that needs an internet connection and an API key. Everything else runs locally.

1. Get a key from your chosen provider.
2. In the sidebar, pick the provider from **AI provider** and paste the key.
3. Click **Generate AI analyst note** below the figures.

The model only sees the extracted numbers, not the PDF. Treat the note as a draft and check its claims against the report. Keys are used for the current session only and are never saved to a file in the project.

## Getting a report to test with

- Search for "[company name] annual report 2024-25 pdf", or
- Go to bseindia.com or nseindia.com, search for the company, and open the Annual Report section.

Use a **text-based** PDF. If you can't select any text in the PDF, it's a scanned copy, and the app can't read it.

Good first tests are large companies with clean reports, such as Infosys, TCS, Reliance or HDFC Bank. Start with one report before you try a batch.

## Strengths

- **Quick first pass.** A report that would take twenty minutes to scan for numbers gives you a table in under two minutes.
- **You can check every number.** The source-line column shows where each value came from, so nothing is a black box.
- **Built for Indian reports.** Indian digit grouping, ₹ crore and lakh, Ind AS line-item names, and consolidated or standalone choice.
- **Private by default.** Files are processed in memory on the machine running the app. Nothing is stored after the session.
- **Free to run.** The core features need no paid service.
- **Honest about gaps.** When a figure isn't found, the app says so and gives you a box to type it in yourself.

## Limitations

Please read these before you rely on the output.

- **Text-based PDFs only.** Scanned reports need OCR first, and the app won't do that for you.
- **It reads text patterns, not meaning.** It finds lines by their labels. If a company uses an unusual label, a figure can be missed or pulled from the wrong row.
- **Some figures are calculated, not reported.** Gross margin, EBITDA, total liabilities and the growth rates are derived, and they can differ from what the company publishes.
- **Units and basis can be misread.** Auto-detect works on most reports, but check the units message at the top of the results.
- **Tested on a limited set of reports.** Results will vary with layout, and banks, insurers and NBFCs use different formats that this app doesn't handle well.
- **Large files are slow.** A 400-page report can take a few minutes on an ordinary laptop.
- **The AI note is only as good as the numbers.** It can still write confident sentences about a wrong figure.
- **Not investment advice.** This tool helps you read reports faster. It doesn't tell you what to buy or sell.

## Tips for accurate results

- Check the **Units** and **Statement basis** settings before reading the numbers.
- Compare two or three key figures with the report's balance sheet and profit and loss statement.
- If an indicator is missing, use the **Fill in manually** box instead of guessing.
- For banks and financial companies, expect gaps. Read the bank's own financial summary alongside the app's output.

## Project structure

```
annual-report-analyzer/
├── app.py            # The web interface: upload, tables, charts, AI note
├── indicators.py     # Reads the PDF and extracts the figures
├── hero_ui.py        # The header banner
├── requirements.txt  # Libraries to install
├── VALIDATION.md     # Manual checks of extracted figures against reports
└── .streamlit/
    └── config.toml   # Dark theme settings
```

## Built with

Streamlit, pdfplumber, pandas, Plotly and the OpenAI Python client.

## About this project

I'm a finance and accounting student with a background in accounts and operations. I built this tool to speed up a task I kept doing by hand: pulling the same financial figures from annual reports and checking them against the source.

**How the project was built:** I used an AI assistant (Claude) to help write the first version of the code. I was responsible for defining what the tool should do, choosing the indicators and ratios, setting up the environment, running and debugging the app, testing it on real annual reports, and checking the outputs against the reports. I can explain how each file works and why it is structured the way it is.

### What I learned

- **Python for a real application:** organising code across several files, using functions, dictionaries and lists, and reading a file's bytes into memory.
- **Working with PDFs:** extracting text from a document with pdfplumber, handling line breaks and inconsistent spacing, and writing matching rules that tolerate small layout differences.
- **Financial analysis:** the difference between reported and derived figures, consolidated and standalone statements, how units such as crore and lakh change a result, and which consistency checks catch extraction errors.
- **Data handling and presentation:** building tables with pandas, charts with Plotly, and formatting numbers in Indian digit grouping.
- **Building a web app:** creating an interactive interface with Streamlit, managing sidebar settings and session state, and exporting results as CSV and Markdown.
- **Working with APIs safely:** calling an external AI service with a user-supplied key and keeping keys out of source code.
- **Development tools:** using a terminal, Python virtual environments, `pip` and `requirements.txt`, Git and GitHub, and deploying to a public URL.
- **Debugging:** reading error messages, tracing them to a file and line, and fixing environment problems such as PATH settings and missing dependencies.

### Skills demonstrated

| Area | Evidence |
|---|---|
| Financial statement analysis | Ratio definitions, source-line traceability, consistency checks |
| Validation and critical thinking | Manual checks of extracted figures against the reports (see `VALIDATION.md`) |
| Python programming | Multi-file project, functions, data structures, error handling |
| Data engineering basics | PDF parsing, text normalisation, pattern matching |
| Software deployment | Public app on Streamlit Community Cloud, version-controlled on GitHub |

### Validation

I tested the extraction on the reports listed in `VALIDATION.md`. For each report I compared the app's figures with the original statements and recorded any mismatch, missing value or unit error, and what I changed in response.

### What I would improve next

- Add bank and NBFC layouts, which use different line-item names.
- Test on a larger sample of reports and measure accuracy for each indicator.
- Replace pattern matching with table extraction for reports where the layout is clean.
- Add a comparison against company-published ratios to flag differences.
