import pandas as pd
from stock_universe import STOCK_UNIVERSE, RISK_FREE_RATE, MARKET_RETURN

# Illustrative operating assumptions for a hypothetical Paytm business line.
EBIT = 140_000_000
D_AND_A = 22_000_000
CAPEX = 35_000_000
DELTA_NWC = 8_000_000
TAX_RATE = 0.25
BASE_FCFF = EBIT * (1 - TAX_RATE) + D_AND_A - CAPEX - DELTA_NWC
GROWTH = [0.12, 0.10, 0.08, 0.07, 0.06]
TERMINAL_GROWTH = 0.06
BETA = STOCK_UNIVERSE["PAYINFRA"]["beta"]
COST_OF_EQUITY = RISK_FREE_RATE + BETA * (MARKET_RETURN - RISK_FREE_RATE)
PRETAX_COST_DEBT = 0.09
AFTER_TAX_DEBT = PRETAX_COST_DEBT * (1 - TAX_RATE)
EQUITY_WEIGHT, DEBT_WEIGHT = 0.75, 0.25
WACC = EQUITY_WEIGHT * COST_OF_EQUITY + DEBT_WEIGHT * AFTER_TAX_DEBT

assert WACC - TERMINAL_GROWTH >= 0.03
assert (WACC - 0.01) - (TERMINAL_GROWTH + 0.01) >= 0.01

def dcf_value(wacc=WACC, g=TERMINAL_GROWTH):
    if wacc <= g:
        raise ValueError("WACC must exceed terminal growth")
    fcffs, pv_explicit = [], 0.0
    fcf = BASE_FCFF
    for year, growth in enumerate(GROWTH, 1):
        fcf *= 1 + growth
        fcffs.append(fcf)
        pv_explicit += fcf / (1 + wacc) ** year
    terminal_value = fcffs[-1] * (1 + g) / (wacc - g)
    pv_terminal = terminal_value / (1 + wacc) ** 5
    return pv_explicit + pv_terminal, fcffs, terminal_value, pv_explicit, pv_terminal

def main():
    base, fcffs, terminal_value, pv_explicit, pv_terminal = dcf_value()
    sensitivity = []
    for w_delta in [-0.01, 0, 0.01]:
        row = []
        for g_delta in [-0.01, 0, 0.01]:
            value, *_ = dcf_value(WACC + w_delta, TERMINAL_GROWTH + g_delta)
            row.append(value)
        sensitivity.append(row)
    sens = pd.DataFrame(
        sensitivity,
        index=["WACC -1pp", "WACC base", "WACC +1pp"],
        columns=["g -1pp", "g base", "g +1pp"]
    )
    sens.to_csv("dcf_sensitivity.csv")

    projection = pd.DataFrame({"year": range(1, 6), "growth_rate": GROWTH, "fcff_inr": fcffs})
    projection.to_csv("dcf_projection.csv", index=False)

    ebitda = 140_000_000
    multiple = 8.0
    ev_ebitda = ebitda * multiple
    worst_gap = (WACC - 0.01) - (TERMINAL_GROWTH + 0.01)

    with open("dcf_report.md", "w") as f:
        f.write("# DCF Valuation Report\n\n")
        f.write(
            f"## FCFF build\n\nEBIT = INR {EBIT:,.0f}; D&A = INR {D_AND_A:,.0f}; "
            f"CapEx = INR {CAPEX:,.0f}; ΔNWC = INR {DELTA_NWC:,.0f}; tax rate = {TAX_RATE:.1%}. "
            f"Using FCFF = EBIT × (1 − tax) + D&A − CapEx − ΔNWC, base FCFF = **INR {BASE_FCFF:,.0f}**.\n\n"
        )
        f.write(
            f"Cost of equity uses PAYINFRA beta {BETA:.2f}: Re = {COST_OF_EQUITY:.2%}. "
            f"After-tax cost of debt = {AFTER_TAX_DEBT:.2%}; capital structure = 75% equity / 25% debt; "
            f"WACC = **{WACC:.2%}**. Terminal growth = **{TERMINAL_GROWTH:.2%}**.\n\n"
        )
        f.write("## Five-year FCFF projection\n\n" + projection.to_markdown(index=False) + "\n\n")
        f.write(
            f"Terminal value: INR {terminal_value:,.0f}; PV of explicit FCFF: INR {pv_explicit:,.0f}; "
            f"PV of terminal value: INR {pv_terminal:,.0f}; **DCF enterprise value: INR {base:,.0f}**.\n\n"
        )
        f.write("## Sensitivity — enterprise value (INR)\n\n" + sens.to_markdown(floatfmt=",.0f") + "\n\n")
        f.write(
            f"Worst-case sensitivity cell uses WACC {WACC-.01:.2%} and terminal growth {TERMINAL_GROWTH+.01:.2%}; "
            f"the gap is **{worst_gap:.2%}**, satisfying the required ≥1 percentage-point safety margin.\n\n"
        )
        f.write(
            f"## EV/EBITDA cross-check\n\nIllustrative EBITDA = INR {ebitda:,.0f}; multiple = {multiple:.1f}x; "
            f"implied EV = INR {ev_ebitda:,.0f}. The DCF estimate is {base/ev_ebitda:.2f}x the multiple-based value, "
            "showing that the DCF is more sensitive to long-duration growth and discount-rate assumptions. Both are illustrative valuation lenses for the fictional business line.\n"
        )
    print(f"DCF EV = INR {base:,.0f}; WACC = {WACC:.2%}; terminal growth = {TERMINAL_GROWTH:.2%}")
    print(sens)

if __name__ == "__main__":
    main()
