from __future__ import annotations

import math
from dataclasses import dataclass


@dataclass(frozen=True)
class BondSpec:
    market_price: float      # Current market price (dirty price)
    face_value: float = 100.0
    coupon_rate: float = 0.06  # Annual coupon rate (e.g., 0.06 for 6%)
    frequency: int = 2         # Payments per year: 1, 2, 4, 12
    periods: float = 10.0      # Total remaining coupon periods (supports fractional)


def bond_price_and_deriv(y: float, spec: BondSpec) -> tuple[float, float]:
    """Return (P(y), dP/dy) for nominal annual yield y compounded `spec.frequency` times/yr."""
    m = spec.frequency
    r = y / m
    if r <= -1.0:
        raise ValueError("Periodic discount rate (y / frequency) must be greater than -1.")

    coupon = (spec.face_value * spec.coupon_rate) / m
    n = spec.periods

    # Handle exact fractional or integer periods cleanly
    full_periods = int(math.floor(n))
    frac = n - full_periods

    pv = 0.0
    dpv_dy = 0.0

    # Integer coupon cash flows: t = 1 ... full_periods
    for t in range(1, full_periods + 1):
        disc = (1.0 + r) ** (-t)
        pv += coupon * disc
        dpv_dy += -(t / m) * coupon * ((1.0 + r) ** (-t - 1))

    # Final cash flow (remaining coupon + par at period n)
    final_cf = spec.face_value + (coupon if frac == 0.0 or n == full_periods else coupon * frac)
    # Note: if n is non-integer, we treat final payment at exact period n
    if n != full_periods:
        final_cf = spec.face_value + coupon

    disc_n = (1.0 + r) ** (-n)
    pv += final_cf * disc_n
    dpv_dy += -(n / m) * final_cf * ((1.0 + r) ** (-n - 1))

    return pv, dpv_dy


def solve_ytm_newton(
    spec: BondSpec,
    initial_guess: float | None = None,
    tol: float = 1e-12,
    max_iter: int = 100,
) -> float:
    """Solve for annualized YTM using Newton-Raphson with safe step damping and bisection fallback."""
    if spec.market_price <= 0:
        raise ValueError("Market price must be positive.")
    if spec.face_value <= 0:
        raise ValueError("Face value must be positive.")
    if spec.frequency <= 0:
        raise ValueError("Frequency must be positive.")
    if spec.periods <= 0:
        raise ValueError("Periods must be positive.")

    # Initial guess: current yield approximation (or coupon rate)
    y = initial_guess if initial_guess is not None else max(
        (spec.face_value * spec.coupon_rate) / spec.market_price,
        -0.5 * spec.frequency + 1e-4,
    )

    min_y = -spec.frequency * 0.999  # Keep 1 + y/m > 0
    low, high = min_y, 2.0

    # Expand upper bracket if needed so f(low) and f(high) bracket zero
    f_low = bond_price_and_deriv(low, spec)[0] - spec.market_price
    f_high = bond_price_and_deriv(high, spec)[0] - spec.market_price
    while f_low * f_high > 0 and high < 10.0:
        high *= 1.5
        f_high = bond_price_and_deriv(high, spec)[0] - spec.market_price

    for _ in range(max_iter):
        pv, dpv = bond_price_and_deriv(y, spec)
        diff = pv - spec.market_price

        if abs(diff) < tol:
            return y

        # Update bracket if possible
        if diff > 0:
            low = max(low, y)
        else:
            high = min(high, y)

        # Fallback to bisection if derivative is too flat or step jumps out of safe range
        if abs(dpv) < 1e-14:
            y = 0.5 * (low + high)
            continue

        step = diff / dpv
        candidate = y - step

        if candidate <= min_y or candidate > high * 2.0:
            y = 0.5 * (low + high)
        else:
            y = candidate
            if abs(step) < tol:
                return y

    raise RuntimeError(f"YTM solver did not converge within {max_iter} iterations.")


if __name__ == "__main__":
    # Example: 5-year semi-annual bond, 6% coupon, par 100, trading at 95.50
    bond = BondSpec(
        market_price=95.50,
        face_value=100.0,
        coupon_rate=0.06,
        frequency=2,
        periods=10,
    )
    ytm = solve_ytm_newton(bond)
    checked_price, _ = bond_price_and_deriv(ytm, bond)

    print(f"Implied YTM (annualized, semi-annual compounding): {ytm:.6%}")
    print(f"Repriced bond value: {checked_price:.8f} (Target: {bond.market_price:.8f})")