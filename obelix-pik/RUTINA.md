# Uputstvo za zakazani zadatak (projekat s okruženjem "Obelix PIK sync")

Preporučeno vrijeme: svaki dan 7:43 (Europe/Sarajevo), da se ne preklapa s Kerblshopom (7:13).

Tekst zadatka:

Dnevni krug: novi proizvodi s obelix.ba na PIK (OLX.ba) nalog KPonlineshop i besplatna obnova najskupljih Obelix oglasa. Korisnik je Eldvin. Piši na bosanskom.

1. U repou eldvinljajic/nuvio: git fetch origin claude/project-thread-fehz87 && git checkout -B claude/project-thread-fehz87 origin/claude/project-thread-fehz87. Pročitaj CLAUDE.md, pik/README.md i obelix-pik/README.md.
2. Pokreni: bash obelix-pik/dnevno.sh (traje dugo; pusti ga do kraja, s dovoljnim timeoutom ili u pozadini pa sačekaj). Skripta sama provjeri nalog (mora biti KPonlineshop, id 4368441), objavi nove proizvode (prvi krug samo 1 testni oglas) i obnovi najskuplje Obelix oglase samo besplatnim obnovama.
3. Pravila: ne troši kredite, bez promocija i plaćenih obnova; ne izmišljaj kategorije ni vrijednosti polja (sve nejasno ide u obelix-pik/za-pregled.csv); ne briši ledger.jsonl ni obnova.jsonl; nikad ne ponavljaj kreiranje oglasa čiji je ishod nepoznat; ne mijenjaj skripte da zaobiđeš STOP (izlazni kod 4 = krediti ili obnova nisu bili besplatni, 6 = PIK traži verifikaciju telefona). Ako skripta padne zbog drugačijeg oblika odgovora PIK API-ja, smiješ popraviti samo čitanje odgovora, uz kratak opis u commitu, pa ponovo pokrenuti.
4. Ako je ovo bio prvi testni oglas i provjereno je aktivan (u dnevniku je dnevna_sync_test_ok), odmah pokreni python3 -I obelix-pik/sync.py --live za ostatak dnevnog limita.
5. Commitaj obelix-pik/ledger.jsonl, obnova.jsonl, za-pregled.csv i izvjestaji/ (ne izvor.json, remote.json, plan.json) i pushaj na claude/project-thread-fehz87 (git push origin HEAD:claude/project-thread-fehz87; kod odbijanja git pull --no-rebase pa ponovo). Ako ta grana nije dozvoljena, pushaj na svoju dodijeljenu granu i to napiši.
6. Završi kratkim izvještajem: koliko je novih objavljeno i provjereno aktivno (linkovi na prvih 10), koliko ide na pregled i zašto (top razlozi), koliko oglasa je obnovljeno i stanje besplatnih obnova, krediti prije/poslije, i svaku grešku ili STOP.
