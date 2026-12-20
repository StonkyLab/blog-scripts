# RSI backtest

[Česky](#česky) | [English](#english)

## Česky

Skript a data k článku Stonky Lab. Test jednoduché RSI strategie na 4hodinových svíčkách BTCUSDT z Binance.

### Spuštění

Z kořenové složky repozitáře (Python 3):

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install pandas numpy matplotlib
cd rsi_backtest
python rsi_backtest.py
```

Skript načítá přiložený `BTCUSDT.csv`, vypíše výsledky (česky) a uloží graf do `rsi_backtest_results.png`. S parametrem `--en` má graf anglické popisky a uloží se do `rsi_backtest_results_en.png`. Bez grafického prostředí ho spusťte pomocí `MPLBACKEND=Agg python rsi_backtest.py`. Vzhled grafu je v souboru `stonky.mplstyle` v kořenové složce, společném pro všechny grafy v článcích.

## English

The script and data for a Stonky Lab article. A test of a simple RSI strategy on 4-hour BTCUSDT candles from Binance.

### How to run

From the root folder of the repository (Python 3):

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install pandas numpy matplotlib
cd rsi_backtest
python rsi_backtest.py --en
```

The script reads the enclosed `BTCUSDT.csv`, prints the results (in Czech) and saves the chart. With `--en` the chart has English labels and is saved as `rsi_backtest_results_en.png`; without it the labels are Czech and the file is `rsi_backtest_results.png`. Without a graphical environment, run it as `MPLBACKEND=Agg python rsi_backtest.py --en`. The look of the chart is in `stonky.mplstyle` in the root folder, shared by all the charts in the articles.
