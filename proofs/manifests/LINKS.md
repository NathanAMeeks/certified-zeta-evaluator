# Links for future reference

Nathan A. Meeks & Grok. Written 2026-11-30, America/Phoenix (MST).

Public GitHub copies plus the local working copy on this computer are the intended record. No separate algo backup tarball and no Drive upload of code were made (Nathan, 2026-11-30 4:53 AM MST: one local copy or Drive, plus GitHub, is enough).

All ζ / Λ items below are **candidate and unrefereed** and are **not a proof of RH or of Λ = 0**.

## Repositories

| Repo | URL | Tip (as of 2026-11-30) | One-line description |
|---|---|---|---|
| certified-zeta-evaluator | https://github.com/NathanAMeeks/certified-zeta-evaluator | `cdd86f869b4ba54e21d4290f7830c12ee0c0bd94` (`main`) | Arb-certified FFT-batched Riemann–Siegel Z evaluator and Turing/Trudgian completeness check; database releases are attached here. |
| lambda-route-record | https://github.com/NathanAMeeks/lambda-route-record | `d0c1c8cf88e340efe0a68cdc7e811551ed71bb47` (`main`) | Record of the Λ-route U candidates, the 2026-11-29 Alpöge test, C3/C5/Raymond packets, and Lean GS/GM/RS sketches. |
| ver3-rh-dec2nd2025 | https://github.com/NathanAMeeks/ver3-rh-dec2nd2025 | `f38cab2ab10a447e47a1798a566440c53736af35` (`master`) | Dec 2, 2025 Leech-lattice Kähler / Li-positivity drafts, plus the numerical test that E(n) and D(n) do not track λ_n. |
| drake-equation-model | https://github.com/NathanAMeeks/drake-equation-model | `393a7b1e04edecfddba30f2e778e5f4571b40569` (`main`) | Time-aware extended Drake equation; v8 headline code is in the repo, sample arrays and SETI data are in releases. |
| modulus-turing | https://github.com/NathanAMeeks/modulus-turing | `0ff7fa30fa58b65f7eff7229602e0820ba70ae5e` (`master`) | Experimental subset-sum hybrid (tilted Fourier certificate, Bareiss LLL, MITM). Does not prove P=NP. |
| grokbot-token-efficiency | https://github.com/NathanAMeeks/grokbot-token-efficiency | `6b9a4d41b61be617f63b3e9490cef04128927015` (`main`) | Grok Bot token-efficiency rules and notes. |

## Notable commits

| Commit | URL | One-line description |
|---|---|---|
| CZE v9p(h) + first DB manifest | https://github.com/NathanAMeeks/certified-zeta-evaluator/commit/cdd86f869b4ba54e21d4290f7830c12ee0c0bd94 | Publish candidate v9p(h), referee sources, benchmark chart, and committed-database manifest (2026-11-07 8:17 PM MST). Database releases r2–r4 are tagged at this same commit, with no extra code commit. |
| lambda-route-record initial | https://github.com/NathanAMeeks/lambda-route-record/commit/4bc5f902cd8652722a3790abe2e2a87892b9f34b | Initial RECORD and the 2026-11-29 C5-vs-RH test (9:51 PM MST). |
| lambda-route-record packets | https://github.com/NathanAMeeks/lambda-route-record/commit/d0c1c8cf88e340efe0a68cdc7e811551ed71bb47 | Add C3, C5, and Raymond referee packets and Lean GS/GM/RS sketches (2026-11-30). Emails in the Raymond manuscript copies were redacted; the internal referee-contact list was not included. |
| ver3 drafts | https://github.com/NathanAMeeks/ver3-rh-dec2nd2025/commit/4efe9ff22c6758eb97cb2f63e7194bc1c36627a6 | Add the Dec 2, 2025 Leech–Li drafts. Conditional on two conjectures. Does not prove RH. |
| ver3 numerical test | https://github.com/NathanAMeeks/ver3-rh-dec2nd2025/commit/f38cab2ab10a447e47a1798a566440c53736af35 | Numerical test of E(n), D(n) vs Li coefficients. Test only, not a proof. |
| Drake v8 headline code | https://github.com/NathanAMeeks/drake-equation-model/commit/cdc0fd7c4ad2a40b2a16478a6fab6bfbe071e8f4 | Publish Drake model v8 as the headline (radio-or-better median 73.5). |
| Drake MANIFEST pointer | https://github.com/NathanAMeeks/drake-equation-model/commit/393a7b1e04edecfddba30f2e778e5f4571b40569 | Point v8 publish rows at cdc0fd7. |

Local CZE `main` is diverged from origin (`ahead 2, behind 9`). Those two local Oct 18 Gabcke/Trudgian commits were **not** pushed. Origin already has that work under other SHAs plus v7/v8/v9p.

## Certified-zeta-evaluator database releases

| Tag | URL | One-line description |
|---|---|---|
| candidate-db-w165467-20261107 | https://github.com/NathanAMeeks/certified-zeta-evaluator/releases/tag/candidate-db-w165467-20261107 | r1: windows 0–165467 (165,468 PROVEN; 7,283,509,475 net zeros; 19.766 GB proof data). Window 165468 was excluded here and later resolved in r2. Prerelease, unrefereed, not a proof of RH. Published 2026-11-08 3:32 AM MST. |
| candidate-db-w165468-437451-20261116 | https://github.com/NathanAMeeks/certified-zeta-evaluator/releases/tag/candidate-db-w165468-437451-20261116 | r2: windows 165468–437451 (271,984 PROVEN; 11,967,197,200 net zeros). Prerelease, unrefereed, not a proof of RH. Published 2026-11-16 8:58 AM MST. |
| candidate-db-w437452-695793-20261118 | https://github.com/NathanAMeeks/certified-zeta-evaluator/releases/tag/candidate-db-w437452-695793-20261118 | r3: windows 437452–695793 (258,342 PROVEN; 11,367,337,641 net zeros; 0 OPEN-P). Prerelease, unrefereed, not a proof of RH. Published 2026-11-18 9:39 PM MST. |
| candidate-db-w695794-775093-20261130 | https://github.com/NathanAMeeks/certified-zeta-evaluator/releases/tag/candidate-db-w695794-775093-20261130 | r4: windows 695794–775093 (79,300 PROVEN; 3,489,363,801 net zeros beyond r3; cumulative 34,107,408,117). Also hosts the previously local `w0-437451_proofs.tsv.xz` and `w437452-695793_proofs.tsv.xz`. Prerelease, unrefereed, not a proof of RH. Tagged at `cdd86f869b`. |

## Drake-equation-model data releases

| Tag | URL | One-line description |
|---|---|---|
| seti-data-2026-11-09 | https://github.com/NathanAMeeks/drake-equation-model/releases/tag/seti-data-2026-11-09 | Raw SETI segment: Breakthrough Listen GBT 3I/ATLAS plus Voyager-1 control (2026-11-09). |
| data-2026-11-09 | https://github.com/NathanAMeeks/drake-equation-model/releases/tag/data-2026-11-09 | Model sample arrays through the pre-v8 / v5 era (2026-11-09). |
| data-v8-2026-11-30 | https://github.com/NathanAMeeks/drake-equation-model/releases/tag/data-v8-2026-11-30 | v8 headline and one-at-a-time ablation sample arrays plus `best_*.json` (32 data files + SHA256SUMS). Code was already in the repo; these arrays were not in the Nov 9 data release. |

## Existing Google Drive project folder

https://drive.google.com/drive/folders/1w6_3lPKPVLTlYRBtrNN2jiT8vIslAwR_ — existing home for important project files (already used). No new algo-backup upload was made on 2026-11-30.

## Hex-key manifest branch (2026-11-30)

Local `certified-zeta-evaluator` `main` is diverged from origin (`ahead 2, behind 9`), so this was pushed on a new branch rather than fast-forwarded to `main`. Those two local commits were not pushed.

| Item | URL | One-line description |
|---|---|---|
| Branch `proofs-manifests-2026-11-30` | https://github.com/NathanAMeeks/certified-zeta-evaluator/tree/proofs-manifests-2026-11-30 | Hex-key manifests for windows 0–775093 under `proofs/manifests/`. |
| Commit `53d0089` | https://github.com/NathanAMeeks/certified-zeta-evaluator/commit/53d0089ae797419365456642d6c0633598b5b8d5 | Add windows.tsv.xz, SUMMARY, LINKS, and the historical-failure table. Candidate, unrefereed. Does not prove RH. |
