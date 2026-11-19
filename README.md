# Newton-Raphson Bond YTM Solver

A dependency-free Python module (`ytm_solver.py`) that solves for the annualized Yield to Maturity (YTM) of fixed-rate coupon bonds using Newton-Raphson root finding with bracketed bisection fallback.

## What It Does

* **Bond Specification (`BondSpec`):** An immutable dataclass capturing market dirty price, face value, annual coupon rate, compounding frequency, and remaining coupon periods (including fractional periods).
* **Analytical Pricing & Sensitivity (`bond_price_and_deriv`):** Evaluates exact present value $P(y)$ alongside its analytical first derivative $dP/dy$ with respect to nominal annual yield $y$ under periodic compounding.
* **Safeguarded Solver (`solve_ytm_newton`):** Starts from a current-yield approximation and iterates using Newton-Raphson steps down to a default tolerance of $10^{-12}$. Automatically tracks upper and lower yield brackets and falls back to bisection if derivatives flatten or candidate steps leave the domain ($1 + y/m > 0$).

## Requirements

* Python 3.10+ (uses only standard library modules `math` and `dataclasses`)

## Usage

Run the script directly to solve the built-in benchmark (5-year semi-annual bond, $6\%$ coupon, $100$ par, trading at $95.50$):

```bash
python ytm_solver.py
```

### Example Output

```text
Implied YTM (annualized, semi-annual compounding): 7.085328%
Repriced bond value: 95.50000000 (Target: 95.50000000)
```

## Assumptions & Limitations

* **Dirty Price & Flat Yield Curve:** Expects dirty market price as input and discounts all cash flows at a single constant nominal yield $y$ compounded at coupon frequency.
* **Non-Integer Periods:** Discounts integer coupon dates $t = 1 \dots \lfloor n \rfloor$ and places the final principal plus full periodic coupon at exact period $n$, without separate day-count accrued-interest splitting.
