# Stage 4 — Risk, Asset Pricing & Margin of Safety

Stages 1–3 established what the business is worth. Stage 4 turns value into a
decision and controls the risk of being wrong. Three lenses: factor exposure,
the margin of safety, and where the cycle and your own psychology stand.

## 1. Factor exposure — the Fama-French five-factor lens

The CAPM explains returns with a single market factor and, empirically, explains
them poorly. The Fama-French five-factor model does materially better by adding
four systematic sources of return. Characterize the name on all five so you know
what you are *actually* exposed to — much of a "stock call" is an unintended
factor bet.

| Factor | Long − short leg | A positive loading means the stock behaves like… |
|---|---|---|
| **Market (Mkt−RF)** | market − risk-free | the market (systematic beta) |
| **Size (SMB)** | small − big | a small-cap |
| **Value (HML)** | high − low book-to-market | a value stock |
| **Profitability (RMW)** | robust − weak operating profitability | a highly profitable firm |
| **Investment (CMA)** | conservative − aggressive asset growth | a firm that invests conservatively |

Two ways to get the exposures, both in `scripts/factors.py`:
- **Return-based:** regress the stock's excess returns on the five factor return
  series (OLS). The loadings are the betas; the intercept is alpha. Use when you
  have a return history and the factor data.
- **Fundamentals-based screen:** classify the firm directly from its
  characteristics — market cap (size), book-to-market (value/growth), operating
  profitability (robust/weak), and asset-growth (conservative/aggressive
  investment). Use when you don't have return series, or as a sanity check.

**The lethal combination.** The five-factor model surfaces a specific,
avoidable trap: firms that are **small, invest aggressively, and are weakly
profitable** have historically earned abnormally low average returns — the low
end of RMW and the aggressive end of CMA, concentrated in small caps, compound
against you. `scripts/factors.py` flags this quadrant explicitly. A name sitting
there is not automatically un-investable, but the burden of proof is much higher:
you need a very clear, specific reason the future breaks from that base rate.

Report the factor profile plainly: "this is a small-cap, high-investment,
low-profitability name — the model's worst quadrant; the thesis must overcome
that," or "large, profitable, conservative-investment, modest value tilt — the
factor wind is at its back."

## 2. Margin of safety — cheapness is the discipline

Value investing controls risk not with hedges but with **price**: buy well below
a conservative estimate of intrinsic value so that even if you are wrong on the
details, the discount absorbs the error. Cheapness relative to value — not
growth, not narrative — is the most consistent driver of long-run returns.

- **Quantify the discount.** Margin of safety = (intrinsic value − price) ÷
  intrinsic value. Demand a meaningful cushion — commonly **≥ 20–30%**, wider for
  lower-quality or harder-to-forecast businesses. `scripts/valuation.py`
  (margin-of-safety mode) reports the discount and the base/bull/bear implied
  return.
- **Use a conservative intrinsic value.** The margin of safety is only real if
  the value it discounts is itself cautious. Pairing an aggressive DCF with a
  20% "discount" is self-deception. Prefer the bear-leaning base case.
- **No margin of safety, no position.** A wonderful business at a price that
  assumes perfection is a bad investment; the absence of disasters, not the
  chase for top-decile winners, builds long records. If the discount isn't
  there, the correct action is to wait, not to relax the standard.

## 3. Cycle and behavior — be disciplined when it's hardest

Asset prices oscillate far more than the underlying fundamentals because
investors swing between euphoria and depression, greed and fear. The practical
consequence is a paradox you must internalize: **risk is highest exactly when it
feels lowest.** When markets are hot, investors accept rosy projections, pay up
for perfection, and reach for return in a low-return environment — precisely when
the odds are worst. When markets are fearful, quality goes on sale.

Enforce the counter-discipline:
- **When sentiment is euphoric** (tight spreads, IPO frenzy, "this time is
  different", multiples far above history), raise your skepticism, widen the
  required margin of safety, and be willing to do nothing. Reaching for return in
  a low-return world is how permanent losses happen.
- **When sentiment is fearful** (forced selling, capitulation, indiscriminate
  markdowns), lean in on names where your Stage 1–3 work says the franchise is
  intact. The best entry prices come from others' distress, not comfort.
- **Name where the cycle sits** for this specific security and how it cuts. A
  cheap multiple in a euphoric market may still be a crowded long; a fair
  multiple in a panicked market may be a gift. Position sizing should reflect
  both the margin of safety and where the pendulum is.

## Output of Stage 4 → the decision

Combine: the factor profile (and whether it's the lethal quadrant), the
quantified margin of safety against a conservative value, and the cycle read.
Produce a clear verdict — buy / pass / short, size, and the catalyst path — and
state explicitly what would have to be true for you to be wrong. That last line
is the honesty check the whole underwrite exists to earn.
