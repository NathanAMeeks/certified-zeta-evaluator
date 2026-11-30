# Hex-key proof manifest — windows 0–775093

Nathan A. Meeks & Grok. Written 2026-11-30, America/Phoenix (MST).

**Candidate, unrefereed numerical results. This is not a proof of the Riemann Hypothesis.**

This folder is the compact local hex-key record for every committed window from the start of the 3×10¹² run through window 775093. Each row holds the window id, Turing zero count, final status, SHA-256 of the compressed bracket file (`.txt.xz`), and the CZE release (`r1`–`r4`) that stores that file inside `proof-data.tar.part*`. Bracket bytes themselves live on GitHub, not in this folder.

## Coverage

| Item | Value |
|---|---|
| Windows | 0–775093 (775,094 windows, contiguous) |
| Final status | All 775,094 **PROVEN** (0 remain failed) |
| Coverage | t = 3,000,000,000,000 → 3,007,968,709,400 |
| Net zeros (N-chain) | 34,107,408,117 = N(hi of 775093) 12,396,510,427,778 − N_start 12,362,403,019,661 |
| Next excluded window | 775094 (run is stopped; last run 2026-11-22 3:19 AM MST) |

The Turing zero-count column sums to a larger number than the N-chain total because adjacent windows overlap. Use the N-chain figure for net zeros.

## Releases

| Code | Windows | Net zeros after previous release | Release |
|---|---:|---:|---|
| r1 | 0–165467 (165,468) | 7,283,509,475 | https://github.com/NathanAMeeks/certified-zeta-evaluator/releases/tag/candidate-db-w165467-20261107 |
| r2 | 165468–437451 (271,984) | 11,967,197,200 (cumulative 19,250,706,675) | https://github.com/NathanAMeeks/certified-zeta-evaluator/releases/tag/candidate-db-w165468-437451-20261116 |
| r3 | 437452–695793 (258,342) | 11,367,337,641 (cumulative 30,618,044,316) | https://github.com/NathanAMeeks/certified-zeta-evaluator/releases/tag/candidate-db-w437452-695793-20261118 |
| r4 | 695794–775093 (79,300) | 3,489,363,801 (cumulative 34,107,408,117) | https://github.com/NathanAMeeks/certified-zeta-evaluator/releases/tag/candidate-db-w695794-775093-20261130 |

Standalone hex-proof tables for the earlier ranges (not inside the tars) are attached to the r4 release: `w0-437451_proofs.tsv.xz` and `w437452-695793_proofs.tsv.xz`.

See `releases.json` for tags, asset-name pattern, and per-release stats. Every `r1`–`r4` database release is a prerelease and is labeled candidate/unrefereed.

## Historical failures (all later resolved)

These windows had a non-PROVEN attempt and were later committed as PROVEN. Details are in `historical_failures.tsv`. Window **165468** was excluded from the first release and published, resolved, in r2.

| idx | First failure (America/Phoenix) | Final status | Release |
|---:|---|---|---|
| 36 | UNPROVEN_budget 2026-10-28 7:41 PM MST | PROVEN | r1 |
| 226 | UNPROVEN_budget 2026-10-28 7:44 PM MST | PROVEN | r1 |
| 308 | UNPROVEN_budget 2026-10-28 7:52 PM MST | PROVEN | r1 |
| 519 | UNPROVEN_budget 2026-10-28 8:19 PM MST | PROVEN | r1 |
| 8758 | UNPROVEN_budget 2026-10-29 3:49 PM MST | PROVEN | r1 |
| 10202 | UNPROVEN_budget 2026-10-29 10:40 PM MST | PROVEN | r1 |
| 38498 | PROVEN_IND_GATE_FAILED 2026-10-30 9:14 PM MST | PROVEN | r1 |
| 87817 | UNPROVEN_budget 2026-11-01 3:52 PM MST | PROVEN | r1 |
| **165468** | UNPROVEN_budget 2026-11-02 10:38 PM MST | PROVEN | r2 |
| 332152 | PROVEN_IND_GATE_FAILED 2026-11-09 2:19 PM MST | PROVEN | r2 |
| 537194 | UNPROVEN_budget twice, 2026-11-17 3:28 AM and 10:38 AM MST | PROVEN | r3 |

No historical failure falls in r4 (695794–775093).

## Files here

| File | What it is |
|---|---|
| `SUMMARY.md` | This note |
| `LINKS.md` | Repo, commit, and release URLs for future reference |
| `windows.tsv.xz` | One row per window: `idx`, `zeros`, `status`, `hist_fail`, `compressed_sha256`, `release` |
| `historical_failures.tsv` | The 11 windows above |
| `releases.json` | Release metadata and the same failure list in JSON |
| `DELETION_LOG.md` | Written when local copies are removed after a hash check (if/when that step runs) |

To read the table: `xzcat windows.tsv.xz | less`. To check one window’s hex: `xzcat windows.tsv.xz | awk -F'\t' '$1==165468 {print}'`.

SHA-256 values are of the compressed bracket file (`brackets/wNNNNNNN_T….txt.xz`). The file itself is a member of that release’s `proof-data.tar.part*` archive, not a standalone asset.
