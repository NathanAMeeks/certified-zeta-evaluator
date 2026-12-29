# Publication limitations

Scope: the current committed boundary is 775,094 windows (`0–775093`) across r1–r4; see the [committed database boundary in the README](../README.md#committed-database-boundary). The bullets below were written for the r1 preparation (2026-11-07). Each later release carries its own `LIMITATIONS.md` asset.

- All own mathematical/numerical results are candidate/unrefereed. No RH claim. Internal Audit is not external peer review.
- r1: Existing checkpoint reports a halted, unclean run; the selected boundary is committed ledger coverage through idx165467, not a claim the run is currently healthy or resumed.
- The standalone v9p(h) estimate is not end-to-end production throughput. Exact supplied chart retained despite heterogeneous historical comparisons; README supplies material caveats.
- No full seven-billion-zero mathematical re-certification was run during preparation. Full compressed checksums and ledger chain validation are artifact/metadata checks; bounded raw-hash/count samples and available regression tests are reported separately.
- 98,218 early committed rows lack historical raw bracket hashes. No hashes have been invented as if recorded at proof time.
- The historical runtime is not a portable turnkey production deployment: hardcoded paths and pinned fast-tier hashes remain. Portable isolated referee instructions use existing Arb fallback without changing source or disabling proof checks.
- Source code files are copied exactly, not modified. Existing unrelated repository work is not overwritten. The staged tree has no git history; the future publisher must integrate it on the actual remote main without discarding unrelated changes.
- Legacy source results/documents are retained as historical context. They do not override the current boundary, README or conservative referee settings.
- No credential files, cache files, binaries, lockfiles, unrelated workspace directories or uncommitted failed-window bracket are publication inputs. Third-party binaries are not bundled; dependencies must be obtained separately under their licenses.
