# Kellyho kritérium

Skripty k článku Stonky Lab o optimální velikosti sázky. Počítají na hře s vychýlenou
mincí, tedy na experimentu, který v roce 2016 provedli Haghani a Dewey
([arxiv.org/abs/1701.01427](https://arxiv.org/abs/1701.01427)).

Hra: na minci padá panna v 60 % hodů, výhra 1:1, 300 hodů, počáteční kapitál
25 dolarů.

- `kelly_numbers.py` vypíše všechna čísla, která článek uvádí.
- `kelly_criterion.py` nakreslí graf `kelly_criterion.png` a vypíše základní čísla.

## Spuštění

Z kořenové složky repozitáře (Python 3):

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install numpy matplotlib
cd kelly_criterion
python kelly_numbers.py
python kelly_criterion.py
```

Bez grafického prostředí spusťte druhý skript pomocí `MPLBACKEND=Agg python kelly_criterion.py`.

## Co spočítá `kelly_numbers.py`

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

## Co spočítá `kelly_criterion.py`

- Kellyho vzorec na obou příkladech, mediánový výsledek podle velikosti sázky, sázku
  s nulovým růstem, podíl růstu a rozptylu při polovičním Kelly a pravděpodobnosti
  poklesu.
- Monte Carlo s 20 000 hráči, ze kterého vychází graf `kelly_criterion.png`.

Na konci běží tři kontrolní `assert`y: analytické Kellyho optimum musí sedět
s maximem růstové křivky, dvojnásobný Kelly musí mít záporný růst a simulovaný
medián se musí shodovat s analytickým výsledkem.
