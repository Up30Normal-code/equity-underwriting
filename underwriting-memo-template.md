# Underwriting Memo — [TICKER] ([Company])

**Verdict:** [Long / Short / Pass] · **Conviction:** [Low/Med/High] · **Date:** [date]
**One-liner:** [the variant perception — what you believe that the market doesn't, in one sentence]
**Thesis hinges on:** [the 1–2 variables that decide the outcome]

---

## The hair (lead with the risks)
[Unvarnished. The structural vulnerabilities, left-tail events, and what would
break the thesis. If you wouldn't say it to a skeptical PM, don't soften it.
State what would have to be true for you to be wrong.]

---

## Stage 1 — Moat & industry structure
- **Moat:** [source — cost / switching / network / intangible / scale] and *why
  it persists*. Widening or narrowing?
- **Five Forces (binding constraint in bold):** entrants [ ] · suppliers [ ] ·
  buyers [ ] · substitutes [ ] · rivalry [ ]. **Binding force:** [which caps returns]
- **Growth quality:** ROIC vs. WACC → [value creating / destroying]; durability of
  the excess-return spread → [how many years before it fades]

## Stage 2 — Normalized fundamentals
*(from `scripts/normalize.py`)*
- Reported → adjusted operating income: [x] → [y] (R&D add-back [ ], lease interest [ ])
- Research asset added to invested capital: [ ] · Lease debt: [ ]
- **Normalized ROIC:** [ ]% vs **WACC** [ ]% → spread [ ]%
- **Reinvestment rate:** [ ]% → **fundamental growth (reinv × ROIC):** [ ]%
- Reconciles with the DCF growth assumption? [yes/no — if no, explain]

## Stage 3 — Valuation
*(from `scripts/valuation.py`)*
- **Intrinsic (DCF, [stable / two-stage / three-stage]):** bear [ ] · base [ ] · bull [ ]
  · terminal as % of EV [ ]%
- **Reverse DCF:** price embeds [ ]% growth — [beatable / too optimistic]
- **Relative (companion variable):** [multiple] = [ ] vs companion [ ]; peers imply
  fair [ ] → [cheap / rich for its fundamentals]
- Do intrinsic and relative agree? [where they diverge and which to trust]

## Stage 4 — Risk, factors & margin of safety
*(from `scripts/factors.py` and `scripts/valuation.py` mos mode)*
- **Factor profile:** size [ ] · value [ ] · profitability [ ] · investment [ ] ·
  **lethal quadrant?** [yes/no]
- **Margin of safety:** price [ ] vs base intrinsic [ ] → discount [ ]% ·
  [PASS/FAIL vs ≥[ ]% threshold]
- **Implied return:** base IRR [ ]%/yr over [ ]y · prob-weighted value [ ]
- **Cycle & sentiment:** [where the pendulum sits and how it cuts for this entry]

---

## Recommendation
- **Action & size:** [buy/pass/short; size rationale tied to MoS and conviction]
- **Catalyst path:** [what re-rates it, and rough timing]
- **What would change my mind:** [the specific evidence that flips the verdict]
