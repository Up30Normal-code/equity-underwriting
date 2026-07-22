#!/usr/bin/env python3
"""
valuation.py — Stage 3/4 intrinsic & relative valuation and margin of safety.

Modes (--mode):
  dcf       Life-cycle FCFF DCF (stable / two-stage / three-stage via `stages`).
  reverse   Solve for the high-growth rate the current price implies.
  multiples Relative valuation with the companion variable (P/E↔growth,
            P/B↔ROE, EV/Sales↔margin, EV/EBITDA↔returns).
  mos       Margin-of-safety summary across base / bull / bear.

Usage:
    python valuation.py --demo                 # runs every mode on example data
    python valuation.py --mode dcf --input d.json
    cat d.json | python valuation.py --mode multiples --stdin

Discount FCFF at WACC (firm value). Keep cash-flow definition and discount rate
consistent. See references/valuation-methods.md for the assumptions.
"""
import argparse
import json
import sys


# ----------------------------------------------------------------------------- DCF
def project_fcff(base_fcff, stages):
    """Yield (year, fcff, growth_applied) for each explicit-forecast year.
    Each stage: {"years": n, "growth": g}  OR
                {"years": n, "growth_start": g0, "growth_end": g1}  (linear fade)."""
    fcff = base_fcff
    year = 0
    for st in stages:
        yrs = int(st["years"])
        if "growth" in st:
            growths = [st["growth"]] * yrs
        else:
            g0, g1 = st["growth_start"], st["growth_end"]
            # linear interpolation across the stage
            growths = [g0 + (g1 - g0) * (i + 1) / yrs for i in range(yrs)]
        for g in growths:
            year += 1
            fcff = fcff * (1 + g)
            yield year, fcff, g


def dcf(data):
    base = data["base_fcff"]
    wacc = data["wacc"]
    g_term = data["terminal_growth"]
    stages = data.get("stages", [])

    if g_term >= wacc:
        raise ValueError("terminal_growth must be < wacc for a finite value")

    rows = list(project_fcff(base, stages))
    pv_explicit = 0.0
    for year, fcff, g in rows:
        pv_explicit += fcff / ((1 + wacc) ** year)

    last_year = rows[-1][0] if rows else 0
    last_fcff = rows[-1][1] if rows else base
    fcff_terminal = last_fcff * (1 + g_term)
    terminal_value = fcff_terminal / (wacc - g_term)
    pv_terminal = terminal_value / ((1 + wacc) ** last_year)

    enterprise_value = pv_explicit + pv_terminal
    net_debt = data.get("net_debt", 0.0)
    equity_value = enterprise_value - net_debt
    shares = data.get("shares")
    per_share = equity_value / shares if shares else None

    # terminal reinvestment consistency check
    roic_term = data.get("terminal_roic")
    implied_reinv = (g_term / roic_term) if roic_term else None

    return {
        "enterprise_value": enterprise_value,
        "pv_explicit": pv_explicit,
        "pv_terminal": pv_terminal,
        "terminal_value_fraction": pv_terminal / enterprise_value if enterprise_value else None,
        "net_debt": net_debt,
        "equity_value": equity_value,
        "value_per_share": per_share,
        "years_projected": last_year,
        "terminal_growth": g_term,
        "terminal_reinvestment_rate": implied_reinv,
        "forecast": [{"year": y, "fcff": round(f, 2), "growth": round(g, 4)} for y, f, g in rows],
    }


def print_dcf(r):
    print("=" * 64)
    print("INTRINSIC VALUE — FCFF DCF")
    print("=" * 64)
    for row in r["forecast"]:
        print(f"  Y{row['year']:>2}  g={row['growth']*100:6.2f}%   FCFF={row['fcff']:>12,.1f}")
    print("-" * 64)
    print(f"PV of explicit FCFF            {r['pv_explicit']:>14,.1f}")
    print(f"PV of terminal value          {r['pv_terminal']:>14,.1f}")
    if r["terminal_value_fraction"] is not None:
        tvf = r["terminal_value_fraction"] * 100
        flag = "  ⚠ terminal-heavy" if tvf > 75 else ""
        print(f"  terminal as % of EV          {tvf:>13.1f}%{flag}")
    print(f"Enterprise value              {r['enterprise_value']:>14,.1f}")
    print(f"less net debt                 {r['net_debt']:>14,.1f}")
    print(f"Equity value                  {r['equity_value']:>14,.1f}")
    if r["value_per_share"] is not None:
        print(f"Value per share               {r['value_per_share']:>14,.2f}")
    if r["terminal_reinvestment_rate"] is not None:
        print(f"\nTerminal reinvestment rate = g/ROIC = {r['terminal_reinvestment_rate']*100:.1f}%")
        print("  (pair terminal growth with a consistent reinvestment rate; low")
        print("   reinvestment + high terminal growth manufactures value)")
    print("=" * 64)


# --------------------------------------------------------------------- reverse DCF
def reverse_dcf(data):
    """Solve for the constant high-growth rate (over `high_years`, then fade to
    terminal) that makes the DCF equal the current price/target EV."""
    target_ev = data.get("target_enterprise_value")
    if target_ev is None:
        price = data["price"]
        shares = data["shares"]
        net_debt = data.get("net_debt", 0.0)
        target_ev = price * shares + net_debt

    base = data["base_fcff"]
    wacc = data["wacc"]
    g_term = data["terminal_growth"]
    high_years = int(data.get("high_years", 5))
    fade_years = int(data.get("fade_years", 5))

    def ev_for_growth(g):
        stages = [{"years": high_years, "growth": g}]
        if fade_years:
            stages.append({"years": fade_years, "growth_start": g, "growth_end": g_term})
        r = dcf({"base_fcff": base, "wacc": wacc, "terminal_growth": g_term, "stages": stages})
        return r["enterprise_value"]

    lo, hi = -0.50, 1.00
    if ev_for_growth(lo) > target_ev:
        return {"implied_growth": None, "note": "price below even a -50% growth DCF; deeply pessimistic"}
    if ev_for_growth(hi) < target_ev:
        return {"implied_growth": None, "note": "price above even a +100% growth DCF; extremely optimistic"}
    for _ in range(200):
        mid = (lo + hi) / 2
        if ev_for_growth(mid) < target_ev:
            lo = mid
        else:
            hi = mid
    g = (lo + hi) / 2
    return {
        "implied_growth": g,
        "target_enterprise_value": target_ev,
        "high_years": high_years,
        "note": "growth the current price embeds over the high-growth window; judge if beatable",
    }


def print_reverse(r):
    print("=" * 64)
    print("REVERSE DCF — WHAT THE PRICE IMPLIES")
    print("=" * 64)
    if r.get("implied_growth") is None:
        print(r["note"])
    else:
        print(f"Target enterprise value       {r['target_enterprise_value']:>14,.1f}")
        print(f"High-growth window            {r['high_years']} years")
        print(f"Implied high-growth rate      {r['implied_growth']*100:>13.2f}%")
        print(f"\n{r['note']}")
    print("=" * 64)


# ---------------------------------------------------------------------- multiples
def _ols_simple(xs, ys):
    """Single-variable OLS: y = a + b*x. Returns (a, b, r2)."""
    n = len(xs)
    mx = sum(xs) / n
    my = sum(ys) / n
    sxx = sum((x - mx) ** 2 for x in xs)
    sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    if sxx == 0:
        return my, 0.0, 0.0
    b = sxy / sxx
    a = my - b * mx
    ss_tot = sum((y - my) ** 2 for y in ys)
    ss_res = sum((y - (a + b * x)) ** 2 for x, y in zip(xs, ys))
    r2 = 1 - ss_res / ss_tot if ss_tot else 0.0
    return a, b, r2


def multiples(data):
    label = data.get("multiple", "multiple")
    comp_label = data.get("companion_label", "companion variable")
    tgt = data["target"]
    peers = data["peers"]

    # Normalized ratio (e.g., PEG = P/E ÷ growth) vs peer median
    def ratio(item):
        return item["multiple"] / item["companion"] if item["companion"] else float("nan")

    peer_ratios = sorted(ratio(p) for p in peers if p["companion"])
    med = peer_ratios[len(peer_ratios) // 2] if peer_ratios else float("nan")
    tgt_ratio = ratio(tgt)

    result = {
        "multiple": label,
        "companion": comp_label,
        "target": {"name": tgt.get("name", "TARGET"),
                   "multiple": tgt["multiple"], "companion": tgt["companion"],
                   "normalized_ratio": tgt_ratio},
        "peer_median_normalized_ratio": med,
        "cheap_on_normalized_ratio": tgt_ratio < med if med == med else None,
    }

    # Regression-predicted fair multiple (needs >= 3 peers)
    if len(peers) >= 3:
        xs = [p["companion"] for p in peers]
        ys = [p["multiple"] for p in peers]
        a, b, r2 = _ols_simple(xs, ys)
        predicted = a + b * tgt["companion"]
        residual = tgt["multiple"] - predicted
        result["regression"] = {
            "intercept": a, "slope": b, "r2": r2,
            "predicted_fair_multiple": predicted,
            "actual_multiple": tgt["multiple"],
            "residual": residual,
            "cheap_vs_regression": residual < 0,
        }
    return result


def print_multiples(r):
    print("=" * 64)
    print(f"RELATIVE VALUE — {r['multiple']} vs its companion ({r['companion']})")
    print("=" * 64)
    t = r["target"]
    print(f"Target {t['name']}: {r['multiple']}={t['multiple']}, "
          f"{r['companion']}={t['companion']}")
    print(f"  Normalized ratio ({r['multiple']}÷companion)  {t['normalized_ratio']:.2f}")
    print(f"  Peer median normalized ratio        {r['peer_median_normalized_ratio']:.2f}")
    if r["cheap_on_normalized_ratio"] is not None:
        verdict = "CHEAP for its fundamentals" if r["cheap_on_normalized_ratio"] else "RICH for its fundamentals"
        print(f"  → {verdict}")
    if "regression" in r:
        rg = r["regression"]
        print(f"\nPeer regression: {r['multiple']} = {rg['intercept']:.2f} + "
              f"{rg['slope']:.2f}×{r['companion']}  (R²={rg['r2']:.2f})")
        print(f"  Predicted fair {r['multiple']:<8}        {rg['predicted_fair_multiple']:.2f}")
        print(f"  Actual {r['multiple']:<14}        {rg['actual_multiple']:.2f}")
        print(f"  Residual                        {rg['residual']:+.2f}")
        verdict = "CHEAP vs peers given fundamentals" if rg["cheap_vs_regression"] else "RICH vs peers given fundamentals"
        print(f"  → {verdict}")
    print("A low multiple is a bargain ONLY when its companion variable is strong.")
    print("=" * 64)


# --------------------------------------------------------------------------- MoS
def margin_of_safety(data):
    price = data["price"]
    intr = data["intrinsic"]  # {"bear":..,"base":..,"bull":..}
    probs = data.get("probabilities", {"bear": 0.25, "base": 0.50, "bull": 0.25})
    threshold = data.get("threshold", 0.25)
    horizon = data.get("horizon_years", 3)

    scenarios = {}
    for k, v in intr.items():
        discount = (v - price) / v if v else float("nan")   # margin of safety to that value
        upside = (v - price) / price if price else float("nan")
        irr = (v / price) ** (1 / horizon) - 1 if price and v > 0 else float("nan")
        scenarios[k] = {"intrinsic": v, "mos": discount, "upside": upside, "implied_irr": irr}

    exp_value = sum(intr[k] * probs.get(k, 0) for k in intr)
    base_v = intr.get("base", exp_value)
    mos_base = (base_v - price) / base_v if base_v else float("nan")
    mos_expected = (exp_value - price) / exp_value if exp_value else float("nan")
    passes = mos_base >= threshold

    return {
        "price": price,
        "scenarios": scenarios,
        "probability_weighted_value": exp_value,
        "mos_vs_base": mos_base,
        "mos_vs_expected_value": mos_expected,
        "threshold": threshold,
        "passes_threshold": passes,
        "horizon_years": horizon,
    }


def print_mos(r):
    print("=" * 64)
    print("MARGIN OF SAFETY")
    print("=" * 64)
    print(f"Current price                 {r['price']:>12,.2f}")
    print(f"{'scenario':<10}{'intrinsic':>12}{'MoS':>10}{'upside':>10}{'IRR/yr':>10}")
    for k in ("bear", "base", "bull"):
        if k in r["scenarios"]:
            s = r["scenarios"][k]
            print(f"{k:<10}{s['intrinsic']:>12,.2f}{s['mos']*100:>9.1f}%"
                  f"{s['upside']*100:>9.1f}%{s['implied_irr']*100:>9.1f}%")
    print("-" * 64)
    print(f"Probability-weighted value    {r['probability_weighted_value']:>12,.2f}")
    print(f"MoS vs base intrinsic         {r['mos_vs_base']*100:>11.1f}%")
    print(f"MoS vs prob-weighted value    {r['mos_vs_expected_value']*100:>11.1f}%")
    print(f"Threshold                     {r['threshold']*100:>11.1f}%")
    verdict = "PASS — discount adequate" if r["passes_threshold"] else "FAIL — insufficient margin of safety; wait"
    print(f"→ {verdict}")
    print("=" * 64)


# --------------------------------------------------------------------------- demo
DEMO = {
    "dcf": {
        "base_fcff": 500, "wacc": 0.09, "terminal_growth": 0.025,
        "terminal_roic": 0.12, "net_debt": 1000, "shares": 100,
        "stages": [
            {"years": 5, "growth": 0.14},
            {"years": 5, "growth_start": 0.14, "growth_end": 0.025},
        ],
    },
    "reverse": {
        "price": 95, "shares": 100, "net_debt": 1000,
        "base_fcff": 500, "wacc": 0.09, "terminal_growth": 0.025,
        "high_years": 5, "fade_years": 5,
    },
    "multiples": {
        "multiple": "P/B", "companion_label": "ROE",
        "target": {"name": "TGT", "multiple": 1.4, "companion": 0.16},
        "peers": [
            {"name": "A", "multiple": 2.6, "companion": 0.18},
            {"name": "B", "multiple": 1.9, "companion": 0.14},
            {"name": "C", "multiple": 3.1, "companion": 0.22},
            {"name": "D", "multiple": 1.2, "companion": 0.09},
        ],
    },
    "mos": {
        "price": 95,
        "intrinsic": {"bear": 88, "base": 135, "bull": 180},
        "probabilities": {"bear": 0.30, "base": 0.50, "bull": 0.20},
        "threshold": 0.25, "horizon_years": 3,
    },
}

DISPATCH = {
    "dcf": (dcf, print_dcf),
    "reverse": (reverse_dcf, print_reverse),
    "multiples": (multiples, print_multiples),
    "mos": (margin_of_safety, print_mos),
}


def main():
    ap = argparse.ArgumentParser(description="Intrinsic & relative valuation, margin of safety.")
    ap.add_argument("--mode", choices=list(DISPATCH), help="Which analysis to run.")
    ap.add_argument("--input", help="Path to JSON payload.")
    ap.add_argument("--stdin", action="store_true", help="Read JSON from stdin.")
    ap.add_argument("--demo", action="store_true", help="Run every mode on example data.")
    ap.add_argument("--json", action="store_true", help="Emit JSON instead of a report.")
    args = ap.parse_args()

    if args.demo:
        for mode, (fn, printer) in DISPATCH.items():
            print(f"\n### DEMO: {mode} ###")
            result = fn(DEMO[mode])
            printer(result)
        return

    if not args.mode:
        ap.error("provide --mode (or use --demo)")
    if args.input:
        with open(args.input) as f:
            data = json.load(f)
    elif args.stdin:
        data = json.load(sys.stdin)
    else:
        ap.error("provide --input FILE or --stdin")

    fn, printer = DISPATCH[args.mode]
    result = fn(data)
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        printer(result)


if __name__ == "__main__":
    main()
