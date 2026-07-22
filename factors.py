#!/usr/bin/env python3
"""
factors.py — Stage 4 Fama-French five-factor exposure & the lethal-combination screen.

Modes (--mode):
  regress  Estimate factor loadings (Mkt-RF, SMB, HML, RMW, CMA) + alpha by OLS
           on a stock return series. Pure standard library — no numpy needed.
  screen   Classify a firm from its fundamentals (size / value / profitability /
           investment) and flag the "lethal combination": small + aggressive
           investment + weak profitability, historically abnormally low returns.

Usage:
    python factors.py --demo
    python factors.py --mode regress --input r.json
    python factors.py --mode screen  --input s.json

Factor legs: SMB = small−big, HML = value−growth (high−low B/M),
RMW = robust−weak profitability, CMA = conservative−aggressive investment.
"""
import argparse
import json
import sys


# ------------------------------------------------------- pure-python OLS (normal eq.)
def _solve(A, b):
    """Solve A x = b by Gaussian elimination with partial pivoting. A is n×n."""
    n = len(A)
    M = [row[:] + [b[i]] for i, row in enumerate(A)]
    for col in range(n):
        piv = max(range(col, n), key=lambda r: abs(M[r][col]))
        if abs(M[piv][col]) < 1e-12:
            raise ValueError("singular matrix (collinear factors?)")
        M[col], M[piv] = M[piv], M[col]
        pivval = M[col][col]
        M[col] = [v / pivval for v in M[col]]
        for r in range(n):
            if r != col and M[r][col] != 0:
                factor = M[r][col]
                M[r] = [v - factor * M[col][k] for k, v in enumerate(M[r])]
    return [M[i][n] for i in range(n)]


def ols(y, X):
    """Multiple regression y = X b (X already includes an intercept column).
    Returns (coefs, r2). Uses normal equations X'X b = X'y."""
    n = len(y)
    k = len(X[0])
    XtX = [[sum(X[r][i] * X[r][j] for r in range(n)) for j in range(k)] for i in range(k)]
    Xty = [sum(X[r][i] * y[r] for r in range(n)) for i in range(k)]
    coefs = _solve(XtX, Xty)
    my = sum(y) / n
    ss_tot = sum((v - my) ** 2 for v in y)
    ss_res = sum((y[r] - sum(coefs[i] * X[r][i] for i in range(k))) ** 2 for r in range(n))
    r2 = 1 - ss_res / ss_tot if ss_tot else 0.0
    return coefs, r2


FACTOR_ORDER = ["MktRF", "SMB", "HML", "RMW", "CMA"]
FACTOR_MEANING = {
    "MktRF": ("market beta", "moves with the market"),
    "SMB": ("size", "tilts small-cap (+) vs large-cap (−)"),
    "HML": ("value", "tilts value (+) vs growth (−)"),
    "RMW": ("profitability", "robust/profitable (+) vs weak (−)"),
    "CMA": ("investment", "conservative (+) vs aggressive asset growth (−)"),
}


def regress(data):
    stock = data["stock_returns"]
    rf = data.get("rf")
    factors = data["factors"]
    excess = [stock[i] - (rf[i] if rf else 0.0) for i in range(len(stock))]
    cols = [k for k in FACTOR_ORDER if k in factors]
    n = len(excess)
    X = [[1.0] + [factors[c][i] for c in cols] for i in range(n)]
    coefs, r2 = ols(excess, X)
    alpha = coefs[0]
    loadings = dict(zip(cols, coefs[1:]))
    return {"alpha": alpha, "loadings": loadings, "r2": r2, "n_obs": n, "factors_used": cols}


def print_regress(r):
    print("=" * 64)
    print("FAMA-FRENCH FIVE-FACTOR EXPOSURE (OLS)")
    print("=" * 64)
    print(f"Observations: {r['n_obs']}    R²: {r['r2']:.3f}")
    print(f"Alpha (per-period): {r['alpha']*100:+.3f}%   "
          f"(annualized≈{((1+r['alpha'])**12-1)*100:+.2f}% if monthly)")
    print("-" * 64)
    print(f"{'factor':<8}{'loading':>10}   interpretation")
    for c in r["factors_used"]:
        b = r["loadings"][c]
        name, meaning = FACTOR_MEANING[c]
        tilt = ""
        if c != "MktRF":
            tilt = f"  → {'positive' if b > 0 else 'negative'} tilt"
        print(f"{c:<8}{b:>10.3f}   {name}: {meaning}{tilt}")
    print("-" * 64)
    # lethal-combination read from loadings
    small = r["loadings"].get("SMB", 0) > 0
    weak_prof = r["loadings"].get("RMW", 0) < 0
    aggressive = r["loadings"].get("CMA", 0) < 0
    if small and weak_prof and aggressive:
        print("⚠ LETHAL COMBINATION (by loadings): small + weak profitability +")
        print("  aggressive investment — the model's worst-return quadrant.")
    print("=" * 64)


# ---------------------------------------------------------------------- screen
def screen(data):
    mcap = data["market_cap"]
    btm = data.get("book_to_market")
    prof = data.get("operating_profitability")     # operating profit / book equity
    asset_growth = data.get("asset_growth")
    # thresholds (tunable; defaults are rough, universe-relative in practice)
    small_cap_max = data.get("small_cap_threshold", 2e9)
    value_btm_min = data.get("value_btm_threshold", 0.5)
    robust_prof_min = data.get("robust_profitability_threshold", 0.20)
    aggressive_ag_min = data.get("aggressive_investment_threshold", 0.20)

    size = "small" if mcap < small_cap_max else "big"
    value = None if btm is None else ("value" if btm >= value_btm_min else "growth")
    profq = None if prof is None else ("robust" if prof >= robust_prof_min else "weak")
    invq = None if asset_growth is None else (
        "aggressive" if asset_growth >= aggressive_ag_min else "conservative")

    lethal = (size == "small" and profq == "weak" and invq == "aggressive")
    return {
        "size": size, "value_growth": value, "profitability": profq,
        "investment": invq, "lethal_combination": lethal,
        "inputs": {"market_cap": mcap, "book_to_market": btm,
                   "operating_profitability": prof, "asset_growth": asset_growth},
    }


def print_screen(r):
    print("=" * 64)
    print("FAMA-FRENCH FUNDAMENTALS SCREEN")
    print("=" * 64)
    print(f"Size (SMB)            {r['size']}")
    print(f"Value/Growth (HML)    {r['value_growth']}")
    print(f"Profitability (RMW)   {r['profitability']}")
    print(f"Investment (CMA)      {r['investment']}")
    print("-" * 64)
    if r["lethal_combination"]:
        print("⚠ LETHAL COMBINATION: small-cap + weak profitability + aggressive")
        print("  investment. Historically abnormally low average returns. The bar")
        print("  for owning this is much higher — you need a specific reason the")
        print("  future breaks from that base rate.")
    else:
        tailwinds = []
        if r["size"] == "big":
            tailwinds.append("large-cap")
        if r["profitability"] == "robust":
            tailwinds.append("robust profitability (RMW+)")
        if r["investment"] == "conservative":
            tailwinds.append("conservative investment (CMA+)")
        if r["value_growth"] == "value":
            tailwinds.append("value tilt (HML+)")
        msg = ", ".join(tailwinds) if tailwinds else "no strong factor tilt"
        print(f"Not in the lethal quadrant. Factor read: {msg}.")
    print("(Thresholds are universe-relative; pass custom *_threshold keys to tune.)")
    print("=" * 64)


DEMO = {
    "regress": {
        "stock_returns": [0.05, -0.02, 0.03, 0.07, -0.04, 0.02, 0.06, -0.01, 0.04, 0.03, -0.03, 0.05],
        "rf": [0.002] * 12,
        "factors": {
            "MktRF": [0.04, -0.03, 0.02, 0.05, -0.05, 0.01, 0.05, -0.02, 0.03, 0.02, -0.04, 0.04],
            "SMB": [0.01, 0.00, -0.01, 0.02, -0.02, 0.01, 0.00, -0.01, 0.01, 0.00, -0.01, 0.01],
            "HML": [-0.01, 0.01, 0.00, -0.02, 0.02, -0.01, 0.00, 0.01, -0.01, 0.00, 0.01, -0.01],
            "RMW": [0.01, -0.01, 0.01, 0.01, -0.01, 0.00, 0.01, -0.01, 0.01, 0.00, -0.01, 0.01],
            "CMA": [0.00, 0.01, -0.01, 0.00, 0.01, -0.01, 0.00, 0.01, -0.01, 0.00, 0.01, 0.00],
        },
    },
    "screen": {
        "market_cap": 700e6,
        "book_to_market": 0.35,
        "operating_profitability": 0.06,
        "asset_growth": 0.34,
    },
}

DISPATCH = {"regress": (regress, print_regress), "screen": (screen, print_screen)}


def main():
    ap = argparse.ArgumentParser(description="Fama-French five-factor exposure & screen.")
    ap.add_argument("--mode", choices=list(DISPATCH))
    ap.add_argument("--input", help="Path to JSON payload.")
    ap.add_argument("--stdin", action="store_true")
    ap.add_argument("--demo", action="store_true")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    if args.demo:
        for mode, (fn, printer) in DISPATCH.items():
            print(f"\n### DEMO: {mode} ###")
            printer(fn(DEMO[mode]))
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
