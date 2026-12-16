# Synthetic-data tests

Proposed: `test_verification.py` contains synthetic human-review, blacklist, and manual action tests written before the
corresponding implementation. Execution has **not** been verified; the attempted RED run was blocked by unavailable
network access.

Implemented: `test_pattern_detection.py` covers same-day distinct-check suspicion, duplicates, incomplete checks,
invalid joins, minimum model size, anomaly labels, and model settings. A local focused run under Python 3.13.5 passed 8
tests; a complete repository regression run has not been performed.

Implemented: `test_cleaning.py` uses synthetic identifiers to test normalization, deduplication, incomplete/empty
checks, check conflicts, unknown links, and daylight-saving validation.

Run with `python -m pytest python/tests/test_cleaning.py` in the project Python 3.13 environment. Execution has not been
verified yet.

Additional tests for future development:

- Duplicate vehicle entries in a single completed check count once.
- The same plate with different issuing jurisdictions remains distinct.
- Empty completed checks contribute to observation opportunity, not sightings.
- Incomplete and other-area checks never establish absence.
- No future records leak into a historical cutoff.
- Daylight saving time and missing timestamps are handled explicitly.

Do not use actual identifiable parking records as GitHub test fixtures.

## Required development workflow (new work)

For future changes, use **test-driven development: RED → GREEN → REFACTOR**.
Read [../TDD_GUIDE.md](../docs/guides/TDD_GUIDE.md).

1. Write a small `pytest` test of the intended behavior before implementing it.
2. Run it and confirm it fails for the intended reason (**RED**).
3. Implement the smallest working solution and rerun (**GREEN**).
4. Refactor, run focused and full tests, and record actual results (**REFACTOR**).
5. Log AI assistance and obtain student reading/acceptance before committing, pushing or submitting AI-assisted sprint
   material.

The existing cleaning tests were drafted alongside an implementation, not demonstrably test-first. Do not claim past TDD
evidence. This document update has not run tests.

## Synthetic generator tests

`test_synthetic_data.py` validates reproducibility, 38-space maximum, one/two rounds each day, Edmonton timezone, empty
surveys and recurring fictional IDs. Run:

```powershell
.\\.venv\\Scripts\\python.exe -m pytest python/tests/test_synthetic_data.py -q
```

Focused local tests: **6 passed** under Python 3.13.5. The full project regression suite and GitHub CI were not verified
in this change. See [synthetic generation guide](../docs/planning/SYNTHETIC_DATA_GUIDE.md).
