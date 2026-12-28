# [NUM] offline test of independent gates on scratch copies (Nathan A. Meeks & Grok); candidate, unrefereed
# t111 B4 (Audit FAIL #3): PROVEN_RH windows are labelled and skipped — the whole-window G-Turing+G-RS referee does not
# apply (rh_concav_pair 1of2/2of2 lines are same-sign by construction and cannot pass G-RS). Unconditional PROVEN windows unchanged.
# RHX_HOME overrides the run home (default '..', as when this file lives in live spotcheck/).
import csv, glob, json, shutil, os, sys
HERE=os.path.dirname(os.path.abspath(__file__))
H=os.environ.get('RHX_HOME','..')
for p in (HERE, os.path.join(HERE,'..','spotcheck'), os.path.join(H,'spotcheck')):
    if os.path.exists(os.path.join(p,'indgates.py')):
        if p not in sys.path: sys.path.insert(0, p)
        break
import indgates as g
scdir=os.path.join(H,'scratch','indtest'); os.makedirs(scdir, exist_ok=True)
rows = {}
for r in csv.reader(open(os.path.join(H,'ledger.csv'))):
    if r[0] != 'idx' and r[8] in ('PROVEN', 'PROVEN_RH'): rows[int(r[0])] = r
outpath=os.environ.get('IND_OUT','ind_test.jsonl')
for i in map(int, sys.argv[1:]):
    r = rows[i]; T, lo, hi, Na, Nb = int(r[1]), int(r[2]), int(r[3]), int(r[6]), int(r[7])
    notes = r[18] if len(r)>18 else ''
    if r[8]=='PROVEN_RH' or 'RH-ASSUMED' in notes:
        out = dict(idx=i, result='SKIPPED', status='PROVEN_RH',
                   label='RH-ASSUMED: rh_concav_pair 1of2/2of2 lines are not sign-change brackets; whole-window G-Turing+G-RS not run (would not apply; same-sign a,c by construction). RH is an external dependency, not checked by this pipeline.',
                   notes=notes[:200], Na=Na, Nb=Nb)
        print(json.dumps(out), flush=True)
        open(outpath, 'a').write(json.dumps(out) + '\n')
        continue
    f = glob.glob(os.path.join(H,f'brackets/w{i:07d}_*'))[0]; sc = os.path.join(scdir, os.path.basename(f)); shutil.copy(f, sc)
    res, log = g.resolve(T, lo, hi, g.read_br(sc), Na, Nb, f'offline test idx={i}')
    out = dict(idx=i, result=res, status=r[8], **log); print(json.dumps(out), flush=True)
    open(outpath, 'a').write(json.dumps(out) + '\n')
