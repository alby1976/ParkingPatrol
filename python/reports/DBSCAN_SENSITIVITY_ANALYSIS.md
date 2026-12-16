# DEV-S02 — Exploratory DBSCAN sensitivity

**Scope:** Post-course research; [issue #16](https://github.com/alby1976/ParkingPatrol/issues/16).
The signed DATA120 release and its Isolation Forest/LOF/supervised analysis
remain unchanged.

## Research question and method

Can density clustering describe highly repeated vehicle-day feature patterns
without treating rare patterns as verified parking violations?

- Input: fictional vehicle-day observations from the existing six-feature
  allowlist. Exclude nonfinite rows from fitting; report missing coverage as
  unavailable. Remove constant columns (the single-lot area-count column
  was constant in these simulations).
- Fit a common frequency-aware standard scaler; compare DBSCAN on all
  eligible rows against exact unique patterns with their observation counts
  supplied as sample weights. Canonical pattern order makes the comparison
  repeatable, and positional mapping preserves original row multiplicity.
- A pattern repeated at least min_samples times can be a core point even
  without other distinct nearby patterns. Equal weights for unique patterns
  would answer a different density question. Canonical order controls
  ambiguous border assignment in this implementation, not a universal
  uniqueness guarantee for DBSCAN.
- A scored label of -1 indicates noise, not a parking violation. Null labels
  and noise fields represent unscored rows; they are not negative labels.
- Use four standardized radii, eps = 0.25, 0.5, 1.0, 2.0, spanning narrow
  neighborhoods to broad ones, and min_samples = 3, 5, 10, spanning low
  to higher observation density. This is an exploratory grid, not
  a performance-optimized or production-selected configuration.
- Generate three 10-day simulations per inspection setting (seeds 120, 42,
  19; one-check probability 0%, 25%, 75%; 38 spaces, occupancy rate 0.65,
  no third inspections, complaints, or incomplete inspections). This
  gives 108 paired parameter comparisons (nine simulated datasets).

## Reproduce

From the Python project directory, with Python 3.13 and requirements installed:

```powershell
python -m reports.build_dbscan_report
python -m pytest tests/test_density_clustering.py tests/test_build_dbscan_report.py -q
python -m pytest -q
```

The aggregate CSV `generated/dbscan_sensitivity.csv` contains counts,
cluster sizes and label disagreements. The PNG
`generated/dbscan_sensitivity.png` displays noise fraction by radius,
inspection setting and minimum density. Both are reproducible local outputs,
not changes to the original presentation. The CSV contains no vehicle IDs.

## Observed results

Environment: Linux, CPython 3.13.5, scikit-learn 1.10.0,
NumPy 2.5.5, pandas 3.1.2, pytest 9.2.0.

All 108 full-row/weighted comparisons had **zero label disagreements**.
Each of the nine datasets had 268–350 eligible vehicle-day observations
and 15–49 unique feature patterns. Repeated parameter trials reuse the
same rows; they are not 32,856 independent observations.

### Mean noise rate across the nine simulations

| eps | min_samples 3 | min_samples 5 | min_samples 10 |
| ---: | ---: | ---: | ---: |
| 0.25 | 2.06% | 5.36% | 13.76% |
| 0.50 | 2.06% | 5.36% | 13.76% |
| 1.00 | 0.07% | 0.15% | 1.45% |
| 2.00 | 0.03% | 0.03% | 0.03% |

The noise fraction varied from 0% to 17.86%; 37 of 108 comparisons
produced no noise. Cluster counts ranged from 2 to 16. This instability
across parameter choices is meaningful even though the weighted and full
representations agree. A low/no noise rate is not a validation result.

### Inspection-setting sensitivity

| Probability of one check | Mean checks per 10-day dataset | Mean unique patterns |
| ---: | ---: | ---: |
| 0% | 20.00 | 46.00 |
| 25% | 17.00 | 38.33 |
| 75% | 12.67 | 22.33 |

The synthetic generator uses different random paths when inspection settings
change. Treat this as scenario sensitivity, not an isolated causal effect.

### Example: seed 120, 25% one-check probability

The current generator produced 17 checks, 406 fictional sightings,
299 vehicle-day rows and 35 unique patterns. This is **not** the earlier
historical 18-check/448-sighting/315-row dataset cited in issue #16.
The current generator was used unchanged; historical counts are not
overwritten or claimed reproduced.

At eps 0.5 and min_samples 5, 12 clusters and 15 noise rows (5.02%)
were observed; the largest cluster contains 70 rows. The two largest
clusters describe, respectively, one recorded check out of two completed
checks, and two recorded checks out of two, with median recent distinct
days of one. Noise rows had median five recent distinct observation days
versus one for clustered rows. These descriptions reflect observed
frequency and inspection opportunity, not continuous parking duration or
customer status. At eps 1.0 and the same min_samples, the same rows
form three clusters and zero noise rows.

## Interpretation and boundaries

Weighted unique-pattern DBSCAN preserved full-row behavior in these
experiments, so it merits continued investigation for duplicate-heavy
features. It did not create new independent observations or establish
accuracy. Discrete and correlated features, repeated observations of the
same vehicles, and inspection opportunity affect Euclidean distance and
density. Standardization does not remove correlation or prove that all
variables deserve equal influence. The area-count column is omitted only
when constant; check_hour_span is a time between observations, never
parking duration.

Use DBSCAN here as an in-sample descriptive analysis only. The estimator
does not provide a native predict method for later data; a future teacher
needs an explicit training-only assignment rule, leakage tests and
separate handling of noise, disagreement and abstention. Do not fit on
the test period to obtain its pseudo-labels. DEV-S03 should investigate
HDBSCAN's sensitivity before selecting any combined teacher, rather than
choosing the configuration with an attractive noise rate. No operational
statuses, ticketing, towing, real records or enforcement integrations are
included.

Source: scikit-learn, DBSCAN API documentation:
https://scikit-learn.org/stable/modules/generated/sklearn.cluster.DBSCAN.html
(method parameters, noise semantics and sample weights).

## Verification evidence

- Baseline: 140 tests passed on Python 3.13.5.
- RED: 22 clustering tests and 2 reporting tests failed with the intended
  NotImplementedError stubs in separate focused runs.
- GREEN: 24 focused tests passed after implementing clustering and reporting.
- REFACTOR: 27 focused tests passed after status-flow simplification,
  chart readability adjustments, and regression coverage for all-noise,
  nullable/empty input and field collisions.
- Additional type-validation and CLI integration tests passed in the final
  full regression: **169 passed in 24.55 seconds** under coverage 7.18.0.
  Combined statement/branch coverage: overall 89%, density clustering
  100%, DBSCAN reporting 95%.
- One joblib warning reports that physical CPU cores could not be detected
  in the execution environment; it did not cause test failures.
- Source files passed syntax compilation and the 88-character line check.
  No claim is made that the tests ran on Windows/Python 3.13.14; local
  Windows verification and the signed commit remain separate owner steps.
