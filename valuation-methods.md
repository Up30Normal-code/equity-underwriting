# Stage 3 — Intrinsic & Relative Valuation

Two independent estimates of value that should roughly agree; when they don't,
the disagreement is the analysis. Intrinsic value says what the cash flows are
worth; relative value says what the market pays comparable cash flows today. Use
`scripts/valuation.py` for all of it.

## A. Intrinsic value — DCF matched to the life cycle

The value of any asset is the present value of its expected future cash flows,
discounted at a rate reflecting their risk. The modeling choice is *how many
stages*, and that follows the company's position in its life cycle — which is
really a statement about how long excess returns (ROIC − WACC > 0) persist before
competition erodes them (the fade you underwrote in Stage 1).

**Discount rate.** Value the firm's free cash flow to the firm (FCFF) at the
**WACC**; value equity free cash flow (FCFE) at the **cost of equity**. Keep
cash-flow definition and discount rate consistent (a frequent, fatal mistake is
discounting FCFF at the cost of equity).

`FCFF = EBIT(1−t) + D&A − Capex − ΔWorking capital` (use *normalized* EBIT from
Stage 2). `FCFE = FCFF − after-tax interest + net borrowing`.

**Pick the model by life-cycle phase:**

- **Stable / mature → single-stage (Gordon).**
  `Value = FCFF_1 / (WACC − g)`, with `g` the perpetual growth rate.
  Use when growth is at or near the economy's rate and returns are stable.

- **High growth from a temporary advantage → two-stage.**
  Project explicit FCFF for the high-growth years, then a terminal value once the
  moat's excess return fades to maturity:
  `Value = Σ FCFF_t/(1+WACC)^t + [FCFF_{n+1}/(WACC − g_stable)]/(1+WACC)^n`.
  Use when a real but time-limited advantage supports above-normal growth that
  will converge.

- **Young / very high growth → three-stage.**
  High growth, then a **transition** phase where growth *and* margins decline
  linearly toward mature levels, then stable perpetuity. Use for early-life
  firms whose current growth and margins are both far from steady state. The
  transition stage is what stops you from capitalizing a startup's peak growth
  forever.

**Terminal value discipline (where most DCFs go wrong):**
- `g_stable` **cannot exceed the economy's nominal growth rate** indefinitely —
  cap it at roughly the risk-free rate. A perpetual growth above the economy
  implies the firm eventually becomes the entire economy.
- In steady state, reinvestment must be consistent with growth:
  `terminal reinvestment rate = g_stable / ROIC_stable`. Don't pair high terminal
  growth with low reinvestment — that manufactures value from nothing.
- The terminal value often drives >70% of the answer. Always report what fraction
  of value sits in the terminal, and sanity-check the implied exit multiple.

**Reverse DCF.** Also run the model backward: solve for the growth/margin the
*current price* implies, then judge whether that embedded expectation is
beatable. This reframes "is it cheap?" as "what does the market already believe,
and is that belief too optimistic or too pessimistic?" — often the sharpest
single output.

Always produce **base / bull / bear**, not one number. A point estimate is false
precision; the range and the probability weighting are the actual thesis.

## B. Relative value — multiples with their companion variable

Multiples are shorthand for a DCF, and every multiple is *driven by* a
fundamental **companion variable**. The near-universal error is comparing a
multiple in a vacuum. **A low multiple is only cheap if the companion variable is
strong.** A low multiple with a weak companion variable is usually a value trap.

**Two consistency rules:**
1. Numerator and denominator must match the same claimants. Equity value over
   equity fundamentals (P/E, P/B, P/S-equity); enterprise value over
   pre-financing fundamentals (EV/EBITDA, EV/Sales, EV/EBIT, EV/IC). Never put
   EV over a post-interest, equity-level number.
2. Compare like risk, growth, and cash-flow profiles — or explicitly adjust for
   the companion variable when they differ.

**The multiple → companion-variable map:**

| Multiple | Primary companion variable | Cheap only if… |
|---|---|---|
| **P/E** | Expected **growth** (and risk) | low P/E **and** solid, durable growth (low PEG for the right reasons) |
| **PEG** | growth quality/durability | low **and** growth is real, not one-off |
| **P/B** | **ROE** | low P/B **and** high ROE (low P/B + low ROE = trap) |
| **EV/EBITDA** | reinvestment need, growth, ROIC | low **and** low capex intensity / high returns |
| **EV/Sales** | after-tax **operating margin** | low **and** high/expanding margins |
| **EV/IC** | **ROIC / WACC** spread | low **and** ROIC comfortably above WACC |

**How to use `scripts/valuation.py` (multiples mode):** feed the target and a peer
set with each name's multiple *and* its companion variable. The script computes
the peer relationship (a normalized ratio like P/E-per-point-of-growth or
P/B-per-point-of-ROE, and, when there are enough peers, a regression-predicted
"fair" multiple) and reports the target's **residual** — how it is priced *given*
its own fundamentals. That residual, not the raw multiple, tells you whether it
is genuinely cheap.

## Reconcile the two

State the intrinsic value range, the relative-value read, and where they
disagree. If the DCF says cheap but every companion-variable-adjusted multiple
says fair, distrust the DCF's growth or terminal assumptions. If both point the
same way with a wide margin of safety, the case is strong. Carry the intrinsic
range into Stage 4 for the margin-of-safety test.
