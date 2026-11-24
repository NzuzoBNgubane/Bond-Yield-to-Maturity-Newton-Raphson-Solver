# ytm_solver.py

Zero-dependency Python module for solving the annualized Yield to Maturity (YTM) of fixed-rate coupon bonds via Newton-Raphson with bracketed bisection fallback.

## Components

- `BondSpec` — Frozen dataclass holding dirty price, face value, annual coupon rate, compounding frequency, and remaining periods (supports fractional periods).
- `bond_price_and_deriv` — Computes exact present value `P(y)` and its analytical first derivative `dP/dy` under periodic compounding.
- `solve_ytm_newton` — Initializes from a current-yield guess and iterates Newton-Raphson steps down to `1e-12` tolerance, maintaining upper/lower yield brackets and falling back to bisection if the derivative flattens or a step leaves `1 + y/m > 0`.

## Usage

Requires Python 3.10+ (standard library only: `math`, `dataclasses`). Run directly to test the default 5-year semi-annual benchmark (6% coupon, 100 par, trading at 95.50):

```bash
python ytm_solver.py
```

Output:

```text
Implied YTM (annualized, semi-annual compounding): 7.085328%
Repriced bond value: 95.50000000 (Target: 95.50000000)
```
