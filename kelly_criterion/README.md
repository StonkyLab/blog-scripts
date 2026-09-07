# Kelly kritérium

Skript k článku Stonky Lab. Reprodukuje všechna čísla o optimální velikosti sázky
na hře s vychýlenou mincí - tedy na experimentu, který v roce 2016 provedli
Haghani a Dewey ([arxiv.org/abs/1701.01427](https://arxiv.org/abs/1701.01427)).

Hra: mince padá na hlavu v 60 % případů, výhra 1:1, 300 hodů, počáteční kapitál
25 dolarů.

## Spuštění

Z kořenové složky repozitáře (Python 3):

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install numpy matplotlib
cd kelly_criterion
python kelly_criterion.py
```

Bez grafického prostředí ho spusťte pomocí `MPLBACKEND=Agg python kelly_criterion.py`.

## Co skript spočítá

- Kelly vzorec `f* = (p*b - q) / b` na dvou příkladech z článku (mince a strategie
  s 55% úspěšností a výplatou 2:1).
- Mediánový výsledek po 300 hodech pro sázky od 5 % do 65 % kapitálu.
- Sázku, při které se růst láme do záporu (vychází 38,9 %, tedy 1,95násobek Kelly).
- Kolik růstu a rozptylu zbyde při polovičním Kelly (74,7 % růstu, 25 % rozptylu).
- Pravděpodobnost, že kapitál někdy klesne o zadaný propad, pro plný a poloviční Kelly.
- Monte Carlo s 20 000 hráči, ze kterého vychází graf `kelly_criterion.png`.

Na konci běží tři kontrolní `assert`y: analytické Kelly optimum musí sedět
s maximem růstové křivky, dvojnásobný Kelly musí mít záporný růst a simulovaný
medián se musí shodovat s analytickým výsledkem.
