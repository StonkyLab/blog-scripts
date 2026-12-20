"""Všechna čísla z článku o Kellyho kritériu (graf kreslí kelly_criterion.py).

Mince 60/40 z pokusu Haghaniho a Deweyho (2016): vklad 25 dolarů, výhra 1:1,
300 hodů, na pannu se v každém hodu sází pevný podíl f aktuálního kapitálu.
Spuštění: python kelly_numbers.py  (numpy; Monte Carlo s pevným seedem, pár sekund)
"""
from math import log

import numpy as np

P, Q, START, FLIPS = 0.6, 0.4, 25.0, 300
KELLY = P - Q  # (p*b - q) / b pro b = 1


def growth(f):
    """Očekávaný logaritmický růst kapitálu na jeden hod při sázce f."""
    return P * log(1 + f) + Q * log(1 - f)


print(f"Kelly, mince: {KELLY:.3f}; strategie 55 %, 2:1: {(0.55 * 2 - 0.45) / 2:.3f}")
print(f"Strategie 55 %, 2:1: průměrný zisk na obchod {0.55 * 2 - 0.45:.2f} R; "
      f"pozice při stopu 2 %: {0.325 / 0.02:.2f}x kapitál")

print("\nMedián po 300 hodech (180 panen, 120 orlů), z 25 dolarů:")
for f in (0.05, 0.10, 0.15, 0.20, 0.25, 0.30, 0.40, 0.50, 0.65):
    m = (1 + f) ** 180 * (1 - f) ** 120
    print(f"  f={f:.2f}: x{m:.4g} -> ${START * m:,.4g}   "
          f"růst {growth(f) / growth(KELLY):.1%} Kellyho")

lo, hi = KELLY, 0.99  # půlení intervalu: sázka s nulovým růstem
for _ in range(100):
    mid = (lo + hi) / 2
    lo, hi = (mid, hi) if growth(mid) > 0 else (lo, mid)
print(f"Nulový růst při f={lo:.4f} = {lo / KELLY:.3f}x Kelly")
print(f"Přeceněná výhoda: skutečné p=0.55, sázka 0.20 -> růst {0.55 * log(1.2) + 0.45 * log(0.8):+.5f}")

print("\nPrůměr (očekávaná hodnota) po 300 hodech, z 25 dolarů:")
for f in (0.2, 0.4):
    print(f"  f={f}: ${START * (1 + f * (P - Q)) ** FLIPS:,.0f}")
print(f"  kdo vsadí pokaždé všechno, přežije 300 hodů s pravděpodobností 0.6^300 = {P ** FLIPS:.1e}")

print("\nP(kapitál někdy klesne na x-násobek dnešní hodnoty), spojitý model: plný Kelly x, poloviční x^3")
for d in (0.2, 0.3, 0.5, 0.8, 0.9):
    print(f"  pokles {d:.0%}: plný {1 - d:.1%}  poloviční {(1 - d) ** 3:.2%}")

rng = np.random.default_rng(2026)


def simulate(f, n=200_000, cap=None):
    w = np.full(n, START)
    peak, max_dd = w.copy(), np.zeros(n)
    capped = np.zeros(n, bool)
    for _ in range(FLIPS):
        win = rng.random(n) < P
        w = np.where(capped, w, w * np.where(win, 1 + f, 1 - f))
        if cap is not None:
            capped |= w >= cap
            w = np.minimum(w, cap)
        peak = np.maximum(peak, w)
        max_dd = np.maximum(max_dd, 1 - w / peak)
    return w, capped, max_dd


print("\nMonte Carlo, 200 000 hráčů:")
for f in (0.10, 0.20):
    w, capped, _ = simulate(f, cap=250.0)
    print(f"  strop 250 $, f={f:.2f}: na strop se dostane {capped.mean():.1%}, průměrná výplata {w.mean():.0f} $")
for f in (0.10, 0.20):
    _, _, dd = simulate(f)
    print(f"  bez stropu, f={f:.2f}: propad od vrcholu >= 50 %: {(dd >= 0.5).mean():.1%}, "
          f">= 80 %: {(dd >= 0.8).mean():.1%}, medián největšího propadu {np.median(dd):.0%}")

print("\nSpojitý Kelly f* = mu / sigma^2, mu = 12 %, sigma = 20 % (nulová bezriziková sazba):")
mu, sigma = 0.12, 0.20
for lev in (1.0, 1.5, 3.0, 6.0, 10.0):
    g = lev * mu - lev ** 2 * sigma ** 2 / 2
    print(f"  páka {lev:>4}: logaritmický růst {g:+.3f}/rok -> typický účet x{np.exp(g):.2f} za rok")
for sharpe in (0.6, 1.34):
    print(f"  Sharpe {sharpe}: nejvyšší růst S^2/2 = {sharpe ** 2 / 2:.3f}")
print(f"  poměr {1.34 ** 2 / 0.6 ** 2:.2f}x")
