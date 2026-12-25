#!/bin/bash
# Dnevni krug za KPonlineshop (okruzenje "Obelix PIK sync"): provjera naloga, objava novih s obelix.ba, obnova najskupljih.
# Prvi krug ove sinhronizacije (u dnevniku nema dnevna_sync_test_ok) objavljuje samo 1 testni oglas.
cd "$(dirname "$0")"
python3 -I ../pik/provjeri_nalog.py KPonlineshop || exit 1
if grep -q dnevna_sync_test_ok ledger.jsonl 2>/dev/null; then python3 -I sync.py --live; else python3 -I sync.py --live --test; fi
rc=$?; echo "OBJAVA RC $rc"
python3 -I obnova.py --live; echo "OBNOVA RC $?"
exit $rc
