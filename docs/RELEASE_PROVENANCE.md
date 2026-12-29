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

**`openp_arb_rereferee` retroactive audit outcome:** **2,468 / 2,468 (100%)** came back `RESOLVED (unconditional)` on pure Arb (`[Arb G-Turing+G-RS]`) — **780** in `r1`, **1,688** in `r2`, **0** unresolved, **0** failures. None had to be re-proved; the pre-pass backup `fixes_ledger.csv.pre_arb_rereferee` is preserved locally.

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

`/workspace/rh_extend` does contain intermediate copies of the driver and gates, named by deployment rather than by release. Four of them, the r4-era backups `logs/pre_t109_stream/`, `logs/pre_t111_hybridA/`, `logs/pre_t111_B4/` and `logs/pre_t112_hybrid/`, now have their small Python and script text files committed under [`proof-runtime-r2-r4/snapshots/`](../proof-runtime-r2-r4/snapshots/), byte-for-byte, so external referees can check the SHA-256s below and read the as-run r4 code directly on GitHub. The other backups are **not** copied into this repository. Together they show that the driver and gates changed several times inside r2–r4, and that the final working copy is later than the run.

| Backup (under `/workspace/rh_extend`) | What it precedes | `driver_t106.py` | `gates.py` | `indgates.py` |
|---|---|---|---|---|
| `gates.py.preW332152` | window 332152 fix (inside r2) | — | `8aebd80b469949c9dcd18cac7e559c613d180765b73499f54133236a6f068293` | — |
| `logs/pre_t106_nocond/` | t106_nocond resume at 437452 (start of r3, 2026-11-16 18:10 MST) | `2dc3e22bc4a2ea3c92a4b027917382c3b79d423b07d0a787e83931d1882d7a8b` | `eeeecee1a86d8aca0fb6e9e990fa92a5079a7d476619763732857bbd52566ff7` | `0d2e73704d1985979f3ade4cb496d31a9d4b8b61bce9e7bb9f0edcfc82ab91bd` |
| `logs/pre_t106_nocond2/` | t106_nocond2 (2026-11-16 19:00 MST, from 443952) | `2519257e585a717998968768b661533f444c51c90d467339bb790f0e0a1c4c67` | — | — |
| `logs/pre_w537194/` | w537194 gates deploy (2026-11-17 17:24 MST, from 537194) | — | `dbb6637e526ac5c91e2785ccf763b22bca8f144a85101621a0c46c27dc7f63fa` | — |
| `logs/pre_t107_fixres/` | t107_fixres (2026-11-18 00:00 MST, from 576194) | `2dc01e3637b2d6500e6d47f9f5943fd7d6833c972b4651e827419b282b4ad6ff` | `dcecedf41047bc8cbe5af17f4a8809451b37b108990194592ccc4e0ec71af7ff` | — |
| `logs/pre_t108_logfit/` | t108_logfit (2026-11-18 15:20 MST, from 635994) | `9b332f2defef79e9a241f093d8a6bc504d58e9cabdf421ceaa2e025652d0b2f6` | `64caa4f2452bdc7b4b9d4c95829898f77026710847cd65362f4c29977a6d6ffd` | `380b64dd60127149413a40ee02ab7053f9951d4ccf79bfe189aa08330a37b51c` |
| `logs/pre_pub_r3/` | driver_pub_r3 (2026-11-18 21:43 MST, from 697094, inside r4) | `9b332f2defef79e9a241f093d8a6bc504d58e9cabdf421ceaa2e025652d0b2f6` | — | — |
| `logs/pre_t109_stream/` → [`proof-runtime-r2-r4/snapshots/pre_t109_stream/`](../proof-runtime-r2-r4/snapshots/pre_t109_stream/) | t109_stream (2026-11-21 22:19 MST, from 736094) | `43957a56804c23611c352fde01d08af6c424deb299acd40322a732a9b33ffea1` | `6f5dd5b48238d05dac8aa09e0d221f15d0b13de8fa3aab743ca99b7e00185b61` | `380b64dd60127149413a40ee02ab7053f9951d4ccf79bfe189aa08330a37b51c` |
| `logs/pre_t111_hybridA/` → [`proof-runtime-r2-r4/snapshots/pre_t111_hybridA/`](../proof-runtime-r2-r4/snapshots/pre_t111_hybridA/) | t111_hybridA (2026-11-21 23:14 MST, from 749094) | `ef1b6ec9d5e1a382af02c93b662e900ea3c2d3ca20a881500424901c12641f31` | `a6650c8d78c756c974b82f605a20f57d1849272520613833396fd465aa17dbe0` | `380b64dd60127149413a40ee02ab7053f9951d4ccf79bfe189aa08330a37b51c` |
| `logs/pre_t111_B4/` → [`proof-runtime-r2-r4/snapshots/pre_t111_B4/`](../proof-runtime-r2-r4/snapshots/pre_t111_B4/) | t111_B4 (2026-11-22 02:53 MST, from 762094) | `d5255b9d7ced286caf1a577b38a363afffa7d9840625216bf70e4a74aab5263d` | `a6650c8d78c756c974b82f605a20f57d1849272520613833396fd465aa17dbe0` | `380b64dd60127149413a40ee02ab7053f9951d4ccf79bfe189aa08330a37b51c` |
| `logs/pre_t112_hybrid/` → [`proof-runtime-r2-r4/snapshots/pre_t112_hybrid/`](../proof-runtime-r2-r4/snapshots/pre_t112_hybrid/) | t112_hybrid (2026-11-29 01:42 MST, after the run stopped) | `4c61b2b2b35520d64d7d5e2083f1ec5aa7ffa6e71338702dd3fcbe684068e35a` | `6ca5e65ce10e113f3a03a277f7f8c6a10ff0ec3588ccc9f8abd36ca2bda27355` | `380b64dd60127149413a40ee02ab7053f9951d4ccf79bfe189aa08330a37b51c` |
| final working copy, committed in `proof-runtime-r2-r4/` | after t112 and t109_logcompact (2026-11-29) | `48f684d7a0035ba109365fbb0ba4a7f4b75c7aafa9d5f88d77ce53db46c73d60` | `59dbee89fb78b894d5fec004dc57881a6af06f17e74100bafe887a7151698f29` | `a284d5eba65b4e38ff08b515d75844c659610d79cd497000c7b182ca4068a1ad` |

There are also older `*.preT98*`–`*.preT106*` siblings beside the live files; those are r1-era or earlier development backups. `proof-runtime/` matches `gates.py.preT106f`, `driver_t106.py.preT106d`/`.preT106e`, and `spotcheck/indgates.py.preT106d`/`.preT106f`.

### Committed r4-era snapshot files

The four directories under [`proof-runtime-r2-r4/snapshots/`](../proof-runtime-r2-r4/snapshots/) hold the small Python and script text files of those backups, with relative paths preserved (`spotcheck/`, `bench/`, `v9p/build.sh`). Every SHA-256 below was recomputed from the committed bytes and matches the source file under `/workspace/rh_extend/logs/`. Not copied: compiled binaries (`v9p/fftzi_v9`, `fftzi_v9z`, `fftzi_a`, `fftzi_rh`, `ahtrim`), `layout.env` configuration files, the `logs/` and `scratch/` subdirectories, and the C sources already committed elsewhere (`v9p/fftzi_v9.c` `87c2ce27…` in `proof-runtime/v9p/`; `v9p/fftzi_a.c` `b507490e…` and `v9p/fftzi_v9z.c` `00bf86fd…` in `proof-runtime-r2-r4/v9p/`). `pre_t112_hybrid/v9p/ahtrim.c` (`b01fd749…`) is included because it is small C source that was not already in the repository. `pre_t112_hybrid/` was taken 2026-11-29, after the run stopped at window 775093, and is the latest preserved as-run r4-era driver.

| Committed path | SHA-256 |
|---|---|
| `proof-runtime-r2-r4/snapshots/pre_t109_stream/anticipate.py` | `18037ff5fed2c7efcf1ae2ea4e381efcbfadaa3fd183f947f0162f540cb9bc39` |
| `proof-runtime-r2-r4/snapshots/pre_t109_stream/driver_t106.py` | `43957a56804c23611c352fde01d08af6c424deb299acd40322a732a9b33ffea1` |
| `proof-runtime-r2-r4/snapshots/pre_t109_stream/gates.py` | `6f5dd5b48238d05dac8aa09e0d221f15d0b13de8fa3aab743ca99b7e00185b61` |
| `proof-runtime-r2-r4/snapshots/pre_t109_stream/spotcheck/indgates.py` | `380b64dd60127149413a40ee02ab7053f9951d4ccf79bfe189aa08330a37b51c` |
| `proof-runtime-r2-r4/snapshots/pre_t109_stream/spotcheck/plattgate.py` | `91c47023c335021b6cea4f999efc1e0fc06b05721ad9baa3ffe72c873b5891ae` |
| `proof-runtime-r2-r4/snapshots/pre_t111_hybridA/anticipate.py` | `18037ff5fed2c7efcf1ae2ea4e381efcbfadaa3fd183f947f0162f540cb9bc39` |
| `proof-runtime-r2-r4/snapshots/pre_t111_hybridA/driver_t106.py` | `ef1b6ec9d5e1a382af02c93b662e900ea3c2d3ca20a881500424901c12641f31` |
| `proof-runtime-r2-r4/snapshots/pre_t111_hybridA/gates.py` | `a6650c8d78c756c974b82f605a20f57d1849272520613833396fd465aa17dbe0` |
| `proof-runtime-r2-r4/snapshots/pre_t111_hybridA/spotcheck/indgates.py` | `380b64dd60127149413a40ee02ab7053f9951d4ccf79bfe189aa08330a37b51c` |
| `proof-runtime-r2-r4/snapshots/pre_t111_hybridA/spotcheck/plattgate.py` | `91c47023c335021b6cea4f999efc1e0fc06b05721ad9baa3ffe72c873b5891ae` |
| `proof-runtime-r2-r4/snapshots/pre_t111_B4/anticipate.py` | `18037ff5fed2c7efcf1ae2ea4e381efcbfadaa3fd183f947f0162f540cb9bc39` |
| `proof-runtime-r2-r4/snapshots/pre_t111_B4/bench/make_csv.py` | `0f604a95b56bd5c4bafc4a9fa5f23716ffe214015595cd6cd7fd962a760df50d` |
| `proof-runtime-r2-r4/snapshots/pre_t111_B4/driver_t106.py` | `d5255b9d7ced286caf1a577b38a363afffa7d9840625216bf70e4a74aab5263d` |
| `proof-runtime-r2-r4/snapshots/pre_t111_B4/gates.py` | `a6650c8d78c756c974b82f605a20f57d1849272520613833396fd465aa17dbe0` |
| `proof-runtime-r2-r4/snapshots/pre_t111_B4/spotcheck/ind_test.py` | `03cd4b0c93a12a9f11f5177a1cadc419310d764327f701e0c28eab07880a2b4b` |
| `proof-runtime-r2-r4/snapshots/pre_t111_B4/spotcheck/indgates.py` | `380b64dd60127149413a40ee02ab7053f9951d4ccf79bfe189aa08330a37b51c` |
| `proof-runtime-r2-r4/snapshots/pre_t111_B4/spotcheck/plattgate.py` | `91c47023c335021b6cea4f999efc1e0fc06b05721ad9baa3ffe72c873b5891ae` |
| `proof-runtime-r2-r4/snapshots/pre_t111_B4/spotcheck/spot.py` | `ba1fd9d9edaacdaf7f0189f0aaa93273d7c570c44fac465bef4453cd43d9f3d9` |
| `proof-runtime-r2-r4/snapshots/pre_t111_B4/status.sh` | `3e5a2cd7309cb5c470adbf50697eba28064a8d115d38ec1f131de0c2991b67c9` |
| `proof-runtime-r2-r4/snapshots/pre_t112_hybrid/anticipate.py` | `18037ff5fed2c7efcf1ae2ea4e381efcbfadaa3fd183f947f0162f540cb9bc39` |
| `proof-runtime-r2-r4/snapshots/pre_t112_hybrid/bench/make_csv.py` | `f0fe43db6f5ab6fec81b01793be38cca8b90ab0897556c87c831cef985e2ee8d` |
| `proof-runtime-r2-r4/snapshots/pre_t112_hybrid/bench/tools_CONSUMERS.md` | `2036262a500e4f7f8b82b25003e87da35cafc94fcbf8643d0cb77ac5f1b88492` |
| `proof-runtime-r2-r4/snapshots/pre_t112_hybrid/driver_t106.py` | `4c61b2b2b35520d64d7d5e2083f1ec5aa7ffa6e71338702dd3fcbe684068e35a` |
| `proof-runtime-r2-r4/snapshots/pre_t112_hybrid/gates.py` | `6ca5e65ce10e113f3a03a277f7f8c6a10ff0ec3588ccc9f8abd36ca2bda27355` |
| `proof-runtime-r2-r4/snapshots/pre_t112_hybrid/spotcheck/ind_test.py` | `44fa54016b45712464246e5e36569a3bd0c9497b68ae45cc8ced97cb38073a3a` |
| `proof-runtime-r2-r4/snapshots/pre_t112_hybrid/spotcheck/indgates.py` | `380b64dd60127149413a40ee02ab7053f9951d4ccf79bfe189aa08330a37b51c` |
| `proof-runtime-r2-r4/snapshots/pre_t112_hybrid/spotcheck/plattgate.py` | `91c47023c335021b6cea4f999efc1e0fc06b05721ad9baa3ffe72c873b5891ae` |
| `proof-runtime-r2-r4/snapshots/pre_t112_hybrid/spotcheck/spot.py` | `d10dca6975102a382df5755a109e2fabef15b93d0c512cdd82267a193550c126` |
| `proof-runtime-r2-r4/snapshots/pre_t112_hybrid/status.sh` | `05284b3676b9c28e0415702dc4421d87f50e9ae25ddfe4c3239317bcec175af2` |
| `proof-runtime-r2-r4/snapshots/pre_t112_hybrid/v9p/ahtrim.c` | `b01fd749e521d835b90c18d96cf41808fcf6c713d64961f3386156ac89855839` |
| `proof-runtime-r2-r4/snapshots/pre_t112_hybrid/v9p/build.sh` | `df9fd47d6e2dc0990d126a9a176a6bd943988971bc3bd0c7c98e5a89b9d16322` |

### `fftzi_rh` (`fftzi_b.c`) structural lock

`fftzi_rh` is the binary built from `fftzi_b.c`, the RH-assumed last-resort evaluator. The driver pins that binary by SHA-256 and reaches it only through one isolated function, `_rh_rescue()`. Line numbers below were read from the committed files.

In [`proof-runtime-r2-r4/snapshots/pre_t112_hybrid/driver_t106.py`](../proof-runtime-r2-r4/snapshots/pre_t112_hybrid/driver_t106.py) (SHA-256 `4c61b2b2b35520d64d7d5e2083f1ec5aa7ffa6e71338702dd3fcbe684068e35a`, the as-run r4-era driver preserved after the run stopped):

- Line 60: `V9RSHA = 'c37ea12637b76bd40a4ac13bf51ae995de659a37169ef0f4933a35b799d29681'`, the pinned SHA-256 of the `fftzi_rh` binary kept in `logs/pre_t112_hybrid/v9p/fftzi_rh` (binary not committed). `v9p/b4_src/BUILD.sh` records the same pin: `fftzi_rh (c37ea126) from fftzi_b.c`.
- Lines 408–444: `def _rh_rescue(T, i, zd, env)`, the single isolated RH-assumed rescue. Its only call site is line 876, `rr = _rh_rescue(T, i, zd, env)`, marked as the last resort after every unconditional route has failed.
- Line 412: the rescue returns `None` unless `RH_LAST` and `RHCONCAV` are `'1'` (both default to `'1'`) and the `fftzi_rh` binary matches `V9RSHA`.
- Line 425: `if d1.get('status') != 'PROVEN_RHCONCAV' or p.returncode == 0: return None`.
- Line 430: `gates.glog(H, gate='rh_concav', ...)`, the mandatory gate log written before any return of an RH-assumed result.
- Line 434: the bracket-file tags `rh_concav_pair 1of2` and `rh_concav_pair 2of2`.
- Lines 438–441: the result is hardcoded `status='PROVEN_RH'` (line 438) with the note `RH-ASSUMED:rh_concav` (line 441).
- Lines 112–113: the bidirectional `ledger()` write guard. Line 112 refuses a plain `PROVEN` row that carries an RH marker; line 113 refuses a `PROVEN_RH` row that lacks the `RH-ASSUMED` tag.

In the post-stop live copy [`proof-runtime-r2-r4/driver_t106.py`](../proof-runtime-r2-r4/driver_t106.py) (SHA-256 `48f684d7a0035ba109365fbb0ba4a7f4b75c7aafa9d5f88d77ce53db46c73d60`):

- Line 64: `V9RSHA = 'eb3921262d4d9048022570ec073d9587db8de72b0581db7f9365655e4cd3f5c2'`, the pinned SHA-256 of the `fftzi_rh` binary now installed in the local working directory `/workspace/rh_extend/v9p/fftzi_rh` (binary not committed).
- The same structure is present, shifted: `_rh_rescue()` is lines 712–748, with its only call site at line 1201; the `PROVEN_RHCONCAV` guard is line 729; the `rh_concav` gate log is line 734; the pair tags are line 738; `status='PROVEN_RH'` is line 742 and the `RH-ASSUMED:rh_concav` note is line 745; the bidirectional `ledger()` guard is lines 260–261.
- Line 716: `RH_LAST` and `RHCONCAV` still default to `'1'` (`env.get('RH_LAST', '1')` and `env.get('RHCONCAV', '1')`).

**Two different `fftzi_rh` builds.** The `fftzi_rh` binary currently on disk (`eb3921262d4d9048022570ec073d9587db8de72b0581db7f9365655e4cd3f5c2`, pinned at line 64 of the post-stop Nov 29 `proof-runtime-r2-r4/driver_t106.py`) is a post-r4 rebuild. It is **not** the `c37ea12637b76bd40a4ac13bf51ae995de659a37169ef0f4933a35b799d29681` build that was pinned during r4 (line 60 of `proof-runtime-r2-r4/snapshots/pre_t112_hybrid/driver_t106.py`, and still present as `logs/pre_t112_hybrid/v9p/fftzi_rh`). The live source `v9p/fftzi_b.c` (`a38c6e96…`) differs from the r4-era `v9p/b4_src/fftzi_b.c` (`775d1206…`) by the t112 changes, which were deployed 2026-11-29, after the run stopped at window 775093 on 2026-11-22. A referee diffing the two pins therefore sees two builds of the same last-resort binary, one from r4 and one rebuilt afterwards. Neither ever fired on a committed window: `logs/gates.jsonl` has no `rh_concav` row and `ledger.csv` has no `PROVEN_RH` row.

**`RH_LAST` / `RHCONCAV` are not recorded at startup.** In both `driver_t106.py` copies, `RH_LAST` and `RHCONCAV` are only read inside `_rh_rescue()` (live line 716; `pre_t112_hybrid` line 412), apart from comments. The driver does **not** write `RH_LAST` or `RHCONCAV` into `gates.jsonl`, `t103.log`, or `checkpoint.json` at startup, and neither name occurs in the current `logs/gates.jsonl`, `logs/t103.log` or `checkpoint.json`. The checkpoint stores no environment values. So the logs do not show which value those switches had during a run; the defaults (`'1'`) are what the code uses when they are unset.

`fftzi_rh` remains installed in the local working directory, and `RH_LAST` / `RHCONCAV` default to `'1'` there (line 716). The run is currently stopped at window 775093, so any future strictly unconditional resume must pass `RH_LAST=0`. This note makes no RH claim.

Because these backups exist, the new folder keeps the name `proof-runtime-r2-r4/`, but it is the **final evolved working copy**, not a snapshot of the code as it ran for r2 or r3. No single file is labeled as the exact r2 or r3 release code. The C evaluator core `fftzi_v9.c` (`87c2ce27db4bb71b52074b3aebf0f69e0a56d785fb009abfd4a919fac8845bea`) remained unchanged.

## Next-run driver: `proof-runtime-next/` (r5+)

**Nathan A. Meeks & Grok — [NUM]/[LEM] candidate, unrefereed. No RH claim.**

For any future resume (`r5` onward), use [`proof-runtime-next/driver_t106.py`](../proof-runtime-next/driver_t106.py), SHA-256 `71210908b02b19341022d6437f354caab4bbf75b0f7f4d6f4eb07a1d5ace3670`, byte-identical to the live `/workspace/rh_extend/driver_t106.py` after the t113_prov_harden change approved by Nathan on 2026-12-28. The previous live driver, SHA-256 `48f684d7a0035ba109365fbb0ba4a7f4b75c7aafa9d5f88d77ce53db46c73d60`, is unchanged in [`proof-runtime-r2-r4/`](../proof-runtime-r2-r4/) and in the local backup `/workspace/rh_extend/logs/pre_t113_prov_harden/driver_t106.py`. `proof-runtime/` (`r1`) and `proof-runtime-r2-r4/` (`r2`–`r4`) are historical records and are not modified by this change. The dependencies `gates.py`, `anticipate.py` and `spotcheck/indgates.py` are unchanged and are the copies in `proof-runtime-r2-r4/`. No run has been started with the new driver.

| Change | Detail |
|---|---|
| `RH_LAST` default | `'1'` → `'0'` (line 764). `_rh_rescue()` runs only when `RH_LAST=1` is passed explicitly. `RHCONCAV` still defaults to `'1'` and the `fftzi_rh` pin is still required. The structural locks are unchanged when it is enabled. The statements above that `RH_LAST` / `RHCONCAV` default to `'1'` describe the historical `r2`–`r4` driver, which is unchanged. |
| Startup provenance | Once per start in `main()` (line 1012), after the checkpoint load and segment resolution: one `<timestamp> PROVENANCE {json}` line appended to `logs/t103.log`, and the same JSON as one line in the new `logs/run_provenance.jsonl`. Records `ts`; resolved `RH_LAST`, `RHCONCAV`, `PAIRSEEK`, `ZDIPS_ATT1`, `GATE_FASTCP`; for `fftzi_v9`, `fftzi_v9z`, `fftzi_a`, `fftzi_rh` the on-disk `sha256` (`null` if missing), `pinned_sha256` and `matches_pin`; `window_width` (`B - A`); `start_idx`; `start_T`; `driver_sha256`; `git_commit` (`REPO_COMMIT`, else `git rev-parse HEAD`, else `null`). `fftzi_v9` has no runtime pin, so its reference pin is the published live hash `7c48db14…`. This closes the gap noted above that `RH_LAST` / `RHCONCAV` were not recorded at startup. |
| Per-window binary | Every new `COMMITTED` entry in `logs/commit_t106.jsonl` (line 1293) keeps `commit`, `fin_new`, `t`, `m`, `cpu` in order and adds `binary` and `binary_sha256`. `binary` is `fftzi_rh` for a window committed by the RH-assumed last resort; otherwise the binary of the last driver-level window evaluation that wrote the window's bracket dump (`fftzi_a`, `fftzi_v9z` or `fftzi_v9` on a streamlined attempt 1; `fftzi_v9` for the t108 window, the full ladder and the MAXR=200 rung). Gate repairs (`pair_cert`, `close_pair`) probe with `fftzi_v9` and may splice brackets; `binary` names the window-evaluation binary, not those probes. The prefix checks hash raw bytes and read only `commit`, so old and new entries verify together. |

**Why `ledger.csv` notes are left untouched.** `ledger()` (lines 308–310 of the new driver) and the commit OPEN-P check test the notes with plain substring checks (`m in str(row[-1])`) for the `_RH_MARK` and `_NC_MARK` markers. A `bin=` tag in notes could interact with those guards, so the binary is recorded only in `commit_t106.jsonl`, and `ledger()` is byte-identical to the previous driver.

Smoke test in a scratch temp dir only (syntax check plus unit checks of the default, the provenance record, the commit-log fields and prefix checks, and untouched ledger notes): all checks passed; no live run was started. Details: [`proof-runtime-next/README.md`](../proof-runtime-next/README.md).

### Pre-registered scout calibration and `r5+` forward-look tables (`[HEUR]`)

Committed *before* `r5` starts under `proof-runtime-next/`:

| File | Rows | SHA-256 |
|---|---|---|
| [`proof-runtime-next/SCOUT_PREPATCH_TABLE.md`](../proof-runtime-next/SCOUT_PREPATCH_TABLE.md) | summary + full `r5+` table | `3480e3e36d5e534506832b8fb7c2c0de377604cd8d732a30cb472e3a7fd51d7c` |
| [`proof-runtime-next/scout_nov1_calibration.tsv`](../proof-runtime-next/scout_nov1_calibration.tsv) | 57 flagged rows | `75a29bf4ef36fd8a18bb662ee241a7e1efcae15fb78667db67df9e9e61914af7` |
| [`proof-runtime-next/scout_r5_flagged.tsv`](../proof-runtime-next/scout_r5_flagged.tsv) | 15 flagged rows (`w775094`–`w775393`) | `8af2f5c8fa264ff966fc63f0715bd3ab139382dbfadbc29af30528c88c1e98d8` |

- **Honest Nov 1 scout calibration (vs. `r1`):** `9/57` (`15.79%` precision, `3.43×` lift over the `4.61%` full-`r1` base rate, `18.37%` recall) on dominant overlap (160-unit grid offset); `10/57` (`17.54%`) on any overlap.
- **Pre-registered `r5+` `[HEUR]` forward-look table:** exact contiguous `w775094`–`w775393` (300 windows, 0 grid offset), flagging `15/300` (`5.00%`) as `UNPROVEN_budget` (max deficit `2`), committed prior to any `r5` run.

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
