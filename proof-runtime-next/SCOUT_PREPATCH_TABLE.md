# Scout calibration and r5+ forward-look predictions

**Nathan A. Meeks & Grok — [HEUR]/[NUM] candidate, unrefereed; not a proof of RH.**

Prepared December 28, 2026 (MST). Both scout passes are diagnostic first attempts. A scout `PROVEN` status is not a committed acceptance, and these tables make no claim about the Riemann Hypothesis.

## 1. Historical Nov 1, 2026 scout calibration against r1

The Nov 1 scout file contains 925 windows, recorded from 2026-11-01T10:54:45-07:00 to 2026-11-01T11:16:31-07:00 (MST): **868 `PROVEN` and 57 `UNPROVEN_budget`**. It covers [3,001,000,000,000, 3,001,009,509,040]. The corresponding committed r1 ledger entries were written later the same day, from 2026-11-01T18:22:26-07:00 to 2026-11-01T18:33:02-07:00 (MST), so the scout preceded those r1 commits. All matched r1 windows ended with status `PROVEN`.

**Result:** the historical scout flags are enriched for independent gating relative to the base rate, but most flagged windows were not independently gated, and most gated windows were not flagged. The fresh r5+ table below is a recorded prediction to evaluate; the historical data do not establish the scout as an accurate predictor.

### Grid alignment

- **Exact `[lo, hi]` match: 0/925.** The two grids are not aligned. Both use a step of 10,280 and a width of 10,320 in this region, but the nearest r1 window starts 160 units after the corresponding scout window.
- **Interval-overlap match:** every scout window overlaps exactly two committed r1 windows with positive length. It overlaps the preceding r1 window by **200** units and the main r1 window by **10,160** units (98.45% of the scout window).
  - Scout n=0, [3001000000000, 3001000010320]: exact match none; overlaps r1 idx 97203 (200) and idx 97204 (10,160); dominant idx **97204**, [3001000000160, 3001000010480].
  - Scout n=924, [3001009498720, 3001009509040]: exact match none; overlaps r1 idx 98127 (200) and idx 98128 (10,160); dominant idx **98128**, [3001009498880, 3001009509200].
- **Dominant overlap (primary, one-to-one):** scout n maps to r1 idx **97204 + n**, covering idx **97204–98128** (925 distinct r1 windows).
- **Any overlap (secondary):** a scout window is positive if either overlapping r1 window is positive. This covers r1 idx **97203–98128** (926 distinct r1 windows). It nearly doubles the local positive rate because most r1 windows touch two scout windows.
- Intervals that touch only at an endpoint are not counted as overlapping.

### Outcome definition and base rates

The positive outcome is at least one `fixes_ledger.csv` row whose `gate` starts with `independent:`, joined by committed r1 idx. r1 is idx **0–165467** (165,468 distinct windows). Counting distinct r1 windows reproduces **7,622** independently gated windows. Eight earlier r1 indices have superseded failed rows; their final committed rows are used, and none of those duplicates is in the scout region. In the local region, the fixes-ledger classification agrees exactly with the `IND-gate:RESOLVED` notes in `ledger.csv`.

- Full r1 base rate: **7,622/165,468 = 4.6062% (4.61%)**.
- Local dominant-match base rate: **49/925 (5.30%)**.
- Local any-overlap base rate: **95/925 (10.27%)**.
- This is the current fixes ledger, including the later Nov 16 `openp_arb_rereferee` records. Those later records add no new independently gated windows in this local region: restricting the outcome to non-retroactive independent gates gives the same confusion matrices. Across all of r1, restricting to non-retroactive independent gates leaves 7,619 independently gated windows.

### Confusion matrix: dominant overlap (primary)

| Scout | r1 independent:* | r1 not independent:* | Total |
|---|---:|---:|---:|
| Flagged `UNPROVEN_budget` | TP 9 | FP 48 | 57 |
| `PROVEN` | FN 40 | TN 828 | 868 |
| Total | 49 | 876 | 925 |

### Confusion matrix: any positive overlap

| Scout | r1 independent:* | r1 not independent:* | Total |
|---|---:|---:|---:|
| Flagged `UNPROVEN_budget` | TP 10 | FP 47 | 57 |
| `PROVEN` | FN 85 | TN 783 | 868 |
| Total | 95 | 830 | 925 |

### Metrics

| Metric | Dominant overlap | Any overlap | Localized independent-gate chunks |
|---|---:|---:|---:|
| Precision / hit rate | 9/57 (15.79%) | 10/57 (17.54%) | 9/57 (15.79%) |
| Recall | 9/49 (18.37%) | 10/95 (10.53%) | 9/50 (18.00%) |
| Standard false-negative rate, FN/(TP+FN) | 40/49 (81.63%) | 85/95 (89.47%) | 41/50 (82.00%) |
| Scout-PROVEN windows that were gated, FN/(FN+TN) | 40/868 (4.61%) | 85/868 (9.79%) | 41/868 (4.72%) |
| False-positive rate, FP/(FP+TN) | 48/876 (5.48%) | 47/830 (5.66%) | 48/875 (5.49%) |
| Lift vs full r1 base rate (4.6062%) | 3.428× | 3.809× | 3.428× |
| Local base rate | 49/925 (5.30%) | 95/925 (10.27%) | 50/925 (5.41%) |
| Lift vs corresponding local base rate | 2.981× | 1.708× | 2.921× |
| Fisher exact test, two-sided p | 0.002004 | 0.07091 | 0.002327 |

The localized check is an additional sensitivity analysis. Every local independent-gate record gives a specific chunk interval; this check marks a scout window positive when it overlaps that chunk. The Fisher test treats windows as independent observations and does not account for dependence caused by overlapping windows.

### Summary of the 57 flagged windows

The complete 57-row table is `scout_nov1_calibration.tsv`. All 925 matched windows, including false negatives, are in `scout_nov1_all_925.tsv`. Of the 57 scout flags, 53 had deficit 2, 3 had deficit 4, and 1 had deficit 1. All nine dominant-match true positives had scout deficit 2.

| r1 outcome among the 57 flagged windows | Dominant overlap | Any overlap | All 925: dominant | All 925: any overlap | Full r1, distinct windows |
|---|---:|---:|---:|---:|---:|
| `independent:*` | 9/57 (15.79%) | 10/57 (17.54%) | 49/925 (5.30%) | 95/925 (10.27%) | 7,622/165,468 (4.61%) |
| `attempts > 1` | 9/57 (15.79%) | 10/57 (17.54%) | 50/925 (5.41%) | 97/925 (10.49%) | 9,845/165,468 (5.95%) |
| `close_pair_chunked` | 9/57 (15.79%) | 10/57 (17.54%) | 49/925 (5.30%) | 95/925 (10.27%) | 7,628/165,468 (4.61%) |
| `c0_cut` | 3/57 (5.26%) | 4/57 (7.02%) | 36/925 (3.89%) | 38/925 (4.11%) | 6,479/165,468 (3.92%) |
| `nstep` | 0/57 (0.00%) | 0/57 (0.00%) | 1/925 (0.11%) | 2/925 (0.22%) | 184/165,468 (0.11%) |

Among the 57 flagged windows, the number with `attempts > 1` or `close_pair_chunked` was 9 under dominant matching and 10 under any-overlap matching. All matched r1 windows are committed as `PROVEN`; a scout false positive here means only that r1 did not use an independent gate for that window.

## 2. Fresh pre-registered r5+ forward-look [HEUR] predictions

- **Windows:** w775094–w775393 inclusive, **300 windows**, consecutive and contiguous with the last committed window w775093.
- **`T_arg`:** 3,007,968,709,280 (w775094) through 3,007,971,783,000 (w775393).
- **First window:** `lo` = 3,007,968,709,360, `hi` = 3,007,968,719,680. w775093 ended at hi = 3,007,968,709,400, leaving the required 40-unit overlap.
- **Last window:** `lo` = 3,007,971,783,080, `hi` = 3,007,971,793,400.
- **Covered interval:** **[3,007,968,709,360, 3,007,971,793,400]**.
- **Grid:** A=80, B=10400, width=10,320, step=10,280, adjacent overlap=40.
- **Binary:** `/workspace/rh_extend/v9p/fftzi_v9`, SHA-256 `7c48db1452fae772b56b9dcdb666d6fc93accb5524d178d85a6bb7448ceb182d`.
- **Parameters:** the same single first pass as `/workspace/rh_extend/scout/scout.py`, invoking the binary directly: `fftzi_v9 T_arg 0.24 65536 80 10400 60 /dev/null dbl`, with `V9_FIRST_ONLY=1` and `ZDUMP=/dev/null`. This is attempt 1 of the wrapper used by `scout.py`: delta=0.24, P=65536, last numeric argument=60, double mode. No fallback or gating was run. The subprocess received a minimal environment so unrelated evaluator overrides could not affect it.
- **Cache:** a separate copy of the original scout cache at `/workspace/meeks_test/scout_prepatch/ahcache_scratch.bin`. The original `scout.py` gives the evaluator `scout/scout_ahcache.bin`, and the evaluator writes its cache when extending it. This run gave the evaluator only the scratch copy.
- **Execution:** one core (CPU 1, selected as idle from a one-second `/proc/stat` sample), `nice -n 19`, with the rest of the filesystem mounted read-only using bubblewrap. Started 2026-12-28T17:24:22.167047-07:00; finished 2026-12-28T17:26:56.861249-07:00 (MST). **Elapsed time 154.694 s**; sum of per-window wall times 154.633 s.
- **Status counts:** `PROVEN` 285, `UNPROVEN_budget` 15.
- **Flagged:** **15/300 (5.00%)**; maximum deficit **2**.
- **Outputs:** all 300 rows are in `scout_r5_300.jsonl`; flagged rows are in `scout_r5_flagged.tsv`.

A window is flagged if its status starts with `UNPROVEN_`, its deficit is positive, or it has any scout flags. Deficit is `turing - found`, following `scout.py`.

**Scoring rule proposed for r5+:** commit this record before starting r5. After r5, match by exact idx and `[lo, hi]` if the same grid is retained, and score the flagged windows against `independent:*` gates. If the next run uses a different grid, use the dominant-overlap match as primary and report any-overlap matching as secondary. Also report any change of evaluator. Given the weak historical calibration, unflagged windows should not be treated as guaranteed to avoid gating.

| idx | T_arg | lo | hi | status | found | turing | deficit | flags | wall_s |
|---:|---:|---:|---:|---|---:|---:|---:|---|---:|
| 775126 | 3007969038240 | 3007969038320 | 3007969048640 | UNPROVEN_budget | 44172 | 44174 | 2 | not_proven_attempt1;deficit_2 | 1.739 |
| 775142 | 3007969202720 | 3007969202800 | 3007969213120 | UNPROVEN_budget | 44173 | 44175 | 2 | not_proven_attempt1;deficit_2 | 1.71 |
| 775145 | 3007969233560 | 3007969233640 | 3007969243960 | UNPROVEN_budget | 44173 | 44175 | 2 | not_proven_attempt1;deficit_2 | 1.799 |
| 775162 | 3007969408320 | 3007969408400 | 3007969418720 | UNPROVEN_budget | 44172 | 44174 | 2 | not_proven_attempt1;deficit_2 | 1.719 |
| 775171 | 3007969500840 | 3007969500920 | 3007969511240 | UNPROVEN_budget | 44172 | 44174 | 2 | not_proven_attempt1;deficit_2 | 1.774 |
| 775227 | 3007970076520 | 3007970076600 | 3007970086920 | UNPROVEN_budget | 44171 | 44173 | 2 | not_proven_attempt1;deficit_2 | 2.004 |
| 775237 | 3007970179320 | 3007970179400 | 3007970189720 | UNPROVEN_budget | 44172 | 44174 | 2 | not_proven_attempt1;deficit_2 | 1.829 |
| 775239 | 3007970199880 | 3007970199960 | 3007970210280 | UNPROVEN_budget | 44171 | 44173 | 2 | not_proven_attempt1;deficit_2 | 1.848 |
| 775262 | 3007970436320 | 3007970436400 | 3007970446720 | UNPROVEN_budget | 44172 | 44174 | 2 | not_proven_attempt1;deficit_2 | 1.709 |
| 775263 | 3007970446600 | 3007970446680 | 3007970457000 | UNPROVEN_budget | 44172 | 44174 | 2 | not_proven_attempt1;deficit_2 | 1.714 |
| 775276 | 3007970580240 | 3007970580320 | 3007970590640 | UNPROVEN_budget | 44171 | 44173 | 2 | not_proven_attempt1;deficit_2 | 1.795 |
| 775300 | 3007970826960 | 3007970827040 | 3007970837360 | UNPROVEN_budget | 44172 | 44174 | 2 | not_proven_attempt1;deficit_2 | 1.795 |
| 775306 | 3007970888640 | 3007970888720 | 3007970899040 | UNPROVEN_budget | 44172 | 44174 | 2 | not_proven_attempt1;deficit_2 | 1.721 |
| 775359 | 3007971433480 | 3007971433560 | 3007971443880 | UNPROVEN_budget | 44172 | 44174 | 2 | not_proven_attempt1;deficit_2 | 1.753 |
| 775383 | 3007971680200 | 3007971680280 | 3007971690600 | UNPROVEN_budget | 44172 | 44174 | 2 | not_proven_attempt1;deficit_2 | 1.727 |

## 3. Integrity and input provenance

The before/after comparison is recorded in `inputs_before.sha256`, `inputs_after.sha256`, and `integrity_check.txt`. Output checksums are in `MANIFEST.sha256`. No live certified run was started, and nothing was committed or pushed by this scratch run.

| Input | SHA-256 |
|---|---|
| `/workspace/rh_extend/scout/STOP` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `/workspace/rh_extend/scout/scout.jsonl` | `c60d75563d8bfb938a3a77ae8f1835a4ecaa578c12edee3651fb3405ab41034a` |
| `/workspace/rh_extend/scout/scout.out` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `/workspace/rh_extend/scout/scout.pid` | `efd4a9b5263ee26d7feffc04ad98a3ef69bc6b36fa04ee71ff542af949415a1a` |
| `/workspace/rh_extend/scout/scout.py` | `183381cca31d37c9e4e00f682a7684ee5028bac29602188e677f76f595c9d6ea` |
| `/workspace/rh_extend/scout/scout_ahcache.bin` | `5b7595edf821fe0f4a3aa502ae8f403023d0ea4ba721abf9e493847dc662eb14` |
| `/workspace/rh_extend/scout/scout_state.json` | `6db471ee728ea535e58d53faf053975ac5b5f1b1001654482b06ebc9ef1effe3` |
| `/workspace/rh_extend/scout/start.sh` | `e325cdb0aa280080222e803e96f9d11d8d4c7f9deedf2924483c5c945cdd7dba` |
| `/workspace/rh_extend/checkpoint.json` | `2d17c70d8fcf0af7498bd988623d62aeb8fe9468b36f25722efcaea9a5f4fda4` |
| `/workspace/rh_extend/v9p/fftzi_v9` | `7c48db1452fae772b56b9dcdb666d6fc93accb5524d178d85a6bb7448ceb182d` |
| `/workspace/rh_extend/v9p/ahcache.bin` | `dad06ef3cb59941a46af838ef981172c520c34e276f9f347ee4e33e88eb755a0` |
| `/workspace/rh_extend/ledger.csv` | `ebca5f98e5a6b284bfe7d38b1c9e372bfd892f1efbd06f07c7be13f673ff5a67` |
| `/workspace/rh_extend/fixes_ledger.csv` | `b3eb3ab9733ba6dd65b91a4169e04527754edebe9a1b0a163b05695520234999` |
| `/workspace/rh_extend/v9p/v9/v9run.sh` | `0523a0a059fc4701ce29bfdd4b926ede6626c63d02696fddcd80de4820c5b5f2` |
