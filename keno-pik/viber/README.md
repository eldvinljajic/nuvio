# Kvadovi iz Vibera (25.12.2026)

Slike, cijene i specifikacije koje je Kenan poslao. Nisu na kenopromet.ba, pa imaju interne oznake 900xxx umjesto woo ID-a.

| Oznaka | Kvad | Cijena | Status |
|---|---|---|---|
| 900049 | BestMoto 49 ccm | 1.050 KM | novo, transmisija nepotvrđena |
| 900203 | BestMoto 200 ccm GA203 | 4.000 KM | novo, spremno |
| 900208 | BestMoto 250 ccm GA208 | 5.000 KM | novo, transmisija nepotvrđena |
| 900204 | BestMoto 230 ccm GA204 | 4.500 KM | novo, transmisija nepotvrđena |
| – | BestMoto 125 ccm GA110 | 2.380 KM | već objavljen (woo 61178), stiglo je 6 slika crveno-crne verzije |

- `python3 -I viber/dodaj_u_plan.py atv|kponlineshop --live`, pa `python3 -I publish.py <atv|kponlineshop> --live --only <oznaka>` u okruženju tog naloga.
- Eldvin je 25.12.2026. odobrio trošenje kredita za ove kvadove i objavu na svim profilima gdje je moguće.
- KPonlineshop: sva četiri su u `kponlineshop/plan.json` (kat. 370), spremna za objavu u okruženju „Obelix PIK sync“.
- KPatvcentar: u `atv/plan.json` je samo GA203. Ostala tri čekaju potvrdu transmisije. Profil je pun (10/10), a koje oglase skinuti nije odlučeno. Postojeći se ne diraju bez Eldvinove odluke.
- KPAutoMotoShop: preskočeno. PIK je 25.12.2026. odbio GA203 u kat. 2457 („Nije moguće objaviti oglas u ovoj kategoriji“, `ledger.jsonl`). Kategorije za dijelove nisu ispravne za cijeli kvad.
- Izostavljeno iz opisa: dimenzija guma za 49 ccm (tabela navodi i 13 i 14 inča), „water-cooled carburetor“ i „windshaft“.
