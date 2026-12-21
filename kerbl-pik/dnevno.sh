#!/bin/bash
# Dnevni krug za Kerblshop (okruzenje "Kerblshop PIK sync"): provjera naloga, objava novih, obnova najskupljih.
# Prvi zivi krug (nema nijednog published_verified u dnevniku) objavljuje samo 1 testni oglas.
cd "$(dirname "$0")"
python3 -I ../pik/provjeri_nalog.py Kerblshop || exit 1
if grep -q published_verified ledger.jsonl 2>/dev/null; then python3 -I sync.py --live; else python3 -I sync.py --live --max 1; fi
rc=$?; echo "OBJAVA RC $rc"
python3 -I obnova.py --live; echo "OBNOVA RC $?"
exit $rc
