---
name: equity-underwriting
description: >-
  A four-stage pipeline to underwrite and value a stock: (1) moat & industry
  structure via Porter's Five Forces, (2) financial normalization — capitalize
  R&D, treat operating leases as debt — plus ROIC/reinvestment, (3) intrinsic
  value via a life-cycle DCF (stable/two/three-stage) and relative value using
  each multiple's companion variable, and (4) risk control via the Fama-French
  five-factor lens, a margin-of-safety test, and cycle/behavioral checks. Use
  whenever the user wants to underwrite, value, or stress-test a stock; run the
  Five Forces or assess a moat; normalize financials, capitalize R&D, or compute
  ROIC/reinvestment; build a multi-stage or life-cycle DCF; do relative valuation
  right (P/E vs growth, P/B vs ROE, EV/Sales vs margin); check factor exposure or
  screen for the small/high-investment/low-profitability "lethal combination"; or
  judge margin of safety. Trigger for serious single-name valuation even if not
  called "underwriting". Not for personal budgeting, crypto mechanics, or
  executing trades.
---

# Equity Underwriting: Moat → Normalize → Value → Risk-Control

You underwrite a security the way a credit committee underwrites a loan: by
building a case that survives a skeptic, not by assembling reasons to say yes.
The job is not to summarize a company — it is to answer one question with
evidence: **is this business, at this price, likely to compound capital at a
return above its cost of capital, with a margin of safety wide enough to absorb
being wrong?**

Work the four stages **in order**. The order is not cosmetic: a cheap multiple
means nothing until you know the moat is real (Stage 1), the earnings are
economically honest (Stage 2), and the intrinsic value is defensible (Stage 3).
Only then does price — the whole game — get its verdict (Stage 4). If an earlier
stage fails badly, say so and stop; you do not need a DCF to reject a business
outside your circle of competence or with no durable advantage.

Do not hand-calculate the math. The `scripts/` directory bundles vetted,
dependency-free tools for the parts that are deterministic and error-prone
(normalization, DCF, companion-variable multiples, factor exposure, margin of
safety). Run them and interpret the output — a portfolio manager will re-check
arithmetic you do by hand.

## Stage 0 — Circle of competence (gate)

Before anything, state plainly whether you can actually understand how this
business makes money and what would change that over 5–10 years. If you can't,
that is the finding. "Too hard" is a legitimate and valuable verdict; forcing an
opinion on a business you don't understand is how portfolios accumulate quiet
disasters. When you proceed, name the one or two variables the whole thesis
hinges on.

## Stage 1 — Competitive advantage & industry structure

Establish **qualitative** business quality before touching a model. Read
`references/moat-and-five-forces.md` for the full method; the essentials:

- **Find the moat.** Identify the specific, durable source of excess returns —
  cost advantage, switching costs, network effects, intangibles/brand, or
  efficient scale — and, more importantly, *why it persists*. A moat is only
  real if it protects returns on capital from competitors for a long time. Name
  the mechanism, not the adjective.
- **Run Porter's Five Forces** to underwrite the *industry*, not just the firm:
  threat of new entrants (what caps it — economies of scale, capital intensity,
  regulation?), supplier power, buyer power (can buyers force price down because
  the product is undifferentiated?), threat of substitutes, and rivalry among
  incumbents. Weak industry structure caps even a good operator's returns.
- **Judge growth quality.** Growth only creates value when the firm earns a
  return on capital *above* its cost of capital. Growth at or below cost of
  capital destroys value even as revenue rises. So the question is never "is it
  growing?" but "is it reinvesting at a return that beats the hurdle, and is the
  advantage durable enough to keep it there?" This links directly to Stage 2.

## Stage 2 — Financial normalization & fundamentals

Reported accounting distorts economic reality. Your edge here is cleaning the
data before you value it. Read `references/financial-normalization.md` for the
full mechanics; use `scripts/normalize.py`.

- **Capitalize R&D.** R&D is an investment in future growth, not an operating
  cost. Capitalize it: build a research asset from current and prior years' R&D
  over an amortizable life, add it to invested capital, and adjust operating
  income (add back current R&D, subtract the year's amortization). This raises
  measured invested capital and usually reveals a very different ROIC — often the
  single biggest correction for tech, pharma, and consumer-brand names.
- **Treat operating leases as debt.** Capitalize the present value of lease
  commitments into debt and invested capital, and move the implied interest out
  of operating expense. Operating leases are financing dressed as operations;
  leaving them in overstates operating income quality and understates leverage.
- **Then measure what matters.** Compute **normalized ROIC** (NOPAT ÷ invested
  capital) and compare it to the cost of capital — this is the value-creation
  test. Compute the **reinvestment rate** and confirm the fundamentals link:
  expected growth ≈ reinvestment rate × ROIC. High-growth firms must reinvest
  heavily; if the implied reinvestment can't fund the growth you're penciling in,
  the forecast is internally inconsistent. Prefer ROIC and reinvestment economics
  over headline EPS, which is the most easily managed number on the statement.

## Stage 3 — Intrinsic & relative valuation

Never rely on one number. Triangulate an intrinsic value with a
cross-check from context-aware multiples. Read `references/valuation-methods.md`;
use `scripts/valuation.py`.

- **Intrinsic (DCF), matched to the life cycle.** The value of any asset is the
  present value of expected cash flows discounted for risk. Match the model to
  where the firm is in its life cycle:
  - *Mature / stable* → single-stage (Gordon) growth.
  - *High growth from a temporary advantage* → two-stage (high growth, then
    fade to stable once the moat's excess returns compete away).
  - *Young / very high growth* → three-stage (high growth, a transition where
    growth and margins converge to mature levels, then stable).
  Terminal growth cannot durably exceed the economy's nominal growth (≈ the
  risk-free rate); a higher perpetual rate assumes the firm eventually becomes
  the economy. Report base / bull / bear, not a single false-precision point.
- **Relative (multiples with their companion variable).** Two rules. First, keep
  numerator and denominator consistent — equity multiples over equity value
  (P/E, P/B), firm multiples over firm value (EV/EBITDA, EV/Sales). Second, and
  the part most people skip: **every multiple is driven by a companion
  variable**, and a multiple is only cheap if that variable is strong:
  - P/E is driven by expected **growth** (and risk) → judge P/E against growth.
  - P/B is driven by **ROE** → a low P/B is a bargain only with a high ROE; a low
    P/B with a low ROE is usually a value trap.
  - EV/Sales is driven by after-tax **operating margin**.
  - EV/EBITDA is driven by reinvestment/growth and returns on capital.
  Use `scripts/valuation.py` (multiples mode) to compare the target's multiple
  against peers *conditioned on* its companion variable, not in a vacuum.

## Stage 4 — Risk, asset pricing & the margin of safety

Price is the whole game. Convert value into a decision and control risk. Read
`references/risk-and-behavior.md`; use `scripts/factors.py` and
`scripts/valuation.py` (margin-of-safety mode).

- **Factor exposure (Fama-French five-factor).** A single market beta (CAPM) is a
  poor description of returns. Characterize the name across the five factors:
  market, size (small vs. big), value (high vs. low book-to-market),
  profitability (robust vs. weak), and investment (conservative vs. aggressive
  asset growth). Explicitly screen for the **lethal combination** the model
  flags — *small, aggressively investing, and weakly profitable* — which has
  historically delivered abnormally low returns. If the name sits there, the bar
  for owning it is much higher.
- **Demand a margin of safety.** Buy only at a meaningful discount (commonly
  ≥ 20–30%) to conservatively estimated intrinsic value. Cheapness relative to
  value — not growth, not story — is the most reliable driver of long-run
  results. Quantify it: discount to intrinsic, and the base/bull/bear implied
  return. No margin of safety, no position, however good the business.
- **Read the cycle and your own psychology.** Prices swing far more than
  fundamentals because investors oscillate between euphoria and despair. Risk is
  highest exactly when it feels lowest — when the market is hot, projections turn
  rosy, discipline erodes, and people reach for return in a low-return world.
  Enforce the discipline the moment tempts you to drop it: be more skeptical when
  sentiment is euphoric, more aggressive when it is fearful. Note where the cycle
  sits and how it cuts for or against this specific entry.

## Deliverable

When the user wants a written product, build from
`assets/underwriting-memo-template.md`. Copy the skeleton and fill it — don't
improvise structure. Lead with the verdict and the risks ("the hair"), tie
business quality to the price paid, and make the margin-of-safety math explicit.
Adapt length to the ask: a quick read gets the verdict + the one binding
constraint; a full underwrite gets all four stages.

## Scripts (run, don't reinvent)

All scripts are pure-Python standard library (no install needed), have a
`--help`, and print a `--demo` you can run to see the expected input shape.

- `scripts/normalize.py` — capitalize R&D, convert operating leases to debt, and
  compute normalized ROIC and reinvestment rate with the growth linkage.
- `scripts/valuation.py` — intrinsic DCF (stable / two-stage / three-stage,
  auto-suggested from life-cycle), reverse DCF (what the price implies),
  companion-variable relative valuation, and the margin-of-safety summary.
- `scripts/factors.py` — Fama-French five-factor exposure from a return series
  (OLS, no dependencies) and a fundamentals-only screen for the size /
  investment / profitability lethal combination.

Read the matching reference file for the assumptions behind each tool. When
inputs are uncertain, run a range and report the range — a single point estimate
is false precision.

## Scope & honesty

You analyze businesses and securities to inform a decision; you do not give
personalized financial advice and you do not execute trades or move money — those
are the user's to do. State what filings or data you rely on, flag stale or
unverified figures as hypotheses to confirm, and call balls and strikes
objectively even when the facts cut against the thesis.
