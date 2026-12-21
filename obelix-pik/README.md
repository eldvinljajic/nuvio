# Obelix.ba -> PIK (KPonlineshop)

Objava proizvoda s obelix.ba na PIK profil KPonlineshop (id 4368441, Platinum, Cazin).
Token se ne čuva ovdje: proxy okruženja **"Obelix PIK sync"** ga ubacuje u zahtjeve na api.olx.ba (dozvoljen je i obelix.ba).

## Dnevna sinhronizacija (od 21.12.2026)

Isto kao `kerbl-pik/`. Pokreće je zakazani zadatak u projektu čije je okruženje "Obelix PIK sync".

- `sync.py` – čita obelix.ba (Store API) i sve KPonlineshop oglase (aktivni, skriveni, neaktivni, istekli). Objavljuje samo proizvode na stanju kojih nema na PIK-u, najskuplje prve, najviše `max_objava_dnevno` (150; PIK limit naloga je 350/dan).
  Duplikati se sprječavaju preko `ledger.jsonl` (dnevnik prve objave, 3431 oglas), SKU `OB-<woo id>` i istog naziva na PIK-u.
  Kategorija: većinska PIK kategorija proizvoda iste Woo kategorije koji su već uspješno objavljeni (iz dnevnika). Ako nije jednoznačna, kategorija ima naknadu ili obavezna polja, ili je proizvod ranije odbijen zbog podataka → `za-pregled.csv` (vrijednosti se ne izmišljaju).
  Varijabilni proizvod = jedan oglas s cijenom „od“ i spiskom varijanti, kao kod prve objave.
- `obnova.py` – svaki dan obnavlja `obnova_dnevno` (20) najskupljih aktivnih **Obelix** oglasa (ne Keno kvadove `KP-` na istom nalogu), **samo besplatnim obnovama**. Plaćena obnova ili pad kredita → STOP.
- `dnevno.sh` – cijeli dnevni krug. Dok u dnevniku nema `dnevna_sync_test_ok`, objavi samo 1 testni oglas.
- Izlazni kodovi sync.py: 0 gotovo, 3 dnevni limit, 4 krediti su pali (STOP), 5 greška čitanja, 6 PIK traži verifikaciju telefona (STOP, korisnik mora verifikovati broj na olx.ba).
- `izvjestaji/` – dnevni izvještaji. `ledger.jsonl` i `obnova.jsonl` se nikad ne brišu.

Proba bez objave: `python3 -I sync.py` i `python3 -I obnova.py`.

## Prva objava (28.11.–7.12.2026, gotova)

`fetch_kerbl_details.py`, `extra_map.py`, `build_plan.py`, `publish.py`, `run.sh` radili su nad lokalnim `data/` folderom (nije u repou).
Rezultat: 3431 oglas objavljen i provjeren; `za-rucnu-dopunu.csv` (proizvodi kojima fale obavezna PIK polja) i `za-pregled.csv` (stari spisak, dnevni krug ga prepisuje).
