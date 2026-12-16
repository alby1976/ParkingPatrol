# DEV-S03 — Hierarchical density clustering sensitivity

**Scope:** Post-course research; [issue #16](https://github.com/alby1976/ParkingPatrol/issues/16).
Preserve the signed DATA120 release and the prior DBSCAN experimental outputs.
No production or independent violation labels are used.

## Question

Does HDBSCAN describe repeated vehicle-day feature patterns meaningfully
without relying on a single neighborhood radius? Is removing duplicate
feature vectors an acceptable substitute for fitting all observed rows?

## Implementation and experiment

Use `sklearn.cluster.HDBSCAN` from the existing scikit-learn dependency
(installed version 1.10.0 on Linux CPython 3.13.5). The API is available in
the project's existing scikit-learn version range; no external
`hdbscan` package or new dependency is required.

- Retain the six approved numeric feature columns, excluding constant
  columns and withholding results for missing or infinite measurements.
- Share the canonical pattern preparation logic with DEV-S02 DBSCAN;
  existing DBSCAN regression tests remain unchanged.
- Standardize the varying features with observation-frequency means and
  variances. Fit HDBSCAN on all eligible rows by default. Use a separate
  unweighted unique-pattern experiment with exactly the same scaler.
- Unlike DBSCAN, scikit-learn HDBSCAN's `fit(X, y=None)` has no
  `sample_weight` parameter. Collapsing patterns changes density and
  the units of minimum cluster size; it is not an optimization equivalent
  to full-row HDBSCAN.
- Use Euclidean distance, excess-of-mass cluster selection, no single
  cluster option, one fitting job and explicit `copy=True` to make the
  configuration consistent across scikit-learn versions. Test minimum cluster sizes
  3, 5, 10, 20 and neighborhood sample counts 3, 5, 10 (including the
  point itself). These are exploratory settings, not tuned parameters.
- Fit in canonical feature order and map full-row labels and membership
  strengths to the original row positions, preserving even duplicate
  index values. Unlike a weighted-pattern shortcut, this retains every
  fitted label. Exact feature ties may make row-level assignment
  ambiguous; identical-pattern identity cannot be inferred from geometry.
- A scored label of -1 is noise. Nullable results distinguish
  `insufficient_samples`, `insufficient_coverage`, `no_feature_variation`
  and `insufficient_unique_patterns` from scored noise. Membership
  strength is a relative cluster membership measure, not calibrated
  probability of abnormal or illicit parking.
- Use the same nine fictional 10-day simulations as DEV-S02:
  seeds 120, 42, 19; one-check probabilities 0%, 25%, 75%.
  Other generator settings retain their existing defaults. The
  constant `distinct_areas_day` field was excluded from fitting.

For each parameter pair and simulation, report scored and unscored counts
(via eligible and fit counts), cluster count, mapped observation cluster
sizes, and noise fraction among scored rows. Compare the full and unique
representations only on jointly scored rows. Noise disagreement compares
binary noise masks; adjusted Rand index (ARI) compares partitions without
assuming that numeric cluster IDs match. ARI here treats noise as a single
label, not a set of singleton clusters. Unavailable pairs have no reported
agreement score.

## Results

The current generator produced 268–350 eligible rows and only 15–49
distinct numerical patterns per simulation. These are correlated vehicle-day
observations rather than independent vehicles or independent samples.

| Measure | Result |
| --- | ---: |
| Paired parameter comparisons | 108 |
| Fully scored full-row fits | 108 |
| Scored unique-pattern fits | 105 |
| Comparisons with both representations scored | 105 |
| Comparisons with any noise-label disagreement | 104 of 105 |
| Comparisons with partition ARI below 1 | 105 of 105 |
| Mean ARI, jointly scored comparisons | 0.184 |
| ARI range | 0.000–0.478 |
| Full-row noise fraction range | 0–16.92% |
| Unique-pattern noise fraction range (scored only) | 0–100% |
| Full-row cluster count range | 4–29 |
| Full-row comparisons with zero noise | 3 of 108 |
| Unique-pattern fits with all scored rows marked noise | 46 of 105 |

There were 14,697 differing row-level noise decisions across 32,052 jointly
scored row-comparisons. These totals reuse the same simulated rows across
settings; they do not represent independent observations.

### Parameter sensitivity

Arithmetic means across available simulation results, not pooled row rates.
At minimum cluster size 20, one simulation has only 15 unique patterns
(seed 19, 75% one-check probability), making three unique-only fits
unavailable. The corresponding unique-only means use eight rather than
nine simulations; 24 scored unique-only fits at size 20 were all noise.

| Minimum cluster size | Minimum samples | Full-row noise | Unique-only noise |
| ---: | ---: | ---: | ---: |
| 3 | 3 | 1.04% | 0.88% |
| 3 | 5 | 3.55% | 13.25% |
| 3 | 10 | 6.84% | 53.82% |
| 5 | 3 | 2.67% | 11.89% |
| 5 | 5 | 3.45% | 13.34% |
| 5 | 10 | 6.48% | 61.09% |
| 10 | 3 | 4.79% | 33.55% |
| 10 | 5 | 4.89% | 33.55% |
| 10 | 10 | 7.11% | 67.97% |
| 20 | 3 | 9.91% | 100% |
| 20 | 5 | 9.32% | 100% |
| 20 | 10 | 11.37% | 100% |

For example, seed 120 with 25% one-check probability and both parameters
set to 5 has 299 eligible rows and 35 unique patterns. Full-row HDBSCAN
produced 18 clusters and 16 noise observations (5.35%). Unique-only
HDBSCAN produced five clusters and nine noise observations after mapping
to original row multiplicity (3.01%). Fifteen noise decisions differed;
ARI was 0.437. Lower noise is not, by itself, better performance.

### Interpretation

DEV-S02 found no clustering-label disagreement when compressing exact
patterns using DBSCAN frequency weights in its tested grid.
HDBSCAN's unweighted distinct-pattern approach instead removes the
observed frequency distribution. The results show a substantial difference.
Neither representation is independently validated, and the parameter
thresholds have different sample units. Do not use unique-only fitting
as a drop-in replacement for all-row fitting.

Keep full-row HDBSCAN as the descriptive research default. Do not infer
that it is superior to DBSCAN, LOF or Isolation Forest from noise rates,
and do not select a final parameter configuration on the basis of these
results alone. Future comparison needs common evaluation inputs,
coverage/abstention and agreement analyses, temporal leakage protection,
and an explicitly designed out-of-sample scoring strategy before training
on combined pseudo-labels. Multiple density-based algorithms may share
errors. Independent human verification remains necessary for any
operational decision.

## Reproduction

From the `python` directory with the existing Python 3.13 environment:

```powershell
python -m reports.build_hdbscan_report
python -m pytest -q
```

The command writes aggregate-only outputs to the ignored generated
directory: `hdbscan_sensitivity.csv` and `hdbscan_sensitivity.png`.
The plot shows mean noise among scored rows, using available seeds;
an entirely unscored parameter group appears as a gap. Consult the CSV
for coverage, cluster sizes and disagreement counts.

### References

- [scikit-learn HDBSCAN API](https://scikit-learn.org/stable/modules/generated/sklearn.cluster.HDBSCAN.html):
  parameter definitions, membership strength, and fit interface.
- [scikit-learn DBSCAN API](https://scikit-learn.org/stable/modules/generated/sklearn.cluster.DBSCAN.html):
  weighted density semantics.
- [DEV-S02 DBSCAN analysis](DBSCAN_SENSITIVITY_ANALYSIS.md).
