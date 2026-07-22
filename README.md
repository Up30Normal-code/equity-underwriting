# equity-underwriting

A [Claude Agent Skill](https://docs.claude.com/en/docs/claude-code/skills) that
underwrites and values a single stock through a disciplined four-stage pipeline —
the way a credit committee underwrites a loan, not a backward-looking summary.

The job it encodes: answer one question with evidence — *is this business, at
this price, likely to compound capital at a return above its cost of capital,
with a margin of safety wide enough to absorb being wrong?*

## The pipeline

Work the four stages **in order** — a cheap multiple means nothing until the moat
is real, the earnings are economically honest, and the intrinsic value is
defensible.

1. **Moat & industry structure** — identify the durable competitive advantage and
   its mechanism, run Porter's Five Forces on the *industry*, and apply the
   growth-quality test (growth only creates value when ROIC exceeds the cost of
   capital).
2. **Financial normalization** — restate accounting to economic reality:
   capitalize R&D into a research asset, treat operating leases as debt, then
   compute normalized ROIC vs. WACC and the reinvestment → implied-growth linkage.
3. **Valuation** — intrinsic value via a life-cycle-matched DCF (stable /
   two-stage / three-stage) and a reverse DCF, cross-checked with relative value
   done right: every multiple judged against its **companion variable**
   (P/E ↔ growth, P/B ↔ ROE, EV/Sales ↔ operating margin).
4. **Risk & margin of safety** — Fama-French five-factor exposure and the
   small / high-investment / low-profitability "lethal combination" screen, a
   quantified margin-of-safety test, and market-cycle behavioral discipline.

## What's inside

```
equity-underwriting/
├── SKILL.md                              # the orchestrating workflow
├── references/                           # one deep-dive doc per stage
│   ├── moat-and-five-forces.md
│   ├── financial-normalization.md
│   ├── valuation-methods.md
│   └── risk-and-behavior.md
├── scripts/                              # pure-Python, stdlib only (no installs)
│   ├── normalize.py                      # R&D capitalization, leases-as-debt, ROIC, reinvestment
│   ├── valuation.py                      # dcf / reverse / multiples / mos modes
│   └── factors.py                        # regress (5-factor OLS) / screen modes
└── assets/
    └── underwriting-memo-template.md     # the PM-ready deliverable
```

## The scripts

All scripts are dependency-free (Python 3 standard library), take JSON via
`--input FILE` or `--stdin`, print a report or `--json`, and ship a runnable
`--demo`:

| Script | What it does |
|--------|--------------|
| `normalize.py` | Capitalizes R&D and operating leases, then computes normalized ROIC, the ROIC−WACC value-creation spread, and the reinvestment × ROIC → implied-growth check. |
| `valuation.py` | `dcf` (multi-stage), `reverse` (growth the price implies), `multiples` (companion-variable relative value), `mos` (margin of safety across base/bull/bear). |
| `factors.py` | `regress` (Fama-French five-factor OLS from a return series) and `screen` (fundamentals-based factor classification + lethal-combination flag). |

```bash
python scripts/normalize.py --demo
python scripts/valuation.py --demo
python scripts/factors.py --demo
```

## Install & use

- **As a skill:** install the packaged `.skill` file, or copy this folder into
  `~/.claude/skills/equity-underwriting/`. Then ask Claude to underwrite,
  normalize, value, or stress-test a name — it triggers on serious single-name
  valuation work even without the word "underwrite".
- **Standalone:** run any script directly (see `--demo` above).

## Scope

Research tooling to inform a decision — **not** personalized investment advice,
and it does not execute trades or move money. It states what data it relies on,
flags stale or unverified figures as hypotheses to confirm, and calls facts
objectively even when they cut against the thesis.
