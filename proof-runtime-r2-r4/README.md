# proof-runtime-r2-r4 — final evolved driver/gate working copy (post-r1)

**Nathan A. Meeks & Grok — [NUM]/[LEM] candidate, unrefereed. This does not prove RH.**

This folder holds the final evolved working copy of the live driver and gate code from `/workspace/rh_extend`, copied read-only. It is **not** a per-release snapshot of `r2`, `r3` or `r4`: the three Python files below were last changed by the t112 / t109_logcompact deployments on 2026-11-29, after the run stopped at window 775093 (2026-11-22 03:19 MST). The `r1` snapshot stays in [`proof-runtime/`](../proof-runtime/), which this commit leaves untouched. See [docs/RELEASE_PROVENANCE.md](../docs/RELEASE_PROVENANCE.md) for the per-release table, the intermediate backups found on disk, and the tag note.

Do not run this historical production driver against a live database.

## Files

| File | SHA-256 | Note |
|---|---|---|
| `gates.py` | `59dbee89fb78b894d5fec004dc57881a6af06f17e74100bafe887a7151698f29` | final working copy; `r1` copy in `proof-runtime/gates.py` is `bc6e79aa939ae24ee4a0ae6de8582ecd973b9df4ecf4eb9053b167be18d64497` |
| `spotcheck/indgates.py` | `a284d5eba65b4e38ff08b515d75844c659610d79cd497000c7b182ca4068a1ad` | final working copy; `r1` copy is `49c439a8429f92f278c2451586777ac715393d1d332e4e19bcaab2ef8328f86a` |
| `driver_t106.py` | `48f684d7a0035ba109365fbb0ba4a7f4b75c7aafa9d5f88d77ce53db46c73d60` | final working copy; `r1` copy is `e79fd0f9f3d4e104efbd0efb30e9a43f7283b810445afeb15c412838c2091822` |
| `anticipate.py` | `18037ff5fed2c7efcf1ae2ea4e381efcbfadaa3fd183f947f0162f540cb9bc39` | imported by `driver_t106.py` (`import gates, anticipate`) and by `gates.py`; search-only route ordering, never decides validity. Not present in `proof-runtime/`. |
| `v9p/fftzi_a.c` | `b507490e353d976ac78b696b31f83ba1a300195a59ce3c5c8e264d80ca364879` | r4-era source, from `logs/pre_t112_hybrid/v9p/fftzi_a.c` (same as `v9p/b4_src/fftzi_a.c`). Rebuilds to the r4 binary `fftzi_a` `2091035c30122c3e7a56090cfc707662b354fc981739c2e91302c43b84d5fdd1`. Used in r4 from window 749102 (pairseek, 2026-11-21 23:14 MST). |
| `v9p/fftzi_v9z.c` | `00bf86fd54ad58a7c863c0f2652abc2f546ba5ee3f918fefb11d68f04b009b07` | r4-era source, from `logs/pre_t112_hybrid/v9p/fftzi_v9z.c`. Compiled under the name `fftzi_v9.c` it rebuilds to the r4 binary `fftzi_v9z` `4f63b187af9630401cd370db56ddab2b384d8ec12e7b62347fe818f1e892078f`. Used in r4 from window 736094 (t109_stream ZDIPS, 2026-11-21 22:19 MST). |

## C evaluator core

`v9p/fftzi_v9.c` is **not** duplicated here. The live `/workspace/rh_extend/v9p/fftzi_v9.c` is byte-identical to [`proof-runtime/v9p/fftzi_v9.c`](../proof-runtime/v9p/fftzi_v9.c), SHA-256 `87c2ce27db4bb71b52074b3aebf0f69e0a56d785fb009abfd4a919fac8845bea`. The copies kept in `logs/pre_t109_stream/v9p/` and `logs/pre_t112_hybrid/v9p/` have the same hash.

The live `v9p/fftzi_a.c` (`0ff3bd0562debe2425111a381e003b11e6e5124a27b54c4abe4f949cfa4edb35`) and `v9p/fftzi_v9z.c` (`c4b4e75d52539b1be944d2da85e953b8bdfcddea8b88e9947a0c200f0d75464c`) are the later t112 sources (deployed 2026-11-29, after the run ended), so the r4-era sources are the ones copied here.

`fftzi_b.c` (source of the `fftzi_rh` RH-assumed last-resort binary, installed at t111_B4 on 2026-11-22 02:53 MST) is not included: `logs/gates.jsonl` has no `rh_concav` row and `ledger.csv` has no `PROVEN_RH` row, so no committed window records its use.

No binaries, caches, logs, ledgers, lock files or credentials are included.
