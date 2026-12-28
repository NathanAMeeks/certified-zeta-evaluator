#!/usr/bin/env python3
# [NUM] candidate, unrefereed. Contiguous certified zeta-zero verification above 3e12 with the v9 evaluator
# (v9 = v7 speed + v8 gated self-correcting loop, directed by Nathan A. Meeks). Credit: Nathan A. Meeks & Grok.
# Extends a verified height only; does NOT prove RH.
# t106 (Nathan A. Meeks & Grok): explicit contiguous-prefix commit guard + commit log; GATE_K gated windows share the gate pool; G-RS tiers in spotcheck/indgates.py.
# t103 (Nathan A. Meeks & Grok): checkpoint every CK_EVERY windows with ledger_rows + truncate-on-restart; xz batched per CK_EVERY windows, raw .txt swept on restart.
# t102: 1 orchestrator core (main/commit/xz) + 7 v9 workers; gate map calls go to one shared pinned pool, head window first (Nathan A. Meeks & Grok).
# t98: parallel independent windows on WORKER_CPUS; ordered atomic commit of the contiguous PROVEN prefix only (Nathan A. Meeks & Grok).
import shutil, json, math, os, subprocess, sys, time, datetime
# t106g (Nathan A. Meeks & Grok): T106f telemetry removed; GIL-heavy finder work off the orchestrator process (FINDER_POOL); per-commit monotonic+CPU
#   stamps so host pauses can be excluded from speed (logs/commit_t106.jsonl m/cpu).
# t106g2 (Nathan A. Meeks & Grok; candidate, needs Audit): T107-LX rung removed; pool calls watched (dead/hung worker -> pool restart + retry once,
#   then PoolLost = failure path, never accepted); incremental commit-log startup check; OFF paths removed (HYB_VC value sharing, V9RUN wrapper,
#   XZSTAG, PC_FAST, S3). Referee independence (t98c) is now structural: no G-Turing/G-RS value-sharing code exists.
# t106g3 (Nathan A. Meeks & Grok; Audit t106g2 B1 + (3)): pools never re-forked mid-batch (lost call -> PoolLost at once = refusal/failure path;
#   new pools only at the next batch start); verified commit-log prefix re-hashed (sha256) at every start, mismatch -> full scan.
# t106_failfix (Nathan A. Meeks & Grok; meeks_test/refine/t106_fail FIX.md F1-F3 + ANTICIPATE.md §4; candidate, needs Audit):
#   F1 a whole-window gate_ladder referee is not re-run when a t104/t106e turing_end_unpinned referee already RESOLVED on the same bytes (zd sha);
#   F2 class-D windows (deficit 1, or deficit 2 with the deepest dip in the Turing pad and no pair certificate) try that same referee rung first,
#      then the unchanged default order; F3 an IND/t104 FAIL while the gate pool is lost raises PoolLost (crash rc 5, nothing committed, no FAILED.md).
# t106_nocond (Nathan A. Meeks & Grok; Nathan via Audit 2026-11-16 "resolve the conditions within the algo ... all unconditional"; candidate, needs Audit):
#   no window commits PROVEN with an OPEN-P step: referees never use G-Platt (spotcheck/indgates.py: A Arb -> C finer mesh -> B split, else FAIL);
#   hard check at commit (not an assert statement, survives -O): any OPEN-P step in the IND/t104/worker referee logs, or an OPEN-P/CONDITIONAL/G-Platt
#   marker in the row notes -> window refused (FAILED.md, rc 2); ledger() also refuses to write such a PROVEN row (crash, rc 5, nothing written).
#   B2: every committed PROVEN is unconditional; checkpoint proven_unconditional + batch/runs.log line say so. N1: on a crash (rc 5) queued windows
#   are cancelled and not started (stop flag + shutdown(cancel_futures=True)). F2: an early-t104 edge window carries the gate_ladder trigger
#   (F1 reuse only on identical zd sha, else gate_ladder runs), so it never commits on the t104 rung alone. F4: t104/t106e acceptance is in the
#   commit OPEN-P check (labeling no longer needed: a conditional result cannot commit).
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import gates, anticipate
_NC_MARK = ('CONDITIONAL', 'OPEN-P', 'G-Platt')
def _nc_chain_bad(logs, notes):
    """t106_nocond: OPEN-P steps in the proof chain (referee logs) or markers in the notes; [] = unconditional."""
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(gates.__file__)), 'spotcheck')); import indgates
    bad = [s for lg in logs if lg for s in indgates.openp_steps(lg)]
    return bad + [m for m in _NC_MARK if any(m in str(x) for x in notes)]
XZL = '-' + os.environ.get('XZLEVEL', '1')   # t106c (Nathan A. Meeks & Grok; Audit v9_vs_t106b #1): xz -6 -> -1; brackets_sha is on the raw bytes, unchanged
# t113_prov_harden (Nathan A. Meeks & Grok; candidate, unrefereed; Nathan approved the next-run hardening package): (1) RH_LAST default '1' -> '0' (the RH-ASSUMED
#   last resort _rh_rescue() is opt-in: it runs only when RH_LAST=1 is passed explicitly; the four structural locks are unchanged when enabled);
#   (2) one structured startup provenance record per start (PROVENANCE {...} line in logs/t103.log + one JSON line in logs/run_provenance.jsonl);
#   (3) every COMMITTED entry in logs/commit_t106.jsonl gains "binary" (basename of the fftzi binary that produced the committed result) and
#   "binary_sha256" (its on-disk sha256, hashed once at startup); ledger.csv notes are NOT changed (the notes substring guards stay as they are).
# t112 (Nathan A. Meeks & Grok; approved): per-window bracket compression gzip -1 (14 ms) instead of xz -1 (47 ms); brackets_sha stays the sha256 of the UNCOMPRESSED bytes.
# BR_COMP=xz restores xz -1. New files are wNNNNNNN_T<T>.txt.gz (gzip -n: no name/mtime in the header); existing .txt.xz files stay valid and are read as before.
BR_COMP = os.environ.get('BR_COMP', 'gz')
_COMP_CMD = ['gzip', '-n', '-1', '-f'] if BR_COMP == 'gz' else ['xz', '-T1', XZL, '-f']
V9BIN = os.environ.get('V9BIN', '/workspace/rh_extend/v9p/fftzi_v9')
# t109_stream #2 (Nathan A. Meeks & Grok): fftzi_v9z = fftzi_v9 + the search-only ZDIPS export (same evaluation code, same stdout/ZDUMP bytes); used only
# for the fast-path attempt 1 when ZDIPS_ATT1=1 (default) and the pinned binary exists. Missing/mismatched binary or ZDIPS_ATT1=0 -> fftzi_v9 as before.
V9ZBIN = os.environ.get('V9ZBIN', os.path.join(os.path.dirname(V9BIN), 'fftzi_v9z'))
V9ZSHA = '749db31441151a04d458ace1adf4c93d7841b270b34ca8d4cc47584c3004c8e8'   # Audit F1: pin; LAUNCH line 6; refuse ZDIPS unless sha256 matches
_V9Z_OK = {}   # path -> bool
STREAM_REF_FAIL = [0]   # Audit F3: count of streamlined-path referee FAILs this process (log + this counter)
def _v9z_pinned():
    """True iff V9ZBIN exists and sha256 == V9ZSHA. Cached per path. Mismatch/absent -> ZDIPS off (t108 0.02-dump path)."""
    p_ = V9ZBIN
    if p_ not in _V9Z_OK:
        ok_ = False
        if os.path.exists(p_):
            import hashlib
            ok_ = hashlib.sha256(open(p_, 'rb').read()).hexdigest() == V9ZSHA
        _V9Z_OK[p_] = ok_
    return _V9Z_OK[p_]
# t111_hybrid A PAIRSEEK (Nathan A. Meeks & Grok; candidate): fftzi_a = fftzi_v9z + PAIRSEEK (env PAIRSEEK=1): inside each same-sign run that holds a quintic
# dip, the signed minimum of Z is sought with the certified band-limited double probe (Lemma BL, the certificate every v9 probe uses); a certified opposite
# sign adds 2 certified sign changes. Attempt 1 only; kill switch PAIRSEEK=0 or binary absent/sha mismatch -> t109 attempt 1 exactly. A window that needed it gets the
# unchanged independent close_pair_chunk referee on pc_chunk blocks (PSEEK_REF=1) OR, B2 default PSEEK_ARB=1, an Arb indgates.sgn re-check of each (a,u,c) (no fftzi code; Lemma H standard).
V9ABIN = os.environ.get('V9ABIN', os.path.join(os.path.dirname(V9BIN), 'fftzi_a'))
V9ASHA = '17bc70bf5410e9d8c757b90dfa8208ade1bbb56a8d9cd3a0735783233abc9977'   # t111 (Audit F1 style): pin fftzi_a; LAUNCH line; refuse PAIRSEEK unless sha256 matches
V9RSHA = 'eb3921262d4d9048022570ec073d9587db8de72b0581db7f9365655e4cd3f5c2'   # t111 B: pin fftzi_rh; LAUNCH line; refuse RHCONCAV/PAIRSEEK-on-rh unless sha256 matches
AHTSHA = 'ae798ad90a436d62526809add905e1650f56a9dcb6f05f8132bed491f950020d'   # t111: pin ahtrim; LAUNCH line; mismatch/absent -> full cache exactly as before
V9RBIN = os.environ.get('V9RBIN', os.path.join(os.path.dirname(V9BIN), 'fftzi_rh'))
# t111_hybrid B2 [RH-ASSUMED last resort] (Nathan A. Meeks & Grok; Audit t111 FAIL #1 fixes; RHCONCAV.md). RH is an EXTERNAL dependency here (Alpoge Lean proof, reported verified by
# the Lean/Mathlib communities 2026-11-21; NOT checked by this pipeline). Nathan's order stands ("Fold into proven count"): a window proven by the dip lemma counts in the
# proven window / zero / coverage totals, but is machine-distinguishable: ledger status PROVEN_RH (never plain PROVEN), notes tag 'RH-ASSUMED:rh_concav', own checkpoint counters
# proven_rh / zeros_rh / rh_idx / rh_first_idx, an rh pair = TWO bracket lines (a c rh_concav_pair 1of2 / 2of2). It runs ONLY as a last resort: after attempt 1, pair_cert, close_pair, the
# ladder and every unconditional rung have failed and FAILED.md would otherwise be written; it never preempts an unconditional route. RH_LAST=0 -> no RH stage (= fixed_A behaviour).
# RHOvercount (lower count above the Turing upper bound) and a referee FAIL are hard failures: recorded in FAILED.md AND the rc 5 crash path, nothing committed.
# t111 B3 (Audit FAIL #2, Nathan: resume the fold-in fix): whenever cumulative proven_rh>0 the batch-line totals clause is
# "includes N_rh RH-assumed windows / Z_rh zeros (first idx I)" and the suffix never prints "not RH" (also on later R=0 batches).
# A home that has never had an RH window prints a line byte-identical to live.
# t109_logcompact (Nathan A. Meeks & Grok; candidate, unrefereed; not an RH claim): if logs/commit_t106.manifest.jsonl
# exists, t103_restart checks the manifest chain and hashes only the live tail (VERIFY_FULL / unclean / 24h also re-hash sealed
# segment bodies). A sealed-segment error is fail-closed (rc 3, clog_seal_error, FAILED.md, nothing committed). Compaction is offline
# (tools/logcompact.py). No-manifest homes keep the previous t106g3/t109 path unchanged.
class RHOvercount(Exception): pass
class RHRefereeFail(RHOvercount): pass
_RH_MARK = ('RH-ASSUMED', 'rh_concav')   # a plain PROVEN row may never carry these; a PROVEN_RH row must carry RH-ASSUMED
def _pinned(p_, sha_):
    """True iff p_ exists and sha256 == sha_. Cached per path (shares _V9Z_OK). Mismatch/absent -> that feature off."""
    k_ = (p_, sha_)
    if k_ not in _V9Z_OK:
        ok_ = False
        if os.path.exists(p_):
            import hashlib
            ok_ = hashlib.sha256(open(p_, 'rb').read()).hexdigest() == sha_
        _V9Z_OK[k_] = ok_
    return _V9Z_OK[k_]
# t113_prov_harden (Nathan A. Meeks & Grok; candidate, unrefereed): provenance helpers. Read-only on the binaries; never change acceptance.
V9SHA = '7c48db1452fae772b56b9dcdb666d6fc93accb5524d178d85a6bb7448ceb182d'   # fftzi_v9 has no runtime pin in the driver; this is the published live fftzi_v9 sha256 (reference only)
_BIN_SHA = {}   # path -> on-disk sha256 (None if missing/unreadable); filled at startup, hashed on first use otherwise
def _bin_sha(p_):
    if p_ not in _BIN_SHA:
        try: _BIN_SHA[p_] = hashlib.sha256(open(p_, 'rb').read()).hexdigest() if os.path.isfile(p_) else None
        except OSError: _BIN_SHA[p_] = None
    return _BIN_SHA[p_]
def _git_commit():
    if os.environ.get('REPO_COMMIT'): return os.environ['REPO_COMMIT']
    try:
        r_ = subprocess.run(['git', '-C', os.path.dirname(os.path.abspath(__file__)), 'rev-parse', 'HEAD'], capture_output=True, text=True, timeout=10)
        if r_.returncode == 0 and r_.stdout.strip(): return r_.stdout.strip()
    except Exception: pass
    return None
def _startup_provenance(c):
    """t113_prov_harden: one record per start -> 'PROVENANCE {json}' line in logs/t103.log and one JSON line in logs/run_provenance.jsonl. Never raises into the run."""
    try:
        bins_ = {}
        for nm_, p_, pin_ in (('fftzi_v9', V9BIN, V9SHA), ('fftzi_v9z', V9ZBIN, V9ZSHA), ('fftzi_a', V9ABIN, V9ASHA), ('fftzi_rh', V9RBIN, V9RSHA)):
            _BIN_SHA.pop(p_, None); s_ = _bin_sha(p_)
            bins_[nm_] = dict(path=p_, sha256=s_, pinned_sha256=pin_, matches_pin=(s_ is not None and s_ == pin_))
        try: dsha_ = hashlib.sha256(open(os.path.abspath(__file__), 'rb').read()).hexdigest()
        except OSError: dsha_ = None
        rec_ = dict(ts=now(), event='startup_provenance', tag='t113_prov_harden',
                    flags=dict(RH_LAST=os.environ.get('RH_LAST', '0'), RHCONCAV=os.environ.get('RHCONCAV', '1'), PAIRSEEK=os.environ.get('PAIRSEEK', '1'),
                               ZDIPS_ATT1=os.environ.get('ZDIPS_ATT1', '1'), GATE_FASTCP=os.environ.get('GATE_FASTCP', '1')),
                    binaries=bins_, window_width=B - A, start_idx=c['next_idx'], start_T=c['next_T'], driver_sha256=dsha_, git_commit=_git_commit(),
                    pid=os.getpid(), home=H)
        line_ = json.dumps(rec_, sort_keys=False)
        os.makedirs(f'{H}/logs', exist_ok=True)
        with open(f'{H}/logs/t103.log', 'a') as f_: f_.write(f'{now()} PROVENANCE {line_}\n')
        with open(f'{H}/logs/run_provenance.jsonl', 'a') as f_: f_.write(line_ + '\n'); f_.flush(); os.fsync(f_.fileno())
        return rec_
    except Exception as e_:
        try: open(f'{H}/logs/t103.log', 'a').write(f'{now()} t113_prov_harden startup provenance not written: {type(e_).__name__}: {e_}\n')
        except Exception: pass
        return None
def _commit_binary(R, rh=False):
    """t113_prov_harden: (basename, sha256) of the fftzi binary that produced the committed result (commit_t106.jsonl only)."""
    p_ = V9RBIN if rh else (R.get('wbin') or V9BIN)
    return os.path.basename(p_), _bin_sha(p_)
import hashlib
H = os.environ.get('RHX_HOME', os.path.dirname(os.path.abspath(__file__)))
CK, LED, FAIL = os.environ.get('CKPT', f'{H}/checkpoint.json'), f'{H}/ledger.csv', os.environ.get('FAILMD', f'{H}/FAILED.md')
LED = os.environ.get('LEDGER', LED)
A = 80                       # fftzi arg a: window starts at T+A
P, B = 65536, 10400           # fftzi P and b (SPEED2 v9 benchmark config, 60/60 PROVEN): window [T+80, T+10400], width 10320
B = int(os.environ.get('WIN_LEN', str(B)))   # t106c (Nathan A. Meeks & Grok; scratch testing only): window length switch, default 10400 = live
if B != 10400:   # fftzi_v9 needs P a power of 2 (P=98304 -> certified=0); smallest 2^k with 0.24*P >= 1.2*(B+140) (v9 ladder 'need'); gives 65536 at 10400
    P = 1
    while 0.24 * P < (12 * (B + 140) + 9) // 10: P *= 2
OVL = 40                     # overlap between consecutive windows (t-units)
STEP = (B - A) - OVL         # 10280
# t112 item 3 (Nathan A. Meeks & Grok; candidate, unrefereed; Nathan approved window 12960 for a NEW SEGMENT ONLY): window length is per SEGMENT.
# A resume ALWAYS keeps the checkpoint's window (c['params'], default 10400 for a checkpoint without params); WIN_LEN is honoured only for a FRESH home (no committed
# window), as before. A new segment starts only with env NEW_SEGMENT=1 (window NEW_SEGMENT_WIN, default 12960) at the checkpoint's next_idx; it is recorded in
# c['segments'] and c['params'], and every later resume reads it from there (no env needed). Windows never straddle a segment; T continues from next_T, so contiguity
# (lo == previous hi - OVL) is unchanged. NEW_SEGMENT unset (default) = byte-for-byte B4 window behaviour.
def _P_for(Bv):
    if Bv == 10400: return 65536
    Pv = 1
    while 0.24 * Pv < (12 * (Bv + 140) + 9) // 10: Pv *= 2
    return Pv
def _seg_apply(c):
    global P, B, STEP
    started = c.get('next_idx', 0) > 0 or c.get('windows', 0) > 0
    note = None
    if started:
        ck = c.get('params') or {}; Bck = int(ck.get('B', 10400))
        if os.environ.get('NEW_SEGMENT', '0') == '1':
            Bn = int(os.environ.get('NEW_SEGMENT_WIN', os.environ.get('WIN_LEN', '12960')))
            if Bn != Bck:
                segs = c.get('segments') or [dict(from_idx=0, from_T=None, A=A, P=int(ck.get('P', _P_for(Bck))), B=Bck, OVL=OVL, STEP=int(ck.get('STEP', (Bck - A) - OVL)), note='legacy segment (checkpoint params)')]
                segs.append(dict(from_idx=c['next_idx'], from_T=c['next_T'], A=A, P=_P_for(Bn), B=Bn, OVL=OVL, STEP=(Bn - A) - OVL, started=now()))
                c['segments'] = segs; Bck = Bn; note = f"NEW SEGMENT from idx {c['next_idx']} T {c['next_T']}: window {Bn}"
        B = Bck; P = _P_for(Bck) if Bck != 10400 else 65536; STEP = (B - A) - OVL
    gates.set_window(A, B)
    return note
NWIN = int(os.environ.get('BATCH_WINDOWS', '1300'))
T0 = 3_000_000_000_000 - A   # first window starts exactly at t = 3e12
CPU = os.environ.get('CPU', '7'); XZCPUS = os.environ.get('XZCPUS', '0-5'); XZPAR = int(os.environ.get('XZPAR', '3'))
COLS = 'idx,T_arg,lo,hi,zeros_turing,cert_sign_changes,Na,Nb,status,delta,P_used,attempts,sec_v9,wall_s,overlap_N,overlap_brackets,timestamp,brackets_sha,notes'   # t106 (e): +brackets_sha before notes (old rows: 18 cols, no sha)
def now(): return datetime.datetime.now().astimezone().isoformat(timespec='seconds')
def load():
    if os.path.exists(CK): return json.load(open(CK))
    return dict(next_T=T0, next_idx=0, N_start=None, N_last_hi=None, covered_lo=3e12, covered_hi=3e12, windows=0, zeros=0,
                failures=0, last_run=None, last_result=None, ledger_rows=0, clog_bytes=0, params=dict(A=A, P=P, B=B, OVL=OVL, STEP=STEP))
CLOG = f'{H}/logs/commit_t106.jsonl'
CLOG_MANIFEST = f'{H}/logs/commit_t106.manifest.jsonl'   # t109_logcompact: present only after an offline seal
CLOG_SEGDIR = f'{H}/logs/commit_t106.seg'
_CLOG_ZERO_SHA = '0' * 64
def _manifest_load():
    # (ents, err). err is 'manifest-bad' on a non-JSON line or a JSON-ok entry missing required keys (incl. end). Never raises.
    ents = []
    if not os.path.exists(CLOG_MANIFEST): return [], None
    need = ('i', 'start', 'end', 'bytes', 'sha256', 'prev_sha')
    try:
        with open(CLOG_MANIFEST) as f:
            for line in f:
                if not line.strip(): continue
                try:
                    e = json.loads(line)
                except Exception:
                    return ents, 'manifest-bad'
                if not isinstance(e, dict) or any(k not in e for k in need):
                    return ents, 'manifest-bad'
                ents.append(e)
    except Exception:
        return ents, 'manifest-bad'
    return ents, None
def _manifest_entries():
    ents, _err = _manifest_load()
    return ents
def _sealed_end(ents=None):
    if ents is None:
        ents, err = _manifest_load()
        if err: return 0
    if not ents: return 0
    try: return int(ents[-1]['end'])
    except (KeyError, TypeError, ValueError): return 0
def _manifest_chain_ok(ents, errs=None):
    prev, prev_end = _CLOG_ZERO_SHA, 0
    bad = []
    for i, e in enumerate(ents):
        if e.get('i') != i or e.get('prev_sha') != prev or int(e.get('start', -1)) != prev_end:
            bad.append(f'chain at {i}')
        if int(e.get('end', 0)) - int(e.get('start', 0)) != int(e.get('bytes', -1)):
            bad.append(f'sizes at {i}')
        prev, prev_end = e.get('sha256', ''), int(e.get('end', prev_end))
    if errs is not None: errs.extend(bad)
    return not bad
def _sealed_parts(ents=None):
    # (path, logical_lo, size) for each sealed segment, then the live tail
    ents = _manifest_entries() if ents is None else ents
    parts = []
    for e in ents:
        try:
            parts.append((os.path.join(CLOG_SEGDIR, f"{int(e['i']):05d}.jsonl"), int(e['start']), int(e['bytes'])))
        except (KeyError, TypeError, ValueError):
            break   # malformed manifest entry: chain check will set manifest-bad; do not crash
    se = parts[-1][1] + parts[-1][2] if parts else 0
    live = os.path.getsize(CLOG) if os.path.exists(CLOG) else 0
    parts.append((CLOG, se, live))
    return parts, se
def _clog_logical_size(ents=None):
    parts, se = _sealed_parts(ents)
    return se + (os.path.getsize(CLOG) if os.path.exists(CLOG) else 0)
def _sealed_sizes_ok(ents):
    return _sealed_files_state(ents) is None
def _sealed_files_state(ents):
    # None if every sealed segment exists and has the manifest size; else a clog_seal_error code
    for e in ents:
        try:
            pth = os.path.join(CLOG_SEGDIR, f"{int(e['i']):05d}.jsonl"); nbytes = int(e['bytes'])
        except (KeyError, TypeError, ValueError):
            return 'manifest-bad'
        if not os.path.exists(pth): return 'segment-missing'
        if os.path.getsize(pth) != nbytes: return 'segment-size'
    return None
def _sealed_bodies_ok(ents):
    import hashlib as _hl
    for e in ents:
        p = os.path.join(CLOG_SEGDIR, f"{e['i']:05d}.jsonl")
        if not os.path.exists(p) or os.path.getsize(p) != int(e['bytes']): return False
        h = _hl.sha256()
        with open(p, 'rb') as f:
            for chunk in iter(lambda: f.read(8 << 20), b''): h.update(chunk)
        if h.hexdigest() != e['sha256']: return False
    return True
def _iter_clog_lines(start=0, ents=None):
    # yield (logical_offset, line_bytes) starting at the first line with offset >= start
    parts, _se = _sealed_parts(ents)
    for path, lo, sz in parts:
        if lo + sz <= start: continue
        if not path or not os.path.exists(path):
            continue
        file_off = max(0, start - lo)
        with open(path, 'rb') as f:
            if file_off:
                f.seek(file_off - 1)
                prev = f.read(1)
                logical = lo + file_off
                if prev != b'\n':   # start landed mid-line: drop the partial, then yield complete lines
                    rest = f.readline(); logical += len(rest)
            else:
                logical = lo
            for line in f:
                yield logical, line
                logical += len(line)
def _clog_truncate(c):
    # Never truncate a sealed segment. Only the live tail may be shortened to logical clog_bytes.
    se = _sealed_end()
    want = c['clog_bytes']
    if want < se:
        open(f'{H}/logs/t103.log', 'a').write(f'{now()} t109_logcompact refusing to truncate sealed prefix (want={want} sealed_end={se})\n')
        return False
    if not os.path.exists(CLOG):
        return want == se
    live_want = want - se
    if os.path.getsize(CLOG) > live_want:
        with open(CLOG, 'r+b') as f: f.truncate(live_want); f.flush(); os.fsync(f.fileno())
        open(f'{H}/logs/t103.log', 'a').write(f'{now()} t106 truncated commit log to {want} bytes (live tail {live_want})\n')
    return True
def save(c):
    # t106 B2 (re-audit): clog_bytes is NOT stamped here; the commit loop sets it to the offset just after the last COMMITTED entry
    tmp = CK + '.tmp'
    with open(tmp, 'w') as f: json.dump(c, f, indent=1); f.flush(); os.fsync(f.fileno())
    os.replace(tmp, CK)
def ledger(row):
    if str(row[8]) == 'PROVEN' and any(m in str(row[-1]) for m in _RH_MARK): raise RuntimeError(f't111 B2: refusing to write plain PROVEN row idx={row[0]} carrying an RH marker (nothing written)')
    if str(row[8]) == 'PROVEN_RH' and 'RH-ASSUMED' not in str(row[-1]): raise RuntimeError(f't111 B2: refusing PROVEN_RH row idx={row[0]} without the RH-ASSUMED tag (nothing written)')
    if str(row[8]) in ('PROVEN', 'PROVEN_RH') and any(m in str(row[-1]) for m in _NC_MARK):   # t106_nocond last line of defence: never write a conditional PROVEN row
        raise RuntimeError(f't106_nocond: refusing to write PROVEN row idx={row[0]} with OPEN-P marker in notes (nothing written)')
    new = not os.path.exists(LED)
    with open(LED, 'a') as f:
        if new: f.write(COLS + '\n')
        f.write(','.join(str(x) for x in row) + '\n'); f.flush(); os.fsync(f.fileno())
def nrows(fn):
    if not os.path.exists(fn): return 0
    with open(fn, 'rb') as f: return sum(1 for _ in f)
def _legacy_offsets(c):
    # t106 B2: checkpoint without ledger_rows/clog_bytes (legacy ck or older t106): the trusted prefix is the rows/entries with idx < next_idx,
    # in file order, up to the first one at or past next_idx (everything after was written after the checkpoint and will be redone).
    lr = 0
    if os.path.exists(LED):
        with open(LED, 'rb') as f:
            for l in f:
                x = l.split(b',', 1)[0]
                if x.isdigit() and int(x) >= c['next_idx']: break
                lr += 1
    cb = 0
    for off, l in _iter_clog_lines(0):
        try: ok = l.endswith(b'\n') and json.loads(l)['commit'] < c['next_idx']
        except Exception: ok = False
        if not ok: break
        cb = off + len(l)
    return lr, cb
def _clog_scan(c, start):
    # bytes from `start` that are complete entries with commit < next_idx (stops at the first entry that is not)
    cb = start
    for off, l in _iter_clog_lines(start):
        try: ok = l.endswith(b'\n') and json.loads(l)['commit'] < c['next_idx']
        except Exception: ok = False
        if not ok: break
        cb = off + len(l)
    return cb
def _clog_anchor(c, off):
    # off is the end of a complete committed entry: byte off-1 is '\n' and the line ending there parses with commit < next_idx (off=0: empty prefix)
    if off == 0: return True
    if _clog_logical_size() < off: return False
    # find the line that ends at off
    start = 0; line = None
    # walk back from off-1 to previous newline across parts
    parts, _se = _sealed_parts()
    # locate the part containing off-1
    target = off - 1
    path = lo = None
    for pth, plo, psz in parts:
        if plo <= target < plo + psz:
            path, lo = pth, plo; break
    if path is None or not os.path.exists(path): return False
    with open(path, 'rb') as f:
        f.seek(off - lo - 1)
        if f.read(1) != b'\n': return False
        k = off - lo - 1; start_rel = 0
        while k > 0:
            n = min(k, 1 << 20); f.seek(k - n); j = f.read(n).rfind(b'\n')
            if j >= 0: start_rel = k - n + j + 1; break
            k -= n
        # if no newline in this file before off, the line may start in an earlier part (only possible if a line crossed a seal, which we never write)
        f.seek(start_rel); line = f.read(off - lo - start_rel)
    try: return json.loads(line)['commit'] < c['next_idx']
    except Exception: return False
def _clog_sha(lo, hi, h=None):
    # t106g3: sha256 of commit-log bytes [lo, hi), continuing h if given; None if the log is shorter than hi.
    # t109_logcompact: the byte range is logical (sealed segments + live tail) when a manifest exists.
    import hashlib
    h = h or hashlib.sha256()
    if hi == 0: return h
    if _clog_logical_size() < hi: return None
    nleft = hi - lo
    if nleft < 0: return None
    parts, _se = _sealed_parts()
    for path, plo, psz in parts:
        a, b = max(lo, plo), min(hi, plo + psz)
        if a >= b: continue
        if not os.path.exists(path): return None
        with open(path, 'rb') as f:
            f.seek(a - plo); n = b - a
            while n > 0:
                buf = f.read(min(n, 8 << 20))
                if not buf: return None
                h.update(buf); n -= len(buf)
    return h
def _bgnice():   # t109_stream #3: background startup checks run at nice STARTUP_BG_NICE (per thread; Linux setpriority on the TID); 0 = unchanged
    n = int(os.environ.get('STARTUP_BG_NICE', '10'))
    if n > 0:
        try: import threading; os.setpriority(os.PRIO_PROCESS, threading.get_native_id(), n)
        except Exception: pass
def _sealed_prefix_check(v, want, cb, out):
    # Incremental check when a manifest exists: trust sealed running_sha (or re-hash bodies if VERIFY_FULL), hash only the live tail.
    import hashlib
    ents = _manifest_entries(); se = _sealed_end(ents); errs = []
    if not ents or not _manifest_chain_ok(ents, errs) or not _sealed_sizes_ok(ents):
        out['r'] = ('MISMATCH', None); out['e'] = 'manifest:' + ','.join(errs) if errs else 'manifest-bad'; return
    full = os.environ.get('VERIFY_FULL', '0') == '1'
    if full and not _sealed_bodies_ok(ents):
        out['r'] = ('MISMATCH', None); out['e'] = 'sealed-body'; return
    if v < se:
        out['r'] = ('MISMATCH', None); out['e'] = 'verified-inside-sealed'; return
    running = ents[-1]['running_sha']
    live_sha = None
    if v > se:
        hs = _clog_sha(se, v)
        if hs is None: out['r'] = ('MISMATCH', None); out['e'] = 'live-short'; return
        live_sha = hs.hexdigest()
    # accept the pre-seal prefix sha (it equals running_sha when v==se) or a later running_sha pin
    if want not in (running, None) and not (isinstance(want, str) and (want == running or want.startswith('sealed:'))):
        # first start after seal: want is the old sha256([0,v)); that equals running when v==se
        if not (v == se and want == running):
            # live-extended prefix: we do not re-hash sealed bytes; require the pin to be running_sha (set on the previous sealed start)
            if v > se and want == running:
                pass
            else:
                out['r'] = ('MISMATCH', None); out['e'] = 'prefix-pin'; return
    # extend over [v, cb)
    new_live = live_sha
    if cb > v:
        if v < se: out['r'] = ('MISMATCH', None); return
        hs2 = _clog_sha(se, cb)
        if hs2 is None: out['r'] = ('MISMATCH', None); out['e'] = 'live-extend'; return
        new_live = hs2.hexdigest()
    elif v == se:
        new_live = hashlib.sha256().hexdigest() if (cb == se) else live_sha
    out['r'] = ('ok', running)
    out['live_sha'] = new_live
    if os.path.exists(CLOG_MANIFEST):
        import hashlib as _hl
        out['manifest_sha'] = _hl.sha256(open(CLOG_MANIFEST, 'rb').read()).hexdigest()
def _clog_bg(v, want, cb, out):
    # t109_stream #3 (Nathan A. Meeks & Grok): the t106g3 prefix check, moved off the serial start: sha256 of [0, v) == the saved sha, then continued over
    # [v, cb) -> the new prefix sha. Same bytes, same compare; main() applies the verdict before the FIRST commit (_bg_gate), never after.
    # t109_logcompact: if a manifest is present, check the chain and hash only the live tail (do not re-hash sealed segments unless VERIFY_FULL=1).
    _bgnice(); t_ = time.time()
    try:
        if _manifest_entries():
            _sealed_prefix_check(v, want, cb, out)
        else:
            hs = _clog_sha(0, v)
            if hs is None or hs.hexdigest() != want: out['r'] = ('MISMATCH', None)
            else:
                hs = _clog_sha(v, cb, hs); out['r'] = ('ok', hs.hexdigest() if hs is not None else None)
    except Exception as e: out['r'] = ('MISMATCH', None); out['e'] = f'{type(e).__name__}: {e}'
    out['sec'] = time.time() - t_
def t103_restart(c, bg=False):
    if 'ledger_rows' not in c or 'clog_bytes' not in c:
        lr, cb = _legacy_offsets(c); c['ledger_rows'] = c.get('ledger_rows') if isinstance(c.get('ledger_rows'), int) else lr; c['clog_bytes'] = cb   # stored clog_bytes of a legacy ck is untrusted (old save() stamped file size)
        open(f'{H}/logs/t103.log', 'a').write(f'{now()} t106 legacy checkpoint: trusted ledger_rows={c["ledger_rows"]} clog_bytes={c["clog_bytes"]}\n')
    # t106 B2: drop commit-log entries written after the last checkpoint (they will be redone)
    # t106g2 (Nathan A. Meeks & Grok; Audit PRUNE #1): same rule, incremental. Bytes [0, clog_verified) were proven at an earlier start to be complete
    # entries with commit < next_idx(then) <= next_idx(now) (next_idx never decreases); the driver only appends to the log and truncates it to
    # clog_bytes >= clog_verified, so that prefix still satisfies the rule. Only the tail [clog_verified, ...) is parsed, after an anchor check.
    # Full scan (the old behaviour) when: no clog_verified yet, anchor check fails, previous run not clean, >24 h since the last full scan, VERIFY_FULL=1.
    # The ledger pass of _legacy_offsets was unused here (only [1] was taken) and is gone.
    # t109_logcompact: load the manifest first (fail-closed). A non-JSON line or a JSON-ok entry missing required keys
    # (including `end`) is manifest-bad — never an uncaught JSONDecodeError / KeyError (Audit non-blocking 1).
    ents, load_err = _manifest_load()
    sealed = os.path.exists(CLOG_MANIFEST)
    seal_err = load_err
    if seal_err:
        c['clog_seal_error'] = seal_err
        open(f'{H}/logs/t103.log', 'a').write(f'{now()} t109_logcompact CORRUPT sealed segment detected ({seal_err}); sealed bytes not truncated; fail-closed\n')
        v = c.get('clog_verified'); fullc = True; hs = None; pinfo = seal_err
    else:
        v = c.get('clog_verified'); fullc = (c.get('clean') is not True or time.time() - c.get('last_full_clog', 0) > 86400 or os.environ.get('VERIFY_FULL', '0') == '1'
                                         or not isinstance(v, int) or not 0 <= v <= c['clog_bytes'] or not _clog_anchor(c, v))
        hs = None; pinfo = 'n/a'
    # t106g3 (Nathan A. Meeks & Grok; Audit t106g2 (3)): every incremental start re-hashes the whole verified prefix [0, v) (~1.4 s on the live
    # 1.9 GB log) and compares it with the sha256 saved when that prefix was proven; missing or different -> full scan (t106g strength per start).
    # t109_stream #3: bg=True (STARTUP_BG=1) and an incremental start with a saved prefix sha -> the re-hash of [0, v) runs in a background thread
    # (_clog_bg) after the pools are forked; this start keeps the OLD (clog_verified, clog_prefix_sha) until main() has the verdict, before any commit.
    # MISMATCH there -> the full scan from 0 + truncation + new sha below run at that point (same final state as here; still before any commit).
    # t109_logcompact: a present manifest is an incremental fast path: the sealed prefix is checked via the chain (and bodies iff fullc / VERIFY_FULL).
    if sealed and not seal_err:
        errs = []
        st = _sealed_files_state(ents)
        if not _manifest_chain_ok(ents, errs):
            fullc = True; seal_err = 'manifest-bad'; pinfo = 'manifest-bad'
        elif st is not None:
            fullc = True; seal_err = st; pinfo = st
        elif fullc or os.environ.get('VERIFY_FULL', '0') == '1':
            if not _sealed_bodies_ok(ents):
                seal_err = 'sealed-body-mismatch'
                pinfo = 'CORRUPT'
        if seal_err:
            c['clog_seal_error'] = seal_err
            open(f'{H}/logs/t103.log', 'a').write(f'{now()} t109_logcompact CORRUPT sealed segment detected ({seal_err}); sealed bytes not truncated; fail-closed\n')
            # do not scan/truncate sealed data; live tail may still be scanned below
    defer = bg and not fullc and isinstance(c.get('clog_prefix_sha'), str)
    if defer: pinfo = 'deferred(bg)'
    elif not fullc:
        if sealed:
            out_ = {}; _sealed_prefix_check(v, c.get('clog_prefix_sha'), c['clog_bytes'], out_)
            if out_.get('r', ('MISMATCH',))[0] == 'ok':
                pinfo = 'ok-sealed'; hs = None
                if out_.get('live_sha') is not None: c['clog_live_sha'] = out_['live_sha']
                if out_.get('manifest_sha'): c['clog_manifest_sha'] = out_['manifest_sha']
            else:
                fullc = True; pinfo = 'MISMATCH'
        else:
            hs = _clog_sha(0, v)
            if not isinstance(c.get('clog_prefix_sha'), str): fullc = True; pinfo = 'missing'
            elif hs is None or hs.hexdigest() != c['clog_prefix_sha']: fullc = True; pinfo = 'MISMATCH'
            else: pinfo = 'ok'
    cb = _clog_scan(c, 0 if (fullc and not sealed) else (v if not (fullc and sealed) else _sealed_end(ents)))
    # sealed + any seal error: do not change sealed_end trust; scan only the live tail (start at sealed_end)
    if sealed and seal_err:
        cb = max(cb, _sealed_end(ents))
        c['clog_bytes'] = min(c['clog_bytes'], cb) if cb >= _sealed_end(ents) else c['clog_bytes']
    else:
        if fullc: c['last_full_clog'] = time.time()
        c['clog_bytes'] = min(c['clog_bytes'], cb)   # never trust past the prefix of entries with commit < next_idx
    open(f'{H}/logs/t103.log', 'a').write(f'{now()} t106g3 commit-log check {"full" if fullc else "incremental"} from={0 if fullc else v} prefix_sha={pinfo} trusted={c["clog_bytes"]}' + (f' sealed_end={_sealed_end(ents)}' if sealed else '') + (' CORRUPT' if seal_err else '') + '\n')
    if not seal_err:
        _clog_truncate(c)
    pend_ = None
    if seal_err:
        c['clog_seal_error'] = seal_err
        # leave clog_verified / prefix sha unchanged so a later verify still sees the mismatch; do not truncate sealed
        pend_ = None
    elif defer: pend_ = dict(v=v, want=c['clog_prefix_sha'], cb=c['clog_bytes'])   # t109_stream #3: verdict pending; old (clog_verified, sha) kept meanwhile
    else:
        c['clog_verified'] = c['clog_bytes']   # t106g2: proven prefix (saved by main() right after t103_restart)
        if sealed:
            se = _sealed_end(ents)
            c['clog_prefix_sha'] = ents[-1].get('running_sha') if ents else None
            hs_live = _clog_sha(se, c['clog_bytes']) if c['clog_bytes'] > se else None
            import hashlib as _hl
            c['clog_live_sha'] = hs_live.hexdigest() if hs_live is not None else (_hl.sha256().hexdigest() if c['clog_bytes'] == se else None)
            if os.path.exists(CLOG_MANIFEST):
                c['clog_manifest_sha'] = _hl.sha256(open(CLOG_MANIFEST, 'rb').read()).hexdigest()
        else:
            hs = _clog_sha(v, c['clog_bytes'], hs) if not fullc else _clog_sha(0, c['clog_bytes'])   # t106g3: sha256 of [0, clog_verified), saved with it
            c['clog_prefix_sha'] = hs.hexdigest() if hs is not None else None   # (None only if the log vanished/shrank under us -> next start is full)
    # t103: ledger rows past the checkpoint's ledger_rows belong to windows the checkpoint has not committed (crash between saves);
    # they will be redone, so cut them (kept in ledger.csv.t103cut). Sweep committed raw .txt -> xz.
    n = nrows(LED)
    if n > c['ledger_rows']:
        with open(LED, 'rb') as f: keep = b''.join(l for _, l in zip(range(c['ledger_rows']), f))
        open(LED + '.t103cut', 'ab').write(open(LED, 'rb').read()[len(keep):])
        if c['ledger_rows'] <= 1: os.remove(LED); c['ledger_rows'] = 0   # header-only/empty -> fresh file (header rewritten by ledger())
        else:
            with open(LED, 'r+b') as f: f.truncate(len(keep)); f.flush(); os.fsync(f.fileno())
        open(f'{H}/logs/t103.log', 'a').write(f'{now()} truncated ledger {n}->{c["ledger_rows"]} rows (cut rows kept in ledger.csv.t103cut)\n')
    import glob
    for t_ in glob.glob(f'{H}/brackets/w*_T*.txt.tmp*'): os.remove(t_)   # t106 (f): stray temp files of an interrupted atomic write
    raw = [f for f in glob.glob(f'{H}/brackets/w*_T*.txt') if int(os.path.basename(f)[1:8]) < c['next_idx']]   # (t112: compressed by _COMP_CMD)
    for k in range(0, len(raw), 200):
        r = subprocess.run(['taskset', '-c', XZCPUS, 'nice'] + _COMP_CMD + raw[k:k + 200])
        if r.returncode: open(f'{H}/logs/xz.log', 'a').write(f'{now()} sweep xz rc={r.returncode} files={len(raw[k:k+200])}\n')
    return pend_
def _clog_full_now(c):
    # t109_stream #3: the t106g3 MISMATCH branch, run at the gate (before any commit): full scan from 0, truncate, prefix = [0, clog_bytes)
    # t109_logcompact: never truncate sealed segments; a sealed-body mismatch is recorded and left for verify / the operator.
    ents, load_err = _manifest_load()
    if load_err:
        c['clog_seal_error'] = load_err
        open(f'{H}/logs/t103.log', 'a').write(f'{now()} t109_logcompact CORRUPT sealed segment (bg verdict, {load_err}); sealed bytes not truncated\n')
        return
    if ents and not _sealed_bodies_ok(ents):
        c['clog_seal_error'] = 'sealed-body-mismatch'
        open(f'{H}/logs/t103.log', 'a').write(f'{now()} t109_logcompact CORRUPT sealed segment (bg verdict); sealed bytes not truncated\n')
        se = _sealed_end(ents); cb = _clog_scan(c, se); c['clog_bytes'] = min(c['clog_bytes'], cb) if cb >= se else c['clog_bytes']
        _clog_truncate(c); return
    cb = _clog_scan(c, 0 if not ents else _sealed_end(ents)); c['last_full_clog'] = time.time(); c['clog_bytes'] = min(c['clog_bytes'], cb)
    open(f'{H}/logs/t103.log', 'a').write(f'{now()} t106g3 commit-log check full from={"0" if not ents else "sealed_end"} prefix_sha=MISMATCH trusted={c["clog_bytes"]} (t109 bg verdict)\n')
    _clog_truncate(c)
    c['clog_verified'] = c['clog_bytes']
    if ents:
        se = _sealed_end(ents); c['clog_prefix_sha'] = ents[-1]['running_sha']
        import hashlib as _hl
        hs_live = _clog_sha(se, c['clog_bytes']) if c['clog_bytes'] > se else None
        c['clog_live_sha'] = hs_live.hexdigest() if hs_live is not None else _hl.sha256().hexdigest()
        if os.path.exists(CLOG_MANIFEST):
            c['clog_manifest_sha'] = _hl.sha256(open(CLOG_MANIFEST, 'rb').read()).hexdigest()
    else:
        hs = _clog_sha(0, c['clog_bytes']); c['clog_prefix_sha'] = hs.hexdigest() if hs is not None else None
import hashlib, re
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(gates.__file__)), 'spotcheck')); import indgates as _indg
from decimal import Decimal as _D, getcontext as _gc; _gc().prec = 60
PRM, PRMH, JRN = dict(anticipate.PARAMS0), '', None
# t112 X1 (Nathan A. Meeks & Grok): the zd bracket text was read three times per window (line count, ovB over all ~44k lines, read for the sha). Now: count newlines on the
# bytes, ovB stops at the first bracket end > A+OVL (zd is sorted by construction: fftzi ZDUMP order, sorted() in gates; a last-line guard falls back to the full count if not),
# and the commit stage reads the file once for ovB and the write. X1=0 -> the original three text passes.
def _zdread(fn): return open(fn, 'rb').read() if os.environ.get('X1', '1') == '1' else None
def _nlines(fn):
    if os.environ.get('X1', '1') != '1':
        with open(fn) as f: return sum(1 for _ in f)
    d = open(fn, 'rb').read(); return d.count(b'\n') + (1 if d and not d.endswith(b'\n') else 0)
def _ovb(fn, thr, data):
    if data is None: return sum(1 for l in open(fn) if float(l.split()[1]) <= thr)
    pos = 0; n = len(data); c = 0; broke = False
    while pos < n:
        e = data.find(b'\n', pos); e = n if e < 0 else e
        if float(data[pos:e].split()[1]) <= thr: c += 1
        else: broke = True; break
        pos = e + 1
    if broke:   # sortedness guard (cheap): the LAST line's end must also be > thr, else count everything (original semantics)
        ls = data.rstrip(b'\n'); lb = float(ls[ls.rfind(b'\n') + 1:].split()[1])
        if lb <= thr: return sum(1 for l in data.decode().splitlines() if float(l.split()[1]) <= thr)
    return c
def atomic_write(fn, data):
    # t106 (f): temp file in the same dir, fsync, rename, fsync the dir -> a reader/crash sees the old file or the complete new one, never a torn file
    d = os.path.dirname(fn); tmp = f'{fn}.tmp{os.getpid()}'
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o644)
    try:
        mv = memoryview(data)
        while mv: n = os.write(fd, mv); mv = mv[n:]
        os.fsync(fd)
    finally: os.close(fd)
    os.replace(tmp, fn); dfd = os.open(d, os.O_RDONLY | os.O_DIRECTORY)
    try: os.fsync(dfd)
    finally: os.close(dfd)
def brackets_sha_of(fn):
    # sha256 of the (uncompressed) bracket file; .xz / .gz (t112) is decompressed. None if absent. A raw file wins; if both .gz and .xz exist (redone window) the newer one is used.
    import lzma, gzip
    if os.path.exists(fn): cand = [(fn, open)]
    else:
        cand = sorted(((p, op) for p, op in ((fn + '.xz', lzma.open), (fn + '.gz', gzip.open)) if os.path.exists(p)), key=lambda t: -os.stat(t[0]).st_mtime_ns)
    for p, op in cand[:1]:
        h = hashlib.sha256()
        with op(p, 'rb') as f:
            for b in iter(lambda: f.read(1 << 20), b''): h.update(b)
        return h.hexdigest()
    return None
def _is_sha(x): return len(x) == 64 and all(ch in '0123456789abcdef' for ch in x)
# t106_nocond2 (Nathan A. Meeks & Grok; Nathan's order to delete published local brackets 0-437451, keep.tsv kept): a published window whose bracket
# file is ABSENT is verified against the frozen published manifest (release BRACKETS_SHA256.tsv, column ledger_raw_sha256) instead of the file. The
# manifest bytes are hash-pinned here; pin mismatch / missing manifest / idx or T not in it / sha not an exact match -> the row stays bad (HALT rc 3 as
# before). A present file is always hashed as before. idx > PUB_HI: unchanged.
PUB_HI = 695793   # publish_w695793 (r3): extends the absent-file manifest path to release 3
PUB_MANIFESTS = (   # (file name, pinned sha256 of the file bytes, first idx, last idx); = GitHub assets (release 1 repo data/ + tar member; release 2 asset)
    ('r1_BRACKETS_SHA256.tsv', '5465733aa0460b2b41392f853082fc82e227cf4dbf3c1f72e984d925db243275', 0, 165467),
    ('r2_BRACKETS_SHA256.tsv', 'd80578bdf1ec26d6e3752318da2a0c865e2c009e74542c6e1602f18e16bd928b', 165468, 437451),
    ('r3_BRACKETS_SHA256.tsv', '475cf5832f4186c60d569d6ba2e48c7755aa14ede5dc4e48dfa983030c492915', 437452, 695793))
PUB_DIR = os.environ.get('PUB_MANIFEST_DIR', f'{H}/published_manifests')
_PUB = None   # (dict idx -> (T, ledger_raw_sha256), error or '')
def _pub_load():
    global _PUB
    if _PUB is not None: return _PUB
    M = {}; err = ''
    try:
        for name, pin, i0, i1 in PUB_MANIFESTS:
            fn = os.path.join(PUB_DIR, name)
            if not os.path.isfile(fn): raise ValueError(f'{name} missing')
            data = open(fn, 'rb').read()
            if hashlib.sha256(data).hexdigest() != pin: raise ValueError(f'{name} sha256 != pin {pin[:12]}')
            L_ = data.decode().split('\n')
            if L_[0] != 'path\tbytes\tcompressed_sha256\tledger_raw_sha256\tbrackets' or L_[-1] != '': raise ValueError(f'{name} bad format')
            got = set()
            for l in L_[1:-1]:
                p, _b, _c, rs, _n = l.split('\t'); m = re.fullmatch(r'brackets/w(\d{7})_T(\d+)\.txt\.xz', p)
                if not m or int(m[1]) in M or not i0 <= int(m[1]) <= i1: raise ValueError(f'{name} bad row {p}')
                M[int(m[1])] = (int(m[2]), rs); got.add(int(m[1]))
            if len(got) != i1 - i0 + 1: raise ValueError(f'{name} rows {len(got)} != {i1 - i0 + 1}')
    except Exception as e: M = {}; err = f'{type(e).__name__}: {e}'
    _PUB = (M, err); return _PUB
def _pub_ok(i, T, want):
    # True only if idx is published, the manifests load with their pins, and manifest (T, ledger_raw_sha256) == (ledger T, ledger brackets_sha) exactly
    if not 0 <= i <= PUB_HI: return False
    M, err = _pub_load(); r = M.get(i)
    return not err and r is not None and r[0] == T and _is_sha(r[1]) and r[1] == want
PUBV = dict(n=0, err='')
def verify_brackets(c, last_k=int(os.environ.get('VERIFY_LAST', '64')), full=False, sample=int(os.environ.get('VERIFY_SAMPLE', '64')), bgn=False):
    # t106b (Nathan A. Meeks & Grok; Audit speed REPORT): incremental (e) check. Checked: every row at/after c['verified_rows'] (rows committed since
    # the last clean verification), every still-uncompressed .txt, the last last_k rows, and a random sample of older rows. full=True: every row.
    # Returns (mismatches, rows_checked, total_sha_rows). Old rows without a sha are accepted (unchanged).
    if not os.path.exists(LED): return [], 0, 0
    rows = []; vr = c.get('verified_rows', 0) if not full else 0; n = 0
    with open(LED) as f:
        for l in f:
            n += 1; x = l.rstrip('\n').split(',')
            if x[0].isdigit() and len(x) > 18 and x[8] in ('PROVEN', 'PROVEN_RH') and _is_sha(x[17]) and int(x[0]) < c['next_idx']: rows.append((n, int(x[0]), int(x[1]), x[17]))
    old = [k for k, r in enumerate(rows) if r[0] <= vr and k < len(rows) - last_k]
    samp = set()
    if not full and old:   # t106b (Audit nit): rotating sample, cursor persisted in the checkpoint (every old row checked once per len(old)/sample restarts)
        cur = c.get('verify_cursor', 0) % len(old); samp = {old[(cur + q) % len(old)] for q in range(min(sample, len(old)))}; c['verify_cursor'] = (cur + sample) % len(old)
    bad = []; seen = set(); m = 0; todo = []; npub = 0; PUBV['err'] = ''
    # t112 X5: one scandir of brackets/ replaces one os.path.exists per old ledger row (2.6 s of syscalls per start on 775k rows); same set of still-uncompressed .txt files. X5=0 -> exists().
    _raw = None
    if os.environ.get('X5', '1') == '1':
        try: _raw = {e.name for e in os.scandir(f'{H}/brackets') if e.name.endswith('.txt')}
        except OSError: _raw = None
    for k, (ln, i, T, want) in enumerate(rows):
        fn = f'{H}/brackets/w{i:07d}_T{T}.txt'
        if not (full or ln > vr or k >= len(rows) - last_k or k in samp or ((os.path.basename(fn) in _raw) if _raw is not None else os.path.exists(fn))) or (i, T) in seen: continue
        seen.add((i, T)); todo.append((i, want, fn, T)); m += 1
    # t106g (Nathan A. Meeks & Grok): same files, same order, same comparison; sha/xz in VERIFY_THREADS threads (hashlib + lzma release the GIL)
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(max(1, int(os.environ.get('VERIFY_THREADS', '8'))), **({'initializer': _bgnice} if bgn else {})) as vx:   # t109 #3: bgn = background start
        for (i, want, fn, T), got in zip(todo, vx.map(brackets_sha_of, [t_[2] for t_ in todo])):
            if got is None and i <= PUB_HI:   # t106_nocond2: ABSENT published file -> pinned manifest, exact sha match only
                if _pub_ok(i, T, want): npub += 1; continue
                PUBV['err'] = _pub_load()[1] or PUBV['err']
            if got != want: bad.append((i, want, got))
    PUBV['n'] = npub
    return bad, m, len(rows)
class _R:
    def __init__(s, rc, out, err): s.returncode, s.stdout, s.stderr, s.args = rc, out, err, ['v9direct']
def _g6(x):   # awk 'print a+b' (OFMT %.6g)
    return '%.6g' % x
def v9direct(T, P, B, env, binp=None):
    """t106c (Nathan A. Meeks & Grok; Audit v9_vs_t106b #4): v9run.sh ported to Python, same ladder, same fftzi_v9 argv, same stdout/stderr/rc
    contract; no bash/grep/awk/sed spawns. Ladder is search-only; only a PROVEN fftzi_v9 result is accepted (unchanged)."""
    T, P, B = int(T), int(P), int(B); need = (12 * (B + 140) + 9) // 10; spent = 0.0; err = []; o = ''
    e = dict(env); e.setdefault('AHCACHE', os.path.join(os.path.dirname(V9BIN), 'ahcache.bin')); cpu = e.get('CPU', '7')
    def run(dl, Pn):
        nonlocal spent, o
        r = subprocess.run(['taskset', '-c', cpu, binp or V9BIN, str(T), dl, str(Pn), '80', str(B), '60', '/dev/null', 'dbl'], env=e, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True)
        o = r.stdout.rstrip('\n'); m = re.search(r'"sec_total":([0-9.]*)', o); spent = float(_g6(spent + float(m.group(1) if m and m.group(1) else 0)))
        if '"status":"PROVEN"' in o:
            return _R(0, '\n'.join(re.sub(r'}$', f',"v9_delta":{dl},"v9_P":{Pn},"sec_all_attempts":{_g6(spent)}}}', l) for l in o.split('\n')) + '\n', ''.join(err))
        err.append(f'v9run: T={T} delta={dl} P={Pn} not proven, escalate\n'); return None
    def grow(Pn, dl):
        while Pn * float(dl) < need: Pn *= 2
        return Pn
    r = run('0.24', P)
    if r: return r
    if e.get('V9_FIRST_ONLY', '0') == '1': return _R(1, o + '\n', ''.join(err))
    Pg = grow(P, '0.24')
    if Pg != P:
        r = run('0.24', Pg)
        if r: return r
    for dl in ('0.2', '0.16', '0.12'):
        r = run(dl, grow(P, dl))
        if r: return r
    return _R(1, o + '\n', ''.join(err))
def V9CALL(T, P, B, env, binp=None):   # t106g2: v9run.sh wrapper path removed (live V9DIRECT=1 since t106c); same ladder, same fftzi_v9 argv
    return v9direct(T, P, B, env, binp)   # t109_stream: binp = fftzi_v9z for the ZDIPS attempt 1 only (None = V9BIN)
def _zsha(fn):
    with open(fn, 'rb') as g: return hashlib.sha256(g.read()).hexdigest()
def _f3(ok, what):   # F3 (Audit t106h B1): a referee FAIL while the gate pool is lost is not a verdict -> crash path (rc 5), never FAILED.md
    sp = gates.SHARED_POOL
    if not ok and sp is not None and getattr(sp, 'lost', None) is not None:
        raise gates.PoolLost(f'{what}: referee FAIL with gate pool lost ({sp.lost}); not a verdict, nothing committed (rc 5, retry at a new batch)')
def _t104(i, T, lo, hi, zd, nbr, found, what):
    """the existing t104/t106e rung: whole-window G-Turing+G-RS referee, N from G-Turing (never v9), accepted only if G-Turing count == brackets == found."""
    zs0 = _zsha(zd)   # F1: sha of the bytes the referee is about to read (a later change of the .z voids the reuse)
    tok, tlog = gates.ind_gate(H, i, T, lo, hi, zd, None, None, 'turing_end_unpinned'); _f3(tok, what)
    tN = [x for x in tlog['steps'] if x.get('gate') == 'G-Turing']
    if tok and tN and tN[-1]['Na'][0] is not None and tN[-1]['Nb'][0] is not None and tN[-1]['Nb'][0] - tN[-1]['Na'][0] == nbr == found:
        return tN[-1]['Na'][0], tN[-1]['Nb'][0], (zs0, tlog)
    return None, None, None
class _Decline(Exception): pass   # t109_stream: the streamlined attempt did not end fully PROVEN -> the unchanged t108 window runs
def _stream_cfg(env):
    """t109_stream (Nathan A. Meeks & Grok; STREAM.md §4.1/§4.2): (MAXR cap for attempt 1 or None, ZDIPS export on). MAXR_ATT1 default 4; >= 20 (the
    fftzi default) or empty/invalid -> no cap (kill switch MAXR_ATT1=20). ZDIPS_ATT1 default 1; 0 or fftzi_v9z missing/sha != V9ZSHA -> off. Both off -> t108 window."""
    m = str(env.get('MAXR_ATT1', '4')).strip()
    try: m = str(int(m)) if 0 < int(m) < 20 else None
    except ValueError: m = None
    return m, (env.get('ZDIPS_ATT1', '1') == '1' and _v9z_pinned())
def _rh_rescue(T, i, zd, env):
    """t111 B2: RH-ASSUMED last resort (see header). Called only from main(), only for a window whose unconditional routes ALL failed (FAILED.md next).
    Runs fftzi_rh (RHCONCAV, no PAIRSEEK) on attempt 1; None = not applicable / not resolved (caller writes FAILED.md as before).
    Raises RHOvercount / RHRefereeFail after recording the contradiction in FAILED.md (hard failures, rc 5)."""
    if env.get('RH_LAST', '0') != '1' or env.get('RHCONCAV', '1') != '1' or not _pinned(V9RBIN, V9RSHA): return None   # t113_prov_harden: RH_LAST default '0' (opt-in only)
    os.makedirs(f'{H}/scratch/zdips', exist_ok=True)
    rhp = f'{H}/scratch/zdips/w{i:07d}_{os.getpid()}.rhp'; zr = zd + '.rh'; s0 = time.time()
    e = dict(env, ZDUMP=zr, V9_FIRST_ONLY='1', MAXR='4', RHCONCAV='1', RHPAIRS=rhp); e.pop('PAIRSEEK', None); e.pop('ZDIPS', None)
    try:
        p = V9CALL(T, P, B, e, V9RBIN)
        try: d1 = json.loads(p.stdout.strip().splitlines()[-1])
        except Exception: d1 = {}
        def _hard(msg):
            with open(FAIL, 'a') as f: f.write(f'# OPEN FAILURE {now()} [RH CONTRADICTION]\n{msg}\nrh_concav last-resort result is NOT committed; checkpoint left at this window; rc 5 crash path.\n\n')
            return msg
        if d1.get('status') == 'ERROR_rh_overcount':
            raise RHOvercount(_hard(f'idx={i} T={T}: dip-lemma lower count above the Turing upper bound (found {d1.get("found")} + 2*{d1.get("rh_pairs")} > {d1.get("max_possible")}): contradicts RH or the code; stop and investigate'))
        if d1.get('status') != 'PROVEN_RHCONCAV' or p.returncode == 0: return None
        try: prs = [tuple(l.split()[:3]) for l in open(rhp)]; br1 = [tuple(l.split()[:2]) for l in open(zr)]
        except (OSError, ValueError, IndexError): return None
        Na, Nb = int(d1['Na_lower']), int(d1['Nb_upper']); f0 = int(d1['found'])
        rok, rlog = gates.rh_concav_referee(T, A, B, prs, [tuple(map(float, x)) for x in br1])
        gates.glog(H, gate='rh_concav', idx=i, T=T, result=rlog.get('result'), pairs=len(prs), sec=rlog.get('sec'), res=rlog.get('res'), last_resort=True)
        if rlog.get('result') == 'FAIL': raise RHRefereeFail(_hard(f'idx={i} T={T}: rh_concav referee FAIL {rlog.get("why", "")} res={rlog.get("res")}'))
        if not (rok and len(br1) == f0 and f0 + 2 * len(prs) == Nb - Na and Na > 0 and prs): return None
        lines = [(float(a_), float(b_), f'{a_} {b_}\n') for a_, b_ in br1]   # a pair = TWO bracket lines (a c) so line-count consumers see 2 zeros; kept sorted by (lo, hi)
        for a_, u_, c_ in prs: lines += [(float(a_), float(c_), f'{a_} {c_} rh_concav_pair 1of2\n'), (float(a_), float(c_), f'{a_} {c_} rh_concav_pair 2of2\n')]
        lines.sort(key=lambda x: (x[0], x[1], x[2]))
        with open(zd, 'w') as g: g.writelines(x[2] for x in lines)
        found = f0 + 2 * len(prs)
        d1.update(found=found, status='PROVEN_RH', rh_concav=len(prs))
        return dict(st='PROVEN_RH', found=found, Na=Na, Nb=Nb, tur=Nb - Na, nbr=found, d=d1, rlog=rlog, npairs=len(prs), sec=round(time.time() - s0, 2),
                    p=subprocess.CompletedProcess(p.args, 0, stdout=json.dumps(d1) + '\n', stderr=p.stderr),
                    note=f"RH-ASSUMED:rh_concav dip lemma (RHCONCAV.md) last resort after all unconditional routes failed; pairs={len(prs)} (2 bracket lines each, tag rh_concav_pair); referee=RESOLVED(Arb a,b,c) {rlog.get('sec')}s; counted in proven total per Nathan; RH via Alpoge Lean proof, external, not checked by this pipeline")
    finally:
        for fn_ in (rhp, zr):
            if os.path.exists(fn_): os.remove(fn_)
def window(T, i, env):
    """t109_stream (Nathan A. Meeks & Grok): SEARCH-ONLY speed path, then the unchanged t108 window. The streamlined attempt (attempt 1 capped at
    MAXR_ATT1 refine rounds, pair_cert candidates from attempt 1's ZDIPS dip list) is kept ONLY if the window ends PROVEN with the same acceptance
    as t108 (attempt 1 PROVEN, or a Lemma H pair certificate + Lemma CP + pc_chunk/check_block + the independent close_pair_chunk referee RESOLVED).
    Any other outcome (attempt 1 short by other than 2 with all found certified, no certificate, referee not RESOLVED) raises _Decline and the
    whole t108 window runs from scratch (uncapped attempt 1, 0.02-dump pair_cert, B0 route, close_pair, ladder, MAXR=200, t104/t106e). So a window
    t108 proves is always proven, and every t108 failure path is reached exactly as before; the streamlined path can only make proofs faster."""
    s0 = time.time(); c0h = gates.c0_gate(H, i, T, A, B); m1, zon = _stream_cfg(env)
    if m1 is not None or zon:
        zf = None
        if zon: os.makedirs(f'{H}/scratch/zdips', exist_ok=True); zf = f'{H}/scratch/zdips/w{i:07d}_{os.getpid()}.bin'
        try: return _window(T, i, env, (m1, zf), c0h, s0)
        except _Decline as e: gates.glog(H, gate='stream', idx=i, T=T, result='declined -> t108 window', why=str(e), maxr_att1=m1, zdips=zf is not None)
        except (OSError, ValueError) as e:   # Audit F2: missing/truncated ZDIPS must not become batch rc 5
            if not (zf and ('ZDIPS' in str(e) or 'zdips' in str(e).lower() or zf in str(e))): raise
            gates.glog(H, gate='stream', idx=i, T=T, result='declined -> t108 window', why=f'zdips_unreadable: {type(e).__name__}: {e}', maxr_att1=m1, zdips=True)
        finally:
            if zf and os.path.exists(zf): os.remove(zf)
    return _window(T, i, env, None, c0h, s0)
def _window(T, i, env, SM=None, c0h=None, s0=None):
    """[t98] one window: all work independent of the previous window (Nathan A. Meeks & Grok). t109_stream: SM=(maxr_att1, zdips file) or None (= t108)."""
    lo, hi = T + A, T + B; info = None
    braw = f'{H}/brackets/w{i:07d}_T{T}.txt'
    hdr_line = (f'# [NUM] candidate, unrefereed. Certified sign-change brackets of Z(t), t = {T} + u; window [{lo}, {hi}]; v9p (v9 + C0 removable-singularity fix); Nathan A. Meeks & Grok\n')   # t106 (f): header kept in memory; file written atomically at commit
    zd = braw + '.z'; s = s0 if s0 is not None else time.time(); notes = []
    if (gates.c0_gate(H, i, T, A, B) if c0h is None else c0h): notes.append('HEUR-gate:C0_cut(Dedekind cut, Nathan A. Meeks)')
    # cheap N-step pre-check: does [T, T+B+Lw] cross t_N = 2pi(N+1)^2?  v9p handles it in-path (NSTEP_FIX.md); log it and
    # fail fast (no MAXR rung) if such a window still fails, since that would mean the N-step path itself is broken.
    Nw = math.isqrt(int(T / (2 * math.pi))); tN = 2 * math.pi * (Nw + 1) ** 2; nstep = T <= tN <= T + B + 60 + 1
    if nstep: open(f'{H}/logs/nstep.log', 'a').write(f'{now()} idx={i} T={T} crosses t_N={tN:.1f} (N {Nw}->{Nw+1})\n')
    if nstep: gates.nstep_gate(H, i, T, A, B, Nw, tN)
    fast = os.environ.get('GATE_FASTCP', '1') == '1' and not nstep
    if not fast: SM = None   # t109_stream: N-step / no-fastpath windows run the t108 window unchanged
    wbin = V9BIN   # t113_prov_harden: fftzi binary whose attempt-1 / ladder run produced this window's zd (provenance only; logged in commit_t106.jsonl)
    if SM is None: p = V9CALL(T, P, B, dict(env, ZDUMP=zd, **({'V9_FIRST_ONLY': '1'} if fast else {})))
    else:   # t109_stream #1/#2 (search-only): attempt 1 with refine rounds capped at MAXR_ATT1 and/or the ZDIPS dip-list export (fftzi_v9z)
        PS = env.get('PAIRSEEK', '1') == '1' and _pinned(V9ABIN, V9ASHA); psf = f'{H}/scratch/zdips/w{i:07d}_{os.getpid()}.ps' if PS else None
        if PS: os.makedirs(f'{H}/scratch/zdips', exist_ok=True)
        wbin = V9ABIN if PS else (V9ZBIN if SM[1] else V9BIN)
        p = V9CALL(T, P, B, dict(env, ZDUMP=zd, V9_FIRST_ONLY='1', **({'MAXR': SM[0]} if SM[0] else {}), **({'ZDIPS': SM[1]} if SM[1] else {}), **({'PAIRSEEK': '1', 'PSEEKOUT': psf} if PS else {})), V9ABIN if PS else (V9ZBIN if SM[1] else None))
        if PS and p.returncode == 0:   # t111 A PAIRSEEK: attempt 1 PROVEN with certified pair-search points -> referee blocks (same route as a close_pair chunk)
            try: dps = json.loads(p.stdout.strip().splitlines()[-1])
            except Exception: dps = {}
            if int(dps.get('pseek', 0) or 0) > 0:
                try: prs_ = [tuple(map(float, l.split()[:3])) for l in open(psf)] if os.path.exists(psf) else []; brf = [tuple(map(float, l.split()[:2])) for l in open(zd)]
                except (OSError, ValueError, IndexError) as e_: raise _Decline(f'pairseek output unreadable: {type(e_).__name__}')
                chs = [gates.pc_chunk(a_, c_, brf, A, B) for a_, u_, c_ in prs_]
                if not prs_ or len(prs_) != int(dps['pseek']) or any(x is None for x in chs): raise _Decline(f'pairseek chunk refused ({len(prs_)} pairs)')
                info = dict(gate='close_pair', method='pairseek (certified BL double probe, Lemma BL)', chunks=chs, chunk=[min(x[0] for x in chs), max(x[1] for x in chs)], recovered=2 * len(prs_))
                if os.environ.get('PSEEK_ARB', '1') == '1':   # t111 B2: Arb indgates.sgn re-check of every (a,u,c) replaces the referee (Lemma H standard)
                    _s0 = time.time(); rows_ = [tuple(l.split()[:3]) for l in open(psf)]; sg_ = []
                    for a_s, u_s, c_s in rows_: sg_.append(tuple(_indg.sgn(str(_D(T) + _D(x_))) for x_ in (a_s, u_s, c_s)))
                    bad_ = [r_ for r_, g_ in zip(rows_, sg_) if 0 in g_ or not (g_[0] == g_[2] == -g_[1])]
                    gates.glog(H, gate='pairseek_arb', idx=i, T=T, result='RESOLVED' if not bad_ else 'FAIL', pairs=[list(r_) for r_ in rows_], signs=[list(g_) for g_ in sg_], sec=round(time.time() - _s0, 2))
                    if bad_: raise _Decline(f'pairseek Arb sign re-check failed on {len(bad_)} of {len(rows_)} triples')
                    notes.append(f"HEUR-route:pairseek +{2 * len(prs_)} (v9 certified BL probes) Arb indgates.sgn re-check of (a,u,c) RESOLVED {len(rows_)} triples {round(time.time() - _s0, 2)}s (Lemma H standard; PSEEK_ARB=1)")
                elif os.environ.get('PSEEK_REF', '1') == '1':
                    notes.append(f"HEUR-gate:close_pair(pairseek certified BL-probe pair search, Nathan A. Meeks & Grok) chunk u[{info['chunk'][0]},{info['chunk'][1]}] +{2 * len(prs_)} fastpath")
                else: notes.append(f"HEUR-route:pairseek +{2 * len(prs_)} (v9 certified probes; no referee, PSEEK_REF=0)")
                gates.glog(H, gate='pairseek', idx=i, T=T, pairs=[list(x) for x in prs_], chunks=chs, sec=dps.get('sec_pseek'))
        if psf and os.path.exists(psf): os.remove(psf)
    att = 1 + p.stderr.count('escalate'); err = p.stderr
    t104r = None; ant = None; ANT = anticipate.enabled()   # F1: (zd sha, tlog) of a RESOLVED turing_end_unpinned referee on the current zd
    b0 = None; cpd = None   # t107_fixres: R2 class-B0 route flag (dict when taken) / R3 dips for close_pair cut choice (search only)
    if fast and p.returncode != 0:   # t92 fast path (Nathan A. Meeks & Grok): attempt 1 short by 2/4 with all found brackets certified -> close-pair gate directly
        try: d1 = json.loads(p.stdout.strip().splitlines()[-1])
        except Exception: d1 = {}
        nb1 = _nlines(zd) if os.path.exists(zd) else -1
        dfc = int(d1.get('Nb_upper', 0) or 0) - int(d1.get('Na_lower', 0) or 0) - int(d1.get('found', -1))
        el1 = str(d1.get('status', '')).startswith('UNPROVEN') and int(d1.get('Na_lower', 0) or 0) > 0 and nb1 == d1.get('found')
        if SM is not None and not (el1 and dfc == 2 and os.environ.get('PAIR_CERT', '1') == '1'):   # t109_stream: only a pair-certificate window stays on the fast path
            raise _Decline(f'att1 {d1.get("status")} rounds={d1.get("rounds")} deficit={dfc} el1={el1}')
        def plan_(dip, pc_cert):   # ANTICIPATE features + prediction (search-only)
            nonlocal ant
            ant = dict(f0=anticipate.features_pre(T, A, B), f1=anticipate.features_att1(d1, zd, A, B, dip)); ant['f1']['pair_cert_cert'] = pc_cert
            ant['pred'] = anticipate.predict(ant['f0'], ant['f1'], PRM); ant['plan'] = anticipate.order(ant['pred']['plan']); ant['route_taken'] = 'default'
        def early():   # F2: route ORDER only; the rung's own acceptance rule decides; on a miss the default order follows unchanged
            nonlocal p, t104r
            if ant is None or ant['plan'][0] not in ('t104', 't106e') or os.environ.get('T104_DIP', '1') != '1' or (ant['plan'][0] == 't106e' and os.environ.get('T106E_DEF1', '1') != '1'): return False
            lab = 't104' if ant['plan'][0] == 't104' else 't106e deficit1'; s0 = time.time()
            Na_, Nb_, r_ = _t104(i, T, lo, hi, zd, nb1, d1.get('found'), f'F2 early {lab}')
            ant['early_sec'] = round(time.time() - s0, 2)
            if r_ is None:
                notes.append(f"HEUR-route:F2 early {lab} not resolved -> default order"); ant['route_taken'] = 'default_after_early'; return False
            d1.update(Na_lower=Na_, Nb_upper=Nb_, status='PROVEN'); t104r = r_; ant['route_taken'] = 'early_' + ant['plan'][0]
            p = subprocess.CompletedProcess(p.args, 0, stdout=json.dumps(d1) + '\n', stderr='')
            notes.append(f'IND-gate:{lab} turing_end_unpinned RESOLVED N=[{Na_},{Nb_}] (G-Turing, not v9) route=early(F2 {"+".join(ant["pred"]["cls"])})')
            if ant['plan'][0] == 't104': notes.append('HEUR-route:F2 early t104, close_pair skipped -> gate_ladder trigger kept (t106_nocond F2 fix)')   # never t104 alone
            return True
        if el1 and dfc in (2, 4):
            br1 = [tuple(map(float, l.split()[:2])) for l in open(zd)]
            new1, info1 = (gates.pair_cert(V9BIN, T, A, B, int(d1['Na_lower']), int(d1['Nb_upper']), br1, env, **({'zdips': SM[1]} if SM is not None and SM[1] else {})) if dfc == 2 and os.environ.get('PAIR_CERT', '1') == '1' else (None, {}))  # t98c Lemma H first
            if SM is not None:   # t109_stream: no certificate on the streamlined attempt -> the t108 window decides (0.02 dump, B0, close_pair, ladder ...)
                if new1 is None: raise _Decline(f"pair_cert {info1.get('result')} src={info1.get('src', 'dump0.02')} tried={info1.get('tried')} rounds={d1.get('rounds')}")
                info1.update(stream_maxr_att1=SM[0], stream_att1_rounds=d1.get('rounds'))
            dip1 = info1.pop('_dip', None)   # F2: search-only, never logged as part of the certificate
            b01 = info1.pop('_b0', None); cpd = info1.pop('_dips', None)   # t107_fixres R2/R3: search-only, popped before logging
            if ANT: plan_(dip1, new1 is not None)
            if new1 is not None: gates.glog(H, idx=i, T=T, **info1); info1.update(gate='close_pair', idx=i, T=T, deficit=2, method='Lemma H pair certificate (Arb signs)', result='SPLICED', chunks=[info1['chunk']])
            elif dfc == 2 and os.environ.get('B0_ROUTE', '1') == '1' and anticipate.subeph(b01, d1.get('EPH')):
                # t107_fixres R2 (Nathan A. Meeks & Grok): Arb-certified opposite-sign lobe with |Z(v)| < EPH -> class B0. v9 ladder, MAXR=200 and the v9
                # close_pair probes cannot certify a lobe below EPH (FIXRES.md §1-2: 0 rescues), so they are not run; no acceptance rule changes. The window
                # is not committed and not skipped: it ends UNPROVEN -> FAILED.md (class B0) -> the loop stops as before (Nathan's stop/no-skip rule kept).
                b0 = dict(u=round(b01['u'], 9), zmid=b01['zmid'], zrad=b01['zrad'], eph=d1.get('EPH'), pc=info1.get('result'))
                notes.append(f"HEUR-route:B0 sub-EPH pair (R2) at u={b0['u']} |Z|<={abs(b0['zmid']) + b0['zrad']:.3g} < EPH={b0['eph']} (Arb); pair_cert {b0['pc']}; v9 ladder, MAXR=200, close_pair not run")
                if ant is not None: ant['route_taken'] = 'B0'
                gates.glog(H, gate='route', idx=i, T=T, route='B0', **b0)
            elif ANT and early(): pass   # F2: class D edge pair -> t104 rung first (close_pair fastpath, ladder, MAXR skipped)
            else: new1, info1 = gates.close_pair(H, V9BIN, i, T, A, B, int(d1['Na_lower']), int(d1['Nb_upper']), br1, env, f'{H}/scratch/gate_w{i:07d}', **({'dips': cpd} if cpd else {}))
            gates.glog(H, fastpath=True, returned=new1, orig=br1, **info1)
            if new1 is not None:
                with open(zd, 'w') as g: g.writelines(f'{a!r} {b!r}\n' for a, b in new1)
                d1.update(status='PROVEN', found=len(new1)); info = info1
                p = subprocess.CompletedProcess(p.args, 0, stdout=json.dumps(d1) + '\n', stderr='')
                notes.append(f"HEUR-gate:close_pair(centre-out, Nathan A. Meeks) chunk u[{info['chunk'][0]},{info['chunk'][1]}] +{info['recovered']} fastpath")
        elif ANT and el1:   # ANTICIPATE: other att1 shortfalls (deficit 1, 3, >4) are featured; deficit 1 -> t106e rung first (F2), ladder + MAXR on a miss
            plan_(None, False)
            if dfc == 1: early()
        if p.returncode != 0 and b0 is None:   # not resolved by the fast path: full v9 ladder exactly as before (t107_fixres R2: not for class B0)
            err += '--- fastpath miss: full ladder ---\n'
            wbin = V9BIN   # t113_prov_harden: full ladder reruns on fftzi_v9 and rewrites zd
            p = V9CALL(T, P, B, dict(env, ZDUMP=zd))
            att += 1 + p.stderr.count('escalate'); err += p.stderr
    if p.returncode != 0 and not nstep and b0 is None:   # extra driver rung (search-only): rerun the whole v9 ladder with refine round cap MAXR=200 instead of 20
        wbin = V9BIN   # t113_prov_harden: MAXR=200 rung runs on fftzi_v9 and rewrites zd
        p = V9CALL(T, P, B, dict(env, ZDUMP=zd, MAXR='200'))
        att += 1 + p.stderr.count('escalate'); err += '--- MAXR=200 rung ---\n' + p.stderr
    w = time.time() - s
    try:   # t106f Fix A (Nathan A. Meeks & Grok; Audit error_triage 2026-11-09): w*.err only if the window does not end PROVEN
        d = {}
        try: d = json.loads(p.stdout.strip().splitlines()[-1])
        except Exception: pass
        st = d.get('status', 'NO_OUTPUT'); found = d.get('found', -1)
        Na, Nb = int(d.get('Na_lower', 0) or 0), int(d.get('Nb_upper', 0) or 0); tur = Nb - Na
        nbr = _nlines(zd) if os.path.exists(zd) else -1
        if (p.returncode != 0 and st.startswith('UNPROVEN') and Na > 0 and nbr == found and tur - found in (2, 4)
                and os.environ.get('GATE_CLOSEPAIR', '1') == '1' and b0 is None):
            br0 = [tuple(map(float, l.split()[:2])) for l in open(zd)]
            new, info = gates.close_pair(H, V9BIN, i, T, A, B, Na, Nb, br0, env, f'{H}/scratch/gate_w{i:07d}', **({'dips': cpd} if cpd else {}))
            gates.glog(H, returned=new, orig=br0, **info)
            if new is not None:
                with open(zd, 'w') as g: g.writelines(f'{a:.9f} {b:.9f}\n' for a, b in new)
                found = nbr = len(new); st = 'PROVEN'; p = subprocess.CompletedProcess(p.args, 0)
                notes.append(f"HEUR-gate:close_pair(centre-out, Nathan A. Meeks) chunk u[{info['chunk'][0]},{info['chunk'][1]}] +{info['recovered']}")
            else:
                notes.append(f"HEUR-gate:close_pair FAILED ({info.get('result')})")
                if os.environ.get('T104_DIP', '1') == '1':   # t104 (Nathan A. Meeks & Grok, t132s656): window end count not pinned (e.g. close pair just
                    # beyond hi): whole-window referee with N from G-Turing (+ t104 dip refinement), never from v9; all brackets G-RS certified
                    Na_, Nb_, r_ = _t104(i, T, lo, hi, zd, nbr, found, 't104 turing_end_unpinned')
                    if r_ is not None:
                        Na, Nb = Na_, Nb_; tur = Nb - Na; st = 'PROVEN'; p = subprocess.CompletedProcess(p.args, 0); t104r = r_
                        d.update(Na_lower=Na, Nb_upper=Nb, status='PROVEN')
                        notes.append(f'IND-gate:t104 turing_end_unpinned RESOLVED N=[{Na},{Nb}] (G-Turing, not v9)')
                    else: notes.append('IND-gate:t104 turing_end_unpinned FAILED')
        elif (p.returncode != 0 and st.startswith('UNPROVEN') and Na > 0 and nbr == found and tur - found == 1
                and os.environ.get('T104_DIP', '1') == '1' and os.environ.get('T106E_DEF1', '1') == '1'):
            # t106e (Nathan A. Meeks & Grok; w165468): v9 Turing shortfall of 1 (odd, so not a close pair) never reached the t104 rung. Route it to the
            # SAME turing_end_unpinned referee: N from G-Turing (never v9), every bracket G-RS certified, accepted only if G-Turing count == brackets.
            Na_, Nb_, r_ = _t104(i, T, lo, hi, zd, nbr, found, 't106e deficit1 turing_end_unpinned')
            if r_ is not None:
                Na, Nb = Na_, Nb_; tur = Nb - Na; st = 'PROVEN'; p = subprocess.CompletedProcess(p.args, 0); t104r = r_
                d.update(Na_lower=Na, Nb_upper=Nb, status='PROVEN')
                notes.append(f'IND-gate:t106e deficit1 turing_end_unpinned RESOLVED N=[{Na},{Nb}] (G-Turing, not v9)')
            else: notes.append('IND-gate:t106e deficit1 turing_end_unpinned FAILED')
        pre = None   # t98: run the independent gate in the worker (it needs only this window); commit re-runs it only if overlap fails
        okp = p.returncode == 0 and st == 'PROVEN' and found == tur and nbr == found and Na > 0
        if err.strip() and not okp: open(f'{H}/logs/w{i:07d}.err', 'w').write(err)   # Fix A: failure-only (was unconditional before the gates)
        tp = []; bk = None
        if any(x.startswith('HEUR-gate:close_pair(') for x in notes): tp.append('close_pair_chunk'); bk = [(T + a_, T + b_) for a_, b_ in info.get('chunks') or [info['chunk']]]
        elif any('close_pair' in x for x in notes): tp.append('gate_ladder')
        if i in gates.ind_named(H): tp.append('named_by_Nathan')
        if tp == ['gate_ladder'] and t104r is not None and os.environ.get('IND_DEDUP', '1') == '1' and os.path.exists(zd) and _zsha(zd) == t104r[0]: tp = []   # F1: commit cites the RESOLVED rung
        if tp and okp and os.environ.get('GATE_IND', '1') == '1' and os.path.exists(zd):
            pre = ('+'.join(tp),) + tuple(gates.ind_gate(H, i, T, lo, hi, zd, Na, Nb, '+'.join(tp), blocks=bk if tp == ['close_pair_chunk'] else None))
            _f3(pre[1], f"IND {pre[0]}")
    except BaseException:   # crash after the ladder: keep the escalate log as before Fix A (same bytes), then propagate unchanged
        if err.strip(): open(f'{H}/logs/w{i:07d}.err', 'w').write(err)
        raise
    if SM is not None and not (okp and (pre is None or pre[1])):   # t109_stream: kept only if PROVEN and the worker referee (if any) RESOLVED
        if pre is not None and not pre[1]:   # Audit F3: Arb-certified stream pair whose worker referee did not RESOLVE -> loud flag + counter, then t108 retry
            STREAM_REF_FAIL[0] += 1
            gates.glog(H, gate='stream_ref_fail', idx=i, T=T, result='FAIL', n=STREAM_REF_FAIL[0], okp=okp, referee=pre[1], trigger=pre[0])
            open(f'{H}/logs/t103.log', 'a').write(f'{now()} t109 STREAM_REF_FAIL idx={i} T={T} n={STREAM_REF_FAIL[0]} trigger={pre[0]} (Arb-certified pair; declining to t108 window)\n')
        raise _Decline(f'streamlined result not accepted: okp={okp} referee={None if pre is None else pre[1]}')
    return dict(T=T, i=i, lo=lo, hi=hi, p=p, d=d, st=st, found=found, Na=Na, Nb=Nb, tur=tur, nbr=nbr, notes=notes, w=time.time() - s, att=att, braw=braw, zd=zd, info=info, pre=pre, hdr=hdr_line, err=err, t104r=t104r, ant=ant, b0=b0, wbin=wbin)
def _runlock():
    # t106 B3 (re-audit, Nathan A. Meeks & Grok): the driver takes ITS OWN locks with fresh, non-inheritable fds; inherited fds are never reused.
    #  (1) {H}/driver.lock (separate from run_batch.sh's run.lock -> no deadlock under run_batch.sh), LOCK_EX|LOCK_NB, then fstat ino == stat(path) ino;
    #  (2) the home directory itself (cannot be unlinked while it holds files), LOCK_EX|LOCK_NB.  Either busy/mismatch -> None (exit 4).
    import fcntl
    fn = f'{H}/driver.lock'; fds = []
    try:
        dfd = os.open(H, os.O_RDONLY | os.O_DIRECTORY | os.O_CLOEXEC); fds.append(dfd); fcntl.flock(dfd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        fd = os.open(fn, os.O_RDWR | os.O_CREAT | os.O_CLOEXEC, 0o644); fds.append(fd); fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        if os.fstat(fd).st_ino != os.stat(fn).st_ino: raise OSError('driver.lock replaced/deleted between open and flock')
        global _LOCKFD; _LOCKFD = (fd, fn); return fd
    except OSError:
        for x in fds: os.close(x)
        return None
_LOCKFD = None
def _lock_still_ours():
    # re-checked before every commit: driver.lock must still be the inode we locked
    try: return _LOCKFD is not None and os.fstat(_LOCKFD[0]).st_ino == os.stat(_LOCKFD[1]).st_ino
    except OSError: return False
def _seal_fail_closed(c, in_flight=False):
    # t109_logcompact: a corrupt / missing / size-mismatched / broken-chain sealed segment is fail-closed (rc 3, nothing committed).
    err = c.get('clog_seal_error') or 'unknown'
    what = 'Nothing committed (t109_logcompact; windows already started were discarded).' if in_flight else 'Nothing run; checkpoint records clog_seal_error.'
    with open(FAIL, 'a') as f: f.write(f'# OPEN FAILURE {now()}\nt109_logcompact SEAL-ERROR ({err}): sealed commit-log segment failed verification.\n{what} Sealed files were not truncated. Run logcompact verify; move FAILED.md aside after repair.\n\n')
    line = f"[NUM] batch HALTED: sealed commit-log error ({err}); see {FAIL} and logs/t103.log"
    c['last_run'] = now(); c['last_result'] = line; c['clog_seal_error'] = err; save(c); print(line); return 3
def main():
    if _runlock() is None:
        print(f'[NUM] batch SKIPPED: another driver holds {H}/driver.lock or {H} (t106 driver lock)'); return 4
    c = load(); _segnote = _seg_apply(c); c['params'] = dict(A=A, P=P, B=B, OVL=OVL, STEP=STEP)
    _startup_provenance(c)   # t113_prov_harden: once per start, after the segment/window is resolved (read-only; logs/t103.log + logs/run_provenance.jsonl)
    if _segnote: open(f'{H}/logs/t103.log', 'a').write(f'{now()} t112 {_segnote} (P={P} STEP={STEP})\n')
    if os.path.exists(FAIL):
        line = f"[NUM] batch HALTED: open failure recorded in {FAIL} (window T={c['next_T']}); covered to {c['covered_hi']:.9e}; fix/resolve then move FAILED.md aside"
        c['last_run'] = now(); c['last_result'] = line; save(c); print(line); return 3
    BG = os.environ.get('STARTUP_BG', '1') == '1'   # t109_stream #3 (Nathan A. Meeks & Grok; STREAM.md §4.3): startup checks overlap the batch; 0 = t108 serial start
    _t0 = time.time(); CKE = int(os.environ.get('CK_EVERY', '1')); clogp = t103_restart(c, bg=BG); _t_restart = time.time() - _t0
    save(c)   # t106 B2: persist the truncation point at once, before any work
    if c.get('clog_seal_error'):
        return _seal_fail_closed(c)
    _ts = time.time(); crashed = c.get('clean') is not True   # t106b: no clean-shutdown marker (crash/kill/legacy ck) -> full sweep
    bad = []; vinfo = 'off'; vbg = None
    if os.environ.get('VERIFY_BRACKETS', '1') == '1':
        stale = time.time() - c.get('last_full_verify', 0) > 86400   # t106b: forced full sweep at least once per 24 h
        full = crashed or stale or os.environ.get('VERIFY_FULL', '0') == '1'   # VERIFY_FULL=1 REQUIRED before any export / referee hand-off
        # t109_stream #3: an INCREMENTAL verify (clean start, < 24 h) runs in the background (same rows, same files, same sha compare, same mismatch ->
        # full sweep rule) on a copy of the checkpoint; main() waits for it before the FIRST commit and halts exactly as below (rc 3) on a mismatch.
        # Full sweeps (crash, 24 h, VERIFY_FULL=1) stay serial here, as before.
        if BG and not full: vbg = dict(cc=dict(c), lr=c['ledger_rows'])
    if vbg is None and os.environ.get('VERIFY_BRACKETS', '1') == '1':
        bad, m_, nt_ = verify_brackets(c, full=full)
        if bad and not full: bad, m_, nt_ = verify_brackets(c, full=True); full = True   # mismatch -> full sweep before halting
        vinfo = f"{'full' if full else 'incremental'} checked={m_}/{nt_} bad={len(bad)} published-verified {PUBV['n']}" + (f" pubmanifest={PUBV['err']}" if PUBV['err'] else '')
    if vbg is None: open(f'{H}/logs/t103.log', 'a').write(f'{now()} t106b startup verify {vinfo} crash_flag={crashed} sec={time.time() - _ts:.2f}\n')
    if vbg is not None: pass   # t109_stream #3: verified_rows / last_full_verify are set by _bg_gate from the background verdict
    elif not bad:
        c['verified_rows'] = c['ledger_rows']
        if vinfo.startswith('full'): c['last_full_verify'] = time.time(); c['last_full_verify_iso'] = now()
    c['clean'] = False; save(c)   # t106b: unclean marker while running; set True only on a normal return
    if bad:   # t106 (e): refuse on any committed bracket file whose sha differs from the ledger (forged / corrupted / missing)
        msg = '; '.join(f'idx {i}: ledger {w_[:12]} file {(g_ or "MISSING")[:12]}' for i, w_, g_ in bad[:10])
        with open(FAIL, 'a') as f: f.write(f'# OPEN FAILURE {now()}\nt106 brackets_sha mismatch on resume ({len(bad)} files): {msg}\nNothing run; checkpoint unchanged.\n\n')
        print(f'[NUM] batch HALTED: brackets_sha mismatch on resume ({len(bad)}): {msg}'); return 3
    env = dict(os.environ, AHCACHE=f'{H}/ahcache.bin', CPU=CPU)
    global PRM, PRMH, JRN   # ANTICIPATE: params read once per batch (batch boundary), journal = logs/anticipate.jsonl
    PRM = anticipate.load_params(H); PRMH = anticipate.params_hash(PRM); JRN = anticipate.Journal(f'{H}/logs/anticipate.jsonl')
    xz = []; t_start = time.time(); h0 = c['covered_hi']; z0 = c['zeros']; done = 0; rc = 0; failmsg = ''; rh0 = c.get('proven_rh', 0); rz0 = c.get('zeros_rh', 0)
    jl = open(f'{H}/logs/windows.jsonl', 'a'); XZB = []; FIN = []; cl = open(CLOG, 'a')
    # t106g (Nathan A. Meeks & Grok): commit record = commit, fin_new (finish order since the previous record; was the whole FIN list every time, O(n^2),
    # 1.6 GB log), t (Unix s), m (CLOCK_MONOTONIC s), cpu (process + reaped-children CPU s). Host pause between records = (t2-m2)-(t1-m1): the guest's
    # monotonic clock stops while the VM is paused/snapshotted (verified on the T106f store: 8 realtime-monotonic jumps = 8 silent gaps).
    nfin = [0]; _bt0, _bm0 = time.time(), time.monotonic()
    RHW = set()   # t113_prov_harden: idx committed via the RH-ASSUMED last resort (fftzi_rh); provenance only
    LIDX = set(); LAST = None   # t106 B4 (re-audit): committed (status PROVEN) idx in the ledger, and the last committed (idx, hi)
    if os.path.exists(LED):
        for l_ in open(LED):
            x_ = l_.split(',')
            if x_[0].isdigit() and len(x_) > 8 and x_[8] in ('PROVEN', 'PROVEN_RH'): LIDX.add(int(x_[0])); LAST = (int(x_[0]), int(x_[3]), int(x_[1]))
    from concurrent.futures import ThreadPoolExecutor
    import queue
    cpus = [x for x in os.environ.get('WORKER_CPUS', '1,2,3,4,5,6').split(',') if x]; cq = queue.Queue(); [cq.put(x) for x in cpus]
    import threading as _thr; STOPW = _thr.Event()   # t106_nocond N1: set on crash/FAILED; queued windows are not started
    def job(T, i):
        cpu = cq.get()
        if STOPW.is_set(): cq.put(cpu); return None   # N1: batch is stopping; this window never runs (never committed)
        try:
            r = window(T, i, dict(env, CPU=cpu)); FIN.append(i); return r   # t106: record real finish order (may differ from idx order)
        finally: cq.put(cpu)
    # t98: pre-extend the shared AH cache once (sequential) for the batch's top window, so parallel workers only read it
    # (ah_load is checksummed: a torn read can only force a recompute, never a wrong value)
    _t1 = time.time(); Te = c['next_T'] + (NWIN - 1) * STEP
    subprocess.run(['taskset', '-c', CPU, V9BIN, str(Te), '0.24', str(P), str(A), str(B), '60', '/dev/null', 'dbl'], env=dict(env, ZDUMP='/dev/null'), capture_output=True)
    # t111_hybrid A (Nathan A. Meeks & Grok; candidate, unrefereed): per-batch trimmed AH cache. fftzi ah_load reads + FNV-checksums the WHOLE cache file
    # on every call (46 MB, ~0.07 s of a ~0.35 s clean window). ahtrim (v9p/ahtrim) verifies the full cache's checksum, then writes entries 1..NK bit-for-bit
    # with the SAME ARAD (max radius over all stored entries) + its own checksum -> every fftzi bound and output is identical (t111 tests: ZDUMP + stdout
    # byte-identical); NK = N(batch top + B + 60) rounded up + one 65536 chunk of margin, so no worker ever extends it. Any ahtrim failure -> the full
    # cache exactly as before. Kill switch AHTRIM=0. Search/IO only: no evaluation, certificate, referee or acceptance rule changes.
    if os.environ.get('AHTRIM', '1') == '1':
        _ab = os.environ.get('AHTRIM_BIN', os.path.join(os.path.dirname(V9BIN), 'ahtrim')); _ao = f'{H}/ahcache_batch.bin'
        _nk = (math.isqrt(int((Te + B + 60 + 1) / (2 * math.pi))) // 65536 + 2) * 65536
        try:
            _r = subprocess.run(['taskset', '-c', CPU, _ab, env['AHCACHE'], _ao, str(_nk)], capture_output=True, text=True, timeout=300) if _pinned(_ab, AHTSHA) else None
            if _r is not None and _r.returncode == 0: env['AHCACHE'] = _ao
            else: open(f'{H}/logs/t103.log', 'a').write(f'{now()} t111 AHTRIM not used (rc={None if _r is None else _r.returncode}; bin={os.path.exists(_ab)}; pinned={_pinned(_ab, AHTSHA)}) -> full cache\n')
        except Exception as e_: open(f'{H}/logs/t103.log', 'a').write(f'{now()} t111 AHTRIM error {type(e_).__name__} -> full cache\n')
    # t102 (Nathan A. Meeks & Grok): orchestrator core + shared pinned gate pool + head-first gate scheduler (scheduling only)
    if os.environ.get('T102', '1') == '1':
        import multiprocessing as mp, threading, contextlib
        gcpus = sorted({int(x) for x in os.environ.get('GATE_CPUS', ','.join(cpus)).split(',') if x})
        def _pin(cs):
            os.sched_setaffinity(0, cs)
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(gates.__file__)), 'spotcheck')); import indgates  # before fork: children resolve pickled refs
        _gpn = int(os.environ.get('GATE_PROCS', str(len(gcpus))))   # t106g3: SafePool = same fork Pool, forked once here (batch boundary: no window thread or Popen exists yet), never re-forked; lost call -> PoolLost
        gp = gates.SafePool(lambda: gates.NoReforkPool(_gpn, initializer=_pin, initargs=(gcpus,), context=mp.get_context('fork')), 'gate', f'{H}/logs/pool.log')
        # t106g (Nathan A. Meeks & Grok; T106f store 2026-11-09: in-thread python-flint/numpy finder work held the GIL up to 42 s and froze every driver
        # thread, incl. G-RS timeouts and the ordered commit): the Lemma H finder (pair_cert) runs whole in this small forked pool (same function, same
        # inputs -> same result). FINDER_PROCS=0 restores in-thread execution.
        fpn = int(os.environ.get('FINDER_PROCS', '4'))
        gates.FINDER_POOL = gates.SafePool(lambda: gates.NoReforkPool(fpn, initializer=_pin, initargs=(gcpus,), context=mp.get_context('fork')), 'finder', f'{H}/logs/pool.log') if fpn > 0 else None
        class Sched:
            # at most K gated windows use the shared pool at once; the lowest waiting idx is admitted first;
            # the window that blocks the in-order checkpoint (head) is always admitted at once
            def __init__(s, K): s.K = K; s.cv = threading.Condition(); s.run = set(); s.wait = set(); s.tl = threading.local()
            @contextlib.contextmanager
            def slot(s, i):
                with s.cv:
                    s.wait.add(i)
                    while not (i == st8['head'] or (len(s.run) < s.K and i == min(s.wait))): s.cv.wait(0.5)
                    s.wait.discard(i); s.run.add(i)
                s.tl.held = True
                try: yield
                finally:
                    s.tl.held = False
                    with s.cv: s.run.discard(i); s.cv.notify_all()
        open(f'{H}/logs/t103.log', 'a').write(f'{now()} t106b startup phases: restart={_t_restart:.2f}s ah_preextend+pool={time.time() - _t1:.2f}s\n')
        indgates.grs_reset_timeouts()
        gates.SHARED_POOL = gp; gates.SCHED = Sched(int(os.environ.get('GATE_K', '2')))   # gated windows using the gate pool at once (live GATE_K=8; t106g2: S3/S3_K fallback removed)
    # t109_stream #3: background startup checks start HERE, after the pools are forked (t106g3: no other thread exists at fork) and before any window
    BGT = []; BGS = dict(done=False)
    if clogp is not None:
        clogp['out'] = {}; th_ = _thr.Thread(target=_clog_bg, args=(clogp['v'], clogp['want'], clogp['cb'], clogp['out']), daemon=True); th_.start(); BGT.append(th_)
    if vbg is not None:
        def _vrun(vb=vbg):
            try:
                _bgnice(); t_ = time.time(); b_, m_, n_ = verify_brackets(vb['cc'], full=False, bgn=True); fl_ = False
                if b_: b_, m_, n_ = verify_brackets(vb['cc'], full=True, bgn=True); fl_ = True   # mismatch -> full sweep before halting (as before)
                vb.update(bad=b_, m=m_, nt=n_, full=fl_, npub=PUBV['n'], perr=PUBV['err'], sec=time.time() - t_)
            except BaseException as e_: vb['exc'] = e_   # re-raised in _bg_gate (before any commit): same crash (rc 5, nothing committed) the serial start gives
        th_ = _thr.Thread(target=_vrun, daemon=True); th_.start(); BGT.append(th_)
    def _bg_gate():
        # t109_stream #3: called once before the first commit (and at the end if nothing was committed). Applies the background verdicts exactly as
        # the serial start would have; returns a halt message (brackets_sha mismatch) or None.
        if BGS['done']: return None
        _tw = time.time()
        for th_ in BGT: th_.join()
        BGS['done'] = True; BGS['wait'] = time.time() - _tw
        if clogp is not None:
            r_ = clogp['out'].get('r', ('MISMATCH', None))
            if r_[0] == 'ok' and r_[1] is not None:
                c['clog_verified'] = clogp['cb']; c['clog_prefix_sha'] = r_[1]
                if clogp['out'].get('live_sha') is not None: c['clog_live_sha'] = clogp['out']['live_sha']
                if clogp['out'].get('manifest_sha'): c['clog_manifest_sha'] = clogp['out']['manifest_sha']
            else: _clog_full_now(c)
            open(f'{H}/logs/t103.log', 'a').write(f"{now()} t109 bg commit-log prefix check {r_[0]} sec={clogp['out'].get('sec', 0):.2f}{(' err=' + clogp['out']['e']) if clogp['out'].get('e') else ''}\n")
            if c.get('clog_seal_error'):
                save(c); return ('SEAL-ERROR', c['clog_seal_error'])
        msg_ = None
        if vbg is not None and vbg.get('exc') is not None: raise vbg['exc']
        if vbg is not None:
            c['verify_cursor'] = vbg['cc'].get('verify_cursor', c.get('verify_cursor', 0))
            vinfo_ = f"{'full' if vbg['full'] else 'incremental'} checked={vbg['m']}/{vbg['nt']} bad={len(vbg['bad'])} published-verified {vbg['npub']}" + (f" pubmanifest={vbg['perr']}" if vbg['perr'] else '')
            open(f'{H}/logs/t103.log', 'a').write(f"{now()} t106b startup verify {vinfo_} crash_flag={crashed} sec={vbg['sec']:.2f} (t109 bg, gate wait {BGS['wait']:.2f}s)\n")
            if not vbg['bad']:
                c['verified_rows'] = vbg['lr']
                if vbg['full']: c['last_full_verify'] = time.time(); c['last_full_verify_iso'] = now()
            else:
                msg_ = '; '.join(f'idx {i}: ledger {w_[:12]} file {(g_ or "MISSING")[:12]}' for i, w_, g_ in vbg['bad'][:10]); BGS['nbad'] = len(vbg['bad'])
        save(c); return msg_
    def _bg_halt(msg_):
        # t109_stream #3: brackets_sha mismatch found by the background verify -> same FAILED.md + rc 3 as the serial start; windows already running are
        # stopped and discarded (never committed), exactly like the in-flight windows after a failure.
        STOPW.set()
        for f_ in pend: f_.cancel()
        for f_ in pend:
            if f_.cancelled(): continue
            r_ = f_.result()
            if r_ is None: continue
            for fn_ in (r_['braw'], r_['zd']):
                if os.path.exists(fn_): os.remove(fn_)
        ex.shutdown(wait=True, cancel_futures=True)
        if gates.SHARED_POOL is not None: gates.SHARED_POOL.close(); gates.SHARED_POOL.join()
        if gates.FINDER_POOL is not None: gates.FINDER_POOL.close(); gates.FINDER_POOL.join()
        with open(FAIL, 'a') as f: f.write(f"# OPEN FAILURE {now()}\nt106 brackets_sha mismatch on resume ({BGS['nbad']} files): {msg_}\nNothing committed (t109 background verify; windows already started were discarded); checkpoint unchanged.\n\n")
        print(f"[NUM] batch HALTED: brackets_sha mismatch on resume ({BGS['nbad']}): {msg_}"); return 3
    ex = ThreadPoolExecutor(len(cpus)); pend = []; st8 = dict(T=c['next_T'], i=c['next_idx'], n=0, head=c['next_idx'])
    def fill():
        while len(pend) < int(os.environ.get('LOOKAHEAD', '48')) * len(cpus) and st8['n'] < NWIN:   # consecutive windows in idx order
            pend.append(ex.submit(job, st8['T'], st8['i'])); st8['T'] += STEP; st8['i'] += 1; st8['n'] += 1
    fill()   # t101 (Nathan A. Meeks & Grok): lookahead 4->48 per CPU; a ~40 s gated window no longer stalls all 8 workers (ordered commit unchanged)
    try:
        while pend:
            if not BGS['done']:   # t109_stream #3: background startup verdicts before the first commit
                hm_ = _bg_gate()
                if isinstance(hm_, tuple) and hm_ and hm_[0] == 'SEAL-ERROR':
                    return _seal_fail_closed(c, in_flight=True)
                if hm_ is not None: return _bg_halt(hm_)
            R = pend.pop(0).result(); pre = R['pre']
            T, i, lo, hi, p, d, st, found, Na, Nb, tur, nbr, notes, w, att, braw, zd, info = (R[k] for k in ('T','i','lo','hi','p','d','st','found','Na','Nb','tur','nbr','notes','w','att','braw','zd','info'))
            # (t103 assert replaced by the explicit t106 B4 guard below, which also survives python -O)
            # t106 B4 (every window, incl. the first of a run): adjacency to the committed prefix, idx == checkpoint, idx never already in ledger
            gerr = []
            # expectation from the LEDGER (not the checkpoint the job was generated from): i = last committed idx + 1, T = T0 + i*STEP, lo = last hi - OVL
            if LAST is not None:
                if i != LAST[0] + 1: gerr.append(f'idx {i} != last ledger idx {LAST[0]} + 1')
                # t112: the first window of a NEW SEGMENT starts at last_T + previous_segment.STEP (= checkpoint next_T, so lo == prev hi - OVL). Later windows use the new STEP.
                prev_step = STEP
                _segs = c.get('segments') or []
                if len(_segs) >= 2 and i == _segs[-1].get('from_idx'): prev_step = int(_segs[-2]['STEP'])
                if T != LAST[2] + prev_step: gerr.append(f'T {T} != last ledger T {LAST[2]} + STEP {prev_step}')   # (live grid is not T0+i*STEP: idx/T offset from history)
                if lo != LAST[1] - OVL: gerr.append(f'lo {lo} != last ledger hi {LAST[1]} - OVL')
            else:   # empty ledger (fresh home / first ever window): checkpoint and grid only
                if i != c['next_idx'] or T != c['next_T']: gerr.append(f'idx/T {i}/{T} != checkpoint {c["next_idx"]}/{c["next_T"]}')
            if c['windows'] > 0 and float(lo) != c['covered_hi'] - OVL: gerr.append(f"lo {lo} != covered_hi-OVL {c['covered_hi'] - OVL}")
            if i in LIDX: gerr.append(f'idx {i} already committed in ledger')
            if not _lock_still_ours(): gerr.append('driver.lock no longer ours (deleted/replaced)')
            if gerr:
                msg = f't106 gap/dup guard REFUSED window idx={i}: ' + '; '.join(gerr)
                if R.get('err', '').strip(): open(f'{H}/logs/w{i:07d}.err', 'w').write(R['err'])   # Fix A: refused (uncommitted) window keeps its escalate log as before
                with open(FAIL, 'a') as f: f.write(f'# OPEN FAILURE {now()}\n{msg}\nNothing committed for this window; checkpoint unchanged.\n\n')
                raise RuntimeError(msg)
            ovN = ovB = ''; zdb = None
            jl.write(json.dumps(dict(idx=i, rc=p.returncode, **d)) + '\n'); jl.flush()
            ok = p.returncode == 0 and st == 'PROVEN' and found == tur and nbr == found and Na > 0
            if ok and c['N_last_hi'] is not None:      # contiguity with previous window: N(prev hi) >= N(this lo), overlap counts consistent
                ovN = c['N_last_hi'] - Na
                zdb = _zdread(zd); ovB = _ovb(zd, A + OVL, zdb)
                if not (0 <= ovN and ovB <= ovN <= ovB + 1): ok = False; st = st + '_OVERLAP_MISMATCH'
            trig = []; ilog = None                      # independent-check gates (OPEN-1), Nathan A. Meeks & Grok
            blk = None   # MAXR=200-only windows are v9-standard PROVEN (no uncertain sign) -> not flagged (GATES.md rule G5)
            if any(x.startswith('HEUR-gate:close_pair(') for x in notes): trig.append('close_pair_chunk'); blk = [(T + a_, T + b_) for a_, b_ in info.get('chunks') or [info['chunk']]]
            elif any('close_pair' in x for x in notes): trig.append('gate_ladder')
            if not ok and int(d.get('refine_disagreements', 0) or 0) > 0: trig.append('v9_sign_uncertain')   # error-only (Nathan, t90): a v9-PROVEN window gets no gates
            if 'OVERLAP_MISMATCH' in st: trig.append('overlap_mismatch')
            if i in gates.ind_named(H): trig.append('named_by_Nathan')
            if trig and (ok or 'overlap_mismatch' in trig) and os.environ.get('GATE_IND', '1') == '1' and os.path.exists(zd):
                reuse = None
                if trig == ['gate_ladder'] and R.get('t104r') is not None and os.environ.get('IND_DEDUP', '1') == '1':   # F1 (Rule G5 / Lemma CP: verdict = f(block, brackets))
                    zs = _zsha(zd)
                    if zs == R['t104r'][0]: reuse = R['t104r']
                    else: gates.glog(H, gate='independent', idx=i, T=T, result='REUSE_REFUSED', trigger='gate_ladder', note='zd sha changed since turing_end_unpinned RESOLVED -> gate_ladder runs')
                if reuse is not None:
                    iok, ilog = True, reuse[1]
                    gates.glog(H, gate='independent', idx=i, T=T, result='REUSED', trigger='gate_ladder', reused='turing_end_unpinned', brackets_zd_sha=reuse[0],
                               note='F1: same whole-window block, same brackets bytes, same G-Turing+G-RS code; the RESOLVED rung is cited, not re-run')
                elif pre is not None and pre[0] == '+'.join(trig): iok, ilog = pre[1], pre[2]   # identical call already made in the worker
                else: iok, ilog = gates.ind_gate(H, i, T, lo, hi, zd, Na, Nb, '+'.join(trig), blocks=blk if trig == ['close_pair_chunk'] else None)
                _f3(iok, f"IND {'+'.join(trig)} idx={i}")
                notes.append(f"IND-gate:{'RESOLVED' if iok else 'FAILED'}({'+'.join(s['gate'] for s in ilog['steps'])})" + (f" reused=turing_end_unpinned zd_sha={reuse[0][:12]}" if reuse is not None else ''))
                if not iok: ok = False; st = st + '_IND_GATE_FAILED'
            if anticipate.enabled():   # ANTICIPATE journal: flagged, failures, 1% deterministic sample; search data only
                try:
                    a_ = R.get('ant')
                    if a_ is None: f0_ = anticipate.features_pre(T, A, B); a_ = dict(f0=f0_, pred=anticipate.predict(f0_, {}, PRM), route_taken='default')   # A1/A2 flags (µs)
                    if anticipate.journal_wanted(i, a_.get('pred') or {}, 'PROVEN' if ok else st, PRM):
                        JRN.append(dict(params_hash=PRMH, idx=i, T=T, f0=a_.get('f0'), f1=a_.get('f1'), pred=a_.get('pred'), plan=a_.get('plan'), route_taken=a_.get('route_taken'),
                                        early_sec=a_.get('early_sec'), verdict='PROVEN' if ok else st, secs=round(w, 3), att=att))
                except Exception as e: open(f'{H}/logs/anticipate.err', 'a').write(f'{now()} idx={i} journal skipped: {type(e).__name__}: {e}\n')   # journal never blocks a commit
            if ok:   # t106_nocond hard check at commit: the whole proof chain must be OPEN-P free (IND log incl. F1 reuse, t104/t106e rung, worker IND)
                _nb = _nc_chain_bad([ilog, (R['t104r'][1] if R.get('t104r') else None), (pre[2] if pre else None)], notes)
                if _nb:
                    ok = False; st = st + '_OPENP_ASSERT'; notes.append(f"ASSERT t106_nocond: OPEN-P in proof chain {sorted(set(map(str, _nb)))} -> refused, not committed")
                    gates.glog(H, gate='nocond_assert', idx=i, T=T, result='REFUSED', bad=sorted(set(map(str, _nb))))
            if not ok and st.startswith('UNPROVEN') and 'OVERLAP' not in st and 'IND_GATE' not in st and 'OPENP' not in st and os.path.exists(zd):
                rr = _rh_rescue(T, i, zd, env)   # t111 B2: LAST RESORT only (every unconditional route above has failed; FAILED.md would be written next)
                if rr is not None:
                    zdb = None   # t112 X1: zd rewritten by the rescue -> never reuse the earlier read
                    st, found, Na, Nb, tur, nbr, d, p = rr['st'], rr['found'], rr['Na'], rr['Nb'], rr['tur'], rr['nbr'], rr['d'], rr['p']
                    notes.append(rr['note']); ok = True; R['b0'] = None; RHW.add(i)   # t113_prov_harden: committed brackets come from fftzi_rh
                    if c['N_last_hi'] is not None:   # same contiguity rule as every window (a pair is two lines = 2 zeros)
                        zdb = None; ovN = c['N_last_hi'] - Na; ovB = _ovb(zd, A + OVL, _zdread(zd))   # zd was rewritten by the RH rescue: fresh read
                        if not (0 <= ovN and ovB <= ovN <= ovB + 1): ok = False; st = st + '_OVERLAP_MISMATCH'
                    gates.glog(H, gate='rh_last_resort', idx=i, T=T, result='PROVEN_RH' if ok else st, pairs=rr['npairs'], sec=rr['sec'])
            bsha = ''
            if ok:   # t106 (e)+(f): final bracket file = header + certified brackets, written atomically BEFORE the ledger row; its sha goes in the row
                data = R.get('hdr', '#\n').encode() + (zdb if zdb is not None and os.environ.get('X1', '1') == '1' else open(zd, 'rb').read())
                atomic_write(braw, data); bsha = hashlib.sha256(data).hexdigest()
            row = [i, T, lo, hi, tur, found, Na, Nb, st, d.get('v9_delta', ''), d.get('v9_P', ''), att, d.get('sec_all_attempts', ''), round(w, 3), ovN, ovB, now(), bsha, ';'.join(notes)]
            hdr = not os.path.exists(LED); ledger(row); c['ledger_rows'] = c.get('ledger_rows', 0) + 1 + hdr   # rows = file lines incl. header
            if not ok:
                if R.get('err', '').strip(): open(f'{H}/logs/w{i:07d}.err', 'w').write(R['err'])   # Fix A: FAILED.md below cites logs/w{i:07d}.err
                failmsg = f'window idx={i} T_arg={T} [{lo},{hi}] status={st} found={found} turing={tur} brackets={nbr} rc={p.returncode} attempts={att}'
                with open(FAIL, 'a') as f:
                    if R.get('b0'): f.write(f"# OPEN FAILURE {now()}\n{failmsg}\nclass B0 (sub-EPH close pair, t107_fixres R2): Arb lobe at u={R['b0']['u']} |Z|<={abs(R['b0']['zmid']) + R['b0']['zrad']:.3g} < EPH={R['b0']['eph']}; pair_cert (grid, vertex, Arb descent) did not certify ({R['b0']['pc']}); v9 ladder, MAXR=200 and close_pair not run (cannot certify below EPH); notes: {';'.join(notes)}. Checkpoint left at this window (not skipped). stderr: logs/w{i:07d}.err, json: logs/windows.jsonl idx={i}\n\n")
                    else: f.write(f'# OPEN FAILURE {now()}\n{failmsg}\nAfter full v9 retry ladder + MAXR=200 rung + close-pair gate (if eligible) + independent gates (if triggered); notes: {';'.join(notes)}. Checkpoint left at this window (not skipped). stderr: logs/w{i:07d}.err, json: logs/windows.jsonl idx={i}\n\n')
                c['failures'] += 1; rc = 2; STOPW.set()
                for f_ in pend: f_.cancel()
                for f_ in pend:   # in-flight windows finish, then are discarded (never committed past the failure)
                    if f_.cancelled(): continue
                    r_ = f_.result()
                    if r_ is None: continue   # N1: not started (stop flag)
                    for fn_ in (r_['braw'], r_['zd']):
                        if os.path.exists(fn_): os.remove(fn_)
                pend = []; break
            os.remove(zd)
            XZB.append(braw)
            if c['N_start'] is None: c['N_start'] = Na
            c['N_last_hi'] = Nb; c['zeros'] = Nb - c['N_start']; c['covered_hi'] = float(hi); c['windows'] += 1
            c['next_T'] = T + STEP; c['next_idx'] = i + 1; done += 1
            if st == 'PROVEN_RH':   # t111 B2: counted in windows/zeros/covered above (Nathan: fold into proven count) + its OWN counters / coverage index
                c['proven_rh'] = c.get('proven_rh', 0) + 1; c['zeros_rh'] = c.get('zeros_rh', 0) + found; c.setdefault('rh_idx', []).append(i); c.setdefault('rh_first_idx', i)
            else: c['proven_unconditional'] = c.get('proven_unconditional', 0) + 1   # B2
            _ot = os.times(); _cb, _cs = _commit_binary(R, i in RHW); cl.write(json.dumps(dict(commit=i, fin_new=FIN[nfin[0]:], t=round(time.time(), 3), m=round(time.monotonic(), 3), cpu=round(_ot[0] + _ot[1] + _ot[2] + _ot[3], 2), binary=_cb, binary_sha256=_cs)) + '\n'); nfin[0] = len(FIN); cl.flush(); os.fsync(cl.fileno()); c['clog_bytes'] = _sealed_end() + cl.tell(); LIDX.add(i); LAST = (i, hi, T)   # t106 commit log (B2: fsync); t109_logcompact: logical = sealed_end + live tell
            if done % CKE == 0 or not pend:
                save(c)
                if XZB:   # xz only committed windows' files, one process per checkpoint group
                    while len([q for q in xz if q.poll() is None]) >= XZPAR: time.sleep(0.05)
                    xz = [q for q in xz if q.poll() is None] + [subprocess.Popen(['taskset', '-c', XZCPUS, 'nice'] + _COMP_CMD + XZB)]; XZB = []
            st8['head'] = i + 1
            fill()
    except BaseException:   # t106_nocond N1 (Audit t106g3/failfix): crash path (rc 5): stop queued windows before exit, then re-raise unchanged
        STOPW.set()
        for f_ in pend: f_.cancel()
        ex.shutdown(wait=True, cancel_futures=True)   # in-flight windows finish (existing bounded timeouts); results discarded, nothing committed
        try:
            if gates.SHARED_POOL is not None: gates.SHARED_POOL.close(); gates.SHARED_POOL.join()
            if gates.FINDER_POOL is not None: gates.FINDER_POOL.close(); gates.FINDER_POOL.join()
        except Exception: pass
        open(f'{H}/logs/t103.log', 'a').write(f'{now()} t106_nocond N1: crash -> queued windows cancelled, none started after the crash\n')
        raise
    if not BGS['done']:   # t109_stream #3: nothing was committed (e.g. BATCH_WINDOWS=0): still apply the verdicts before the final save
        hm_ = _bg_gate()
        if hm_ is not None: return _bg_halt(hm_)
    ex.shutdown(wait=True)
    if gates.SHARED_POOL is not None: gates.SHARED_POOL.close(); gates.SHARED_POOL.join()
    if gates.FINDER_POOL is not None: gates.FINDER_POOL.close(); gates.FINDER_POOL.join()
    save(c)
    if XZB: xz.append(subprocess.Popen(['taskset', '-c', XZCPUS, 'nice'] + _COMP_CMD + XZB)); XZB = []
    for q in xz:
        if q.wait(): open(f'{H}/logs/xz.log', 'a').write(f'{now()} xz rc={q.returncode} (logged, batch not failed)\n')
    el = time.time() - t_start
    try:   # t106g: one tiny line per batch; host pause = realtime advance not matched by CLOCK_MONOTONIC (guest frozen)
        _hp = max(0.0, (time.time() - _bt0) - (time.monotonic() - _bm0))
        open(f'{H}/logs/t103.log', 'a').write(f'{now()} t106g batch timing: wall={el:.1f}s host_pause={_hp:.1f}s pause_excluded={el - _hp:.1f}s windows={done}\n')
    except Exception: pass
    _R = c.get('proven_rh', 0) - rh0; _Zr = c.get('zeros_rh', 0) - rz0
    _Nrh, _Zrh, _Irh = c.get('proven_rh', 0) or 0, c.get('zeros_rh', 0) or 0, c.get('rh_first_idx')
    # t111 B3 (Audit FAIL #2): the totals clause keys off CUMULATIVE proven_rh, not just this-batch R.
    # Never-RH ( _Nrh==0 ): the line is byte-identical to live. After any RH window, totals always say
    # "includes N_rh RH-assumed windows / Z_rh zeros (first idx I)" and the suffix never prints "not RH"
    # (this also applies to a later R=0 batch). This-batch wording: R>0 -> "windows certified: U + R PROVEN_RH ..."; R=0 -> "windows PROVEN (all unconditional ...)" for THIS batch.
    _fail = (f' | FAIL {failmsg}' if rc else '')
    _tot = f"total covered to {c['covered_hi']:.9e} ({c['zeros']} zeros since 3e12"
    if _Nrh: _tot += f"; includes {_Nrh} RH-assumed windows / {_Zrh} zeros (first idx {_Irh})"
    _tot += f"); failures {1 if rc else 0}; {el/60:.1f} min" + _fail
    _head = f"[NUM] batch {'OK' if rc == 0 else 'FAILED'}: T {h0:.9e}->{c['covered_hi']:.9e}, +{c['zeros'] - z0} zeros, "
    if _Nrh == 0:
        line = _head + f"{done} windows PROVEN (all unconditional: OPEN-P-free by commit check), " + _tot + ' (candidate, unrefereed; not RH)'
    elif _R == 0:
        line = _head + f"{done} windows PROVEN (all unconditional: OPEN-P-free by commit check), " + _tot + f' (candidate, unrefereed; RH assumed only in the {_Nrh} PROVEN_RH windows)'
    else:
        line = (_head + f"{done} windows certified: {done - _R} unconditional (OPEN-P-free by commit check) + "
                f"{_R} PROVEN_RH (rh_concav dip lemma, last resort; assumes RH; counted in proven total per Nathan; RH via Alpoge Lean proof, external, not checked by this pipeline; {_Zr} zeros in those windows), "
                + _tot + f' (candidate, unrefereed; RH assumed only in the {_Nrh} PROVEN_RH windows)')
    c['last_run'] = now(); c['last_result'] = line; c['clean'] = (rc == 0); save(c)   # t106b clean-shutdown marker
    open(f'{H}/logs/runs.log', 'a').write(c['last_run'] + ' ' + line + '\n')
    print(line); return rc
if __name__ == '__main__':
    try: sys.exit(main())
    except SystemExit: raise
    except Exception as e:
        import traceback; traceback.print_exc()
        print(f'[NUM] batch ERROR: driver crashed ({type(e).__name__}: {e}); checkpoint unchanged past last PROVEN window; see logs/driver.err'); sys.exit(5)
