# PIK nalozi – pregled

Ovdje je spisak svih PIK (OLX.ba) naloga, ko ih vodi i kako se na njih objavljuje. Podaci su u `nalozi.json`.

| Vlasnik | Nalog | PIK id | Paket | Šta smije | Izvor | Cloud okruženje | Token |
|---|---|---|---|---|---|---|---|
| Kenan | KPAutoMotoShop | 4368437 | Bronze | Dijelovi za vozila | kenopromet.ba | Keno Promet PIK sync | ✅ |
| Kenan | KPatvcentar | 4378503 | Bronze | Vozila (ATV) | kenopromet.ba (ATV) | KPatvcentar PIK sync | ✅ |
| Kenan | KPonlineshop | 4368441 | Platinum | sve osim vozila i dijelova | obelix.ba (+ kvadovi) | Obelix PIK sync | ✅ |
| Jasminka | Kerblshop | 2909151 | Platinum | široko | eurogarden.ba (`kerbl-pik/`, dnevno) | Kerblshop PIK sync | ✅ |
| Jasminka | ATVShopBiH | 4373802 | Bronze | Vozila | eurogarden.ba (ATV) | ATVshop PIK sync | ✅ |
| Jasminka | AutoshopX | 4331582 | Bronze | samo auto oprema (Dijelovi za vozila) | eurogarden.ba (auto oprema) | AutoshopX PIK sync | ✅ |

## Pravila
- **Jedno okruženje znači jedan nalog.** Proxy ubacuje token tog okruženja u svaki zahtjev na `api.olx.ba`. Za drugi nalog sesija se mora prebaciti na njegovo okruženje.
- **Prije svake objave** pozovi `python3 -I pik/provjeri_nalog.py <nalog>`. Ako `/me` ne vrati očekivani nalog, objava se ne radi.
- **Token se nikad ne piše u chat ni u repo.** Pravi se na računaru vlasnika PowerShell skriptom ispod i lijepi u sigurno polje (request_credential), host `api.olx.ba`, tip Bearer.
- Svaka objava ide u **dnevnik** (`ledger.jsonl`) svog naloga. Dnevnik se nikad ne briše, jer sprječava duplikate.
- **Bez trošenja kredita i bez promocija**, osim kad vlasnik izričito traži.
- Bronze shop smije samo u svoju krovnu kategoriju. Platinum smije šire, ali ni on ne smije u „Vozila“ i „Dijelove za vozila“.

## Dnevnici Jasminkinih naloga
| Nalog | Dnevnik | Pregled za čitanje |
|---|---|---|
| Kerblshop | `kerbl-pik/ledger.jsonl` | `kerbl-pik/izvjestaji/` |
| AutoshopX | `autoshopx-pik/ledger.jsonl` | `autoshopx-pik/objavljeno.csv` |
| ATVShopBiH | `atvshop-pik/ledger.jsonl` | `atvshop-pik/objavljeno.csv` |

- Na **AutoshopX ide samo auto oprema** s eurogarden.ba.
- Prije i poslije svake objave na AutoshopX ili ATVShopBiH pokreni `python3 -I pik/dnevnik.py autoshopx-pik` (ili `atvshop-pik`). Skripta dopiše nove aktivne oglase i one kojih više nema i osvježi `objavljeno.csv`. Samo čita javne podatke, pa ne traži token tog naloga.
- Proizvod čiji `woo` u dnevniku ima `published_verified` ne objavljuje se ponovo. `uvezen_za_pregled` je oglas bez sigurno poznatog proizvoda, a `vise_nije_aktivan` oglas koji više nije među aktivnima.

## Novi token (PowerShell, na računaru vlasnika)
Zamijeni `NALOG` korisničkim imenom naloga, zalijepi cijeli red u PowerShell i upiši lozinku:
```powershell
$p = Read-Host "Lozinka za NALOG" -AsSecureString; $pw = [Runtime.InteropServices.Marshal]::PtrToStringAuto([Runtime.InteropServices.Marshal]::SecureStringToBSTR($p)); $body = @{ username = "NALOG"; password = $pw; device_name = "pik-sync" } | ConvertTo-Json; try { $r = Invoke-RestMethod -Method Post -Uri "https://api.olx.ba/auth/login" -ContentType "application/json" -Body $body; $r.token | Set-Clipboard; Write-Host "OK - $($r.user.username) ($($r.user.type)). Token je u clipboardu." -ForegroundColor Green } catch { Write-Host "Greska: $($_.ErrorDetails.Message)" -ForegroundColor Red }
```
Zatim u sesiji na okruženju tog naloga otvori polje za token i zalijepi ga (Ctrl+V).
