# wixshop.ba -> PIK wixshop

Samo smjer sajt -> PIK (Eldvin, 24.12.2026.); sajt se ne mijenja. Okruženje **Wixshop PIK sync**. Nastalo iz `kerbl-pik/`.

- `sync.py` bez `--live` radi probu, i bez tokena (tada ne vidi skrivene i istekle oglase). `--live` traži nalog wixshop.
- `veze.json`: Woo proizvod -> postojeći PIK oglasi. I `provjeriti` blokira objavu. Ako roditelj ima vezu, preskaču se sve njegove varijante.
- `objava.py --minuta 9`: objavljuje `plan.json` (najviše 8 sati star) u dijelovima, izlaz 7 znači nastaviti. Najviše `max_objava_dnevno` dnevno ukupno.
- Eldvin 24.12.2026. (kartica): objavljuju se **samo potpuno novi** proizvodi. Isti ili sličan istekli oglas blokira objavu; spisak je u `preskoceno.json`.
- `probna.json`: probna grupa; prvo ide na pregled, pa `--live --only <id...>`.
- `za-pregled.csv`: nema jednoznačne kategorije ili traži obavezna polja. Ne izmišljati vrijednosti.
- Još ne radi: usklađivanje cijena i dostupnosti postojećih oglasa.
- PIK limit je 350 oglasa u **zadnja 24 sata**, ne po kalendarskom danu (25.12. u 9:07 odbijeno nakon 350 objavljenih 24.12. do 18:21). Narednu grupu pokrenuti tek 24 h nakon kraja prethodne.
- `rucno_prijedlog.json`: 758 pripremljenih stavki (25.12.), **čeka Eldvinovo odobrenje**. Tek tada preimenovati u `rucno.json`, koji `sync.py` čita, pa pokrenuti `sync.py` i `objava.py`.
