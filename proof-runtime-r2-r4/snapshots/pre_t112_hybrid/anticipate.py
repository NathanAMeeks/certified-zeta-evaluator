# [NUM]/[HEUR] ANTICIPATE: failure-anticipation route ORDERING for the certified Z(t) run (Nathan A. Meeks idea; code Nathan A. Meeks & Grok).
# Candidate, unrefereed; not RH. Design: meeks_test/refine/t106_fail/ANTICIPATE.md §4 (interface) and FIX.md F2 (first concrete instance).
# Soundness rule (binding, ANTICIPATE.md §0): this module only chooses the ORDER in which already-certified routes are tried. It never
# decides validity, never passes values into G-Turing / G-RS, never changes thresholds, N, counts or timeouts, never skips IND.
# Every predicted plan is completed with the default order (order()), so a wrong prediction only costs time. Kill switch: ANTICIPATE=0.
import os, json, hashlib, math, time, fcntl
SCHEMA = 1
ROUTES = ('pair_cert', 'close_pair', 'v9_ladder', 'maxr200', 't104', 't106e')   # allowlist; new entries only after Code -> Audit -> Nathan
DEFAULT = ROUTES   # today's order in driver_t106.window(): pair_cert -> close_pair -> v9 ladder -> MAXR=200 -> (close_pair) -> t104 | t106e
LW = 60            # v9 Turing pad (driver passes '60' to fftzi_v9)
PARAMS0 = dict(c0_flag=0.01, edge_rule=True, sample_mod=100)   # search-only thresholds (never used by any acceptance rule)
def enabled(): return os.environ.get('ANTICIPATE', '1') != '0'
def _h(b): return hashlib.sha256(b).hexdigest()
def params_hash(params): return _h(json.dumps(params, sort_keys=True).encode())
CODE_HASH = _h(open(os.path.abspath(__file__), 'rb').read())
def load_params(H):
    fn = os.path.join(H, 'predictor_params.json')
    try: p = dict(PARAMS0, **json.load(open(fn)))
    except Exception: p = dict(PARAMS0)
    return p
# ---------------------------------------------------------------- features (pure, cheap)
def _p(t):   # fractional RS phase p = frac(sqrt(t/2pi)); C0 has a removable 0/0 at p in {1/4, 3/4}
    s = math.sqrt(t / (2 * math.pi)); return s - math.floor(s)
def features_pre(T, A, B, Lw=LW, stall_recent=0):
    """A1/A2/E precursors from T alone (µs). c0_hmin = min |p-1/4|,|p-3/4| over [T-Lw, T+B+Lw]; nstep_margin_t = distance (t units)
    from that interval to t_N = 2pi(N+1)^2 (<= 0 means the interval crosses t_N)."""
    a, b = T - Lw, T + B + Lw
    Na, Nb = math.isqrt(int(a / (2 * math.pi))), math.isqrt(int(b / (2 * math.pi)))
    pa, pb = _p(a), _p(b)
    if Na == Nb:   # p increases monotonically on the interval
        c0 = 0.0 if any(pa <= q <= pb for q in (0.25, 0.75)) else min(abs(x - q) for x in (pa, pb) for q in (0.25, 0.75))
    else: c0 = 0.0   # interval wraps p through every value
    tN = 2 * math.pi * (Na + 1) ** 2
    margin = -min(tN - a, b - tN) if a <= tN <= b else min(abs(tN - a), abs(tN - b))
    return dict(c0_hmin=round(c0, 6), nstep_margin_t=round(margin, 3), stall_recent=int(stall_recent))
def smallest_dip(u, z, A, B, Lw=LW):
    """Search-only: the same-sign local |Z| minimum with the smallest relative depth |Z|/max_31(|Z|) on the v9 grid dump (u, z), over
    [A-Lw, B+Lw] (pair_cert's own dump; the same ranking pair_cert uses inside [A+1, B-1]). Returns dict(u, score, side) or None."""
    import numpy as np
    a = np.abs(z)
    k = np.where((np.sign(z[:-2]) == np.sign(z[1:-1])) & (np.sign(z[1:-1]) == np.sign(z[2:])) & (a[1:-1] < a[:-2]) & (a[1:-1] < a[2:]))[0] + 1
    k = k[(u[k] >= A - Lw) & (u[k] <= B + Lw)]
    if not len(k): return None
    from numpy.lib.stride_tricks import sliding_window_view as sw
    M = np.pad(sw(a, 31).max(1), 15, mode='edge'); sc = a[k] / M[k]; j = int(np.argmin(sc)); uu = float(u[k[j]])
    return dict(u=round(uu, 4), score=float(sc[j]), side='hi' if uu > B else ('lo' if uu < A else 'in'))
def features_att1(d, zd_path, A, B, dip=None):
    """B/C/D precursors after v9 attempt 1 (free): deficit, all_cert, dip (from pair_cert's dump, if it ran), edge_dist, n_edge_brackets."""
    found = int(d.get('found', -1) if d.get('found') is not None else -1)
    Na, Nb = int(d.get('Na_lower', 0) or 0), int(d.get('Nb_upper', 0) or 0)
    br = []
    if zd_path and os.path.exists(zd_path):
        with open(zd_path) as f: br = [tuple(map(float, l.split()[:2])) for l in f if l.strip()]
    f1 = dict(status=str(d.get('status', '')), deficit=(Nb - Na - found) if Na > 0 else None, all_cert=(len(br) == found and Na > 0),
              n_edge_brackets=sum(1 for a, b in br if a < A + 1 or b > B - 1))
    if dip:
        f1.update(dip_u=dip['u'], dip_score=dip['score'], dip_side=dip['side'],
                  edge_dist=round(dip['u'] - B, 4) if dip['side'] == 'hi' else (round(A - dip['u'], 4) if dip['side'] == 'lo' else None))
    return f1
# ---------------------------------------------------------------- predictor (search-only)
def predict(f0, f1, params=None):
    """Classes from precursors and an ordered plan (subset of ROUTES, no duplicates). Only classes with a pre-certified route reorder anything:
    D (Turing end unpinned): deficit 1, or deficit 2 with pair_cert not certifying and the deepest same-sign dip in the Turing pad past hi / before lo
    -> the whole-window G-Turing+G-RS referee rung first (t106e for deficit 1, t104 otherwise). B (close pair): pair_cert -> close_pair (= today)."""
    P = dict(PARAMS0, **(params or {})); cls = []; sc = {}; plan = []
    if f0.get('c0_hmin', 1) < P['c0_flag']: cls.append('A1'); sc['A1'] = 1.0
    if f0.get('nstep_margin_t', 1e9) <= 0: cls.append('A2'); sc['A2'] = 1.0
    dfc, allc = f1.get('deficit'), f1.get('all_cert')
    if allc and str(f1.get('status', '')).startswith('UNPROVEN'):
        if dfc == 1: cls.append('D'); sc['D'] = 1.0; plan = ['t106e']
        elif dfc == 2 and P['edge_rule'] and f1.get('dip_side') in ('hi', 'lo') and not f1.get('pair_cert_cert'):
            cls.append('D'); sc['D'] = round(1.0 - float(f1.get('dip_score', 0)), 6); plan = ['t104']
        elif dfc in (2, 4): cls.append('B'); sc['B'] = 1.0; plan = ['pair_cert', 'close_pair']
    return dict(cls=cls, score=sc, plan=plan)
def order(plan):
    """plan + the rest of DEFAULT. Unknown routes and duplicates are dropped (logged by the caller); the result always contains DEFAULT."""
    seen = []
    for r in plan:
        if r in ROUTES and r not in seen: seen.append(r)
    out = seen + [r for r in DEFAULT if r not in seen]
    assert set(out) >= set(DEFAULT) and len(out) == len(set(out))
    return out
def subeph(b0, eph):
    """t107_fixres R2 (Nathan A. Meeks & Grok; Research FIXRES.md R2): class B0 "sub-EPH pair" precursor. True only if pair_cert's Arb descent
    certified an opposite-sign lobe (sgn Z(v) = -s0, ball excludes 0) AND the Arb upper bound |Z(v)| <= |mid| + rad is certainly below the
    window's fftzi EPH (arb comparison; v9 adds EPH as absolute error to every value, so no v9 delta / MAXR / v9 close_pair chunk can certify that
    lobe). Route ORDER only (Lemma CP-S): it never accepts anything. Fail-open: any missing value or error -> False (old order)."""
    try:
        from flint import arb
        if not b0 or not b0.get('opp') or eph is None: return False
        e = float(eph)
        if not (e > 0 and math.isfinite(e)): return False
        return bool(arb(abs(float(b0['zmid']))) + arb(float(b0['zrad'])) < arb(e))
    except Exception: return False
def check_block(lo, hi, pa, pb, A, B):
    """Class-C invariant for a pair's referee block (after clipping to the window): A <= lo < pa < pb < hi <= B, non-empty.
    False -> the caller refuses that route (existing refusal path, e.g. pair_cert -> close_pair)."""
    try: return A <= lo < pa < pb < hi <= B
    except TypeError: return False
# ---------------------------------------------------------------- journal (append-only; logs/anticipate.jsonl)
class Journal:
    def __init__(s, path): s.path = path
    def append(s, rec):
        rec = dict(dict(schema=SCHEMA, code_hash=CODE_HASH, ts=time.strftime('%Y-%m-%dT%H:%M:%S%z')), **rec)
        line = (json.dumps(rec, sort_keys=True, default=str) + '\n').encode()
        fd = os.open(s.path, os.O_WRONLY | os.O_APPEND | os.O_CREAT, 0o644)
        try:
            fcntl.flock(fd, fcntl.LOCK_EX); os.write(fd, line); os.fsync(fd)
        finally: os.close(fd)
    def tail(s, n):
        """last n complete records; a truncated last line is discarded; duplicates by (idx, code_hash) collapse to the last one."""
        if not os.path.exists(s.path): return []
        with open(s.path, 'rb') as f:
            f.seek(0, 2); size = f.tell(); f.seek(max(0, size - max(65536, 4096 * n))); raw = f.read()
        lines = raw.split(b'\n')
        if size > len(raw): lines = lines[1:]          # first line may be cut by the seek
        out = []
        for l in lines:
            if not l.strip(): continue
            try: out.append(json.loads(l))
            except ValueError: continue                 # truncated / torn record
        dd = {}
        for r in out: dd.pop((r.get('idx'), r.get('code_hash')), None); dd[(r.get('idx'), r.get('code_hash'))] = r
        return list(dd.values())[-n:]
def journal_wanted(idx, pred, verdict, params=None):
    """flagged windows, failures, and a deterministic 1% sample of the rest (sha of idx; the unflagged sample measures misses)."""
    P = dict(PARAMS0, **(params or {}))
    return bool(pred.get('cls')) or verdict != 'PROVEN' or int(_h(str(idx).encode())[:8], 16) % P['sample_mod'] == 0
# ---------------------------------------------------------------- offline (batch boundary only)
def _read_all(path):
    out = []
    if os.path.exists(path):
        for l in open(path, 'rb'):
            try: out.append(json.loads(l))
            except ValueError: pass
    return out
def retune(journal_path, params_in):
    """Deterministic, search-only: the edge rule stays on unless >= 5 D-edge predictions exist and more than half of them were misroutes
    (early t104 not resolved). Returns new params incl. their hash; same journal -> same params."""
    P = dict(PARAMS0, **(params_in or {}))
    recs = sorted(_read_all(journal_path), key=lambda r: (r.get('idx', 0), r.get('ts', '')))
    edge = [r for r in recs if 't104' in (r.get('plan') or [])]
    mis = [r for r in edge if r.get('route_taken') != 'early_t104']
    if len(edge) >= 5 and 2 * len(mis) > len(edge): P['edge_rule'] = False
    P['n_journal'] = len(recs); P['params_hash'] = params_hash({k: v for k, v in P.items() if k != 'params_hash'})
    return P
def propose(journal_path, ledgers=()):
    """Text-only proposals: failures and near-misses (attempts >= 10, or a fallback after a prediction) that no known class explains."""
    recs = _read_all(journal_path); out = []
    odd = [r for r in recs if (r.get('verdict') != 'PROVEN' or int(r.get('att', 0) or 0) >= 10) and not (r.get('pred') or {}).get('cls')]
    if odd: out.append(f"{len(odd)} unexplained failure/near-miss windows: idx {sorted(r.get('idx') for r in odd)[:50]} -> Research (no route added)")
    fb = [r for r in recs if (r.get('pred') or {}).get('plan') and r.get('route_taken', '').startswith('default')]
    if fb: out.append(f"{len(fb)} predicted plans fell back to the default order: idx {sorted(r.get('idx') for r in fb)[:50]}")
    return out
