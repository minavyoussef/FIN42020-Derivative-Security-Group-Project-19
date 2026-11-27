"""Group 19 results browser. Run: streamlit run group-project/app.py

Dependencies: streamlit, pandas. Reads the notebook's output/results exports;
never executes the notebook, calls the market-data API, or recalculates models.
"""
from pathlib import Path

import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / "output" / "results"
SECTIONS = ("1. Put-call parity", "2. Implied volatility", "3. Delta hedging", "4. Volatility trade")


def read(section, name):
    """Read fresh exports on each interaction so notebook updates remain visible."""
    path = RESULTS / section / name
    if not path.is_file():
        st.error(f"Missing notebook output: {path.relative_to(ROOT)}. Run the notebook to export its results.")
        st.stop()
    try:
        frame = pd.read_csv(path)
    except (OSError, ValueError) as exc:
        st.error(f"Cannot read {name}: {exc}")
        st.stop()
    if frame.empty:
        st.info(f"The notebook export {name} has no observations.")
        st.stop()
    return frame


def table(frame, filename):
    st.dataframe(frame, hide_index=True, width="stretch")
    st.download_button("Download displayed data", frame.to_csv(index=False), filename, "text/csv", key=filename)


def plot(section, name, caption):
    path = RESULTS / section / name
    if path.is_file():
        st.image(str(path), caption=caption, width="stretch")
    else:
        st.info(f"Plot not exported: {name}")


def main():
    st.set_page_config(page_title="Group 19 | NVDA", page_icon="📈", layout="wide")
    st.title("NVIDIA options")
    st.caption("Group 19 · Trade date: 18 September 2026 · Expiry: 16 October 2026")

    # Master: four analyses, each with a compact outcome from notebook exports.
    parity = read("put_call_parity", "trade_date_parity_results.csv")
    iv = read("implied_volatility", "iv_results.csv")
    hedge_pnl = read("delta_hedging", "iv_delta_hedge_pnl.csv")
    trade = read("volatility_trade", "spread_results.csv")
    decisions = read("volatility_trade", "strategy_decisions.csv").iloc[0]
    total = hedge_pnl.loc[hedge_pnl.component.eq("Total hedged P&L"), "per_standard_contract"].iloc[0]
    atm_index = (iv.strike - iv.stock_close.iloc[0]).abs().idxmin()
    atm = iv.loc[atm_index]
    outside = parity.outside_option_quote_interval.astype(str).str.lower().eq("true").sum()
    trade_outcomes = "; ".join(f"{row.Version}: ${row.pnl_per_standard_spread:,.2f}" for row in trade.itertuples())
    with st.sidebar:
        st.header("Analyses")
        selected = st.radio("Choose a section", SECTIONS, captions=[
            f"{len(parity)} strikes · {outside} outside the quote interval",
            f"ATM call midpoint IV: {atm.call_bsm_iv:.2%}",
            f"IV hedge P&L: ${total:,.2f} per contract",
            f"{decisions['strategy']} · {trade_outcomes}",
        ])
        st.divider()
        st.caption("Source: FIN42020-NVDA-Project.ipynb and its saved result exports.")

    # Detail: only the selected analysis is rendered.
    st.header(selected)
    if selected == SECTIONS[0]:
        a, b, c = st.columns(3)
        a.metric("Trade-date strikes", len(parity))
        b.metric("Outside option quote interval", int(outside))
        near = parity[parity.strike.between(190, 230)]
        c.metric("Mean residual · strikes 190–230", f"${near.parity_residual_last.mean():.3f}/share")
        st.write("Compare observed call-minus-put prices with the discounted-strike parity benchmark. Quote differences alone do not establish executable arbitrage.")
        st.latex(r"R=(C-P)-(S-Ke^{-rT})")
        scope = st.radio("Strike range", ["Near the money (190–230)", "All strikes"], horizontal=True)
        shown = near if scope.startswith("Near") else parity
        st.line_chart(shown.set_index("strike")[["parity_residual_last"]], y_label="USD per share")
        table(shown[["strike", "call_last", "put_last", "parity_residual_last", "outside_option_quote_interval"]], "parity_results.csv")
        with st.expander("Fixed-strike residuals over time"):
            daily = read("put_call_parity", "fixed_strike_residuals.csv")
            st.caption(f"Strike: {daily.strike.iloc[0]:g}")
            st.line_chart(daily.set_index("date")[["parity_residual_last"]], y_label="USD per share")
            table(daily, "fixed_strike_residuals.csv")
        with st.expander("Original notebook plot"):
            plot("put_call_parity", "trade_date_parity.png", "Trade-date residuals across all strikes")

    elif selected == SECTIONS[1]:
        a, b, c = st.columns(3)
        a.metric("ATM strike", f"${atm.strike:g}")
        b.metric("ATM call midpoint IV", f"{atm.call_bsm_iv:.2%}")
        c.metric("ATM put midpoint IV", f"{atm.put_bsm_iv:.2%}")
        st.write("Black–Scholes implied volatility is solved from market prices. Missing estimates remain gaps where the notebook could not obtain a valid IV.")
        basis = st.selectbox("Price basis", ["Bid–ask midpoint", "Last trade", "Provider IV"])
        near_only = st.checkbox("Show near-money strikes (205–235)", value=True)
        shown = iv[iv.strike.between(205, 235)].copy() if near_only else iv.copy()
        columns = {"Bid–ask midpoint": ["call_bsm_iv", "put_bsm_iv"], "Last trade": ["call_bsm_iv_last", "put_bsm_iv_last"], "Provider IV": ["call_implied_volatility", "put_implied_volatility"]}[basis]
        curves = shown.set_index("strike")[columns].mul(100)
        curves.columns = ["Call IV", "Put IV"]
        st.line_chart(curves, y_label="Annualised volatility (%)")
        st.caption("Values in the table are annualised volatility in decimal form (0.30 = 30%).")
        table(shown[["strike", "stock_close"] + columns], "implied_volatility.csv")
        with st.expander("Solver outcomes"):
            table(read("implied_volatility", "iv_solver_summary.csv"), "iv_solver_summary.csv")
        with st.expander("Original notebook plots"):
            plot("implied_volatility", "call_iv_curve.png", "Call implied volatility")
            plot("implied_volatility", "put_iv_curve.png", "Put implied volatility")

    elif selected == SECTIONS[2]:
        ledger = read("delta_hedging", "iv_delta_hedge_ledger.csv")
        a, b, c = st.columns(3)
        a.metric("Hedged P&L / contract", f"${total:,.2f}")
        premium = hedge_pnl.loc[hedge_pnl.component.eq("Option premium received"), "per_standard_contract"].iloc[0]
        a_value = hedge_pnl.loc[hedge_pnl.component.eq("Option payoff paid"), "per_standard_contract"].iloc[0]
        b.metric("Premium received / contract", f"${premium:,.2f}")
        c.metric("Option payoff paid / contract", f"${abs(a_value):,.2f}")
        st.write("The notebook simulates selling the ATM call and rebalancing the stock hedge daily using implied volatility. Financing is included; transaction costs are excluded.")
        st.line_chart(ledger.set_index("date")[["hedged_position_value"]].mul(100), y_label="USD per 100-share contract")
        st.subheader("P&L components")
        table(hedge_pnl[["component", "per_standard_contract"]], "hedge_pnl.csv")
        st.info("The notebook has not yet exported the 22-day historical-volatility hedge. A comparison will be available when that analysis is completed.")
        with st.expander("Daily hedge ledger"):
            st.caption("The original notebook ledger uses per-share units; the chart above scales position value by 100.")
            table(ledger, "iv_delta_hedge_ledger.csv")

    else:
        a, b, c = st.columns(3)
        a.metric("Selected strategy", str(decisions["strategy"]))
        b.metric("Historical volatility", f"{decisions.historical_volatility:.2%}")
        c.metric("ATM implied volatility", f"{decisions.atm_iv:.2%}")
        st.write("The notebook selects the spread using the trade-date volatility comparison and stability rule, then evaluates its payoff at expiry.")
        st.caption(f"Volatility state: {decisions.volatility_state}. Results below are per standard 100-share spread and include financing.")
        for col, row in zip(st.columns(len(trade)), trade.itertuples()):
            col.metric(f"{row.Version} · net P&L", f"${row.pnl_per_standard_spread:,.2f}")
        plot("volatility_trade", "spread_payoff_and_pnl.png", "Notebook payoff and P&L at expiry")
        version = st.selectbox("Spread implementation", trade.Version.tolist())
        legs = read("volatility_trade", "spread_legs.csv")
        st.subheader("Spread legs")
        table(legs[legs.Version.eq(version)], "spread_legs.csv")
        with st.expander("Outcome and selection inputs"):
            table(trade, "spread_results.csv")
            table(read("volatility_trade", "strategy_decisions.csv"), "strategy_decisions.csv")
        with st.expander("Trade-date volatility comparison"):
            plot("volatility_trade", "volatility_comparison.png", "Implied versus historical volatility")


if __name__ == "__main__":
    main()
