#!/bin/bash
python3 - <<'P'
import json,os
f='/workspace/rh_extend/checkpoint.json'
if not os.path.exists(f): print('[NUM] rh_extend: no checkpoint yet (nothing run)'); raise SystemExit
c=json.load(open(f)); op=os.path.exists('/workspace/rh_extend/FAILED.md')
import csv
d={int(x[0]):x for x in csv.reader(open("/workspace/rh_extend/ledger.csv")) if len(x)>8 and x[8]=="PROVEN"}
zz=int(d[max(d)][7])-int(d[min(d)][6])
print(f"[NUM] rh_extend: covered [3e12, {c['covered_hi']:.9e}] contiguous; {zz} distinct zeros verified since 3e12; {c['windows']} windows PROVEN; failures {c['failures']}{' (OPEN, see FAILED.md)' if op else ''}; last run {c['last_run']} (candidate, unrefereed; not RH)")
P
