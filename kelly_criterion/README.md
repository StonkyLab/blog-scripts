# Kellyho kritérium / The Kelly criterion

[Česky](#česky) | [English](#english)

## Česky

Skripty k článku Stonky Lab o optimální velikosti sázky. Počítají na hře s vychýlenou
mincí, tedy na experimentu, který v roce 2016 provedli Haghani a Dewey
([arxiv.org/abs/1701.01427](https://arxiv.org/abs/1701.01427)).

Hra: na minci padá panna v 60 % hodů, výhra 1:1, 300 hodů, počáteční kapitál
25 dolarů.

- `kelly_numbers.py` vypíše všechna čísla, která článek uvádí.
- `kelly_criterion.py` nakreslí graf `kelly_criterion.png` a vypíše základní čísla.

Výpisy obou skriptů jsou česky.

### Spuštění

Z kořenové složky repozitáře (Python 3):

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install numpy matplotlib
cd kelly_criterion
python kelly_numbers.py
python kelly_criterion.py
```

S parametrem `--en` má graf anglické popisky a uloží se do `kelly_criterion_en.png`.
Bez grafického prostředí spusťte druhý skript pomocí `MPLBACKEND=Agg python kelly_criterion.py`.
Vzhled grafu je v souboru `stonky.mplstyle` v kořenové složce, společném pro všechny
grafy v článcích.

### Co spočítá `kelly_numbers.py`

- Kellyho vzorec `f* = (p*b - q) / b` na dvou příkladech z článku (mince a strategie
  s 55% úspěšností a výplatou 2:1), průměrný zisk té strategie na obchod a velikost
  pozice při stop-lossu 2 % od vstupu.
- Mediánový výsledek po 300 hodech pro sázky od 5 % do 65 % kapitálu a podíl
  maximálního růstu, který každá sázka dá (poloviční Kelly 74,7 %).
- Sázku, při které se růst láme do záporu (vychází 38,9 %, tedy 1,95násobek Kelly),
  a růst při výhodě přeceněné na dvojnásobek.
- Průměr (očekávanou hodnotu) hry při sázce 20 % a 40 % a šanci, že hráč, který sází
  pokaždé všechno, přežije 300 hodů.
- Pravděpodobnost, že kapitál někdy klesne o zadaný podíl dnešní hodnoty, pro plný
  a poloviční Kelly.
- Monte Carlo s 200 000 hráči: hru se stropem výplaty 250 dolarů (kolik hráčů se na
  strop dostane a průměrnou výplatu) a propady od vrcholu bez stropu.
- Spojitou podobu `f* = μ / σ²` pro strategii s výnosem 12 % a volatilitou 20 %: růst
  při různé páce a nejvyšší dosažitelný růst podle Sharpe ratia.

### Co spočítá `kelly_criterion.py`

- Kellyho vzorec na obou příkladech, mediánový výsledek podle velikosti sázky, sázku
  s nulovým růstem, podíl růstu a rozptylu při polovičním Kelly a pravděpodobnosti
  poklesu.
- Monte Carlo s 20 000 hráči, ze kterého vychází graf `kelly_criterion.png`.

Na konci běží tři kontrolní `assert`y: analytické Kellyho optimum musí sedět
s maximem růstové křivky, dvojnásobný Kelly musí mít záporný růst a simulovaný
medián se musí shodovat s analytickým výsledkem.

## English

Scripts for the Stonky Lab article on the optimal bet size. They work on the game with
a biased coin, the experiment run by Haghani and Dewey in 2016
([arxiv.org/abs/1701.01427](https://arxiv.org/abs/1701.01427)).

The game: the coin lands heads in 60% of flips, the payout is 1:1, there are 300 flips
and the starting capital is 25 dollars.

- `kelly_numbers.py` prints every number the article quotes.
- `kelly_criterion.py` draws the chart `kelly_criterion.png` and prints the basic numbers.

Both scripts print in Czech.

### How to run

From the root folder of the repository (Python 3):

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install numpy matplotlib
cd kelly_criterion
python kelly_numbers.py
python kelly_criterion.py --en
```

With `--en` the chart has English labels and is saved as `kelly_criterion_en.png`;
without it the labels are Czech. Without a graphical environment, run the second script
as `MPLBACKEND=Agg python kelly_criterion.py --en`. The look of the chart is in
`stonky.mplstyle` in the root folder, shared by all the charts in the articles.

### What `kelly_numbers.py` computes

- The Kelly formula `f* = (p*b - q) / b` on the two examples from the article (the coin,
  and a strategy with a 55% win rate and a 2:1 payout), that strategy's average profit
  per trade and the position size with a stop-loss 2% from the entry.
- The median result after 300 flips for bets from 5% to 65% of capital, and the share of
  the maximum growth each bet gives (half Kelly 74.7%).
- The bet at which growth turns negative (38.9%, i.e. 1.95 times Kelly), and the growth
  when the edge is overestimated twofold.
- The mean (expected value) of the game at bets of 20% and 40%, and the chance that
  a player who bets everything each time survives 300 flips.
- The probability that capital ever falls by a given share of today's value, for full
  and half Kelly.
- A Monte Carlo with 200,000 players: the game with the payout capped at 250 dollars
  (how many players reach the cap, and the mean payout) and peak-to-trough drawdowns
  without the cap.
- The continuous form `f* = μ / σ²` for a strategy with a 12% return and 20% volatility:
  growth at different leverage and the highest attainable growth given the Sharpe ratio.

### What `kelly_criterion.py` computes

- The Kelly formula on both examples, the median result by bet size, the bet with zero
  growth, the share of growth and of variance at half Kelly, and the probabilities of
  a decline.
- A Monte Carlo with 20,000 players, which the chart `kelly_criterion.png` comes from.

Three `assert` checks run at the end: the analytical Kelly optimum must match the
maximum of the growth curve, double Kelly must have negative growth, and the simulated
median must agree with the analytical result.
