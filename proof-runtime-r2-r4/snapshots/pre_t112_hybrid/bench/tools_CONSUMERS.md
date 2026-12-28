# t111 B4: consumers of ledger status == PROVEN / PROVEN_RH (Nathan A. Meeks & Grok). Scratch copies of the modified tools live in this directory and are in LAUNCH_B4.
## Fixed in this bundle
- driver_t106.py batch line (and existing PROVEN_RH ledger/restart/verify filters from B2/B3). Totals key off cumulative proven_rh. Unchanged in B4.
- tools/status.sh — drop-in for live /workspace/rh_extend/status.sh (RHX_HOME for tests). Unchanged in B4.
- tools/prep.py — drop-in fix of scratch/publish_w695793/prep.py (template for the next release). Unchanged in B4.
- tools/make_csv.py — drop-in for live bench/make_csv.py (BENCH_HOME / argv[1] for tests). B4: rh_windows/rh_zeros are per-batch (from "R PROVEN_RH (... Zr zeros in those windows)", 0 if absent); rh_windows_cum/rh_zeros_cum hold the cumulative includes-clause.
- tools/spot.py — drop-in for live spotcheck/spot.py. B4: includes PROVEN_RH; counts rh_concav_pair 1of2/2of2 lines as zeros; does not sign-test tagged pair lines (labelled rh_pair_skipped / rh_pair_lines, never 'samesign' in bad).
- tools/ind_test.py — drop-in for live spotcheck/ind_test.py. B4: PROVEN_RH windows are labelled and skipped (result=SKIPPED); G-Turing+G-RS is not run on them (same-sign pair lines cannot pass G-RS).
- tools/build_proofs.py — drop-in for scratch/publish_w695793/build_proofs.py (the proofs-tsv builder). B4: parses prep's "|rh_pair" stats suffix (no crash); adds rh_pair column; header is honest about PROVEN_RH when any such window is present (status column note). PREP_WORK / PREP_LO / PREP_HI / PROOFS_OUT for tests.
## Inspected, no change needed
- driver internals (verify_brackets, LIDX/LAST, ledger guard) already accept PROVEN_RH (B2).
- gates.py `d.get('status')=='PROVEN'` refers to fftzi JSON status, not the ledger column.
- spotcheck/indgates.py read_br already uses split()[:2]; openp_steps unchanged.
- anticipate.py journals the window verdict string it is given (PROVEN_RH is already passed through).
- scratch/publish_w437451/prep.py is the previous published release; not the next-release template.
- scout.py and charts: hand-entered numbers / "all windows unconditional" prose; no status==PROVEN filter. Would need a manual relabel after an RH window is published.
- Historical scratch copies of drivers/status.sh and *.pre* backups are not live tools.
