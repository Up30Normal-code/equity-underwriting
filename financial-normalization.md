# Stage 2 — Financial Normalization & Fundamentals

Accounting standards optimize for consistency and conservatism, not for
measuring economic return. Before valuing a business you must restate the
financials so they reflect economic reality. Two corrections dominate; both are
implemented in `scripts/normalize.py`.

## 1. Capitalize R&D (it is capex, not opex)

R&D is an investment that produces benefits over many years, but GAAP expenses it
immediately. That understates earnings for growing R&D spenders, and — more
importantly — **understates invested capital**, which inflates ROIC and hides how
capital-intensive the business really is.

**Method (Damodaran):**
1. Choose an **amortizable life** `N` for the research asset (industry-driven):
   software ~3 yrs, consumer/industrial ~5, pharma/biotech ~10. Longer life =
   R&D benefits persist longer.
2. Collect R&D expense for the current year and the prior `N` years.
3. **Research asset** = the unamortized portion of each year's R&D. R&D spent
   `t` years ago retains a fraction `(N − t)/N`:
   `ResearchAsset = Σ_{t=0..N} R&D_{−t} × (N − t)/N` (current year fully
   unamortized, the year `N` back fully amortized).
4. **Amortization this year** = `Σ_{t=1..N} R&D_{−t} / N` (straight-line release
   of past years' capitalized R&D; the current year is not yet amortized).
5. **Adjustments:**
   - Adjusted Operating Income = Operating Income **+** current-year R&D **−**
     amortization of the research asset.
   - Adjusted Invested Capital (and book equity) **+=** Research Asset.

The net effect: earnings rise if R&D is growing (you add back more than you
amortize), and invested capital rises by the whole research asset — so **ROIC
usually falls to a more honest level**. That corrected ROIC is what the
value-creation test in Stage 1 and the growth linkage below should use.

## 2. Capitalize operating leases (they are debt)

An operating lease is a financing commitment — the firm has contracted to pay
fixed amounts to use an asset — but historically it sat off balance sheet, so
operating income looked cleaner and leverage looked lower than reality.
(Post-ASC 842 / IFRS 16, leases are on the balance sheet as right-of-use assets
and lease liabilities, but the analytical treatment below still matters for
reclassifying the expense and for older or non-US filings.)

**Method:**
1. Take future minimum lease commitments (or approximate from current lease
   expense and an average remaining term).
2. **Debt value of leases** = present value of those commitments discounted at
   the firm's **pre-tax cost of debt**.
3. **Adjustments:**
   - Add the debt value of leases to **total debt** and to **invested capital**.
   - Add imputed interest (`debt value × pre-tax cost of debt`) back to operating
     income — it belongs below the operating line as a financing cost, not in
     opex. (The depreciation on the capitalized lease asset stays as an operating
     cost; the standard approximation treats the year's lease payment as
     interest + principal, so the operating-income add-back is the imputed
     interest.)

The effect: higher measured leverage, higher invested capital, and an operating
income that is comparable to a firm that borrowed and bought the asset outright —
which is the point of normalization: make capital-structure choices stop
distorting operating comparisons.

## 3. Measure the economics that matter

With normalized statements, compute the ratios that actually predict value —
not headline EPS, which is the most easily managed figure on the income
statement.

- **NOPAT** = Adjusted Operating Income × (1 − tax rate).
- **Invested Capital** = Debt (incl. capitalized leases) + Equity − Cash &
  equivalents (+ research asset from the R&D adjustment).
- **ROIC** = NOPAT ÷ Invested Capital. Compare to the cost of capital (WACC). The
  spread `ROIC − WACC` is the value-creation engine; a persistently negative
  spread means growth destroys value.
- **Reinvestment rate** = (Net capex + ΔNon-cash working capital) ÷ NOPAT. This is
  the fraction of after-tax operating profit plowed back to grow.
- **Fundamental growth linkage:** `expected operating growth ≈ reinvestment rate
  × ROIC`. This is the internal-consistency check for the whole thesis. If a
  model assumes 15% growth but the reinvestment rate and ROIC only support 8%,
  the growth assumption is unfunded — either reinvestment must rise (lowering
  near-term free cash flow) or the growth is fiction.
- **Equity-side analogues** (when valuing equity directly): Equity reinvestment
  rate = (Net capex + ΔWC − Net debt issued) ÷ Net income; expected equity growth
  ≈ equity reinvestment rate × **ROE**.

Output of Stage 2: normalized operating income, invested capital, ROIC vs. WACC,
reinvestment rate, and the growth the fundamentals actually support — the inputs
Stage 3 discounts. Flag every adjustment you made so a PM can see the bridge from
reported to normalized.
