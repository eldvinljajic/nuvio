# Keno Promet (kenopromet.ba) -> PIK (KPAutoMotoShop)

Ista objava kao `obelix-pik/`, sa drugim izvorom i nalogom. Konfiguracija je u `config.json`: nalog KPAutoMotoShop (id 4368437), Cazin, SKU `KP-<woo id>`. Dnevnik je `ledger.jsonl` i odvojen je od Obelixovog.
Token se ne čuva ovdje. Ubacuje ga proxy okruženja „Keno Promet PIK sync“ u zahtjeve na api.olx.ba. `publish.py` prije objave provjerava `/me` (id, korisničko ime, tip shop).

- `fetch_keno.py` preuzima proizvode iz WooCommerce Store API-ja u `keno.json`.
- `build_plan.py` pravi `plan.json` (obični proizvodi na stanju, kategorija po mapi Woo → OLX) i `za-pregled.csv` (izdvojeni, sa razlogom).
  Kerblshop korak iz Obelixa ne postoji, jer shop nema postojećih oglasa za prepisivanje kategorija.
- `publish.py` objavljuje: draft → slike (jedna po pozivu) → publish → GET provjera `active`. Dnevnik sprječava duplikate i nikad se ne briše.
- `run.sh` vrti krugove i na dnevnom limitu (350) čeka sat pa nastavlja.

Pokretanje iz ove mape: `python3 -I fetch_keno.py . && python3 -I build_plan.py . && python3 -I publish.py . --live --only <woo id> --max 1` (test), pa `bash run.sh`.

## Stanje 30.11.2026
- Objavljeno i provjereno (`active`): 217 oglasa (`objavljeno.csv`). Varijabilni proizvodi su objavljeni kao jedan oglas po varijanti, sa SKU `KP-<id varijante>`.
- `odluke.json` sadrži ručne odluke: ATV godište 2026 po odluci korisnika, km 0, mjenjač i kubikaža iz opisa; kategorije za proizvode bez jasne vrste; gume za bicikl.
- `hold` u dnevniku (27, `za-pregled.csv`): PIK ne dozvoljava shopu kategorije ATV (2457) i Gume za bicikle (977). Kad PIK omogući te kategorije, treba ukloniti `hold` zapise i pokrenuti `run.sh`.
- `build_plan.py` ponovo piše `za-pregled.csv` samo sa izdvojenim iz plana. Hold lista je u `ledger.jsonl`.
