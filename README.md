# FIN42020 Derivative Securities — Group 19 — NVIDIA (NVDA)

NVIDIA options analysis covering put-call parity, implied volatility, delta hedging and volatility trading, with a GARCH extension and an interactive Streamlit dashboard.

**[Live dashboard](https://fin42020-derivative-security-group-project-19-nvda.streamlit.app)** · **[Report](report/report.pdf)** · **[Presentation](FIN42020-Group19-NVDA-Presentation.pptx)** · **[Excel model](FIN42020-Group19-NVDA-Model.xlsx)**

Trade date: **18 September 2026** · Expiry: **16 October 2026**  
Developed for UCD Michael Smurfit Graduate Business School.

## Workflow

Market data preparation and validation feed four analyses:

1. **Put-call parity:** compare matched call and put prices across strikes and dates.
2. **Implied volatility:** estimate Black–Scholes IV and compare call and put curves.
3. **Delta hedging:** rebalance a short ATM call's stock hedge and track financing and P&L.
4. **Volatility trading:** select and evaluate option spreads using historical volatility or a GARCH forecast.

![End-to-end project workflow](e2e-flow-diagram.png)

## Project files

| Resource | Description |
| --- | --- |
| [Main notebook](FIN42020-Derivative-Securities-Group-Project-19-NVDA.ipynb) · [HTML](FIN42020-Derivative-Securities-Group-Project-19-NVDA.html) | Four-part analysis |
| [GARCH notebook](FIN42020-Derivative-Securities-Group-Project-19-NVDA-Volatility%20Trade%20GARCH.ipynb) · [HTML](FIN42020-Derivative-Securities-Group-Project-19-NVDA-Volatility%20Trade%20GARCH.html) | Section 4 extension using prepared data |
| [Dashboard](nvida-options-dashboard.py) | Interactive charts, heatmap tables and downloads |
| [Prepared data](output/processed/) · [Results](output/results/) | Saved notebook inputs and outputs |
| [LaTeX source](report/report.tex) | Report source and figures in `report/assets/` |

## Run locally

From the repository root:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
streamlit run nvida-options-dashboard.py
```

Open the notebooks with `jupyter notebook`. Run the main notebook before the GARCH extension if prepared data are missing.

The dashboard uses saved results and needs no API key. The main notebook downloads missing raw data from Alpha Vantage; set `ALPHAVANTAGE_API_KEY` in your environment or local `.env`. Credentials are excluded from Git; raw downloads are included in `output/raw/`. The GARCH notebook saves its results separately and uses only trade-date and earlier returns for estimation.

The saved main-notebook hedge exports currently cover the implied-volatility hedge. Results use one stock and expiry; stale prices, excluded transaction costs and the short GARCH estimation sample limit interpretation.

## Contributors

| Group member | Student number |
| --- | --- |
| Anay Yogesh Kulkarni | 26133050 |
| Ethan Sutton | 22381791 |
| Jose Francisco Aboytes Hernandez | 26123297 |
| Kaustubh Patil | 25205002 |
| Mina Youssef | 14200381 |
