# FIN42020 Derivative Securities - Group 19 - NVIDIA (NVDA) - [(Streamlit Live Application)](https://fin42020-derivative-security-group-project-19-nvda.streamlit.app)

An option-pricing, hedging and volatility-trading project developed for FIN42020 Derivative Securities at UCD Michael Smurfit Graduate Business School.

The project examines NVIDIA (NVDA) options through put-call parity, implied-volatility estimation, daily delta hedging and volatility spreads. A separate notebook extends the volatility-trading analysis using a GARCH forecast.

---

## Overview

The analysis uses **18 September 2026** as the trade date and **16 October 2026** as the option expiry, covering a 28-calendar-day option life.

The four analyses address:

- Whether call and put prices agree with the put-call parity benchmark
- How implied volatility varies across strikes and option types
- How daily delta hedging changes the exposure and profit of a short ATM call
- How a trade-date volatility view informs the selection and outcome of an options spread

The notebook's data pipeline uses Alpha Vantage stock prices, historical option chains and three-month US Treasury yields. Stock history begins on 18 June 2026 to support rolling historical-volatility estimates. The dashboard reads saved notebook results rather than fetching prices or recalculating option models.

---

## Motivation

Option pricing, hedging and trading decisions depend on a consistent set of market inputs. This project connects data preparation and validation with four practical analyses, showing how observed prices, volatility assumptions and financing affect the interpretation of results.

The Streamlit application presents a Home page with the group contributors and workflow diagram, followed by four analysis views containing outcome summaries, interactive charts, heatmap tables and CSV downloads.

The GARCH extension compares an option-life volatility forecast with ATM implied volatility while retaining the original spread-selection and financing conventions.

---

## Project Workflow

The workflow starts with market data preparation and continues through four analyses:

1. **Market Data Preparation and Validation**  
   Stock prices, option chains and Treasury yields are combined into consistent inputs. Checks cover dates, identifiers, duplicates, numeric values, prices, quotes, maturity and rate conversions; quote-quality issues are flagged for review.

2. **Put-Call Parity**  
   Matched call and put prices are compared with the discounted-strike benchmark across strikes and through time for a fixed strike. Bid-ask ranges and stale prices inform the interpretation of apparent discrepancies.

3. **Implied Volatility**  
   Black-Scholes implied volatility is estimated numerically from option prices. Call and put curves are compared across strikes, with provider IVs and last-price estimates available as cross-checks.

4. **Delta Hedging**  
   A market maker's short ATM call is hedged by rebalancing shares each day. The notebook records the share ledger, financing cash flows and terminal profit or loss. The current saved notebook exports contain the implied-volatility hedge; the historical-volatility comparison is not yet exported by that notebook.

5. **Volatility Trade**  
   Historical volatility and ATM IV inform the choice of butterfly, straddle or strangle under an illustrative stability rule and premium budget. The selected legs are fixed before evaluating the expiry payoff and financed P&L. The sibling GARCH notebook replaces the historical-volatility signal with a forecast estimated using only trade-date and earlier returns.

![End-to-end NVIDIA derivatives project workflow](e2e-flow-diagram.png)

---

## Repository Contents

| Path | Description |
| --- | --- |
| [`nvida-options-dashboard.py`](nvida-options-dashboard.py) | Single-file Streamlit dashboard |
| [`FIN42020-Derivative-Securities-Group-Project-19-NVDA.ipynb`](FIN42020-Derivative-Securities-Group-Project-19-NVDA.ipynb) | Main four-part analysis notebook |
| [`FIN42020-Derivative-Securities-Group-Project-19-NVDA.html`](FIN42020-Derivative-Securities-Group-Project-19-NVDA.html) | HTML export with embedded notebook images |
| [`FIN42020-Derivative-Securities-Group-Project-19-NVDA-Volatility Trade GARCH.ipynb`](FIN42020-Derivative-Securities-Group-Project-19-NVDA-Volatility%20Trade%20GARCH.ipynb) | Standalone Section 4 GARCH extension using the prepared data |
| [`FIN42020-Derivative-Securities-Group-Project-19-NVDA-Volatility Trade GARCH.html`](FIN42020-Derivative-Securities-Group-Project-19-NVDA-Volatility%20Trade%20GARCH.html) | GARCH HTML export with embedded images |
| [`output/processed/`](output/processed/) | Prepared datasets and data manifest |
| [`output/results/`](output/results/) | Saved analysis tables and plots, including separate GARCH results |
| [`report/report.pdf`](report/report.pdf) | Compiled project report |
| [`report/report.tex`](report/report.tex) | LaTeX report source |
| [`report/assets/`](report/assets/) | Report figures and cover logos |

---

## Running the Project

Clone the repository and create a virtual environment:

```bash
git clone https://github.com/minavyoussef/FIN42020-Derivative-Security-Group-Project-19.git
cd FIN42020-Derivative-Security-Group-Project-19
python3 -m venv .venv
source .venv/bin/activate
```

Install the dashboard and notebook dependencies:

```bash
python -m pip install streamlit pandas numpy altair matplotlib scipy requests ipython jinja2 notebook
```

Run the Streamlit application:

```bash
streamlit run nvida-options-dashboard.py
```

To reproduce the main analysis, open the notebook and run its cells in order:

```bash
jupyter notebook "FIN42020-Derivative-Securities-Group-Project-19-NVDA.ipynb"
```

After the main notebook has prepared the data, run the GARCH extension:

```bash
jupyter notebook "FIN42020-Derivative-Securities-Group-Project-19-NVDA-Volatility Trade GARCH.ipynb"
```

The GARCH notebook uses SciPy to fit GARCH(1,1); it does not require the `arch` package or an API key.

To rebuild the report with a LaTeX installation:

```bash
cd report
pdflatex -interaction=nonstopmode -halt-on-error report.tex
pdflatex -interaction=nonstopmode -halt-on-error report.tex
```

---

## Saved market data

The dashboard reads the committed exports under `output/results/` and can run without an Alpha Vantage API key. The main notebook reuses local raw CSV and JSON files under `output/raw/`, downloading missing files when necessary. Raw downloads are excluded from Git; the prepared datasets and analysis outputs are included.

For downloads, set `ALPHAVANTAGE_API_KEY` in the environment or in a local `.env` file at the repository root:

```dotenv
ALPHAVANTAGE_API_KEY=your_api_key_here
```

If no key is available when a download is needed, the notebook prompts for one. Alpha Vantage access permissions and request limits apply, including access to historical option chains. Keep `.env` local; it is excluded from version control.

The GARCH notebook reads `output/processed/section_4_volatility_trade_dataset.csv` and `output/processed/nvda_stock_daily.csv`. Its results are saved to `output/results/volatility_trade_garch/`, leaving the original historical-volatility outputs unchanged.

## Outputs

The project provides:

- Put-call parity residuals across strikes and dates
- Call and put implied-volatility curves and solver outcomes
- An implied-volatility delta-hedge ledger and P&L breakdown
- Volatility-spread decisions, positions, payoff curves and financed results
- GARCH parameters, variance forecasts and a comparison with the original trading signal
- An interactive dashboard, embedded HTML exports and a LaTeX report

The analyses illustrate one stock and one expiry using saved market observations. Last-traded prices may be stale, transaction costs are excluded from the hedge demonstration, and the GARCH estimation history is short. Apparent price discrepancies do not by themselves establish executable arbitrage, and observed trading outcomes do not establish future profitability.

---

## Authors

| Group member | Student number |
| --- | --- |
| Anay Yogesh Kulkarni | 26133050 |
| Ethan Sutton | 22381791 |
| Jose Francisco Aboytes Hernandez | 26123297 |
| Kaustubh Patil | 25205002 |
| Mina Youssef | 14200381 |

**Group 19**  
UCD Michael Smurfit Graduate Business School  
University College Dublin
