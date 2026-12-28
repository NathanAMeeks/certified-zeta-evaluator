# [NUM] independent Arb (python-flint) spot-check of v9p ledger; Nathan A. Meeks & Grok. candidate, unrefereed.
# t111 B4 (Audit FAIL #3): include PROVEN_RH windows. Count rh_concav_pair 1of2/2of2 lines as two zeros; do NOT sign-test
# those tagged pair lines (they are same-sign by construction). Label them rh_pair_skipped, never as 'samesign' in bad.
# RHX_HOME (default '..') is the run home; SPOT_FORCE_PAIRS=1 forces the tagged pair lines into the endpoint sample (reproduction).
import csv,random,lzma,glob,json,math,os
from flint import arb,acb,ctx
ctx.prec=128; random.seed(20261030)
def theta(t): return acb(arb('0.25'),t/2).lgamma().imag - t/2*arb.pi().log()
def Z(t): return (acb(0,theta(t)).exp()*acb(arb('0.5'),t).zeta()).real
H=os.environ.get('RHX_HOME','..')
rows={}
for r in csv.DictReader(open(os.path.join(H,'ledger.csv'))):
    if r['status'] in ('PROVEN','PROVEN_RH'): rows[int(r['idx'])]=r
ids=sorted(rows); n=min(40,len(ids)); samp=sorted(random.sample(ids,n)) if ids else []
if os.environ.get('SPOT_FORCE_IDX'):
    extra=[int(x) for x in os.environ['SPOT_FORCE_IDX'].split(',') if x]
    samp=sorted(set(samp)|set(extra))
res=dict(windows=0,count_ok=0,turing_ok=0,ends=0,ends_ok=0,ends_unc=0,rh=0,rh_pair_skipped=0,rh_pair_lines=[],bad=[])
for i in samp:
    r=rows[i]
    rhwin=r['status']=='PROVEN_RH' or 'RH-ASSUMED' in (r.get('notes') or '')
    if rhwin: res['rh']+=1
    T=int(r['T_arg']); lo,hi=int(r['lo']),int(r['hi']); Na,Nb=int(r['Na']),int(r['Nb'])
    f=glob.glob(os.path.join(H,f'brackets/w{i:07d}_T*.txt.xz'))
    if not f: res['bad'].append([i,'nofile']); continue
    rec=[]
    for l in lzma.open(f[0],'rt'):
        if not l or l[0]=='#': continue
        p=l.split(); rec.append((p[0],p[1],' '.join(p[2:])))
    br=[(a,b) for a,b,t in rec]
    pairs=[(a,b,t) for a,b,t in rec if 'rh_concav_pair' in t]
    res['windows']+=1
    inn=[b for b in br if T+float(b[0])>=lo and T+float(b[1])<=hi]
    if len(inn)==Nb-Na==int(r['cert_sign_changes']): res['count_ok']+=1
    else: res['bad'].append([i,'count',len(inn),Nb-Na])
    S=0.112*math.log(hi)+0.278*math.log(math.log(hi))+2.51
    ok=all(abs(N-(theta(arb(x))/arb.pi()+1)).upper()<S for N,x in ((Na,lo),(Nb,hi)))
    res['turing_ok']+=ok
    if not ok: res['bad'].append([i,'turing'])
    for a,b,t in pairs:   # count them as zeros (above); do not sign-test; label each tagged line
        res['rh_pair_skipped']+=1
        res['rh_pair_lines'].append([i,a,b,t,'skipped_not_sign_tested'])
    sc=[(a,b) for a,b,t in rec if 'rh_concav_pair' not in t]   # sign-change brackets only
    take=list(random.sample(sc,min(5,len(sc)))) if sc else []
    if os.environ.get('SPOT_FORCE_PAIRS')=='1' and pairs:
        # reproduction: also consider the pair intervals; they must still be skipped, not added to bad as samesign
        take += [(a,b) for a,b,_t in pairs]
    for a,b in take:
        if any(x==a and y==b and 'rh_concav_pair' in t for x,y,t in rec):
            continue
        za,zb=Z(T+arb(a)),Z(T+arb(b)); res['ends']+=2
        if za.contains(0) or zb.contains(0): res['ends_unc']+=1; res['bad'].append([i,'unc',a,b]); continue
        if (za>0)!=(zb>0): res['ends_ok']+=2
        else: res['bad'].append([i,'samesign',a,b])
res['sample']=samp; json.dump(res,open(os.environ.get("SPOT_OUT","spot.json"),"w"))
print({k:v for k,v in res.items() if k not in ('sample','rh_pair_lines')})
if res['rh_pair_lines']: print('rh_pair_lines', res['rh_pair_lines'])
