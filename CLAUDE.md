# nuvio

Repo za objavu proizvoda iz web shopova na PIK (OLX.ba) naloge.

- **Pregled svih PIK naloga** (vlasnik, PIK id, paket, cloud okruženje, token, kod, dnevnik): `pik/README.md` i `pik/nalozi.json`. Pročitaj ga prije svakog PIK posla.
- Prije objave pokreni `python3 -I pik/provjeri_nalog.py <nalog>`, jer jedno okruženje znači jedan token, odnosno jedan nalog.
- Keno Promet (kenopromet.ba → KPAutoMotoShop, KPatvcentar, KPonlineshop): `keno-pik/`. Obelix (obelix.ba → KPonlineshop): `obelix-pik/`. Euro Garden (eurogarden.ba → Kerblshop, dnevna sinhronizacija i obnova): `kerbl-pik/`.
- AutoshopX je samo za auto opremu s eurogarden.ba. Dnevnici: `autoshopx-pik/`, `atvshop-pik/` (osvježava ih `pik/dnevnik.py`), `kerbl-pik/`.
- Tokeni se nikad ne pišu u chat ni u repo. Dnevnici `ledger.jsonl` se nikad ne brišu.
- Korisniku se piše na bosanskom.
