# [HEUR-gate] Gated stages for driver.py — Nathan A. Meeks & Grok. [NUM] candidate, unrefereed; not RH. See GATES.md.
# Close-pair gate (method: Nathan A. Meeks, centre-out): chunked reuse of the ORIGINAL certified brackets; no full-window rerun.
# t106_nocond (Nathan A. Meeks & Grok): ind_gate refuses (fail closed) any referee log with an OPEN-P step (indgates.openp_steps); the
#   CONDITIONAL(OPEN-P) result label is gone because such a result can no longer be RESOLVED. Every route (pair_cert, close_pair chunk,
#   older close-pair ladder, t104/t106e, PoolLost refusal paths) reaches a referee only through ind_gate -> indgates.resolve.
import json, math, os, subprocess, datetime
def now(): return datetime.datetime.now().astimezone().isoformat(timespec='seconds')
FLCOLS = ['idx','window_lo','window_hi','gate','trigger','chunk_interval','recovered_brackets','method_ref','lemma_ref_gturing_p','lemma_ref_lemma_h','result','timestamp']   # t106: +lemma refs (Research option A)
import fcntl, threading
_LK = threading.Lock()
def _locked(fn, line):
    with _LK, open(fn + '.lock', 'w') as L:   # t98: serialize log appends across parallel workers
        fcntl.flock(L, fcntl.LOCK_EX)
        with open(fn, 'a') as f: f.write(line); f.flush()
LEM_GTP = 'G-Turing-P (v9p/gturing_p, SOURCE.sha256; WP G.5.t96 Lemma G5-P labels)'
LEM_H = 'LEMMA_EXT.md Lemma H (Arb pair certificate: sgn Z(a)=sgn Z(b)!=sgn Z(c) => 2 sign changes)'
def flog(H, **k):
    """[HEUR] t106 RECORD-ONLY fixes ledger (Nathan A. Meeks & Grok; Research option A). Appends one row per gate firing to {H}/fixes_ledger.csv
    with O_APPEND + fsync. Never returns a value, never raises, never alters a verdict: any error is logged to {H}/logs/fixes_ledger.err.
    FIXLEDGER=0 turns it off. A scratch run (gates.py or H under scratch/) refuses to write a live ledger; a live run writes it (t106d)."""
    if os.environ.get('FIXLEDGER', '1') != '1': return
    try:
        import csv, io; fn = os.environ.get('FIXLEDGER_PATH', f'{H}/fixes_ledger.csv'); rf = os.path.realpath(fn)
        # t106d guard fix: refuse a live-ledger write only from a SCRATCH run (this gates.py or H under scratch/); live runs may write it
        _S = '/workspace/rh_extend/scratch/'; _scr = os.path.realpath(os.path.abspath(__file__)).startswith(_S) or os.path.realpath(H).startswith(_S)
        if _scr and rf.startswith('/workspace/rh_extend/') and not rf.startswith(_S): raise PermissionError(f'refusing live ledger {rf} from scratch run')
        # t106d F1 (Audit): a live run may append ONLY to the live fixes ledger (symlinks resolved); any other FIXLEDGER_PATH is refused
        if not _scr and rf != os.path.realpath('/workspace/rh_extend/fixes_ledger.csv'): raise PermissionError(f'live run: refusing ledger path {rf} (only rh_extend/fixes_ledger.csv)')
        # t106d F2 (Audit re-check F2a): width comes from the EXISTING file's header (10 = pre-t106, 12 = FLCOLS); FIXLEDGER_NCOLS (10|12, default 12)
        # applies only when the file is new. An explicit FIXLEDGER_NCOLS that disagrees with the header, an unknown header, or any row whose width
        # differs from the header is refused and logged (never a mixed-width ledger).
        _env_nc = os.environ.get('FIXLEDGER_NCOLS'); _nc = _env_nc or '12'
        if _nc not in ('10', '12'): raise ValueError(f'FIXLEDGER_NCOLS={_nc}')
        C10 = [c for c in FLCOLS if not c.startswith('lemma_ref_')]
        k.setdefault('lemma_ref_gturing_p', LEM_GTP if 'G-Turing-P' in str(k.get('tiers', '')) or 'Platt' in str(k.get('gate', '')) else 'n/a')
        k.setdefault('lemma_ref_lemma_h', LEM_H if 'Lemma H' in str(k.get('method_ref', '')) + str(k.get('trigger', '')) else 'n/a')
        _r = [k.get(c, 'unknown') if k.get(c) not in (None, '') else 'unknown' for c in FLCOLS[:-1]] + [now()]
        with _LK, open(fn + '.lock', 'w') as L:
            fcntl.flock(L, fcntl.LOCK_EX)   # header read + append under the same lock (no create race, no swap race)
            new = not os.path.exists(fn) or os.path.getsize(fn) == 0
            if new: hdr = FLCOLS if _nc == '12' else C10
            else:
                with open(fn, newline='') as f0: hdr = next(csv.reader(f0), [])   # re-read every write (one small read; no stale cache after a swap)
                if hdr not in (FLCOLS, C10): raise ValueError(f'unknown ledger header ({len(hdr)} cols) in {rf}')
                if _env_nc and int(_env_nc) != len(hdr): raise ValueError(f'FIXLEDGER_NCOLS={_env_nc} but existing ledger header has {len(hdr)} cols')
            row = [v for c, v in zip(FLCOLS, _r) if c in hdr]
            if len(row) != len(hdr): raise ValueError(f'row width {len(row)} != header width {len(hdr)}; refused')
            buf = io.StringIO(); w = csv.writer(buf)
            if new: w.writerow(hdr)
            w.writerow(row)
            fd = os.open(fn, os.O_WRONLY | os.O_APPEND | os.O_CREAT, 0o644)
            try: os.write(fd, buf.getvalue().encode()); os.fsync(fd)
            finally: os.close(fd)
    except Exception as e:
        try: open(f'{H}/logs/fixes_ledger.err', 'a').write(f'{now()} fixes_ledger write failed (non-fatal, record-only): {type(e).__name__}: {e}\n')
        except Exception: pass
def _recovered(T, new, orig):
    # t106: recovered brackets = brackets in the gate's RETURNED list that were not in its input list (from the actual return value)
    if new is None: return 'none (gate returned None)'
    o = {(float(a), float(b)) for a, b in (orig or [])}; r = [(float(a), float(b)) for a, b in new if (float(a), float(b)) not in o]
    return f'{len(r)}: ' + ';'.join(f'{T+a:.4f}..{T+b:.4f}' for a, b in r)
WIN_A, WIN_B = 80, 10400   # t112 (Nathan A. Meeks & Grok): window offsets used only for the fixes-ledger log line below; the driver sets the active segment via set_window()
def set_window(a, b):
    global WIN_A, WIN_B
    WIN_A, WIN_B = int(a), int(b)
def glog(H, **k):
    if k.get('gate') == 'close_pair' and 'T' in k:
        T = k['T']; ch = k.get('chunk')
        flog(H, idx=k.get('idx'), window_lo=T + WIN_A, window_hi=T + WIN_B, gate='close_pair_chunked',
             trigger=f"CP short by {k.get('deficit')}", chunk_interval=(f"u[{ch[0]},{ch[1]}] = t[{T+ch[0]},{T+ch[1]}]" if ch else None),
             recovered_brackets=_recovered(T, k.get('returned'), k.get('orig')),
             method_ref=('Lemma H pair certificate (Arb signs); ' if 'Lemma H' in str(k.get('method', '')) else '') + 'WP §G.3 (Thm G3, chunked splice)', result=k.get('result'))
    k.pop('returned', None); k.pop('orig', None)
    _locked(f'{H}/logs/gates.jsonl', json.dumps(dict(ts=now(), tag='HEUR-gate', **k)) + '\n')
def c0_gate(H, i, T, A, B):
    """0/0 gate: report whether [T+A,T+B] has |p-p0|<0.01 for p0 in {1/4,3/4} (v9p psi_cut fires there; it is in-path in the evaluator)."""
    hits = []   # t112: removed a no-op `for t in (T+A, T+B): pass` loop
    pa, pb = math.sqrt((T + A) / (2 * math.pi)), math.sqrt((T + B) / (2 * math.pi))
    for n in range(int(pa) - 1, int(pb) + 2):
        for p0 in (0.25, 0.75):
            c = n + p0
            if pa < c + 0.01 and pb > c - 0.01: hits.append(dict(p0=p0, t_center=round(2 * math.pi * c * c, 1)))
    if hits:
        glog(H, gate='C0_cut', idx=i, T=T, hits=hits, action='v9p Dedekind-cut enclosure (|h|<0.01) in path')
        flog(H, idx=i, window_lo=T + A, window_hi=T + B, gate='c0_cut', trigger=';'.join(f"|h|<0.01 near p={h['p0']} (t~{h['t_center']})" for h in hits),
             chunk_interval='n/a (in-path)', recovered_brackets='n/a', method_ref='WP §G.1 (Lemma G1)', result='fired; window status in ledger.csv row idx')
    return bool(hits)
def _run(V9BIN, T, delta, b, env, zd, A=80):
    need = 1.2 * (b + 140) / delta; P = 1024
    while P < need: P *= 2
    p = subprocess.run(['taskset', '-c', env.get('CPU', '7'), V9BIN, str(T), str(delta), str(P), str(A), str(b), '60', '/dev/null', 'dbl'],
                       env=dict(env, ZDUMP=zd, MAXR='400'), capture_output=True, text=True)
    try: d = json.loads(p.stdout.strip().splitlines()[-1])
    except Exception: d = {}
    br = [tuple(map(float, l.split()[:2])) for l in open(zd)] if os.path.exists(zd) else []
    ok = d.get('status') == 'PROVEN' and d.get('found') == len(br) and int(d.get('Nb_upper', 0)) - int(d.get('Na_lower', 0)) == len(br)
    return ok, int(d.get('Na_lower', 0) or 0), int(d.get('Nb_upper', 0) or 0), br, P
def chunk(V9BIN, T, lo, hi, env, zd, deltas=(0.24, 0.05, 0.02, 0.005, 0.0005)):
    """certify chunk u in [lo,hi] (integers, relative to T); returns exact N(T+lo), N(T+hi) and brackets (in window u) or None."""
    for dl in deltas:
        ok, na, nb, br, P = _run(V9BIN, T + lo - 80, dl, hi - lo + 80, env, zd)
        if ok: return dict(Na=na, Nb=nb, br=[(a + lo - 80, b + lo - 80) for a, b in br], delta=dl, P=P)
    return None
def snap(x, br):
    """move integer cut x upward until no original bracket contains it."""
    x = int(math.ceil(x))
    for a, b in br:
        if a < x < b: x = int(math.ceil(b)) + 1
    for a, b in br:
        if a < x < b: return snap(x, br)
    return x
def pc_chunk(pa, pb, br, A, B, pad=20):
    """w332152 fix (Nathan A. Meeks & Grok): integer referee block [lo,hi] for a Lemma H pair (pa,pb) in window u-range [A,B].
    Keeps the historical cuts snap(pa-pad), snap(pb+pad) whenever they still bracket the pair (outputs unchanged there); the upward-only snap
    can cascade through dense contiguous brackets past pa (w332152: both cuts -> B+1, a block outside the window that missed the pair), so then
    lo scans DOWN and hi scans UP one integer at a time to the nearest point not strictly inside an original bracket, clamped to the window
    edges A/B (never inside a bracket). Returns [lo,hi] only if A < pa < pb < B, A-pad <= lo < pa, pb < hi <= B+pad (cuts past A/B are clipped to the window by ind_gate, t99),
    neither cut is strictly inside a bracket, and the clipped block [max(lo,A),min(hi,B)] is non-empty; otherwise None (caller refuses the cert)."""
    ins = lambda x: any(a < x < b for a, b in br)
    lo, hi = snap(pa - pad, br), snap(pb + pad, br)
    if not (lo < pa and hi > pb):
        lo = int(math.floor(pa - pad))
        while lo > A and ins(lo): lo -= 1
        lo = max(lo, A)
        hi = int(math.ceil(pb + pad))
        while hi < B and ins(hi): hi += 1
        hi = min(hi, B)
    if not (A < pa < pb < B and A - pad <= lo < pa and pb < hi <= B + pad and max(lo, A) < min(hi, B)) or ins(lo) or ins(hi): return None
    return [lo, hi]
def top_dips(u, z, lo, hi, K, br=None):
    """t107_fixres R3 (Nathan A. Meeks & Grok): SEARCH-ONLY. u of the K same-sign local |Z| minima in [lo, hi] with the smallest relative depth
    |Z|/max_31|Z| on a v9 grid dump (the ranking pair_cert and anticipate.smallest_dip already use).
    t108_logfit (LOGFIT.md §2 R3): if br (certified brackets) is given, dips strictly inside a bracket (lefts[j] < u < rights[j]) are dropped first,
    the same in-gap filter pair_cert applies; pad dips outside [A, B] are never inside a bracket, so they are kept. Kill switch CP_AVOID_INGAP=0."""
    import numpy as np
    from numpy.lib.stride_tricks import sliding_window_view as sw
    a = np.abs(z)
    k = np.where((np.sign(z[:-2]) == np.sign(z[1:-1])) & (np.sign(z[1:-1]) == np.sign(z[2:])) & (a[1:-1] < a[:-2]) & (a[1:-1] < a[2:]))[0] + 1
    k = k[(u[k] >= lo) & (u[k] <= hi)]
    if br and len(k) and os.environ.get('CP_AVOID_INGAP', '1') == '1':   # t108_logfit: in-gap filter (search only)
        bs = sorted(br); L_ = np.array([x for x, y in bs]); R_ = np.array([y for x, y in bs]); j = np.searchsorted(R_, u[k])
        k = k[~((j < len(bs)) & (L_[np.minimum(j, len(bs) - 1)] < u[k]) & (u[k] < R_[np.minimum(j, len(bs) - 1)]))]
    if not len(k) or K <= 0: return []
    M = np.pad(sw(a, 31).max(1), 15, mode='edge'); k = k[np.argsort(a[k] / M[k], kind='stable')]
    return [float(u[j]) for j in k[:K]]
def snap_avoid(m, hi, L, R, br, dips, CH, padL=80, padR=60, it=8):
    """t107_fixres R3 (Nathan A. Meeks & Grok; Research FIXRES.md R3): Turing-pad-aware probe cuts. A close_pair probe chunk [m, hi] runs v9 on
    [m-padL, hi+padR] (_run A=80, arg 60); a near-zero dip in a pad (or within 1 u of a chunk end) defeats the chunk's Turing count (w537194
    rung 3). Move m DOWN to floor(d)-1 (dip then >= 1 u inside the chunk) / hi UP to ceil(d)+1, each to the nearest integer not strictly inside
    an original bracket, until no dip is in [m-padL, m+1) or (hi-1, hi+padR]. Returns (m, hi, moved); the original (m, hi, False) whenever the result
    would leave L < m < hi < R, widen the chunk beyond 4*CH, or not settle within `it` rounds. Cut choice only: every chunk count is still v9
    Lemma CP and must match its boundary N; acceptance is unchanged (Lemma CP-S)."""
    ins = lambda x: any(a < x < b for a, b in br)
    m0, h0 = m, hi
    for _ in range(it):
        bl = [d for d in dips if m - padL <= d < m + 1]; bh = [d for d in dips if hi - 1 < d <= hi + padR]
        if not bl and not bh: return m, hi, (m, hi) != (m0, h0)
        if bl:
            m = int(math.floor(min(bl))) - 1
            while m > L and ins(m): m -= 1
        if bh:
            hi = int(math.ceil(max(bh))) + 1
            while hi < R and ins(hi): hi += 1
        if not (L < m < hi < R) or hi - m > 4 * CH: return m0, h0, False
    return m0, h0, False
def cnt(br, lo, hi): return sum(1 for a, b in br if a >= lo and b <= hi)
def close_pair(H, V9BIN, i, T, A, B, Na, Nb, br, env, scr, CH=int(os.environ.get("GATE_CH", "40")), dips=None):  # t98b multi-chunk (Nathan A. Meeks & Grok); dips: t107_fixres R3
    """br: original certified brackets (u). Recursive centre-out bisection on exact (v9-certified) chunk-boundary counts;
    every part with a positive deficit is bisected further, down to <= 2*CH wide; each deficient chunk is rerun finely and
    spliced. Never reruns the whole window (Nathan's rule). Accept only if every chunk's N matches its boundary N, the splice
    is disjoint, and the total equals the window's Turing count (Lemma CP). Returns (spliced brackets, info) or (None, info)."""
    os.makedirs(scr, exist_ok=True); br = sorted(br); tur = Nb - Na; deficit = tur - len(br)
    info = dict(gate='close_pair', idx=i, T=T, deficit=deficit, method='Nathan A. Meeks centre-out; multi-chunk reuse (t98b)', probes=[])
    if deficit not in (2, 4): info['result'] = 'not_eligible'; return None, info
    k = [0]; segs = []
    def loc(L, R, NL, NR, depth=0):
        d = (NR - NL) - cnt(br, L, R)
        if d < 0: raise ValueError('negative_deficit')
        if d == 0: return
        if R - L <= 2 * CH or depth > 40: segs.append((L, R, NL, NR)); return
        m = snap((L + R) / 2, br); hi = snap(m + CH, br)
        if not (L < m < hi < R): segs.append((L, R, NL, NR)); return
        if dips:   # t107_fixres R3: keep top-K dips out of this probe's Turing pads (cut choice only)
            m, hi, mv = snap_avoid(m, hi, L, R, br, dips, CH)
            if mv: info.setdefault('pad_moves', []).append([m, hi])
        c = chunk(V9BIN, T, m, hi, env, f'{scr}/probe{k[0]}.z'); k[0] += 1
        if c is None: raise ValueError(f'probe_unproven at u={m}')
        info['probes'].append(dict(m=m, hi=hi, dL=(c['Na'] - NL) - cnt(br, L, m), dM=(c['Nb'] - c['Na']) - cnt(br, m, hi), dR=(NR - c['Nb']) - cnt(br, hi, R)))
        loc(L, m, NL, c['Na'], depth + 1); loc(m, hi, c['Na'], c['Nb'], depth + 1); loc(hi, R, c['Nb'], NR, depth + 1)
    try: loc(A, B, Na, Nb)
    except ValueError as e: info['result'] = str(e); return None, info
    new = list(br); rec = 0; chunks = []; recs = []
    for j, (L, R, NL, NR) in enumerate(segs):
        if R - L > 4 * CH + 200: info['result'] = f'segment_too_wide [{L},{R}] (no whole-window rerun)'; return None, info
        c = chunk(V9BIN, T, L, R, env, f'{scr}/final{j}.z', deltas=(0.02, 0.005, 0.0005))
        if c is None or c['Na'] != NL or c['Nb'] != NR: info['result'] = f'final_chunk_unproven_or_N_mismatch [{L},{R}]'; return None, info
        old = [x for x in new if x[0] >= L and x[1] <= R]
        if any(x[0] < L < x[1] or x[0] < R < x[1] for x in new): info['result'] = 'cut_inside_bracket'; return None, info
        rec += len(c['br']) - len(old); new = sorted([x for x in new if not (x[0] >= L and x[1] <= R)] + c['br'])
        chunks.append([L, R]); recs += [x for x in c['br'] if not any(o[0] < x[1] and x[0] < o[1] for o in old)]
    ok = len(new) == tur and all(new[j][1] <= new[j + 1][0] for j in range(len(new) - 1)) and rec == deficit
    info.update(chunk=[min(c[0] for c in chunks), max(c[1] for c in chunks)] if chunks else None, chunks=chunks, chunk_len=sum(c[1] - c[0] for c in chunks),
                recovered=rec, recovered_brackets=recs[:8], result='SPLICED' if ok else 'splice_check_failed')
    return (new if ok else None), info
# ---- t98c: Arb pair certificate (Lemma H), adopted from unified prototype (Nathan A. Meeks & Grok). Finder proposes, Arb disposes; fallback = multi-chunk close_pair.
def _dump(V9BIN, T0, delta, P, env):
    import numpy as np
    import threading; f = f'/tmp/gz_{os.getpid()}_{threading.get_ident()}.txt'
    subprocess.run([V9BIN, str(T0), str(delta), str(P), '80', '200', '60', '/dev/null', 'dbl'], env=dict(env, GZDUMP=f, AHCACHE=env.get('AHCACHE', '')), capture_output=True)
    d = np.loadtxt(f); os.remove(f); return d[:, 0], d[:, 1]
import time
class PoolLost(RuntimeError): pass
import multiprocessing.pool as _mpp
class _NoWorker:
    """t106g3: stands in for a replacement worker that is never forked (pid None, never alive, never exits)."""
    name = 'PoolWorker-none'; daemon = True; pid = None; exitcode = None
    def start(s): pass
    def is_alive(s): return False
    def join(s, timeout=None): pass
    def terminate(s): pass
    def kill(s): pass
class NoReforkPool(_mpp.Pool):
    """t106g3 (Nathan A. Meeks & Grok; Audit t106g2 B1): a multiprocessing Pool that forks its N workers once, at creation, and never again.
    multiprocessing replaces a dead worker by forking from its worker-handler thread; a fork while another driver thread is inside
    subprocess.Popen lets the new worker inherit Popen's exec-status pipe and that Popen then waits forever. Here every Process request after
    the first N gets a _NoWorker, so a dead worker stays dead (SafePool sees it and raises PoolLost) and nothing is forked mid-batch."""
    def Process(s, ctx, *args, **kwds):
        s._nforked = getattr(s, '_nforked', 0) + 1
        if s._nforked > s._processes: return _NoWorker()
        return ctx.Process(*args, **kwds)
class SafePool:
    """t106g2/t106g3 (Nathan A. Meeks & Grok; Audit t106g N1, t106g2 B1): a NoReforkPool whose calls cannot hang forever. Same apply/map
    semantics and results; worker exceptions propagate unchanged. While a call waits (1 s polls), the call is LOST if any worker of the pool has
    died (a task on it would be lost) or the call has run POOL_CALL_TO s (default 1800 = the existing plattgate/gate subprocess timeout) of
    CLOCK_MONOTONIC (frozen during VM host pauses, so a pause never counts). A lost call raises PoolLost at once (no resubmission, never a
    result): the caller's existing refusal/failure path runs (pair_cert -> close_pair; G-RS/G-Turing -> FAILED). The pool is then marked lost:
    its workers are SIGKILLed (no fork) and every later call raises PoolLost without submitting. The pool is never re-forked mid-batch; a new
    pool is created only at the batch boundary, when the next driver process starts (main() creates the pools before any window thread or
    subprocess launch of the batch exists, so no Popen can be in flight during that fork)."""
    def __init__(s, make, name, logf=None):
        import threading
        s.make, s.name, s.logf = make, name, logf; s.lk = threading.Lock(); s.lost = None; s.closed = False; s.killed = False
        s.p = make(); s.procs = list(s.p._pool)
        s.to = float(os.environ.get('POOL_CALL_TO', '1800'))
    def _dead(s): return any(pr.exitcode is not None for pr in s.procs)
    def _log(s, m):
        if s.logf:
            import datetime
            with open(s.logf, 'a') as f: f.write(f"{datetime.datetime.now().astimezone().isoformat(timespec='seconds')} pool={s.name} {m}\n")
    def _lose(s, why):
        with s.lk:
            if s.lost is not None: return
            s.lost = why
        s._log(f'lost: {why}; no re-fork this batch, later calls refused (new pool at the next batch boundary)')
        s._kill(f'pool lost ({why})')
    def _call(s, submit, what):
        import multiprocessing as _mp
        with s.lk:   # submit and _lose are serialized: nothing is submitted to a pool already marked lost
            if s.lost is not None: why = f'pool lost earlier this batch ({s.lost})'; r = None
            else: r = submit(s.p)
        if r is not None:
            t0 = time.monotonic()
            while True:
                try: return r.get(timeout=1.0)
                except _mp.TimeoutError: pass
                if s.lost is not None: why = f'pool lost by another call ({s.lost})'; break
                if s._dead(): why = 'worker died'; s._lose(why); break
                if time.monotonic() - t0 > s.to: why = f'call exceeded {s.to:.0f}s'; s._lose(why); break
        s._log(f'{what} refused: {why}')
        raise PoolLost(f'pool {s.name}: {what} lost ({why})')
    def apply(s, f, args=(), kwds=None): return s._call(lambda p: p.apply_async(f, args, kwds or {}), f'apply({getattr(f, "__name__", f)})')
    def map(s, f, it, chunksize=None):
        it = list(it); return s._call(lambda p: p.map_async(f, it, chunksize), f'map({getattr(f, "__name__", f)},{len(it)})')
    def _kill(s, why):
        with s.lk:
            if s.killed: return
            s.killed = True
        for pr in s.procs:   # kill outright: a worker killed while holding the task-queue lock would make a blocking Pool.terminate() deadlock,
            try: os.kill(pr.pid, 9)   # so terminate() runs in a daemon thread and can never block the caller. Killing forks nothing.
            except OSError: pass
        threading.Thread(target=s.p.terminate, daemon=True).start(); s._log(f'shutdown: workers killed ({why})')
    def close(s):
        with s.lk: s.closed = True
        if s.killed: return
        if s._dead(): s._kill('a worker had died; a dead worker can hold the task-queue lock and block Pool.join')
        else: s.p.close()
    def join(s, timeout=float(os.environ.get('POOL_JOIN_TO', '60'))):   # all calls have returned when the driver joins; nothing is computed here
        if s.killed: return
        t = threading.Thread(target=s.p.join, daemon=True); t.start(); t.join(timeout)
        if t.is_alive(): s._kill(f'join exceeded {timeout:.0f}s')
    def terminate(s):
        with s.lk: s.closed = True
        s.p.terminate()
FINDER_POOL = None   # t106g (Nathan A. Meeks & Grok): set by the driver; pair_cert runs in a forked pool process so its python-flint/numpy work never holds the driver's GIL
def pair_cert(V9BIN, T, A, B, Na, Nb, br, env, K=int(os.environ.get('PC_K', '16')), zdips=None):
    # t109_stream #2: zdips = att1's ZDIPS file -> candidates from it, no 0.02 dump (None = unchanged t108 path; the args tuple is then the t108 one)
    a_ = (V9BIN, T, A, B, Na, Nb, br, env, K) + ((zdips,) if zdips is not None else ())
    if FINDER_POOL is not None:   # same function, same inputs -> same (brackets, info)
        try: return FINDER_POOL.apply(_pair_cert, a_)
        except PoolLost as e: return None, dict(gate='pair_cert', result=f'refused: {e}')   # t106g2/g3: no certificate -> caller's existing close_pair path
    return _pair_cert(*a_)
def load_zdips(fn):
    """t109_stream #2 (Nathan A. Meeks & Grok): fftzi_v9z ZDIPS records (u, lobe sign, |Z|min of the quintic, local max|GZ|), float64 x4. Search-only."""
    import numpy as np
    d = np.fromfile(fn, dtype='<f8')
    if d.size % 4: raise ValueError(f'ZDIPS {fn}: {d.size} doubles, not a multiple of 4')
    d = d.reshape(-1, 4); return d[:, 0], d[:, 1], d[:, 2], d[:, 3]
def _vertex3(du, dz, c0, s0, W=0.002, R=0.03):
    """w537194 fix (Nathan A. Meeks & Grok): SEARCH-ONLY proposal for a Lemma H triple when the 1e-4 fine dump shows no sign flip near the dip
    c0 (w537194: pair at u~333.91886, half-separation ~2.9e-5, min|Z|~2e-8 < fftzi EPH ~1e-7, so every grid sample keeps the dip's sign).
    Least-squares parabola through the fine-dump samples within W of the smallest |Z| sample (all within R of c0); returns (pa, pc, pb) =
    (v - h, v, v + h) with v the parabola vertex and h = 3 * max(predicted half-separation, 1e-4), or None if the fit is not a dip toward 0
    (curvature sign != s0, vertex off the sample by > 1e-4, or < 7 points). Nothing here is trusted: the caller accepts only Arb-certified
    sgn Z(pa) = sgn Z(pb) != sgn Z(pc) with pa..pb inside one gap and the Lemma CP splice check, exactly as for a grid flip."""
    import numpy as np
    near = np.where(np.abs(du - c0) < R)[0]
    if not len(near): return None
    im = near[np.argmin(np.abs(dz[near]))]
    if np.sign(dz[im]) != s0: return None
    w = np.where((np.abs(du - du[im]) <= W) & (np.abs(du - c0) < R))[0]
    if len(w) < 7: return None
    q2, q1, q0 = np.polyfit(du[w] - du[im], dz[w], 2)
    if not (q2 * s0 > 0): return None
    dv = -q1 / (2 * q2)
    if not abs(dv) <= 1e-4: return None
    zmin = q0 - q1 * q1 / (4 * q2); hs = math.sqrt(max(-zmin / q2, 0.0)); h = 3 * max(hs, 1e-4); v = float(du[im] + dv)
    return v - h, v, v + h
def arb_descent(T, c0, s0, gl, gr, half=0.003, tol=1e-7, maxev=int(os.environ.get('PC_DESCENT_MAXEV', '60'))):
    """t107_fixres R1 (Nathan A. Meeks & Grok; Research FIXRES.md R1): SEARCH-ONLY Arb-native dip descent, used by _pair_cert only when the 1e-4 fine
    dump shows no flip AND _vertex3 refuses. Golden-section on s0*mid(Arb Z(T+u)) (128-bit, exact decimal T+u) over [c0-half, c0+half] down to tol;
    if the minimiser v is interior and the Arb balls certify sgn Z(v) = -s0 and sgn Z(gl) = sgn Z(gr) = s0 (opp: a lobe, >= 2 sign changes in the gap by
    IVT; used by the R2 router only), the half-separation r comes from
    an Arb finite-difference curvature and the first k in (3, 10, 30) with s0*mid Z(v -/+ k*r) > 0 and gl < v-k*r < v+k*r < gr gives the triple.
    Nothing here is trusted: the caller re-certifies all three signs with indgates.sgn and runs the unchanged splice / pc_chunk / check_block /
    ind_gate chain. Returns dict(trip=(pa,pc,pb)|None, v, zmid, zrad, opp, nev); zrad is widened by the float rounding of mid/rad (conservative,
    used only by the R2 router). maxev caps every Arb evaluation (default 60)."""
    import sys
    sp = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'spotcheck')
    if sp not in sys.path: sys.path.insert(0, sp)
    import indgates
    from decimal import Decimal as D, getcontext; getcontext().prec = 60
    nev = [0]
    def Zb(x): nev[0] += 1; return indgates.Z(str(D(T) + D(repr(float(x)))), 128)
    f = lambda x: s0 * float(Zb(x).mid())
    out = dict(trip=None, v=None, zmid=None, zrad=None, opp=False, nev=0)
    g = (math.sqrt(5) - 1) / 2; a, b = max(c0 - half, gl), min(c0 + half, gr)
    if not a < b: return out
    x1 = b - g * (b - a); x2 = a + g * (b - a); f1, f2 = f(x1), f(x2)
    a0, b0_ = a, b
    while b - a > tol and nev[0] < maxev - 11:   # 11 evals reserved: vertex ball, gap-end signs (2), curvature (2), up to 3 triple tries (6)
        if f1 < f2: b, x2, f2 = x2, x1, f1; x1 = b - g * (b - a); f1 = f(x1)
        else: a, x1, f1 = x1, x2, f2; x2 = a + g * (b - a); f2 = f(x2)
    v = (a + b) / 2; zv = Zb(v); zm_ = float(zv.mid())
    opp = bool((not zv.contains(0)) and ((zv < 0) if s0 > 0 else (zv > 0)) and a0 + tol < v < b0_ - tol)   # interior minimiser, ball of sign -s0
    if opp:   # the gap's own sign must be s0 at both gap ends (Arb, not fftzi): a wrong s0 or an edge minimiser never flags a lobe
        nev[0] += 2; opp = indgates.sgn(str(D(T) + D(repr(float(gl))))) == s0 and indgates.sgn(str(D(T) + D(repr(float(gr))))) == s0
    out.update(v=v, zmid=zm_, zrad=math.nextafter(float(zv.rad()) + abs(zm_) * 2.0 ** -50 + 1e-300, math.inf), opp=bool(opp))
    if opp:
        h = 1e-5; zpp = (float(Zb(v + h).mid()) + float(Zb(v - h).mid()) - 2 * zm_) / (h * h)
        if zpp * s0 > 0:
            r = math.sqrt(2 * abs(zm_) / abs(zpp))
            for k in (3, 10, 30):
                pa, pb = v - k * r, v + k * r
                if not (gl < pa < v < pb < gr) or nev[0] > maxev - 2: break
                if f(pa) > 0 and f(pb) > 0: out['trip'] = (pa, v, pb); break
    out['nev'] = nev[0]; return out
def _pair_cert(V9BIN, T, A, B, Na, Nb, br, env, K, zdips=None):
    """Heuristic proposes (uncertified fftzi grid dips, fine local grid), Arb disposes (indgates.sgn, independent of fftzi).
    Accepts only: Arb-certified sgn Z(a)=sgn Z(b)!=sgn Z(c), a<c<b inside one gap of br, and the spliced set closes
    Lemma CP on the whole window (len == Nb-Na, pairwise disjoint). Returns (new brackets, info) or (None, info)."""
    import numpy as np, sys
    sp = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'spotcheck')
    if sp not in sys.path: sys.path.insert(0, sp)
    import indgates
    from decimal import Decimal as D, getcontext; getcontext().prec = 60
    br = sorted(br); deficit = (Nb - Na) - len(br); info = dict(gate='pair_cert', deficit=deficit, tried=0, arb=0)
    if deficit != 2: info['result'] = 'not_eligible'; return None, info
    if zdips is not None:   # t109_stream #2 (Nathan A. Meeks & Grok; STREAM.md §4.2) SEARCH-ONLY: candidates = att1's own dip list (fftzi_v9z ZDIPS), no 0.02 dump.
        # Same loop below, same acceptance (Arb sgn x3 + Lemma CP + pc_chunk/check_block). Candidates: A+1 < u < B-1 and strictly in a gap of br (the
        # loop's own in-bracket rule, applied before the K cut so K/PC_MAXTRY rank in-gap dips, as LOGFIT LF3 measured), ordered by |Z|min/loc (stable).
        # No certificate -> (None, info) and the driver reruns the unchanged t108 window (0.02 dump path); this path never decides a failure.
        try: u, z, za_, zl_ = load_zdips(zdips)
        except (OSError, ValueError) as e:   # Audit F2: missing/truncated file -> no certificate (driver declines to t108), never a batch crash
            info['src'] = 'zdips'; info['result'] = f'zdips_unreadable: {type(e).__name__}'; return None, info
        info['src'] = 'zdips'; info['zdips_n'] = int(len(u))
        bs_ = br; L_ = np.array([x for x, y in bs_]); R_ = np.array([y for x, y in bs_])
        # a quintic minimum can sit exactly ON a certified grid point = a bracket end; move it 1e-7 off that end, into the neighbouring interval (a gap
        # if there is one; if both sides are brackets it lands inside one and is dropped). The 0.02-grid dips of the t108 path never hit an end exactly.
        u = np.where(np.isin(u, R_), u + 1e-7, np.where(np.isin(u, L_), u - 1e-7, u)); jj = np.searchsorted(R_, u)
        ing = ~((jj < len(bs_)) & (L_[np.minimum(jj, max(len(bs_) - 1, 0))] < u)) if len(bs_) else np.ones(len(u), bool)
        sc_ = np.where(zl_ > 0, za_ / np.where(zl_ > 0, zl_, 1.0), np.inf)
        k = np.where((u > A + 1) & (u < B - 1) & ing)[0]; k = k[np.argsort(sc_[k], kind='stable')]; info['zdips_ingap'] = int(len(k))
        if os.environ.get('ANTICIPATE', '1') != '0':   # F2 route hint from the same list (search-only; only the anticipate journal reads it on a CERT)
            import anticipate; kp = np.where((u >= A - anticipate.LW) & (u <= B + anticipate.LW))[0]
            if len(kp):
                j_ = int(kp[np.argmin(sc_[kp])]); uu = float(u[j_]); info['_dip'] = dict(u=round(uu, 4), score=float(sc_[j_]), side='hi' if uu > B else ('lo' if uu < A else 'in'))
            else: info['_dip'] = None
    else:
      u, z = _dump(V9BIN, T, 0.02, 524288, env); a = np.abs(z)
      if os.environ.get('CP_AVOID', '1') == '1':   # t107_fixres R3: top-K same-sign dips incl. both Turing pads (search only; driver pops it -> close_pair cut choice)
        info['_dips'] = top_dips(u, z, A - 80, B + 60, int(os.environ.get('CP_AVOID_K', '4')), br)   # t108_logfit: in-gap filter
      if os.environ.get('ANTICIPATE', '1') != '0':   # t106_failfix F2 (Nathan A. Meeks & Grok): deepest same-sign dip on this same dump, incl. the Turing pad;
        import anticipate; info['_dip'] = anticipate.smallest_dip(u, z, A, B)   # search-only route hint; the driver pops it before logging
      k = np.where((np.sign(z[:-2]) == np.sign(z[1:-1])) & (np.sign(z[1:-1]) == np.sign(z[2:])) & (a[1:-1] < a[:-2]) & (a[1:-1] < a[2:]))[0] + 1
      k = k[(u[k] > A + 1) & (u[k] < B - 1)]
      from numpy.lib.stride_tricks import sliding_window_view as sw
      M = np.pad(sw(a, 31).max(1), 15, mode='edge'); k = k[np.argsort(a[k] / M[k])]
    mids = np.array([(x + y) / 2 for x, y in br]); lefts = np.array([x for x, y in br]); rights = np.array([y for x, y in br])
    mt = int(os.environ.get('PC_MAXTRY', '6'))   # t108_logfit (LOGFIT.md LF3): cap on in-gap candidates tried (each = one 1e-4 dump); 0 = no cap (t107 behaviour)
    for kk in k[:K]:
        c0 = u[kk]; j = np.searchsorted(rights, c0)   # gap (rights[j-1], lefts[j])
        if j < len(br) and lefts[j] < c0: continue    # dip inside an old bracket: skip (needs 3-zero logic)
        if mt > 0 and info['tried'] >= mt: info['tried_cap'] = mt; break   # search only: a miss falls back to close_pair as before
        gl = rights[j - 1] if j else A; gr = lefts[j] if j < len(br) else B
        info['tried'] += 1
        T0 = int(T + c0) - 1; du, dz = _dump(V9BIN, T0, 1e-4, 32768, env); du = du + (T0 - T)
        s0 = np.sign(z[kk]); flip = np.where((np.sign(dz) == -s0) & (np.abs(du - c0) < 0.03))[0]
        if len(flip):
            ci = flip[np.argmin(-np.abs(dz[flip]))]; lo_i, hi_i = flip.min() - 1, flip.max() + 1
            if lo_i < 0 or hi_i >= len(du): continue
            pa, pc, pb = du[lo_i], du[ci], du[hi_i]
        else:   # w537194 fix: pair narrower than the 1e-4 grid / below fftzi noise -> vertex proposal (search only; Arb below disposes)
            v3 = _vertex3(du, dz, c0, s0) if os.environ.get('PC_VERTEX', '1') == '1' else None
            if v3 is not None: info['vertex'] = info.get('vertex', 0) + 1
            elif os.environ.get('PC_DESCENT', '1') == '1':   # t107_fixres R1: Arb-native dip descent (search only; Arb below re-certifies)
                nr = np.where(np.abs(du - c0) < 0.03)[0]
                if len(nr) and np.abs(dz[nr]).min() <= float(os.environ.get('PC_DESCENT_ZMAX', '1e-5')):   # only near-zero dips (a +6.9 lobe never descends)
                    ds = arb_descent(T, float(du[nr[np.argmin(np.abs(dz[nr]))]]), float(s0), float(gl), float(gr))
                    info['descent'] = info.get('descent', 0) + 1; info['descent_ev'] = info.get('descent_ev', 0) + ds['nev']
                    if ds['opp'] and (info.get('_b0') is None or abs(ds['zmid']) < abs(info['_b0']['zmid'])):   # R2 input: Arb-certified opposite-sign lobe
                        info['_b0'] = dict(u=ds['v'], zmid=ds['zmid'], zrad=ds['zrad'], opp=True)
                    if ds['trip'] is not None: v3 = ds['trip']; info['descent_trip'] = info.get('descent_trip', 0) + 1
            if v3 is None: continue
            pa, pc, pb = v3
        if not (gl < pa < pc < pb < gr): continue
        ex = lambda x: str(D(T) + D(repr(float(x))))
        sa, sc, sb = (indgates.sgn(ex(x)) for x in (pa, pc, pb)); info['arb'] += 3   # t106g2: PC_FAST (off since t106c) removed
        if sa and sc and sb and sa == sb and sc != sa:
            new = sorted(br + [(float(repr(pa) and pa), float(pc)), (float(pc), float(pb))])
            ok = len(new) == Nb - Na and all(new[i][1] <= new[i + 1][0] for i in range(len(new) - 1))
            ch = pc_chunk(pa, pb, br, A, B)   # w332152 fix: referee block must contain [pa,pb] and lie in [A,B]; else refuse (fallback = close_pair)
            if ch is not None and os.environ.get('ANTICIPATE', '1') != '0':   # ANTICIPATE check_block (class C): clipped block must hold the pair inside [A,B]
                import anticipate
                if not anticipate.check_block(max(ch[0], A), min(ch[1], B), pa, pb, A, B): ch = None
            if ch is None: ok = False; info['chunk_refused'] = [snap(pa - 20, br), snap(pb + 20, br)]
            info.update(result='CERT' if ok else ('chunk_invalid' if ch is None else 'splice_check_failed'), pair=[pa, pc, pb], chunk=ch, recovered=2)
            if ok: return new, info
    info.setdefault('result', 'no_candidate'); return None, info
def nstep_gate(H, i, T, A, B, Nw, tN):
    flog(H, idx=i, window_lo=T + A, window_hi=T + B, gate='nstep', trigger=f'window crosses t_N={tN:.1f} (N {Nw}->{Nw+1})',
         chunk_interval='n/a (in-path)', recovered_brackets='n/a', method_ref='WP §G.2 (Lemma G2)', result='fired; window status in ledger.csv row idx')
# ---- Independent-check gates for OPEN-1 (G-cut, G-Turing, G-RS) — Nathan A. Meeks & Grok. [NUM] candidate, unrefereed; not RH. GATES.md, WP §G.5
def ind_named(H):
    fn = f'{H}/ind_blocks.txt'   # blocks Nathan names: one window idx per line
    return {int(x) for x in open(fn).read().split() if x.isdigit()} if os.path.exists(fn) else set()
SHARED_POOL = None; SCHED = None   # t102 (Nathan A. Meeks & Grok): set by driver; scheduling only, no math change
def ind_gate(H, i, T, lo, hi, zd, Na, Nb, trigger, block=None, blocks=None):
    if SCHED is not None and not getattr(SCHED.tl, 'held', False):
        with SCHED.slot(i): return ind_gate(H, i, T, lo, hi, zd, Na, Nb, trigger, block=block, blocks=blocks)
    if blocks and len(blocks) > 1:   # t98b: each repaired chunk independently (Rule G5 per chunk); all must resolve
        logs = []
        for bl in blocks:
            ok, lg = ind_gate(H, i, T, lo, hi, zd, Na, Nb, trigger, block=tuple(bl)); logs.append(lg)
            if not ok: return False, dict(steps=[s for l in logs for s in l['steps']], need=sum(l.get('need') or 0 for l in logs))
        return True, dict(steps=[s for l in logs for s in l['steps']], need=sum(l.get('need') or 0 for l in logs))
    if blocks: block = tuple(blocks[0])
    if block:   # t99 root-cause fix (Nathan A. Meeks & Grok): the chunk snap (pb+20) could overrun the window [lo,hi]; zeros past hi
        # belong to the next window and have no brackets here, so G-Turing's count exceeded the bracket count (38498: 162 vs 137).
        # Clip the referee block to the window. Sound: Lemma CP-S, cut positions are search only.
        block = (max(block[0], lo), min(block[1], hi))
        if not block[0] < block[1]:   # w332152 fix: empty/inverted block after clipping -> refused (fail closed: window held), never skipped
            log = dict(steps=[], need=None, refused='degenerate_block', block=list(block))
            glog(H, gate='independent', idx=i, T=T, result='REFUSED', **log)
            flog(H, idx=i, window_lo=lo, window_hi=hi, gate='independent:refused', trigger=trigger, chunk_interval=f'[{block[0]},{block[1]}]', recovered_brackets='n/a',
                 method_ref='WP §G.5 (Rule G5); GATES.md', result='REFUSED degenerate_block (empty/inverted after clip to window)')
            return False, log
    # block=(blo,bhi) absolute: the spliced close-pair chunk -> independent Lemma CP on that chunk only (Na=Nb=None: N from G-Turing)
    hint = None
    if block and Na:   # t98 H2 (Nathan A. Meeks & Grok): v9 window count -> chunk count hint (tested by Platt, never trusted)
        bb = [tuple(map(float, l.split()[:2])) for l in open(zd)]
        ha = Na + sum(1 for a, b in bb if T + b <= block[0]); hint = (ha, ha + sum(1 for a, b in bb if T + a >= block[0] and T + b <= block[1]))
    if block: lo, hi, Na, Nb = block[0], block[1], None, None
    sys_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'spotcheck')
    import sys
    if sys_path not in sys.path: sys.path.insert(0, sys_path)
    import indgates
    res, log = indgates.resolve(T, lo, hi, indgates.read_br(zd), Na, Nb, trigger, procs=int(os.environ.get('IND_PROCS', '7')), hint=hint, shared_pool=SHARED_POOL)
    _op = indgates.openp_steps(log)
    if _op: res = 'REFUSED_OPENP'; log['refused'] = f'OPEN-P step(s) {_op} in referee chain (t106_nocond: never conditional; fail closed)'
    gl = ' -> '.join(f"{s['gate']}({s.get('sec', 'refused' if s.get('refused') else '?')}s)" for s in log['steps'])
    glog(H, gate='independent', idx=i, T=T, result=res, **log)
    flog(H, tiers=[t for st_ in log['steps'] for t in (st_.get('tiers') or [])], idx=i, window_lo=lo, window_hi=hi, gate='independent:' + '+'.join(s['gate'] for s in log['steps']), trigger=trigger,
         chunk_interval=(f'[{lo},{hi}]' if block else 'whole window'), recovered_brackets='n/a', method_ref='WP §G.5 (Rule G5); GATES.md',
         result=f"{res} unconditional={'no' if _op else 'yes'} attempt={log.get('attempt', '?')}{(' openp_route=' + log['openp_route']) if log.get('openp_route') else ''} need={log.get('need')} cost={log.get('total_sec')}s [{gl}]")
    return res == 'RESOLVED', log
def rh_concav_referee(T, A, B, pairs, br):
    """t111_hybrid B (Nathan A. Meeks & Grok; RHCONCAV.md) [RH-CONDITIONAL, candidate, unrefereed; not an RH claim]: independent referee for the
    dip-lemma pairs. Recomputes Z at a, b, c itself (indgates.Z = Arb acb.zeta + Arb lgamma theta; shares no code with fftzi; finder values are
    NOT used), at exact decimals T+u, escalating 128/256/512 bits. Accepts a pair only if Z(a), Z(c) are certified with the same sign and
    |Z(b)|_upper < min(|Z(a)|_lower, |Z(c)|_lower); (a,c) must lie in [A,B], be pairwise disjoint and disjoint from every sign-change bracket.
    Under RH (|Z| strictly log-concave on zero-free intervals at these heights) each accepted pair = >= 2 zeros in (a,c). Returns (ok, log)."""
    import sys, time
    sp = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'spotcheck')
    if sp not in sys.path: sys.path.insert(0, sp)
    import indgates
    from decimal import Decimal as D, getcontext; getcontext().prec = 60
    from flint import arb
    s0 = time.time(); log = dict(gate='RH-concav', pairs=len(pairs), res=[])
    iv = sorted((float(a), float(c)) for a, b, c in pairs)
    if any(not (A <= a < c <= B) for a, c in iv) or any(iv[k][1] > iv[k + 1][0] for k in range(len(iv) - 1)):
        log.update(result='FAIL', why='pair interval outside [A,B] or overlapping'); return False, log
    import bisect
    bl = sorted(br); los = [x[0] for x in bl]
    for a, c in iv:   # (a,c) open interval must not meet any bracket (lo, hi)
        k = bisect.bisect_left(los, c)
        if any(lo < c and hi > a for lo, hi in bl[max(0, k - 2):k + 1]):
            log.update(result='FAIL', why=f'pair ({a},{c}) meets a sign-change bracket'); return False, log
    for a, b, c in pairs:
        r = None
        for pr in (128, 256, 512):
            za, zb, zc = (indgates.Z(str(D(T) + D(x)), pr) for x in (a, b, c))
            if za.contains(0) or zc.contains(0): continue
            if (za > 0) != (zc > 0): r = 'sign_mismatch'; break
            lo_ac = min(abs(za).lower(), abs(zc).lower())
            if abs(zb).upper() < lo_ac: r = 'OK'; break
            r = 'not_dip'
        log['res'].append(dict(a=a, b=b, c=c, r=r or 'uncertain', prec=pr, za=float(za.mid()), zb=float(zb.mid()), zc=float(zc.mid())))
        if r != 'OK':   # t111 B: FAIL = a contradiction (sign mismatch / not a dip) -> driver hard failure; UNRESOLVED = Arb could not separate 0 at 512 bits -> decline
            log.update(result='UNRESOLVED' if r in (None, 'uncertain') else 'FAIL', sec=round(time.time() - s0, 2)); return False, log
    log.update(result='RESOLVED', sec=round(time.time() - s0, 2)); return True, log
