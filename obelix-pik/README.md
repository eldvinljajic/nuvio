# Obelix.ba -> PIK (KPonlineshop)

Jednosmjerna objava proizvoda s obelix.ba na PIK profil KPonlineshop (id 4368441, Cazin).
Token se ne čuva ovdje: proxy okruženja "Obelix PIK sync" ga ubacuje u zahtjeve na api.olx.ba.

- `fetch_kerbl_details.py` preuzima kategoriju i atribute istih proizvoda s Kerblshop (Euro Garden) oglasa.
- `build_plan.py` pravi plan.json (obični proizvodi na stanju s jednoznačnom kategorijom) i za-pregled.csv.
- `publish.py` objavljuje; `ledger.jsonl` je dnevnik koji sprječava duplikate (nikad ga ne brisati).
- `run.sh` vrti krugove i čeka kad se potroši dnevni limit.
