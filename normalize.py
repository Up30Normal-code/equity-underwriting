#!/usr/bin/env python3
"""
normalize.py — Stage 2 financial normalization (Damodaran-style).

Restates reported financials to economic reality, then computes the metrics that
actually predict value: normalized ROIC, reinvestment rate, and the fundamental
growth they support.

Two corrections:
  1. Capitalize R&D   — build a research asset from current + prior years' R&D,
                        amortized over an economic life. Adds to invested capital;
                        adjusts operating income (add back current R&D, subtract
                        the year's amortization).
  2. Capitalize leases — PV of future operating-lease commitments becomes debt and
                        invested capital; the imputed interest is added back to
                        operating income (it is a financing cost, not opex).

Usage:
    python normalize.py --demo
    python normalize.py --input payload.json
    cat payload.json | python normalize.py --stdin

See --demo for the exact JSON shape. All keys except operating_income and
tax_rate are optional; omit the R&D or lease block to skip that correction.
"""
import argparse
import json
import sys


def capitalize_rd(rd_history, life):
    """rd_history[0] = current year, [1] = one year ago, ...
    Returns (research_asset, amortization_this_year, current_rd)."""
    if not rd_history or life <= 0:
        return 0.0, 0.0, 0.0
    n = int(life)
    research_asset = 0.0
    amortization = 0.0
    for age, rd in enumerate(rd_history):
        if age > n:
            break  # fully amortized
        remaining_fraction = (n - age) / n
        research_asset += rd * remaining_fraction
        if age >= 1:
            # each prior year's R&D is released straight-line at rd/n per year
            amortization += rd / n
    return research_asset, amortization, rd_history[0]


def capitalize_leases(commitments, pretax_kd, current_lease_expense=None,
                      lease_years=None):
    """PV of operating-lease commitments at the pre-tax cost of debt.
    Either pass an explicit list of future `commitments`, or approximate with a
    level `current_lease_expense` for `lease_years` years."""
    if not commitments and current_lease_expense and lease_years:
        commitments = [current_lease_expense] * int(lease_years)
    if not commitments:
        return 0.0, 0.0
    lease_debt = 0.0
    for t, c in enumerate(commitments, start=1):
        lease_debt += c / ((1 + pretax_kd) ** t)
    imputed_interest = lease_debt * pretax_kd
    return lease_debt, imputed_interest


def normalize(data):
    oi = data["operating_income"]
    tax = data["tax_rate"]

    # --- R&D ---
    rd_history = data.get("rd_history") or []
    rd_life = data.get("rd_amortizable_life", 5)
    research_asset, rd_amort, current_rd = capitalize_rd(rd_history, rd_life)

    # --- Leases ---
    pretax_kd = data.get("pretax_cost_of_debt", 0.06)
    lease_debt, imputed_interest = capitalize_leases(
        data.get("lease_commitments"), pretax_kd,
        data.get("current_lease_expense"), data.get("lease_years"))

    # --- Adjusted operating income ---
    adj_oi = oi + current_rd - rd_amort + imputed_interest
    nopat = adj_oi * (1 - tax)

    # --- Invested capital ---
    book_debt = data.get("book_debt", 0.0)
    book_equity = data.get("book_equity", 0.0)
    cash = data.get("cash", 0.0)
    invested_capital = (book_debt + book_equity - cash
                        + research_asset + lease_debt)

    # --- Reinvestment & growth ---
    net_capex = data.get("net_capex", 0.0)
    dwc = data.get("change_in_wc", 0.0)
    net_rd_reinvestment = max(0.0, current_rd - rd_amort)  # R&D is reinvestment too
    reinvestment = net_capex + dwc + net_rd_reinvestment
    reinvestment_rate = reinvestment / nopat if nopat else float("nan")
    roic = nopat / invested_capital if invested_capital else float("nan")
    implied_growth = reinvestment_rate * roic if invested_capital and nopat else float("nan")

    wacc = data.get("wacc")
    spread = (roic - wacc) if (wacc is not None and roic == roic) else None

    return {
        "reported_operating_income": oi,
        "rd": {
            "amortizable_life": rd_life,
            "research_asset": research_asset,
            "current_year_rd": current_rd,
            "rd_amortization": rd_amort,
            "net_rd_addback": current_rd - rd_amort,
        },
        "leases": {
            "lease_debt": lease_debt,
            "imputed_interest": imputed_interest,
            "pretax_cost_of_debt": pretax_kd,
        },
        "adjusted_operating_income": adj_oi,
        "nopat": nopat,
        "invested_capital": invested_capital,
        "roic": roic,
        "wacc": wacc,
        "roic_minus_wacc": spread,
        "reinvestment": reinvestment,
        "reinvestment_rate": reinvestment_rate,
        "implied_fundamental_growth": implied_growth,
    }


def _fmt(x):
    if isinstance(x, float):
        if x != x:
            return "n/a"
        return f"{x:,.4f}" if abs(x) < 100 else f"{x:,.1f}"
    return str(x)


def print_report(r):
    print("=" * 64)
    print("STAGE 2 — NORMALIZED FINANCIALS")
    print("=" * 64)
    print(f"Reported operating income      {_fmt(r['reported_operating_income'])}")
    rd = r["rd"]
    if rd["research_asset"]:
        print(f"\nR&D capitalization (life={rd['amortizable_life']}y)")
        print(f"  Research asset (→ inv. cap.)  {_fmt(rd['research_asset'])}")
        print(f"  Current-year R&D add-back      {_fmt(rd['current_year_rd'])}")
        print(f"  R&D amortization (subtract)    {_fmt(rd['rd_amortization'])}")
        print(f"  Net R&D add-back to OI         {_fmt(rd['net_rd_addback'])}")
    lz = r["leases"]
    if lz["lease_debt"]:
        print(f"\nOperating-lease capitalization (kd={lz['pretax_cost_of_debt']})")
        print(f"  Lease debt (→ debt & inv. cap) {_fmt(lz['lease_debt'])}")
        print(f"  Imputed interest add-back      {_fmt(lz['imputed_interest'])}")
    print(f"\nAdjusted operating income      {_fmt(r['adjusted_operating_income'])}")
    print(f"NOPAT (after tax)              {_fmt(r['nopat'])}")
    print(f"Invested capital               {_fmt(r['invested_capital'])}")
    print("-" * 64)
    print(f"Normalized ROIC                {r['roic']*100:.2f}%")
    if r["wacc"] is not None:
        print(f"WACC                           {r['wacc']*100:.2f}%")
        if r["roic_minus_wacc"] is not None:
            spread = r["roic_minus_wacc"] * 100
            verdict = "VALUE CREATING" if spread > 0 else "VALUE DESTROYING"
            print(f"ROIC − WACC spread             {spread:+.2f}%  → {verdict}")
    print(f"Reinvestment rate              {r['reinvestment_rate']*100:.2f}%")
    print(f"Implied fundamental growth     {r['implied_fundamental_growth']*100:.2f}%")
    print("  (expected growth ≈ reinvestment rate × ROIC — use this to sanity-")
    print("   check any growth assumption in the DCF)")
    print("=" * 64)


DEMO = {
    "operating_income": 1200,
    "tax_rate": 0.24,
    "rd_history": [400, 350, 300, 260, 220, 180],
    "rd_amortizable_life": 5,
    "lease_commitments": [150, 150, 130, 110, 90, 70],
    "pretax_cost_of_debt": 0.055,
    "book_debt": 2500,
    "book_equity": 4000,
    "cash": 600,
    "net_capex": 500,
    "change_in_wc": 120,
    "wacc": 0.085,
}


def main():
    ap = argparse.ArgumentParser(description="Stage 2 financial normalization.")
    ap.add_argument("--input", help="Path to JSON payload.")
    ap.add_argument("--stdin", action="store_true", help="Read JSON from stdin.")
    ap.add_argument("--demo", action="store_true", help="Run a worked example.")
    ap.add_argument("--json", action="store_true", help="Emit JSON instead of a report.")
    args = ap.parse_args()

    if args.demo:
        data = DEMO
        print(">>> DEMO input:")
        print(json.dumps(data, indent=2))
        print()
    elif args.input:
        with open(args.input) as f:
            data = json.load(f)
    elif args.stdin:
        data = json.load(sys.stdin)
    else:
        ap.error("provide --input FILE, --stdin, or --demo")

    result = normalize(data)
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print_report(result)


if __name__ == "__main__":
    main()
