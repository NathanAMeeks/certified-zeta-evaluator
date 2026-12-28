#!/usr/bin/env python3
# Benchmark extraction (Nathan A. Meeks & Grok). Read-only on logs/ledger; writes stream_vs_t108.csv + README.md. [NUM]
import re,csv,statistics as st,datetime as dt
H='/workspace/rh_extend/'
P=lambda s: dt.datetime.fromisoformat(s)
lay=[];sw={}
gtp=[]
for l in open(H+'logs/layout.log'):
    m=re.match(r'(\S+) layout workers',l)
    if m: lay.append(P(m.group(1)))
    m=re.match(r'(\S+) Math: (switched live to t108_logfit|deployed driver_pub_r3|switched live to t109_stream|switched live to t111_hybridA)',l)
    if m: sw[m.group(2)]=P(m.group(1))
    m=re.match(r'(\S+) GTP fix rung: rc',l)
    if m: gtp.append(P(m.group(1)))
T108=sw['switched live to t108_logfit']; R3=sw['deployed driver_pub_r3']; ST=sw.get('switched live to t109_stream'); HA=sw.get('switched live to t111_hybridA')
ends=[]
for l in open(H+'logs/runs.log'):
    m=re.match(r'(\S+) \[NUM\] batch (OK|FAILED): .*?\+(\d+) zeros, (\d+) windows PROVEN',l)
    if m and P(m.group(1))>T108: ends.append((P(m.group(1)),m.group(2),int(m.group(3)),int(m.group(4)),l))
led=[]
for r in csv.reader(open(H+'ledger.csv')):
    if r[0]=='idx' or len(r)<17: continue
    try: led.append((P(r[16]),int(r[0]),int(r[2]),int(r[3])))
    except: pass
def build(t):
    if HA and t>=HA: return 't111_hybridA'
    if ST and t>=ST: return 'stream_t109'
    return 'pub_r3' if t>=R3 else 't108_logfit'
rows=[];bi={}
prev_end=None
for e,stt,z,w,l in ends:
    starts=[s for s in lay if s<e and (prev_end is None or s>=prev_end)]
    s0=max(starts) if starts else None   # last layout line before the end = this batch's start
    if s0 is None: continue
    prev_end=e
    ws=[x for x in led if s0<x[0]<=e+dt.timedelta(seconds=2)]
    b=build(s0); bi[b]=bi.get(b,0)+1
    wall=(e-s0).total_seconds()
    fl=sum(1 for g in gtp if s0<=g<=e)+(1 if stt!='OK' else 0)
    rows.append([b,bi[b],min(x[1] for x in ws) if ws else '',max(x[1] for x in ws) if ws else '',round(wall,1),w,z,round(z/wall,0),fl,s0.isoformat()])
with open(H+'bench/stream_vs_t108.csv','w',newline='') as f:
    c=csv.writer(f); c.writerow(['build','batch_idx','start_window','end_window','wall_s','windows','zeros','zeros_per_s','failures','start_ts'])
    c.writerows(rows)
def stats(rs):
    w=[r[4] for r in rs]; zs=[r[7] for r in rs]
    return len(rs),st.mean(w),st.median(w),min(w),max(w),st.mean(zs),st.median(zs),sum(r[8] for r in rs),sum(r[6] for r in rs)/sum(w)
def line(name,rs):
    n,m,md,mn,mx,zm,zmd,fl,pool=stats(rs); return f'| {name} | {n} | {m:.1f} | {md:.1f} | {mn:.1f} | {mx:.1f} | {zm:,.0f} | {zmd:,.0f} | {pool:,.0f} | {fl} |'
out=['# t108/pub_r3 vs stream vs hybridA benchmark [NUM]','Nathan A. Meeks & Grok. Candidate, unrefereed; not an RH claim.','',
'wall_s = layout.log start line -> runs.log "batch OK" line (includes startup/verify + commit). Windows/batch = 1300, ~57.2M zeros/batch. Source: logs/layout.log, logs/runs.log, ledger.csv.','',
'| build | batches | mean wall_s | median wall_s | min | max | mean zeros/s | median zeros/s | pooled zeros/s | failures |','|---|---|---|---|---|---|---|---|---|---|']
G=lambda b:[r for r in rows if r[0]==b]
base=[r for r in rows if r[0] in ('t108_logfit','pub_r3')]
bmed=st.median([r[4] for r in base])
bcl=[r for r in base if r[4]<1.5*bmed]
for b in ['t108_logfit','pub_r3','stream_t109','t111_hybridA']:
    if G(b): out.append(line(b,G(b)))
out.append(line('baseline (t108+pub_r3), all',base)); out.append(line('baseline excl. paused (wall<1.5x median)',bcl))
bm=st.mean([r[4] for r in bcl]); bd=st.median([r[4] for r in bcl])
out+=['','## Steady state (batch 1 of each of stream/hybridA dropped as warm-up/verify) [NUM]','']
SS={}
for b in ['stream_t109','t111_hybridA']:
    g=G(b)[1:]
    if g:
        w=[r[4] for r in g]; z=[r[7] for r in g]; SS[b]=(st.mean(w),st.median(w))
        out.append(f'- {b} (n={len(g)}): mean {st.mean(w):.1f} s, median {st.median(w):.1f} s, mean zeros/s {st.mean(z):,.0f}, median {st.median(z):,.0f}')
out.append(f'- baseline excl. paused (n={len(bcl)}): mean {bm:.1f} s, median {bd:.1f} s')
for b,(m,md) in SS.items(): out.append(f'- speedup {b} vs baseline: mean {bm/m:.2f}x, median {bd/md:.2f}x')
if len(SS)==2:
    a=SS['stream_t109'];h=SS['t111_hybridA']; out.append(f'- speedup t111_hybridA vs stream: mean {a[0]/h[0]:.2f}x, median {a[1]/h[1]:.2f}x')
out+=['','## Notes','- Baseline "paused" batches (up to 17,400 s) are loop holds between batches, not compute; use excl.-paused rows.',
'- hybridA batches ran while Code/Audit test jobs (t111_hybrid fixed_B2 units, load avg ~10-16 on 8 cores, see bench/load_hybridA.log) shared the box; STREAM and baseline ran at load ~2-12. Treat hybridA as a conservative (contended) figure. Contended batches show as outliers in the CSV.',
'- Columns: wall_s from layout.log start to runs.log batch-OK line; start_ts = batch start (MST).']
open(H+'bench/README.md','w').write('\n'.join(out)+'\n'); print('\n'.join(out))
