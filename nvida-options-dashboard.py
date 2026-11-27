"""Group 19 results browser. Run: streamlit run group-project/app.py

Dependencies: streamlit, pandas. Reads the notebook's output/results exports;
never executes the notebook, calls the market-data API, or recalculates models.
"""
from pathlib import Path

import altair as alt
import numpy as np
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


def main():
    st.set_page_config(page_title="Group 19 | NVDA", page_icon="📈", layout="wide")
    st.title("FIN42020 Derivative Securities")
    st.caption("Group 19 · NVIDIA (NVDA) · Trade date: 18 September 2026 · Expiry: 16 October 2026")

    with st.sidebar:
        st.header("Project")
        page = st.radio("Navigation", ["Home", *SECTIONS], key="project_navigation")
        st.divider()
        st.caption("Source: notebook and its saved result exports.")

    if page == "Home":
        st.header("Group 19 – NVIDIA (NVDA)")
        st.write("Option pricing, put-call parity, implied volatility, delta hedging and volatility trading.")
        st.subheader("Contributors")
        contributors = pd.DataFrame([
            ("Anay Yogesh Kulkarni", "26133050"),
            ("Ethan Sutton", "22381791"),
            ("Jose Francisco Aboytes Hernandez", "26123297"),
            ("Kaustubh Patil", "25205002"),
            ("Mina Youssef", "14200381"),
        ], columns=["Group member", "Student number"])
        st.dataframe(contributors, hide_index=True, width="stretch")
        st.subheader("End-to-end project workflow")
        diagram = ROOT / "e2e-flow-diagram.png"
        if diagram.is_file():
            st.image(str(diagram), caption="Market data preparation and the four project analyses", width="stretch")
        else:
            st.info("The end-to-end workflow diagram is not available.")
        st.caption("Choose an analysis in the sidebar to explore its results.")
        return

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
    selected = page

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
        parity_table = shown[["strike", "call_last", "put_last", "parity_residual_last"]].copy()
        styled_parity = (
            parity_table.style
            .background_gradient(cmap="Blues", subset=["call_last", "put_last"])
            .background_gradient(cmap="RdBu", subset=["parity_residual_last"],
                                 vmin=-max(parity_table["parity_residual_last"].abs().max(), 0.001),
                                 vmax=max(parity_table["parity_residual_last"].abs().max(), 0.001))
            .format({"strike": "{:g}", "call_last": "{:.2f}", "put_last": "{:.2f}", "parity_residual_last": "{:.3f}"})
        )
        st.dataframe(styled_parity, hide_index=True, width="stretch")
        st.download_button("Download displayed data", parity_table.to_csv(index=False),
                           "parity_results.csv", "text/csv", key="parity_results.csv")
        with st.expander("Fixed-strike residuals over time", expanded=True):
            daily = read("put_call_parity", "fixed_strike_residuals.csv")
            st.caption(f"Strike: {daily.strike.iloc[0]:g}")
            st.line_chart(daily.set_index("date")[["parity_residual_last"]], y_label="USD per share")
            daily_table = daily[["date", "stock_close", "call_last", "put_last", "parity_residual_last"]].copy()
            residual_limit = max(daily_table["parity_residual_last"].abs().max(), 0.001)
            styled_daily = (
                daily_table.style
                .background_gradient(cmap="Blues", subset=["stock_close", "call_last", "put_last"])
                .background_gradient(cmap="RdBu", subset=["parity_residual_last"],
                                     vmin=-residual_limit, vmax=residual_limit)
                .format({"stock_close": "{:.2f}", "call_last": "{:.2f}", "put_last": "{:.2f}",
                         "parity_residual_last": "{:.3f}"})
            )
            st.dataframe(styled_daily, hide_index=True, width="stretch")
            st.download_button("Download displayed data", daily_table.to_csv(index=False),
                               "fixed_strike_residuals.csv", "text/csv", key="fixed_strike_residuals.csv")

    elif selected == SECTIONS[1]:
        a, b, c = st.columns(3)
        a.metric("ATM strike", f"${atm.strike:g}")
        b.metric("ATM call midpoint IV", f"{atm.call_bsm_iv:.2%}")
        c.metric("ATM put midpoint IV", f"{atm.put_bsm_iv:.2%}")
        st.write("Black–Scholes implied volatility is solved from market prices. Missing estimates remain gaps where the notebook could not obtain a valid IV.")
        basis = st.selectbox("Price basis", ["Bid–ask midpoint", "Last trade", "Provider IV"])
        shown = iv.copy()
        columns = {"Bid–ask midpoint": ["call_bsm_iv", "put_bsm_iv"], "Last trade": ["call_bsm_iv_last", "put_bsm_iv_last"], "Provider IV": ["call_implied_volatility", "put_implied_volatility"]}[basis]
        for title, chart_data in [
            ("Near-money strikes (205–235)", iv[iv.strike.between(205, 235)]),
            ("All strikes", iv),
        ]:
            st.subheader(title)
            curves = chart_data.set_index("strike")[columns].mul(100)
            curves.columns = ["Call IV", "Put IV"]
            st.line_chart(curves, y_label="Annualised volatility (%)")
        st.caption("Values in the table are annualised volatility in decimal form (0.30 = 30%).")
        table(shown[["strike", "stock_close"] + columns], "implied_volatility.csv")
        with st.expander("Solver outcomes", expanded=True):
            table(read("implied_volatility", "iv_solver_summary.csv"), "iv_solver_summary.csv")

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
        with st.expander("Daily hedge ledger", expanded=True):
            st.caption("The original notebook ledger uses per-share units; the chart above scales position value by 100.")
            numeric_columns = ledger.select_dtypes(include="number").columns.tolist()
            signed_columns = [column for column in numeric_columns
                              if any(term in column for term in ("pnl", "cash", "value", "traded"))]
            other_columns = [column for column in numeric_columns if column not in signed_columns]
            styled_ledger = ledger.style.format({column: "{:.4f}" for column in numeric_columns})
            if other_columns:
                styled_ledger = styled_ledger.background_gradient(cmap="Blues", subset=other_columns)
            for column in signed_columns:
                limit = max(ledger[column].abs().max(), 0.001)
                styled_ledger = styled_ledger.background_gradient(
                    cmap="RdBu", subset=[column], vmin=-limit, vmax=limit)
            st.dataframe(styled_ledger, hide_index=True, width="stretch")
            st.download_button("Download displayed data", ledger.to_csv(index=False),
                               "iv_delta_hedge_ledger.csv", "text/csv", key="iv_delta_hedge_ledger.csv")

    else:
        a, b, c = st.columns(3)
        a.metric("Selected strategy", str(decisions["strategy"]))
        b.metric("Historical volatility", f"{decisions.historical_volatility:.2%}")
        c.metric("ATM implied volatility", f"{decisions.atm_iv:.2%}")
        st.write("The notebook selects the spread using the trade-date volatility comparison and stability rule, then evaluates its payoff at expiry.")
        st.caption(f"Volatility state: {decisions.volatility_state}. Results below are per standard 100-share spread and include financing.")
        for col, row in zip(st.columns(len(trade)), trade.itertuples()):
            col.metric(f"{row.Version} · net P&L", f"${row.pnl_per_standard_spread:,.2f}")
        st.subheader("Historical and implied volatility")
        volatility = read("volatility_trade", "volatility_comparison.csv")
        near_volatility = volatility[volatility.strike.between(180, 260)]
        vol_curves = near_volatility.set_index("strike")[[
            "call_implied_volatility", "put_implied_volatility", "historical_vol_22"]].mul(100)
        vol_curves.columns = ["Call IV", "Put IV", "22-day historical volatility"]
        st.line_chart(vol_curves, y_label="Annualised volatility (%)")
        st.caption("Strikes 180–260. The horizontal historical-volatility line is the trade-date estimate.")

        st.subheader("Payoff and profit/loss at expiry")
        legs = read("volatility_trade", "spread_legs.csv")
        if legs.strike.nunique() > 1:
            padding = (legs.strike.max() - legs.strike.min()) / 2
        else:
            padding = max(float(legs.strike.iloc[0]) * 0.15, 10)
        price_grid = np.linspace(max(0, legs.strike.min() - padding), legs.strike.max() + padding, 301)
        chart_rows = []
        for result in trade.itertuples(index=False):
            version_legs = legs[legs.Version.eq(result.Version)]
            payoff = np.zeros_like(price_grid)
            for leg in version_legs.itertuples(index=False):
                intrinsic = (np.maximum(price_grid - leg.strike, 0) if leg.option_side == "call"
                             else np.maximum(leg.strike - price_grid, 0))
                payoff += leg.quantity * intrinsic
            # Recover the financed entry cost from the notebook's exported result.
            financed_cost = result.expiry_payoff - result.pnl_after_financing
            for label, values in [(f"{result.Version} payoff", payoff * 100),
                                  (f"{result.Version} net P&L", (payoff - financed_cost) * 100)]:
                chart_rows.extend({"Expiry stock price": price, "USD per spread": value, "Series": label}
                                  for price, value in zip(price_grid, values))
        chart_data = pd.DataFrame(chart_rows)
        curves = alt.Chart(chart_data).mark_line().encode(
            x=alt.X("Expiry stock price:Q", title="Expiry stock price (USD)"),
            y=alt.Y("USD per spread:Q", title="USD per 100-share spread"),
            color="Series:N",
            strokeDash=alt.condition(alt.expr.indexof(alt.datum.Series, "payoff") >= 0, alt.value([6, 4]), alt.value([1, 0])),
            tooltip=["Series:N", alt.Tooltip("Expiry stock price:Q", format=".2f"),
                     alt.Tooltip("USD per spread:Q", format=".2f")])
        zero = alt.Chart(pd.DataFrame({"zero": [0]})).mark_rule(color="gray").encode(y="zero:Q")
        settlement = read("delta_hedging", "iv_delta_hedge_ledger.csv")
        expiry_stock = float(settlement.sort_values("date").iloc[-1].stock_close)
        outcomes = pd.DataFrame({"Expiry stock price": [expiry_stock] * len(trade),
                                 "USD per spread": trade.pnl_per_standard_spread,
                                 "Series": trade.Version + " net P&L"})
        points = alt.Chart(outcomes).mark_point(size=90, filled=True).encode(
            x="Expiry stock price:Q", y="USD per spread:Q", color="Series:N",
            tooltip=["Series:N", alt.Tooltip("Expiry stock price:Q", format=".2f"),
                     alt.Tooltip("USD per spread:Q", format=".2f")])
        st.altair_chart((curves + zero + points).interactive(), width="stretch")
        st.caption(f"Dashed lines: expiry payoff before premium. Solid lines: net P&L after financing. "
                   f"Dots: actual outcome at ${expiry_stock:.2f}. Transaction costs excluded.")
        version = st.selectbox("Spread implementation", trade.Version.tolist())
        st.subheader("Spread legs")
        table(legs[legs.Version.eq(version)], "spread_legs.csv")
        with st.expander("Outcome and selection inputs", expanded=True):
            table(trade, "spread_results.csv")
            table(read("volatility_trade", "strategy_decisions.csv"), "strategy_decisions.csv")


if __name__ == "__main__":
    main()
