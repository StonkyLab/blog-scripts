# RSI backtest

Skript a data k článku Stonky Lab. Test jednoduché RSI strategie na 4hodinových svíčkách BTCUSDT z Binance.

## Spuštění

Z kořenové složky repozitáře (Python 3):

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install pandas numpy matplotlib
cd rsi_backtest
python rsi_backtest.py
```

Skript načítá přiložený `BTCUSDT.csv`, vypíše výsledky a uloží graf do `rsi_backtest_results.png`. S parametrem `--en` má graf anglické popisky a uloží se do `rsi_backtest_results_en.png`. Bez grafického prostředí ho spusťte pomocí `MPLBACKEND=Agg python rsi_backtest.py`.
