#!/usr/bin/env python3
"""
Kelly kritérium na hře s vychýlenou mincí
=========================================
Skript k článku Stonky Lab. Kreslí graf z článku a počítá jeho základní čísla,
všechna ostatní čísla z článku počítá kelly_numbers.py.

Hra: na minci padá panna v 60 % hodů, sázíte na pannu, výhra 1:1,
300 hodů, počáteční kapitál 25 dolarů. Přesně ta hra, kterou v roce 2016
nechali hrát Haghani a Dewey (arxiv.org/abs/1701.01427).
"""

import sys
from pathlib import Path

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

# --en: anglické popisky grafu, uloží se jako kelly_criterion_en.png (pro anglickou
# verzi článku). Výpočet i výpisy jsou v obou případech stejné.
EN = "--en" in sys.argv
tr = lambda cs, en: en if EN else cs   # text grafu česky, nebo anglicky
CHART_FILE = "kelly_criterion_en.png" if EN else "kelly_criterion.png"


def num(x: float, decimals: int = 0) -> str:
    """Číslo v grafu: česky 1 234,5, s --en anglicky 1,234.5."""
    s = f"{x:,.{decimals}f}".replace("-", "−")
    return s if EN else s.replace(",", " ").replace(".", ",")


def pct(x: float, decimals: int = 0) -> str:
    return num(100 * x, decimals) + ("%" if EN else " %")


def money(x: float, decimals: int = 0) -> str:
    return "$" + num(x, decimals) if EN else num(x, decimals) + " $"

# =============================================================================
# Konfigurace
# =============================================================================
P_WIN = 0.60          # pravděpodobnost výhry
PAYOFF = 1.0          # poměr výhra/sázka (1:1 = férová výplata)
N_FLIPS = 300         # počet hodů (30 minut po jednom hodu za 6 sekund)
START = 25.0          # počáteční kapitál v dolarech
N_PATHS = 20000       # počet simulovaných hráčů v Monte Carlu
SEED = 42

# =============================================================================
# Kelly vzorec a rychlost růstu
# =============================================================================
def kelly(p: float, b: float = 1.0) -> float:
    """Optimální podíl kapitálu na sázku: f* = (p*b - q) / b"""
    return (p * b - (1 - p)) / b


def growth_rate(f: float, p: float = P_WIN, b: float = PAYOFF) -> float:
    """Očekávaný logaritmický růst kapitálu na jeden hod."""
    return p * np.log(1 + f * b) + (1 - p) * np.log(1 - f)


def zero_growth_fraction(p: float = P_WIN, b: float = PAYOFF) -> float:
    """Sázka, při které se růst láme do záporu (půlením intervalu)."""
    lo, hi = kelly(p, b), 0.999
    for _ in range(200):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if growth_rate(mid, p, b) > 0 else (lo, mid)
    return lo


def drawdown_prob(dd: float, kelly_fraction: float) -> float:
    """
    Pravděpodobnost, že kapitál někdy klesne o `dd` pod dnešní hodnotu.
    Klasický výsledek pro spojitý případ: a**(2/c - 1), kde a = 1-dd
    a c je násobek plného Kelly. Propad od průběžného vrcholu je
    pravděpodobnější, ten simuluje kelly_numbers.py.
    """
    return (1 - dd) ** (2 / kelly_fraction - 1)


F_KELLY = kelly(P_WIN, PAYOFF)

# =============================================================================
# Vzorec na dvou příkladech z článku
# =============================================================================
print("=" * 64)
print("KELLY VZOREC")
print("=" * 64)
print(f"Mince (p=60 %, výplata 1:1):        f* = {F_KELLY:.1%} kapitálu")
print(f"Strategie (p=55 %, výplata 2:1):    f* = {kelly(0.55, 2.0):.1%} kapitálu")

# =============================================================================
# Kam se kapitál dostane za 300 hodů podle velikosti sázky
# =============================================================================
print("\n" + "=" * 64)
print(f"MEDIÁNOVÝ VÝSLEDEK PO {N_FLIPS} HODECH (start ${START:.0f})")
print("=" * 64)
print(f"{'sázka':>8} {'růst/hod':>12} {'zhodnocení':>14} {'kapitál':>14}")

for f in (0.05, 0.10, 0.15, 0.20, 0.25, 0.30, 0.40, 0.50, 0.65):
    g = growth_rate(f)
    multiple = np.exp(N_FLIPS * g)
    tag = ""
    if abs(f - F_KELLY) < 1e-9:
        tag = "  <- Kelly"
    elif abs(f - F_KELLY / 2) < 1e-9:
        tag = "  <- poloviční Kelly"
    elif abs(f - 2 * F_KELLY) < 1e-9:
        tag = "  <- dvojnásobný Kelly"
    print(f"{f:>7.0%} {g:>+12.6f} {multiple:>13,.1f}x {START * multiple:>13,.2f}${tag}")

f_zero = zero_growth_fraction()
print(f"\nRůst je nulový při sázce {f_zero:.1%}, tedy {f_zero / F_KELLY:.2f}x Kelly.")
print("Nad touto hranicí kapitál dlouhodobě klesá i přes 60% výhodu.")

# =============================================================================
# Poloviční Kelly: kolik růstu za kolik rozptylu
# =============================================================================
half = growth_rate(F_KELLY / 2) / growth_rate(F_KELLY)
print("\n" + "=" * 64)
print("POLOVIČNÍ KELLY")
print("=" * 64)
print(f"Podíl růstu:    {half:.1%}")
print(f"Podíl rozptylu: {(0.5) ** 2:.1%}   (rozptyl roste s druhou mocninou sázky)")

# =============================================================================
# Pravděpodobnost propadu
# =============================================================================
print("\n" + "=" * 64)
print("PRAVDĚPODOBNOST, ŽE KAPITÁL NĚKDY KLESNE O …")
print("=" * 64)
print(f"{'propad':>8} {'plný Kelly':>12} {'poloviční':>12}")
for dd in (0.20, 0.30, 0.50, 0.80, 0.90):
    print(f"{dd:>7.0%} {drawdown_prob(dd, 1.0):>12.1%} {drawdown_prob(dd, 0.5):>12.1%}")

# =============================================================================
# Monte Carlo: co potká typického hráče
# =============================================================================
rng = np.random.default_rng(SEED)
wins = rng.random((N_PATHS, N_FLIPS)) < P_WIN          # sdílené hody pro všechny varianty

variants = {
    "Poloviční Kelly (10 %)": F_KELLY / 2,
    "Kelly (20 %)": F_KELLY,
    "Dvojnásobný Kelly (40 %)": 2 * F_KELLY,
}

print("\n" + "=" * 64)
n_paths_cz = f"{N_PATHS:,}".replace(",", " ")           # česky se tisíce oddělují mezerou
print(f"MONTE CARLO: {n_paths_cz} hráčů, {N_FLIPS} hodů")
print("=" * 64)

bands = {}
for label, f in variants.items():
    steps = np.where(wins, 1 + f * PAYOFF, 1 - f)
    equity = START * np.cumprod(steps, axis=1)
    bands[label] = np.percentile(equity, [10, 90], axis=0)
    final = equity[:, -1]
    print(f"{label:>26}: medián {np.median(final):>12,.2f}$   "
          f"pod vkladem {np.mean(final < START):>5.1%}")

# =============================================================================
# Grafy (vzhled je společný pro všechny grafy v článcích: ../stonky.mplstyle)
# =============================================================================
plt.style.use(Path(__file__).resolve().parent.parent / "stonky.mplstyle")
INK = plt.rcParams["text.color"]
MUTED = plt.rcParams["xtick.color"]
DASHED = (0, (4, 3))

fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(8, 8.4))
title = fig.suptitle(tr("Mince 60 ku 40: kapitál a růst podle velikosti sázky",
                           "A 60/40 coin: capital and growth by bet size"), ha="left")

# 1. Vývoj kapitálu
x = np.arange(1, N_FLIPS + 1)
names = (tr("Poloviční Kelly (10 %)", "Half Kelly (10%)"),
         tr("Kelly (20 %)", "Kelly (20%)"),
         tr("Dvojnásobný Kelly (40 %)", "Double Kelly (40%)"))
for (key, f), name, color in zip(variants.items(), names, ("C1", "C0", "C2")):
    # Mediánová trajektorie analyticky - simulovaný medián skáče po celých
    # počtech výher a v grafu se to projeví jako pila.
    ax1.plot(x, START * np.exp(x * growth_rate(f)), label=name, color=color)
    ax1.fill_between(x, bands[key][0], bands[key][1], color=color, alpha=0.12, linewidth=0)
ax1.axhline(START, color=MUTED, linestyle=DASHED, linewidth=1.5,
            label=tr(f"Vklad {money(START)}", f"Stake {money(START)}"))
ax1.set_yscale("log")
ax1.yaxis.set_major_formatter(
    FuncFormatter(lambda v, _: money(v, max(0, -int(np.floor(np.log10(v)))))))
ax1.set_xlabel(tr("Počet hodů", "Number of flips"))
ax1.set_ylabel(tr("Kapitál (logaritmická osa)", "Capital (log scale)"))
ax1.set_title(tr(f"Medián a pásmo 10–90 % z {num(N_PATHS)} hráčů",
                    f"Median and the 10–90% band of {num(N_PATHS)} players"))
ax1.legend(loc="upper left", ncol=2)

# 2. Tempo růstu podle velikosti sázky
grid = np.linspace(0.001, 0.75, 400)
g = growth_rate(grid)
ax2.axhline(0, color=plt.rcParams["axes.edgecolor"], linewidth=1)
ax2.fill_between(grid, g, 0, where=g < 0, color="C3", alpha=0.12, linewidth=0)
ax2.plot(grid, g, color=INK)
for xv, text in ((F_KELLY, tr(f"Kelly {pct(F_KELLY)}", f"Kelly {pct(F_KELLY)}")),
                 (f_zero, tr(f"nulový růst {pct(f_zero, 1)}", f"zero growth {pct(f_zero, 1)}"))):
    ax2.axvline(xv, color=MUTED, linestyle=DASHED, linewidth=1.5)
    ax2.annotate(text, (xv, -0.17), xytext=(6, 0), textcoords="offset points", va="center")
ax2.annotate(tr("kapitál\ndlouhodobě\nklesá", "capital\nshrinks in the\nlong run"),
             (0.745, -0.045), ha="right", va="center", multialignment="right", color=MUTED)
ax2.set_ylim(-0.23, 0.04)
ax2.xaxis.set_major_formatter(FuncFormatter(lambda v, _: pct(v)))
ax2.yaxis.set_major_formatter(FuncFormatter(lambda v, _: pct(v)))
ax2.set_xlabel(tr("Vsazený podíl kapitálu", "Fraction of capital bet"))
ax2.set_ylabel(tr("Tempo růstu na jeden hod", "Growth rate per flip"))
ax2.set_title(tr("Tempo růstu podle sázky: vlevo od optima mírný svah, vpravo útes",
                    "Growth rate by bet size: a gentle slope on the left, a cliff on the right"))

fig.draw_without_rendering()
title.set_x(ax1.get_position().x0)        # nadpis zarovnaný s levým okrajem grafu
plt.savefig(CHART_FILE)
print(f"\n📊 Graf uložen: {CHART_FILE}")

# =============================================================================
# Kontrola: analytické optimum musí sedět s numerickým i se simulací
# =============================================================================
assert abs(grid[np.argmax(g)] - F_KELLY) < 0.01, "Kelly neodpovídá maximu růstové křivky"
assert growth_rate(2 * F_KELLY) < 0, "Dvojnásobný Kelly musí mít záporný růst"
sim = np.median(START * np.cumprod(np.where(wins, 1 + F_KELLY, 1 - F_KELLY), axis=1)[:, -1])
analytic = START * np.exp(N_FLIPS * growth_rate(F_KELLY))
assert 0.85 < sim / analytic < 1.15, f"Simulace nesedí s analytikou: {sim:.0f} vs {analytic:.0f}"
print("✅ Kontrolní testy prošly")

plt.show()
