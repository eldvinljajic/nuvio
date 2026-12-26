# ATVShopBiH: kvadovi s Vibera (priprema 25.12.2026)

Četiri kvada koja je Kenan poslao na Viber, pripremljena za Jasminkin nalog ATVShopBiH (4373802). **Nijedan još nije aktivan.** Izvor: `keno-pik/viber/` na grani `claude/project-thread-ypylsa`.

| Oznaka | Kvad | Cijena kod Kenana | Transmisija | Slika |
|---|---|---|---|---|
| 900049 | BestMoto 49 ccm | 1.050 KM | Automatik (Eldvinova pretpostavka) | 6 |
| 900203 | BestMoto 200 ccm GA203 | 4.000 KM | Automatik | 6 |
| 900208 | BestMoto 250 ccm GA208 | 5.000 KM | Automatik (Eldvinova pretpostavka) | 8 |
| 900204 | BestMoto 230 ccm GA204 | 4.500 KM | Manuelni (odredio Eldvin) | 6 |

- Duplikata nema: provjereno prema aktivnim oglasima naloga i na eurogarden.ba. GA110 125 ccm je već aktivan (81771717) i nije u planu.
- Opisi nemaju ime prodavca, telefon ni link. Kontakt se prikazuje s naloga ATVShopBiH, a grad je Cazin kao na postojećim oglasima. Red „Više informacija: eurogarden.ba“ nije dodan jer ovih kvadova nema na tom sajtu.
- Tabele sa specifikacijom ne idu kao slike, podaci su u opisu.

## Prije objave
Treba Eldvinova odluka o cijenama i kreditima. Aktivacija vozila je na KPatvcentar koštala oko 49 kredita po oglasu; za četiri je to oko 196, a nalog je 19.12.2026. imao 180. `publish.py --live` odmah šalje i zahtjev za objavu, pa ga ne pokretati bez odobrenja kredita.

**Provjera 25.12.2026 (samo čitanje):** nalog ima 60 kredita, a limit za vozila je 5/10 (`GET /listing-limits`). PIK za kategoriju 2457 navodi `listing_fee` 70 (`GET /categories/2457`), pa cijena aktivacije na ovom nalogu nije potvrđena.

**26.12.2026:** GA208 kreiran kao oglas 82453285 (8 slika, 5.000 KM), Eldvin odobrio do 60 kredita. PIK ga je preko API-ja ostavio `inactive` i nije skinuo kredite (i dalje 60). Čeka ručnu aktivaciju na olx.ba.

## Objava (okruženje „ATVshop PIK sync“)
1. `python3 -I pik/provjeri_nalog.py ATVShopBiH` (ispisuje i stanje kredita)
2. Ako je cijena drugačija: upisati je u `CIJENE` u `kvadovi/napravi_plan.py` i pokrenuti `python3 -I atvshop-pik/kvadovi/napravi_plan.py`
3. `python3 -I pik/dnevnik.py atvshop-pik`
4. `python3 -I keno-pik/publish.py atvshop-pik --live --only <oznaka>`, prvo jedan, pa ponovo korak 1 da se vidi stvarna potrošnja
5. Oglas koji ostane `inactive` aktivira se ručno na olx.ba. Na kraju ponovo korak 3 i commit dnevnika.
