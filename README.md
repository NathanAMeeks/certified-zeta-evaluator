# Certified zeta evaluator and contiguous verification database

**Nathan A. Meeks & Grok — [NUM]/[LEM] candidate, unrefereed. This does not prove RH.**
Internal numerical Audit reports are included for transparency; they are **not external peer review or mathematical certification**.

## Contents and provenance

- `proof-runtime/v9p/fftzi_v9.c`: exact v9p core used for the v9p(h) hybrid/gate lineage; C0 removable-singularity and Riemann–Siegel N-step fixes included. The `(h)` label denotes the hybrid search/gate configuration, not a separate C source. Core SHA256: `87c2ce27db4bb71b52074b3aebf0f69e0a56d785fb009abfd4a919fac8845bea` (byte-identical in the live, speed2/v9p and hybrid/v9p copies).
- `proof-runtime/gates.py`, `spotcheck/indgates.py`, `grs-src/`, G-Turing-P and Platt wrapper sources: referee/repair implementation snapshot. See [referee instructions](docs/REFEREE.md); do not run the historical production driver against a live database.
- [Build and tests](docs/BUILD.md), [data download and verification](docs/DATABASE.md), [publication limitations](docs/LIMITATIONS.md).
- Older evaluator sources and prior documentation are preserved separately; the current entry point is `proof-runtime/v9p/fftzi_v9.c`, not the older `c/interp/fftzi_v9.c`.
- Releases `r1`–`r4` (windows 0–775093) and the final evolved driver/gate working copy: see [release provenance](docs/RELEASE_PROVENANCE.md) and [`proof-runtime-r2-r4/`](proof-runtime-r2-r4/). The per-window hex-key manifests are on branch [`proofs-manifests-2026-11-30`](https://github.com/NathanAMeeks/certified-zeta-evaluator/tree/proofs-manifests-2026-11-30). GitHub release tags `r2`–`r4` are aliases of the Nov 7 `cdd86f869b` commit and do not identify the evolved driver/gate code that produced them; the published tags are unchanged. `proof-runtime/` remains the `r1` snapshot.
- Any future resume (`r5`+): [`proof-runtime-next/`](proof-runtime-next/) holds the t113_prov_harden driver (`RH_LAST` default `'0'`, startup provenance record, per-window `binary` in `commit_t106.jsonl`); see [release provenance](docs/RELEASE_PROVENANCE.md#next-run-driver-proof-runtime-next-r5).

## Committed database boundary

**775,094 contiguous PROVEN windows (`0–775093`), t = 3,000,000,000,000 → 3,007,968,709,400, 34,107,408,117 net zeros** (N-chain: N(start)=12,362,403,019,661, N(end of 775093)=12,396,510,427,778), across releases r1–r4.

**What backs the headline:** the boundary is a certified count resting on the v9p evaluator's trust base (Arb ball arithmetic, Gabcke, Turing/Trudgian, Lemma BL and the hand-derived double-precision bounds). The independent gate is a backstop on 43,058 of 775,094 windows (5.56%): r1 7,622/165,468 (4.61%), r2 16,009/271,984 (5.89%), r3 15,319/258,342 (5.93%), r4 4,108/79,300 (5.18%). The other 732,036 windows (94.44%) rest on the v9p trust base alone. See [external theorems, lemmas, and trust-base dependencies](#external-theorems-lemmas-and-trust-base-dependencies) and [release provenance](docs/RELEASE_PROVENANCE.md).

This is the project's candidate numerical verification record, conditional on its stated lemmas, implementation/library correctness, and the cited verification below 3e12. It is [NUM]/[LEM] candidate and unrefereed, and it does not prove RH. Net zeros are computed from the N-chain, subtracting overlaps (never the sum of per-window counts).

| Release | Windows | Height t | Net zeros added (N-chain) | Standalone net zeros in release | Proof-time raw-SHA coverage | Independent gates |
|---|---|---|---:|---:|---|---|
| [r1](https://github.com/NathanAMeeks/certified-zeta-evaluator/releases/tag/candidate-db-w165467-20261107) | `0–165467` (165,468) | 3,000,000,000,000 → 3,001,701,754,120 | 7,283,509,475 | 7,283,509,475 | 67,250/165,468; 98,218 legacy rows `0–98217` without proof-time raw SHA | Layered: G-Turing+G-RS, G-Platt; Arb re-referee 780/780 RESOLVED |
| [r2](https://github.com/NathanAMeeks/certified-zeta-evaluator/releases/tag/candidate-db-w165468-437451-20261116) | `165468–437451` (271,984) | 3,001,701,754,080 → 3,004,497,749,640 | 11,967,197,200 | 11,967,197,372 | 100% (271,984/271,984) | Layered: G-Turing+G-RS, G-Platt; Arb re-referee 1,688/1,688 RESOLVED |
| [r3](https://github.com/NathanAMeeks/certified-zeta-evaluator/releases/tag/candidate-db-w437452-695793-20261118) | `437452–695793` (258,342) | 3,004,497,749,600 → 3,007,153,505,400 | 11,367,337,641 | 11,367,337,813 | 100% (258,342/258,342) | G-Turing+G-RS only (0 G-Platt, 0 Arb-G-Turing+G-RS) |
| [r4](https://github.com/NathanAMeeks/certified-zeta-evaluator/releases/tag/candidate-db-w695794-775093-20261130) | `695794–775093` (79,300) | 3,007,153,505,360 → 3,007,968,709,400 | 3,489,363,801 | 3,489,363,972 | 100% (79,300/79,300) | G-Turing+G-RS only (0 G-Platt, 0 Arb-G-Turing+G-RS) |
| **Total** | **`0–775093` (775,094)** | **3,000,000,000,000 → 3,007,968,709,400** | **34,107,408,117** | **34,107,408,632** (includes 515 overlapping zeros twice) | | **43,058/775,094 (5.56%)** |

Adjacent releases overlap by 40 in t: each release after r1 starts 40 below the previous release's ending height. **Counting convention:** "Net zeros added" counts from the previous release's ending N, as in [SUMMARY.md](https://github.com/NathanAMeeks/certified-zeta-evaluator/blob/proofs-manifests-2026-11-30/proofs/manifests/SUMMARY.md), and these figures sum exactly to 34,107,408,117. "Standalone net zeros" are the `net_zeros` values in [releases.json](https://github.com/NathanAMeeks/certified-zeta-evaluator/blob/proofs-manifests-2026-11-30/proofs/manifests/releases.json), counted from each release's own starting N; they include zeros already counted at the end of the previous release: 172 in r2, 172 in r3 and 171 in r4 (515 in total). The r4 release notes quote the standalone figure.

The r2 release notes listed 1,632 windows as `CONDITIONAL(OPEN-P)`. The later retroactive `openp_arb_rereferee` audit resolved 2,468/2,468 cases across r1 (780) and r2 (1,688) as `RESOLVED (unconditional)` on pure Arb; see [release provenance](docs/RELEASE_PROVENANCE.md#per-release-provenance).

**Releases and manifests:**

- r1: [candidate-db-w165467-20261107](https://github.com/NathanAMeeks/certified-zeta-evaluator/releases/tag/candidate-db-w165467-20261107); repo manifest [`data/BOUNDARY.json`](data/BOUNDARY.json) / [`data/BRACKETS_SHA256.tsv`](data/BRACKETS_SHA256.tsv)
- r2: [candidate-db-w165468-437451-20261116](https://github.com/NathanAMeeks/certified-zeta-evaluator/releases/tag/candidate-db-w165468-437451-20261116)
- r3: [candidate-db-w437452-695793-20261118](https://github.com/NathanAMeeks/certified-zeta-evaluator/releases/tag/candidate-db-w437452-695793-20261118)
- r4: [candidate-db-w695794-775093-20261130](https://github.com/NathanAMeeks/certified-zeta-evaluator/releases/tag/candidate-db-w695794-775093-20261130)
- Combined r1–r4 manifests: branch [`proofs-manifests-2026-11-30`](https://github.com/NathanAMeeks/certified-zeta-evaluator/tree/proofs-manifests-2026-11-30)

### r1 detail (first release only, windows 0–165467)

For r1, the inspected checkpoint and contiguous `PROVEN` ledger agree on **165,468 windows, indices 0–165467**, covering **t = 3,000,000,000,000 through 3,001,701,754,120**. Endpoint counts: N(start)=12,362,403,019,661; N(end)=12,369,686,529,136; net **7,283,509,475 zeros**, subtracting overlaps (never the sum of per-window counts).

R1 preparation validated the committed ledger/count chain and artifact inventory; it did not independently rerun all seven billion endpoint proofs. At the time of r1, the halted/uncommitted **window 165468 was excluded**, even though a later independent gate result existed for it; window 165468 was later resolved and published in r2. Nine non-PROVEN attempt rows are not part of the committed r1 database.

The complete r1 compressed bracket files, normalized committed ledger, checkpoint and selected proof journals are prepared as bulk release assets, **not merely a count or summary**. See [`data/BOUNDARY.json`](data/BOUNDARY.json) and the [data download instructions](docs/DATABASE.md). Complete r1 data: [candidate database release](https://github.com/NathanAMeeks/certified-zeta-evaluator/releases/tag/candidate-db-w165467-20261107). Download all chunks and SHA256SUMS; the automatic source ZIP is not the database.

**Trust base vs. per-window re-attestation:** For the committed 165,468-window ledger (`0..165467`) as a whole, Lemma BL and the hand-derived double-precision bounds sit in the trust base for the **157,846 windows (95.39%)** proved by `v9p` alone. The remaining **7,622 windows (4.61%)** failed `v9p`'s first-pass certification (7,619 via `close_pair_chunked` repair on the hardest close-pair cases, plus 3 boundary/`gate_ladder` escalations) and required sign-off from an independent gate (`8,618` rows in `fixes_ledger.csv` across `independent:G-Turing+G-RS` [6,954 unique windows], `independent:Arb-G-Turing+G-RS` [752], `independent:G-Platt` [749], and 2 combined rows, including `openp_arb_rereferee` re-checks; in-path `c0_cut` [6,479] and `nstep` [184] fixes stay inside `v9p`). The pure-Arb fallback in `proof-runtime/spotcheck/indgates.py` (and `proof-runtime/platt_wrap.c` via FLINT's Platt evaluator, which avoids Riemann–Siegel and Gabcke) removes Lemma BL and the double-precision tier from the trust base one window at a time, at a cost of roughly hours per window on pure Arb—so rerunning all 165,468 windows is not claimed. That makes a referee's trade explicit: re-prove Lemma BL and the double-precision bounds once, or spot-check N windows in pure Arb. To sample by proof path, join `committed_ledger.csv` with `fixes_ledger.csv` on `idx` (`gate` starting with `independent:` marks the 7,622 independently gated windows; all other 157,846 committed indices were proved by `v9p` alone). Window width note: `idx 0..35` (36 windows) have width `30,960` (0 independently gated); all remaining 165,432 committed windows (`idx 36..165467`) have uniform width `10,320` (7,622 independently gated, 4.61%), so the gated rate is not a mid-run window-size artifact.

Credit: Nathan A. Meeks & Grok.

## External theorems, lemmas, and trust-base dependencies

Every window proof in this repository is conditional on the following four layers (candidate, unrefereed; nothing here proves RH):

1. **Classical analytic and topological theorems:**
   - **Functional equation and Hardy's `Z(t)`:** `Z(t) = exp(i * theta(t)) * zeta(1/2 + i*t)` is real and analytic on `R` with the same zeros (and multiplicities) as `zeta(1/2 + i*t)`.
   - **Intermediate Value Theorem:** each certified sign change `Z(x) * Z(y) < 0` guarantees an odd-order zero on the critical line; `S` pairwise-disjoint sign-change intervals give the lower bound `S <= N(b) - N(a)`.
   - **Riemann–von Mangoldt formula and Argument Principle:** `N(t) = theta(t)/pi + 1 + S(t)` counts all critical-strip zeros with multiplicity; off-line zeros come in conjugate/symmetric pairs, so matching `S = N^+ - N^-` forces every zero in `(a, b]` to be simple and on the critical line.
2. **Published explicit bounds and prior record (cited, not re-proved here):**
   - **Gabcke (1979), Satz 4.2.3 / Formula 8:** Riemann–Siegel remainder `|R_0(t)| <= 0.127 * t^(-3/4)` for `t >= 200` ([`docs/GABCKE_CHECK.md`](docs/GABCKE_CHECK.md); bypassed on `G-Platt`).
   - **Turing's method + Trudgian (2011), *Math. Comp.* 80, Thm 2.2:** `|integral_{t1}^{t2} S(t) dt| <= 2.067 + 0.059 * log(t_2)` for `t_2 > t_1 > 168*pi` ([`docs/TRUDGIAN_SOURCES.md`](docs/TRUDGIAN_SOURCES.md)), used to bracket `N(a)` and `N(b)`.
   - **Higham (2002), Thm 24.2:** radix-2 IEEE-754 double-precision FFT forward-error enclosure.
   - **Platt–Trudgian (2021), *Bull. LMS* 53 (arXiv:2004.09765):** verified base range `[0, 3e12]` extended by our contiguous `N`-chain.
3. **Own hand-derived lemmas (candidate, unrefereed — awaiting human referee):**
   - **Lemma BL ([`docs/SPEED2.md`](docs/SPEED2.md) §2):** Gaussian-windowed sinc interpolation of the finite Riemann–Siegel main sum via Poisson summation and an `erfc` aliasing bound.
   - **Double-precision rounding and phase bounds ([`docs/SPEED.md`](docs/SPEED.md), [`proof-runtime/WHITEPAPER.md`](proof-runtime/WHITEPAPER.md)):** hand-derived IEEE-754 double error radii (`EPH`, `eps_t`, `rsbatch` Cody–Waite/Horner bounds); bypassed on pure-Arb [`proof-runtime/spotcheck/indgates.py`](proof-runtime/spotcheck/indgates.py) and `G-Platt`.
   - **Gate and splice soundness lemmas ([`proof-runtime/WHITEPAPER.md`](proof-runtime/WHITEPAPER.md) §G):** Lemma CP, Theorem G3 (chunked splice), Lemma G1 + G2-cut (C0 removable-singularity Dedekind-cut sinc enclosure), and Lemma G2 (`N`-step split).
4. **Software and hardware trust base:**
   - **FLINT 3 / Arb** (ball arithmetic, `acb_lgamma`, `arb_sin_cos`, `acb_zeta`, and FLINT's Platt evaluator in `proof-runtime/platt_wrap.c`), **GMP/MPFR**, IEEE-754 double round-to-nearest (`-ffp-contract=off`, no `-ffast-math`), and compiler/CPU hardware.

## Supplied benchmark chart (unchanged original)

![Clock-normalized per-core comparison](docs/rh_percore_6way.png)

Exact supplied PNG SHA256: `7499d1f43f09520e5ffb479bead4e283c62c81d6717825514a6440b9476895a3`.

These are heterogeneous benchmark estimates, not controlled head-to-head comparisons. Public Platt/Gourdon figures are crude normalizations from published totals and have not been reproduced here. v9p(h)'s **83.3** is an idle-box, 12-window single-core estimate (0.0050 core-ms/zero at 2.4 GHz), not end-to-end database/referee throughput: it excludes hard repair cases, independent gates and ledger overhead. Internal Audit observed 48–59 units under shared load and one failed first attempt in 40 windows. T106c **19.8** is a shared-host scratch benchmark, **not live**: 17,599,347 net zeros / (46,400 ms × 8 allocated CPUs × 2.4 GHz) = 19.755. Do not use the overlapping sum or CPU-time-normalized ~27. Historic HYB_VC=1 timing results do not authorize sharing G-Turing and G-RS referee values; keep **HYB_VC=0 and PC_FAST=0** for referee handoffs.

Credit Nathan A. Meeks for the midpoint sign-flip probe, v8 cache, v9, Dedekind-cut enclosure, center-outward close-pair search, and ledger-driven lemma extension. Third-party FLINT/Arb, GMP, MPFR and other dependencies retain their own licensing and attribution; no third-party binaries are bundled.
