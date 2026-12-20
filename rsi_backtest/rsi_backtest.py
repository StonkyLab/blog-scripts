#!/usr/bin/env python3
"""
RSI Oversold Strategy Backtest
==============================
Backtest pro ověření teze: "Pokud je RSI pod 30, trh je přeprodaný a cena pravděpodobně poroste."

Data: BTCUSDT 4h svíčky z Binance
Strategie: Nakup, když RSI < 30, prodej když RSI > 70 nebo po N barech
"""

import sys
from pathlib import Path

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from matplotlib.ticker import FuncFormatter
from datetime import datetime

# --en: English chart labels, saved as rsi_backtest_results_en.png (for the
# English version of the article). The backtest itself is the same either way.
EN = "--en" in sys.argv
label = lambda cs, en: en if EN else cs
CHART_FILE = 'rsi_backtest_results_en.png' if EN else 'rsi_backtest_results.png'


def num(x: float, decimals: int = 0) -> str:
    """Číslo v grafu: česky 1 234,5, s --en anglicky 1,234.5."""
    s = f"{x:,.{decimals}f}".replace("-", "−")
    return s if EN else s.replace(",", " ").replace(".", ",")


def signed_pct(x: float) -> str:
    """Výnos v procentech se znaménkem: +13,6 %, s --en +13.6%."""
    return ("+" if x >= 0 else "") + num(x, 1) + ("%" if EN else " %")

# =============================================================================
# Konfigurace
# =============================================================================
RSI_PERIOD = 14
RSI_OVERSOLD = 30
RSI_OVERBOUGHT = 70
MAX_HOLDING_BARS = 24  # Maximální doba držení pozice (24 * 4h = 4 dny)
INITIAL_CAPITAL = 10000
COMMISSION_PCT = 0.1 / 100  # 0.1% poplatek na obchod

# =============================================================================
# Funkce pro výpočet RSI
# =============================================================================
def calculate_rsi(prices: pd.Series, period: int = 14) -> pd.Series:
    """Vypočítá Relative Strength Index"""
    delta = prices.diff()
    gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
    
    rs = gain / loss
    rsi = 100 - (100 / (1 + rs))
    return rsi

# =============================================================================
# Načtení dat
# =============================================================================
print("=" * 60)
print("RSI Oversold Strategy Backtest")
print("=" * 60)

df = pd.read_csv('BTCUSDT.csv')
df['datetime'] = pd.to_datetime(df['timestamp'], unit='ms')
df = df.sort_values('datetime').reset_index(drop=True)

print(f"\nData: BTCUSDT 4h svíčky")
print(f"Období: {df['datetime'].min().date()} až {df['datetime'].max().date()}")
print(f"Počet svíček: {len(df):,}")

# Výpočet RSI
df['rsi'] = calculate_rsi(df['close'], RSI_PERIOD)

# =============================================================================
# Backtest
# =============================================================================
print(f"\n{'='*60}")
print(f"Parametry strategie:")
print(f"  RSI perioda: {RSI_PERIOD}")
print(f"  Nakup když RSI < {RSI_OVERSOLD}")
print(f"  Prodej když RSI > {RSI_OVERBOUGHT} nebo po {MAX_HOLDING_BARS} barech")
print(f"  Poplatek: {COMMISSION_PCT*100:.2f}%")
print(f"{'='*60}")

# Proměnné pro backtest
capital = INITIAL_CAPITAL
position = 0  # 0 = žádná pozice, 1 = long
entry_price = 0
entry_bar = 0
trades = []
equity_curve = [INITIAL_CAPITAL]
equity_dates = [df['datetime'].iloc[RSI_PERIOD]]

for i in range(RSI_PERIOD, len(df)):
    current_price = df['close'].iloc[i]
    current_rsi = df['rsi'].iloc[i]
    current_date = df['datetime'].iloc[i]
    
    # Logika pro vstup
    if position == 0 and current_rsi < RSI_OVERSOLD:
        # Nakup
        position = 1
        entry_price = current_price
        entry_bar = i
        # Odečtení poplatku
        capital *= (1 - COMMISSION_PCT)
    
    # Logika pro výstup
    elif position == 1:
        bars_held = i - entry_bar
        
        # Podmínky pro prodej: RSI overbought NEBO držíme příliš dlouho
        if current_rsi > RSI_OVERBOUGHT or bars_held >= MAX_HOLDING_BARS:
            # Prodej
            pnl_pct = (current_price - entry_price) / entry_price
            capital *= (1 + pnl_pct)
            capital *= (1 - COMMISSION_PCT)  # Poplatek za prodej
            
            trades.append({
                'entry_date': df['datetime'].iloc[entry_bar],
                'exit_date': current_date,
                'entry_price': entry_price,
                'exit_price': current_price,
                'pnl_pct': pnl_pct * 100,
                'bars_held': bars_held,
                'exit_reason': 'RSI Overbought' if current_rsi > RSI_OVERBOUGHT else 'Max Holding'
            })
            
            position = 0
    
    equity_curve.append(capital if position == 0 else capital * (1 + (current_price - entry_price) / entry_price))
    equity_dates.append(current_date)

# =============================================================================
# Statistiky
# =============================================================================
trades_df = pd.DataFrame(trades)

if len(trades_df) > 0:
    winning_trades = trades_df[trades_df['pnl_pct'] > 0]
    losing_trades = trades_df[trades_df['pnl_pct'] <= 0]
    
    total_return = (capital - INITIAL_CAPITAL) / INITIAL_CAPITAL * 100
    win_rate = len(winning_trades) / len(trades_df) * 100
    avg_win = winning_trades['pnl_pct'].mean() if len(winning_trades) > 0 else 0
    avg_loss = losing_trades['pnl_pct'].mean() if len(losing_trades) > 0 else 0
    
    # Výpočet max drawdown
    equity_series = pd.Series(equity_curve)
    rolling_max = equity_series.expanding().max()
    drawdowns = (equity_series - rolling_max) / rolling_max * 100
    max_drawdown = drawdowns.min()
    
    # Buy & Hold pro srovnání
    buy_hold_return = (df['close'].iloc[-1] - df['close'].iloc[RSI_PERIOD]) / df['close'].iloc[RSI_PERIOD] * 100
    
    print(f"\n{'='*60}")
    print("VÝSLEDKY BACKTESTU")
    print(f"{'='*60}")
    print(f"\nCelkový počet obchodů: {len(trades_df)}")
    print(f"Výherních obchodů: {len(winning_trades)} ({win_rate:.1f}%)")
    print(f"Ztrátových obchodů: {len(losing_trades)} ({100-win_rate:.1f}%)")
    print(f"\nPrůměrný zisk (výherní): {avg_win:+.2f}%")
    print(f"Průměrná ztráta (ztrátové): {avg_loss:+.2f}%")
    print(f"\n{'='*60}")
    print(f"CELKOVÝ VÝNOS STRATEGIE: {total_return:+.2f}%")
    print(f"CELKOVÝ VÝNOS BUY & HOLD: {buy_hold_return:+.2f}%")
    print(f"MAXIMÁLNÍ DRAWDOWN: {max_drawdown:.2f}%")
    print(f"{'='*60}")
    
    if total_return < buy_hold_return:
        print(f"\n⚠️  Strategie PODPERFORMOVALA Buy & Hold o {buy_hold_return - total_return:.2f} procentních bodů!")
    
    if total_return < 0:
        print(f"\n❌ Strategie PRODĚLALA {abs(total_return):.2f}% kapitálu!")
else:
    print("\n⚠️  Žádné obchody nebyly provedeny!")
    total_return = 0
    max_drawdown = 0
    buy_hold_return = (df['close'].iloc[-1] - df['close'].iloc[RSI_PERIOD]) / df['close'].iloc[RSI_PERIOD] * 100

# =============================================================================
# Vizualizace (vzhled je společný pro všechny grafy v článcích: ../stonky.mplstyle)
# =============================================================================
plt.style.use(Path(__file__).resolve().parent.parent / "stonky.mplstyle")
INK = plt.rcParams["text.color"]
MUTED = plt.rcParams["xtick.color"]
DASHED = (0, (4, 3))
thousands = FuncFormatter(lambda v, _: num(v))

fig, (ax1, ax2, ax3) = plt.subplots(3, 1, figsize=(8, 9.6), sharex=True,
                                    gridspec_kw={'height_ratios': [1.7, 1, 1]})
title = fig.suptitle(label('Backtest RSI strategie: BTCUSDT, 4h svíčky',
                           'RSI strategy backtest: BTCUSDT, 4h candles'), ha='left')

# 1. Vývoj kapitálu: strategie proti prostému držení Bitcoinu
buy_hold_curve = INITIAL_CAPITAL * (1 + (df['close'].iloc[RSI_PERIOD:] - df['close'].iloc[RSI_PERIOD]) / df['close'].iloc[RSI_PERIOD])
ax1.plot(df['datetime'].iloc[RSI_PERIOD:], buy_hold_curve.values, color='C1', linewidth=1.5,
         label=label(f'Držení Bitcoinu ({signed_pct(buy_hold_return)})',
                     f'Holding Bitcoin ({signed_pct(buy_hold_return)})'))
ax1.plot(equity_dates, equity_curve, color='C0',
         label=label(f'RSI strategie ({signed_pct(total_return)})',
                     f'RSI strategy ({signed_pct(total_return)})'))
ax1.axhline(y=INITIAL_CAPITAL, color=MUTED, linestyle=DASHED, linewidth=1.5,
            label=label(f'Počáteční kapitál {num(INITIAL_CAPITAL)} $',
                        f'Starting capital ${num(INITIAL_CAPITAL)}'))
ax1.fill_between(equity_dates, equity_curve, INITIAL_CAPITAL,
                 where=[e < INITIAL_CAPITAL for e in equity_curve],
                 color='C3', alpha=0.25, linewidth=0)
ax1.fill_between(equity_dates, equity_curve, INITIAL_CAPITAL,
                 where=[e >= INITIAL_CAPITAL for e in equity_curve],
                 color='C0', alpha=0.2, linewidth=0)
ax1.yaxis.set_major_formatter(thousands)
ax1.set_ylabel(label('Kapitál ($)', 'Capital ($)'))
ax1.set_title(label('Vývoj kapitálu', 'Capital'))
ax1.legend(loc='upper left')

# 2. Cena BTC a obchody strategie
ax2.plot(df['datetime'], df['close'], color='C1', linewidth=1)
ax2.yaxis.set_major_formatter(thousands)
ax2.set_ylabel(label('Cena BTC ($)', 'BTC price ($)'))
ax2.set_title(label('Cena BTCUSDT a obchody strategie (zeleně ziskové, červeně ztrátové)',
                    'BTCUSDT price and the strategy\'s trades (green winning, red losing)'))
if len(trades_df) > 0:
    for _, trade in trades_df.iterrows():
        ax2.axvspan(trade['entry_date'], trade['exit_date'], alpha=0.4, linewidth=0,
                    color='C0' if trade['pnl_pct'] > 0 else 'C3')

# 3. RSI
ax3.plot(df['datetime'], df['rsi'], color=MUTED, linewidth=0.6)
ax3.fill_between(df['datetime'], df['rsi'], RSI_OVERSOLD,
                 where=df['rsi'] < RSI_OVERSOLD, color='C0', alpha=0.5, linewidth=0)
for level in (RSI_OVERSOLD, RSI_OVERBOUGHT):
    ax3.axhline(y=level, color=INK, linestyle=DASHED, linewidth=1.5)
ax3.set_ylim(0, 100)
ax3.set_yticks([0, RSI_OVERSOLD, 50, RSI_OVERBOUGHT, 100])
ax3.set_ylabel('RSI')
ax3.set_title(label(f'RSI ({RSI_PERIOD}): nákup pod {RSI_OVERSOLD}, prodej nad {RSI_OVERBOUGHT} nebo po {MAX_HOLDING_BARS} svíčkách',
                    f'RSI ({RSI_PERIOD}): buy below {RSI_OVERSOLD}, sell above {RSI_OVERBOUGHT} or after {MAX_HOLDING_BARS} candles'))
ax3.xaxis.set_major_locator(mdates.YearLocator())
ax3.xaxis.set_major_formatter(mdates.DateFormatter('%Y'))

fig.draw_without_rendering()
title.set_x(ax1.get_position().x0)        # nadpis zarovnaný s levým okrajem grafu
plt.savefig(CHART_FILE)
print(f"\n📊 Graf uložen: {CHART_FILE}")

# =============================================================================
# Závěr
# =============================================================================
print(f"\n{'='*60}")
print("ZÁVĚR")
print(f"{'='*60}")
print("""
Tento backtest demonstruje, proč jednoduché RSI pravidlo "nakup když RSI < 30"
NEFUNGUJE jako samostatná obchodní strategie.

Klíčové problémy:
1. RSI pouze popisuje minulost (kde cena byla), nepředpovídá budoucnost
2. "Přeprodaný" trh může zůstat přeprodaný velmi dlouho (trending markets)
3. Po zahrnutí poplatků se slabá edge zcela vymaže
4. Strategie výrazně zaostává za prostým Buy & Hold

To je přesně to, co popisuje studie Bajgrowicz & Scaillet (2012) v Journal of
Financial Economics - většina jednoduchých technických pravidel ztrácí
statistickou významnost po zahrnutí transakčních nákladů.
""")

plt.show()
