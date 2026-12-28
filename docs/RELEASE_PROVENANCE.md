# Release provenance, r1–r4 (windows 0–775093)

**Nathan A. Meeks & Grok — [NUM]/[LEM] candidate, unrefereed. This does not prove RH, and no RH claim is made.**

Written 2026-12-28 (America/Phoenix, MST) from the live working directory `/workspace/rh_extend` (read-only) and from the GitHub release and tag metadata. Counts below were recomputed from `ledger.csv` (SHA-256 `ebca5f98e5a6b284bfe7d38b1c9e372bfd892f1efbd06f07c7be13f673ff5a67`) and `fixes_ledger.csv` (SHA-256 `b3eb3ab9733ba6dd65b91a4169e04527754edebe9a1b0a163b05695520234999`).

Across all four releases: **windows 0–775093 (775,094 windows), t = 3,000,000,000,000 → 3,007,968,709,400, net 34,107,408,117 zeros** (N-chain: N(hi of 775093) 12,396,510,427,778 − N(start) 12,362,403,019,661). The hex-key manifest for this range is on branch [`proofs-manifests-2026-11-30`](https://github.com/NathanAMeeks/certified-zeta-evaluator/tree/proofs-manifests-2026-11-30) (`proofs/manifests/`).

## Tag note

The four database releases are prereleases. Their tags are:

| Release | Tag | Release URL | Tag commit |
|---|---|---|---|
| r1 | `candidate-db-w165467-20261107` | https://github.com/NathanAMeeks/certified-zeta-evaluator/releases/tag/candidate-db-w165467-20261107 | `cdd86f869b4ba54e21d4290f7830c12ee0c0bd94` (2026-11-07) |
| r2 | `candidate-db-w165468-437451-20261116` | https://github.com/NathanAMeeks/certified-zeta-evaluator/releases/tag/candidate-db-w165468-437451-20261116 | `cdd86f869b4ba54e21d4290f7830c12ee0c0bd94` |
| r3 | `candidate-db-w437452-695793-20261118` | https://github.com/NathanAMeeks/certified-zeta-evaluator/releases/tag/candidate-db-w437452-695793-20261118 | `cdd86f869b4ba54e21d4290f7830c12ee0c0bd94` |
| r4 | `candidate-db-w695794-775093-20261130` | https://github.com/NathanAMeeks/certified-zeta-evaluator/releases/tag/candidate-db-w695794-775093-20261130 | `cdd86f869b4ba54e21d4290f7830c12ee0c0bd94` |

**GitHub release tags r2–r4 are aliases of the Nov 7 `cdd86f869b` commit and do not identify the evolved driver/gate code that produced them.** The published tags are not rewritten or re-tagged. The evolved driver/gate snapshot is committed on `main` under [`proof-runtime-r2-r4/`](../proof-runtime-r2-r4/) so the sources can be read from GitHub alone; that folder is the final working copy, not the code pinned by those tags.

## Per-release provenance

Net zeros per release are counted on the N-chain from the previous release's ending N, so the boundary overlap is not counted twice. "Raw-SHA coverage" is the share of committed PROVEN rows whose ledger row carries the proof-time raw bracket SHA-256.

| | r1 | r2 | r3 | r4 |
|---|---|---|---|---|
| Tag | [`candidate-db-w165467-20261107`](https://github.com/NathanAMeeks/certified-zeta-evaluator/releases/tag/candidate-db-w165467-20261107) | [`candidate-db-w165468-437451-20261116`](https://github.com/NathanAMeeks/certified-zeta-evaluator/releases/tag/candidate-db-w165468-437451-20261116) | [`candidate-db-w437452-695793-20261118`](https://github.com/NathanAMeeks/certified-zeta-evaluator/releases/tag/candidate-db-w437452-695793-20261118) | [`candidate-db-w695794-775093-20261130`](https://github.com/NathanAMeeks/certified-zeta-evaluator/releases/tag/candidate-db-w695794-775093-20261130) |
| Tag commit | `cdd86f869b` | `cdd86f869b` (alias of the Nov 7 commit; does not identify the evolved r2 code) | `cdd86f869b` (alias of the Nov 7 commit; does not identify the evolved r3 code) | `cdd86f869b` (alias of the Nov 7 commit; does not identify the evolved r4 code) |
| Windows | 0–165467 (165,468) | 165468–437451 (271,984) | 437452–695793 (258,342) | 695794–775093 (79,300) |
| Height t | 3,000,000,000,000 → 3,001,701,754,120 | 3,001,701,754,080 → 3,004,497,749,640 | 3,004,497,749,600 → 3,007,153,505,400 | 3,007,153,505,360 → 3,007,968,709,400 |
| Window width | 36 × 30,960 (idx 0–35) + 165,432 × 10,320 | uniform 10,320 | uniform 10,320 | uniform 10,320 |
| Net zeros (N-chain) | 7,283,509,475 | 11,967,197,200 | 11,367,337,641 | 3,489,363,801 |
| Proof-time raw-SHA coverage | 67,250 / 165,468 (98,218 legacy rows, idx 0–98217, have none) | 271,984 / 271,984 (100%) | 258,342 / 258,342 (100%) | 79,300 / 79,300 (100%) |
| Independently gated windows | 7,622 / 165,468 (4.61%) | 16,009 / 271,984 (5.89%) | 15,319 / 258,342 (5.93%) | 4,108 / 79,300 (5.18%) |
| Independent-gate rows | 8,618 | 18,209 | 15,819 | 4,249 |
| Gate paths | `independent:G-Turing+G-RS` 7,058 rows (6,954 windows); `independent:Arb-G-Turing+G-RS` 780 rows (752 windows); `independent:G-Platt` 778 rows (749 windows); plus 2 combined rows (`independent:G-Platt+G-Turing+G-RS`, `independent:G-Turing(hinted)+G-RS`) | `independent:G-Turing+G-RS` 14,827 rows (14,572 windows); `independent:G-Platt` 1,694 rows (1,632 windows); `independent:Arb-G-Turing+G-RS` 1,688 rows (1,632 windows) | all `independent:G-Turing+G-RS` (15,819 rows, 15,319 windows); 0 `G-Platt`, 0 `Arb-G-Turing+G-RS` | all `independent:G-Turing+G-RS` (4,249 rows, 4,108 windows); 0 `G-Platt`, 0 `Arb-G-Turing+G-RS` |
| Layered gates | r1 included `G-Platt` and `Arb-G-Turing+G-RS` re-refereeing | r2 included `G-Platt` and `Arb-G-Turing+G-RS` re-refereeing | r3 used `independent:G-Turing+G-RS` only | r4 used `independent:G-Turing+G-RS` only |
| Driver/gate code as run | `proof-runtime/` (r1 snapshot) | Exact intermediate r2 driver/gate code as run is not preserved as a release snapshot; see backups below. Counts reconstructed from `fixes_ledger.csv` and `ledger.csv`. | Exact intermediate r3 driver/gate code as run is not preserved as a release snapshot; see backups below. Counts reconstructed from `fixes_ledger.csv` and `ledger.csv`. | Final r4-era code is partly preserved in `logs/pre_t112_hybrid/` (taken 2026-11-29, before t112, after the run stopped). The committed `proof-runtime-r2-r4/` Python files are later than that. |

Adjacent releases overlap by 40 in t, which is why each release's starting height is 40 below the previous ending height.

An independently gated window is a distinct `idx` with at least one `fixes_ledger.csv` row whose `gate` starts with `independent:`. Nine non-window rows in `fixes_ledger.csv` (scratch tests and deployment notes, `idx` values such as `t92`) are excluded. In-path `c0_cut` and `nstep` rows stay inside `v9p` and are not independent gates.

## r4 trigger breakdown: 4,108 independently gated windows vs 3,328 `close_pair_chunked` rows

In r4, `close_pair_chunked` has 3,328 rows on 3,328 windows, and 4,108 windows have an `independent:` row. The two sets are not nested:

| r4 group | Windows | Evidence |
|---|---:|---|
| `close_pair_chunked` SPLICED, then `independent:G-Turing+G-RS` | 3,326 | ledger note `HEUR-gate:close_pair(centre-out, Nathan A. Meeks)` plus `IND-gate:RESOLVED(G-Turing+G-RS)` |
| `close_pair_chunked` failed (`final_chunk_unproven_or_N_mismatch`), no independent gate | 2 | idx 730593 and 737304. The splice returned none; the committed PROVEN rows have empty notes, `delta=0.2`, `attempts=4`, and `windows.jsonl` records `status=PROVEN` with `found` equal to the Turing count, i.e. a later v9p ladder attempt proved the window directly. |
| pairseek close-pair chunk, `independent:G-Turing+G-RS`, **no** `close_pair_chunked` row | 749 | trigger `close_pair_chunk`; ledger note `HEUR-gate:close_pair(pairseek certified BL-probe pair search, Nathan A. Meeks & Grok) ... fastpath;IND-gate:RESOLVED(G-Turing+G-RS)`. pairseek logs its own `pairseek` rows in `logs/gates.jsonl`, not `close_pair_chunked` rows in `fixes_ledger.csv`. |
| `turing_end_unpinned` whole-window referee only, no `close_pair_chunked` row | 33 | trigger `turing_end_unpinned`; ledger note `IND-gate:t106e deficit1 turing_end_unpinned RESOLVED ... (G-Turing, not v9)` |
| **Independently gated total** | **4,108** | 3,326 + 749 + 33 |

Check: 3,328 `close_pair_chunked` windows = 3,326 + 2. 4,108 − 3,328 = 780 = 749 + 33 − 2.

Three further r4 windows (included in the 3,326) also have a `turing_end_unpinned` independent row before the close-pair splice; 36 r4 windows have a `turing_end_unpinned` independent row in total (33 + 3). Of the 1,496 r4 windows whose ledger note mentions pairseek, 749 went to the independent G-Turing+G-RS referee and 747 were resolved by the pairseek Arb `indgates.sgn` re-check (`pairseek_arb`, a HEUR route, not an `independent:` row).

## Intermediate backups on disk

`/workspace/rh_extend` does contain intermediate copies of the driver and gates, named by deployment rather than by release. They are **not** copied into this repository. They show that the driver and gates changed several times inside r2–r4, and that the final working copy is later than the run.

| Backup (under `/workspace/rh_extend`) | What it precedes | `driver_t106.py` | `gates.py` | `indgates.py` |
|---|---|---|---|---|
| `gates.py.preW332152` | window 332152 fix (inside r2) | — | `8aebd80b469949c9dcd18cac7e559c613d180765b73499f54133236a6f068293` | — |
| `logs/pre_t106_nocond/` | t106_nocond resume at 437452 (start of r3, 2026-11-16 18:10 MST) | `2dc3e22bc4a2ea3c92a4b027917382c3b79d423b07d0a787e83931d1882d7a8b` | `eeeecee1a86d8aca0fb6e9e990fa92a5079a7d476619763732857bbd52566ff7` | `0d2e73704d1985979f3ade4cb496d31a9d4b8b61bce9e7bb9f0edcfc82ab91bd` |
| `logs/pre_t106_nocond2/` | t106_nocond2 (2026-11-16 19:00 MST, from 443952) | `2519257e585a717998968768b661533f444c51c90d467339bb790f0e0a1c4c67` | — | — |
| `logs/pre_w537194/` | w537194 gates deploy (2026-11-17 17:24 MST, from 537194) | — | `dbb6637e526ac5c91e2785ccf763b22bca8f144a85101621a0c46c27dc7f63fa` | — |
| `logs/pre_t107_fixres/` | t107_fixres (2026-11-18 00:00 MST, from 576194) | `2dc01e3637b2d6500e6d47f9f5943fd7d6833c972b4651e827419b282b4ad6ff` | `dcecedf41047bc8cbe5af17f4a8809451b37b108990194592ccc4e0ec71af7ff` | — |
| `logs/pre_t108_logfit/` | t108_logfit (2026-11-18 15:20 MST, from 635994) | `9b332f2defef79e9a241f093d8a6bc504d58e9cabdf421ceaa2e025652d0b2f6` | `64caa4f2452bdc7b4b9d4c95829898f77026710847cd65362f4c29977a6d6ffd` | `380b64dd60127149413a40ee02ab7053f9951d4ccf79bfe189aa08330a37b51c` |
| `logs/pre_pub_r3/` | driver_pub_r3 (2026-11-18 21:43 MST, from 697094, inside r4) | `9b332f2defef79e9a241f093d8a6bc504d58e9cabdf421ceaa2e025652d0b2f6` | — | — |
| `logs/pre_t109_stream/` | t109_stream (2026-11-21 22:19 MST, from 736094) | `43957a56804c23611c352fde01d08af6c424deb299acd40322a732a9b33ffea1` | `6f5dd5b48238d05dac8aa09e0d221f15d0b13de8fa3aab743ca99b7e00185b61` | `380b64dd60127149413a40ee02ab7053f9951d4ccf79bfe189aa08330a37b51c` |
| `logs/pre_t111_hybridA/` | t111_hybridA (2026-11-21 23:14 MST, from 749094) | `ef1b6ec9d5e1a382af02c93b662e900ea3c2d3ca20a881500424901c12641f31` | `a6650c8d78c756c974b82f605a20f57d1849272520613833396fd465aa17dbe0` | `380b64dd60127149413a40ee02ab7053f9951d4ccf79bfe189aa08330a37b51c` |
| `logs/pre_t111_B4/` | t111_B4 (2026-11-22 02:53 MST, from 762094) | `d5255b9d7ced286caf1a577b38a363afffa7d9840625216bf70e4a74aab5263d` | `a6650c8d78c756c974b82f605a20f57d1849272520613833396fd465aa17dbe0` | `380b64dd60127149413a40ee02ab7053f9951d4ccf79bfe189aa08330a37b51c` |
| `logs/pre_t112_hybrid/` | t112_hybrid (2026-11-29 01:42 MST, after the run stopped) | `4c61b2b2b35520d64d7d5e2083f1ec5aa7ffa6e71338702dd3fcbe684068e35a` | `6ca5e65ce10e113f3a03a277f7f8c6a10ff0ec3588ccc9f8abd36ca2bda27355` | `380b64dd60127149413a40ee02ab7053f9951d4ccf79bfe189aa08330a37b51c` |
| final working copy, committed in `proof-runtime-r2-r4/` | after t112 and t109_logcompact (2026-11-29) | `48f684d7a0035ba109365fbb0ba4a7f4b75c7aafa9d5f88d77ce53db46c73d60` | `59dbee89fb78b894d5fec004dc57881a6af06f17e74100bafe887a7151698f29` | `a284d5eba65b4e38ff08b515d75844c659610d79cd497000c7b182ca4068a1ad` |

There are also older `*.preT98*`–`*.preT106*` siblings beside the live files; those are r1-era or earlier development backups. `proof-runtime/` matches `gates.py.preT106f`, `driver_t106.py.preT106d`/`.preT106e`, and `spotcheck/indgates.py.preT106d`/`.preT106f`.

Because these backups exist, the new folder keeps the name `proof-runtime-r2-r4/`, but it is the **final evolved working copy**, not a snapshot of the code as it ran for r2 or r3. No single file is labeled as the exact r2 or r3 release code. The C evaluator core `fftzi_v9.c` (`87c2ce27db4bb71b52074b3aebf0f69e0a56d785fb009abfd4a919fac8845bea`) remained unchanged.

## SHA-256 comparison: r1 snapshot vs final working copy

| File | r1 `proof-runtime/` | final `proof-runtime-r2-r4/` |
|---|---|---|
| `gates.py` | `bc6e79aa939ae24ee4a0ae6de8582ecd973b9df4ecf4eb9053b167be18d64497` | `59dbee89fb78b894d5fec004dc57881a6af06f17e74100bafe887a7151698f29` |
| `spotcheck/indgates.py` | `49c439a8429f92f278c2451586777ac715393d1d332e4e19bcaab2ef8328f86a` | `a284d5eba65b4e38ff08b515d75844c659610d79cd497000c7b182ca4068a1ad` |
| `driver_t106.py` | `e79fd0f9f3d4e104efbd0efb30e9a43f7283b810445afeb15c412838c2091822` | `48f684d7a0035ba109365fbb0ba4a7f4b75c7aafa9d5f88d77ce53db46c73d60` |
| `v9p/fftzi_v9.c` | `87c2ce27db4bb71b52074b3aebf0f69e0a56d785fb009abfd4a919fac8845bea` | same file, not duplicated; live copy byte-identical |
| `anticipate.py` | not in the r1 snapshot | `18037ff5fed2c7efcf1ae2ea4e381efcbfadaa3fd183f947f0162f540cb9bc39` |
| `v9p/fftzi_a.c` (r4-era) | not in the r1 snapshot | `b507490e353d976ac78b696b31f83ba1a300195a59ce3c5c8e264d80ca364879` |
| `v9p/fftzi_v9z.c` (r4-era) | not in the r1 snapshot | `00bf86fd54ad58a7c863c0f2652abc2f546ba5ee3f918fefb11d68f04b009b07` |

## Other evaluator sources

- `fftzi_v9z` (search-only ZDIPS export) was used in r4 from the t109_stream switch on 2026-11-21 22:19 MST (first committed window after the switch: 736094) through the end of the run. `logs/gates.jsonl` has 1,753 ZDIPS-related rows, idx 736103–775061. Its r4-era source is included.
- `fftzi_a` (PAIRSEEK) was used in r4 from the t111_hybridA switch on 2026-11-21 23:14 MST (first committed window after the switch: 749094). `logs/gates.jsonl` has 1,496 `pairseek` rows, idx 749102–775090, and 747 `pairseek_arb` rows from the t111_B4 switch. Its r4-era source is included.
- `fftzi_b.c` builds `fftzi_rh`, the RH-assumed last-resort binary installed at t111_B4 (2026-11-22 02:53 MST). `logs/gates.jsonl` has no `rh_concav` row and `ledger.csv` has no `PROVEN_RH` row, so no committed window records its use. It is not included.
- `anticipate.py` is imported by the final `driver_t106.py` and is included. It only orders already-certified routes.
- `spotcheck/rs_tb_t112` is a t112 G-RS tier deployed 2026-11-29, after the run stopped, so it was not used in r2–r4.

Neither r2 nor r3 used `fftzi_a` or `fftzi_v9z`: both were deployed during r4.

Credit: Nathan A. Meeks & Grok. Candidate, unrefereed.
