# Kvadovi iz Vibera (25.12.2026)

Slike, cijene i specifikacije koje je Kenan poslao. Nisu na kenopromet.ba, pa imaju interne oznake 900xxx umjesto woo ID-a.

| Oznaka | Kvad | Cijena | Status |
|---|---|---|---|
| 900049 | BestMoto 49 ccm | 1.050 KM | novo, Automatik po Eldvinu |
| 900203 | BestMoto 200 ccm GA203 | 4.000 KM | novo, spremno |
| 900208 | BestMoto 250 ccm GA208 | 5.000 KM | novo, Automatik po Eldvinu |
| 900204 | BestMoto 230 ccm GA204 | 4.500 KM | novo, manuelni mjenjač po Eldvinu |
| – | BestMoto 125 ccm GA110 | 2.380 KM | već objavljen (woo 61178), stiglo je 6 slika crveno-crne verzije |

- `python3 -I viber/dodaj_u_plan.py atv|kponlineshop --live`, pa `python3 -I publish.py <atv|kponlineshop> --live --only <oznaka>` u okruženju tog naloga.
- Eldvin je 25.12.2026. odobrio trošenje kredita za ove kvadove i objavu na svim profilima gdje je moguće.
- KPonlineshop: sva četiri su objavljena i aktivna 25.12.2026. (kat. 370, bez naknade): 900049 → 82439991, 900203 → 82439994, 900204 → 82440000, 900208 → 82440005.
- KPonlineshop, crveni GA110: poseban oglas po Eldvinovoj želji (26.12.2026.), interna oznaka 900110 → 82465296, 2.380 KM, bez naknade. Stari GA110 (woo 61178 → 82254580) ostaje sa svojim slikama.
- KPatvcentar: GA203 je već unesen kao neaktivan oglas 82439921. U `atv/plan.json` su i 49 ccm i GA208 s transmisijom Automatik: Eldvin je rekao da je vjerovatno kao kod ostalih, svih 10 objavljenih je Automatik, a tabela o tome ne govori ništa.
- GA204: Eldvin je 25.12.2026. rekao da se mjenjač upiše kao manuelni, kako piše u tabeli. Stanje na KPatvcentar vodi grana claude/project-thread-hoozlu.
- Eldvin je 25.12.2026. odobrio skidanje BRC oglasa 81964731, 81964716, 81964724 i 81964721 s KPatvcentar da bi stali novi kvadovi. Nalog ima samo 7 kredita, pa se ništa ne skida dok se krediti ne dopune, i skida se samo onoliko koliko novih odmah izlazi.
- KPAutoMotoShop: preskočeno. PIK je 25.12.2026. odbio GA203 u kat. 2457 („Nije moguće objaviti oglas u ovoj kategoriji“, `ledger.jsonl`). Kategorije za dijelove nisu ispravne za cijeli kvad.
- Izostavljeno iz opisa: dimenzija guma za 49 ccm (tabela navodi i 13 i 14 inča), „water-cooled carburetor“ i „windshaft“.
