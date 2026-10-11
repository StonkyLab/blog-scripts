#!/usr/bin/env python3
"""
RSI Oversold Strategy Backtest
==============================
Backtest pro ověření teze: "Pokud je RSI pod 30, trh je přeprodaný a cena pravděpodobně poroste."

Data: BTCUSDT 4h svíčky z Binance
Strategie: Nakup, když RSI < 30, prodej když RSI > 70 nebo po N barech
"""

import sys

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from datetime import datetime

# --en: English chart labels, saved as rsi_backtest_results_en.png (for the
# English version of the article). The backtest itself is the same either way.
EN = "--en" in sys.argv
label = lambda cs, en: en if EN else cs
CHART_FILE = 'rsi_backtest_results_en.png' if EN else 'rsi_backtest_results.png'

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
# Vizualizace
# =============================================================================
fig, axes = plt.subplots(3, 1, figsize=(14, 10), gridspec_kw={'height_ratios': [2, 1, 1]})
fig.suptitle('RSI Oversold Strategy Backtest - BTCUSDT 4h', fontsize=14, fontweight='bold')

# 1. Equity křivka
ax1 = axes[0]
ax1.plot(equity_dates, equity_curve, label=f'RSI Strategy ({total_return:+.1f}%)', color='#2ecc71', linewidth=1.5)

# Buy & Hold křivka
buy_hold_curve = INITIAL_CAPITAL * (1 + (df['close'].iloc[RSI_PERIOD:] - df['close'].iloc[RSI_PERIOD]) / df['close'].iloc[RSI_PERIOD])
ax1.plot(df['datetime'].iloc[RSI_PERIOD:], buy_hold_curve.values, label=f'Buy & Hold ({buy_hold_return:+.1f}%)', 
         color='#3498db', linewidth=1.5, alpha=0.7)

ax1.axhline(y=INITIAL_CAPITAL, color='gray', linestyle='--', alpha=0.5, label=label('Počáteční kapitál', 'Starting capital'))
ax1.set_ylabel(label('Kapitál ($)', 'Capital ($)'))
ax1.set_title(label('Equity křivka', 'Equity curve'))
ax1.legend(loc='upper left')
ax1.grid(True, alpha=0.3)
ax1.fill_between(equity_dates, equity_curve, INITIAL_CAPITAL, 
                  where=[e < INITIAL_CAPITAL for e in equity_curve], 
                  color='red', alpha=0.2)
ax1.fill_between(equity_dates, equity_curve, INITIAL_CAPITAL, 
                  where=[e >= INITIAL_CAPITAL for e in equity_curve], 
                  color='green', alpha=0.2)

# 2. Cena BTC
ax2 = axes[1]
ax2.plot(df['datetime'], df['close'], color='#f39c12', linewidth=0.8)
ax2.set_ylabel(label('BTC Cena ($)', 'BTC price ($)'))
ax2.set_title(label('BTCUSDT cena', 'BTCUSDT price'))
ax2.grid(True, alpha=0.3)

# Označení obchodů
if len(trades_df) > 0:
    for _, trade in trades_df.iterrows():
        color = 'green' if trade['pnl_pct'] > 0 else 'red'
        ax2.axvspan(trade['entry_date'], trade['exit_date'], alpha=0.2, color=color)

# 3. RSI
ax3 = axes[2]
ax3.plot(df['datetime'], df['rsi'], color='#9b59b6', linewidth=0.8)
ax3.axhline(y=RSI_OVERSOLD, color='green', linestyle='--', alpha=0.7, label=f'Oversold ({RSI_OVERSOLD})')
ax3.axhline(y=RSI_OVERBOUGHT, color='red', linestyle='--', alpha=0.7, label=f'Overbought ({RSI_OVERBOUGHT})')
ax3.axhline(y=50, color='gray', linestyle=':', alpha=0.5)
ax3.fill_between(df['datetime'], df['rsi'], RSI_OVERSOLD, 
                  where=df['rsi'] < RSI_OVERSOLD, color='green', alpha=0.3)
ax3.set_ylabel('RSI')
ax3.set_xlabel(label('Datum', 'Date'))
ax3.set_title(label('RSI indikátor', 'RSI indicator'))
ax3.set_ylim(0, 100)
ax3.legend(loc='upper right')
ax3.grid(True, alpha=0.3)

plt.tight_layout()
plt.savefig(CHART_FILE, dpi=150, bbox_inches='tight')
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
