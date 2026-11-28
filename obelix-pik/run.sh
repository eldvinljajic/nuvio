#!/bin/bash
# Rebuild plan from the details fetched so far and publish; on daily limit wait an hour and retry.
cd "$(dirname "$0")/.."; D=$PWD/data
while true; do
  python3 -I scripts/build_plan.py $D | head -2
  python3 -I scripts/publish.py $D --live; rc=$?
  echo "RC $rc $(date -u)"
  if [ $rc -eq 3 ]; then sleep 3600; continue; fi
  if [ $rc -ne 0 ]; then echo "GRESKA - stajem"; exit 1; fi
  if ! pgrep -f fetch_kerbl_details >/dev/null; then python3 -I scripts/build_plan.py $D | head -2; python3 -I scripts/publish.py $D --live; echo "SVE GOTOVO $(date -u)"; exit 0; fi
  sleep 600
done
