#!/bin/bash
# Keno Promet: publish plan.json; on the daily PIK limit (rc 3) wait an hour and retry, same rhythm as obelix-pik/run.sh.
# Scripts, config, plan and ledger all live in this folder, separate from obelix-pik.
cd "$(dirname "$0")"; D=$PWD
python3 -I build_plan.py $D | head -1
while true; do
  python3 -I publish.py $D --live; rc=$?
  echo "RC $rc $(date -u)"
  if [ $rc -eq 3 ]; then sleep 3600; continue; fi
  if [ $rc -ne 0 ]; then echo "GRESKA - stajem"; exit 1; fi
  echo "SVE GOTOVO $(date -u)"; exit 0
done
