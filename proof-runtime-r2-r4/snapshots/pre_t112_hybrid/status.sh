#!/bin/bash
# t111 B3 status (Nathan A. Meeks & Grok). Drop-in for live status.sh. RHX_HOME selects the run home (default /workspace/rh_extend).
# When the home has never had a PROVEN_RH window the printed line is byte-identical to live status.sh.
# Whenever cumulative proven_rh>0 (or any ledger PROVEN_RH row): totals include "N_rh RH-assumed windows / Z_rh zeros (first idx I)" and never say "not RH".
python3 - <<'P'
import json,os,csv
H=os.environ.get('RHX_HOME','/workspace/rh_extend')
f=os.path.join(H,'checkpoint.json')
if not os.path.exists(f): print('[NUM] rh_extend: no checkpoint yet (nothing run)'); raise SystemExit
c=json.load(open(f)); op=os.path.exists(os.path.join(H,'FAILED.md'))
led=os.path.join(H,'ledger.csv')
rows=list(csv.reader(open(led))) if os.path.exists(led) else []
d={int(x[0]):x for x in rows if len(x)>8 and x[0].isdigit() and x[8] in ('PROVEN','PROVEN_RH')}
nrh=c.get('proven_rh') or sum(1 for x in d.values() if x[8]=='PROVEN_RH')
zrh=c.get('zeros_rh') or sum(int(x[5]) for x in d.values() if x[8]=='PROVEN_RH' and x[5].lstrip('-').isdigit())
irh=c.get('rh_first_idx') or (min((int(x[0]) for x in d.values() if x[8]=='PROVEN_RH'), default=None))
zz=(int(d[max(d)][7])-int(d[min(d)][6])) if d else 0
openp=(' (OPEN, see FAILED.md)' if op else '')
if not nrh:
    print(f"[NUM] rh_extend: covered [3e12, {c['covered_hi']:.9e}] contiguous; {zz} distinct zeros verified since 3e12; {c['windows']} windows PROVEN; failures {c['failures']}{openp}; last run {c['last_run']} (candidate, unrefereed; not RH)")
else:
    print(f"[NUM] rh_extend: covered [3e12, {c['covered_hi']:.9e}] contiguous; {zz} distinct zeros verified since 3e12; includes {nrh} RH-assumed windows / {zrh} zeros (first idx {irh}); {c['windows']} windows certified ({c['windows']-nrh} unconditional + {nrh} PROVEN_RH); failures {c['failures']}{openp}; last run {c['last_run']} (candidate, unrefereed; RH assumed only in the {nrh} PROVEN_RH windows)")
P
