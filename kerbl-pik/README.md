# eurogarden.ba -> PIK Kerblshop (dnevna sinhronizacija)

Zamjena za WordPress plugin „EuroGarden – PIK Sync“, koji je nestao sa eurogarden.ba 2.12.2026 (od tada se ništa nije objavljivalo ni usklađivalo; njegove opcije `egpik_*` su još u bazi).
Radi u cloud okruženju **Kerblshop PIK sync** (token Kerblshopa ubacuje proxy, dozvoljeni su api.olx.ba i eurogarden.ba). Pokreće ga zakazani zadatak svaki dan.

- `sync.py` – čita eurogarden.ba (Store API) i sve Kerblshop oglase (aktivni, skriveni, neaktivni, istekli). Objavljuje samo proizvode na stanju kojih nema na PIK-u.
  Duplikati se sprječavaju preko: `veze_plugin.json` (1596 veza iz starog plugina), `ledger.jsonl`, SKU `EG-<woo id>` na PIK-u i istog naziva.
  Kategorija: većinska PIK kategorija postojećih oglasa iste Woo kategorije (`mapa_plugin.json` + svježi oglasi). Ako nije jednoznačna, kategorija ima naknadu ili obavezna polja → `za-pregled.csv` (vrijednosti se ne izmišljaju).
  Auto oprema (AutoshopX) i ATV (ATVShopBiH) se ovdje ne objavljuju. Najviše `max_objava_dnevno` (150), najskuplji prvi. Ako krediti padnu → STOP.
- `obnova.py` – svaki dan obnavlja `obnova_dnevno` (20) najskupljih aktivnih oglasa koji nisu obnovljeni u zadnjih 7 dana (PIK pravilo), **samo besplatnim obnovama** (`/listing/refresh/limits`). Ako se potroši plaćena obnova ili padnu krediti → STOP.
- `dnevno.sh` – cijeli dnevni krug. Prvi živi krug objavi samo 1 testni oglas.
- `izvjestaji/` – dnevni izvještaji. `ledger.jsonl` i `obnova.jsonl` se nikad ne brišu.

Proba bez objave: `python3 -I sync.py` i `python3 -I obnova.py`.
