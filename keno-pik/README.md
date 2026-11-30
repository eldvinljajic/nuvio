# Keno Promet (kenopromet.ba) -> PIK (KPAutoMotoShop)

Ista objava kao `obelix-pik/`, sa drugim izvorom i nalogom. Konfiguracija je u `config.json`: nalog KPAutoMotoShop (id 4368437), Cazin, SKU `KP-<woo id>`. Dnevnik je `ledger.jsonl` i odvojen je od Obelixovog.
Token se ne čuva ovdje. Ubacuje ga proxy okruženja „Keno Promet PIK sync“ u zahtjeve na api.olx.ba. `publish.py` prije objave provjerava `/me` (id, korisničko ime, tip shop).

- `fetch_keno.py` preuzima proizvode iz WooCommerce Store API-ja u `keno.json`.
- `build_plan.py` pravi `plan.json` (obični proizvodi na stanju, kategorija po mapi Woo → OLX) i `za-pregled.csv` (izdvojeni, sa razlogom).
  Kerblshop korak iz Obelixa ne postoji, jer shop nema postojećih oglasa za prepisivanje kategorija.
- `publish.py` objavljuje: draft → slike (jedna po pozivu) → publish → GET provjera `active`. Dnevnik sprječava duplikate i nikad se ne briše.
- `run.sh` vrti krugove i na dnevnom limitu (350) čeka sat pa nastavlja.

Pokretanje iz ove mape: `python3 -I fetch_keno.py . && python3 -I build_plan.py . && python3 -I publish.py . --live --only <woo id> --max 1` (test), pa `bash run.sh`.
