# wixshop.ba -> PIK wixshop

Samo smjer sajt -> PIK (Eldvin, 24.12.2026.); sajt se ne mijenja. Okruženje **Wixshop PIK sync**. Nastalo iz `kerbl-pik/`.

- `sync.py` bez `--live` radi probu, i bez tokena (tada ne vidi skrivene i istekle oglase). `--live` traži nalog wixshop.
- `veze.json`: Woo proizvod -> postojeći PIK oglasi. I `provjeriti` blokira objavu. Ako roditelj ima vezu, preskaču se sve njegove varijante.
- `probna.json`: probna grupa; prvo ide na pregled, pa `--live --only <id...>`.
- `za-pregled.csv`: nema jednoznačne kategorije ili traži obavezna polja. Ne izmišljati vrijednosti.
- Još ne radi: usklađivanje cijena i dostupnosti postojećih oglasa.
