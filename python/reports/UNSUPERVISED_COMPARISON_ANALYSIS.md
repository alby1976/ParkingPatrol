# DEV-S04 — Comparative unsupervised analysis

Refs #16. Post-course exploratory research; the DATA120 submission and
signed milestone remain unchanged.

## Research question

On identical fictional vehicle-day records, how often can Isolation
Forest, Local Outlier Factor (LOF), DBSCAN and HDBSCAN produce a signal?
When two methods score the same observation, how often do their positive
flags overlap, and how stable are the flag fractions across scenarios?

An anomaly or clustering-noise signal is a review hypothesis, not a
verified parking violation. Missing coverage is not evidence of normality.

## Experimental design

All methods receive the same six approved observation features, with
finite-row eligibility and the established scaling/duplicate handling of
their own implementations. Full observation frequency is preserved.
The binary signal for Isolation Forest and LOF is the anomaly flag;
for DBSCAN and HDBSCAN it is the noise label (-1). A nullable Boolean
records abstention separately from a scored negative. Constant feature
columns are omitted by density clustering; they carry no variation.

| Method | Fixed configuration |
| --- | --- |
| Isolation Forest | 100 estimators, contamination 0.10, model seed 42, minimum 20 observations |
| LOF | Contamination 0.10, up to 20 neighbors, minimum 20 observations; established duplicate-neighborhood safeguard |
| DBSCAN | Standardized Euclidean eps 0.5, min_samples 5, full rows |
| HDBSCAN | Standardized Euclidean, min_cluster_size 5, min_samples 5, full rows |

The 21 configurations consist of 18 ten-day simulations using three
seeds (120, 42, 19), three one-check probabilities (0, 0.25, 0.75), and
two inspection designs (third-check and complaint probabilities both
0 or both 0.25). A further three 90-day simulations use the same seeds,
one-check probability 0.25, and third-check and complaint probabilities
both 0.25, matching the preceding supervised simulation design.
All use capacity 38, occupancy 0.65, no incomplete rounds, and the
default start date and daily inspection schedule. Parameters are fixed,
not optimized to maximize agreement. This is a descriptive comparison
of different model objectives, not a calibrated anomaly-budget contest.

The report generates one row for each model and run (84), and one for
each unordered pair and run (126). It retains observation counts and
status counts but exports no individual vehicle records. Across all
runs there were 15,283 eligible vehicle-days, with 268–3,219 per run.
Configurations using the same seed are related simulations, not
independent experimental subjects.

## Metrics and findings

Coverage = scored / all observations; positive fraction = flagged /
scored. Agreement is the fraction of jointly scored observations on
which binary flags match. Positive Jaccard is the intersection divided
by the union of positive sets on those same jointly scored observations.
A zero denominator yields an undefined rate, not zero. Means give each
defined scenario/seed result equal weight; standard deviations are
sample standard deviations of the per-run fractions.

| Model | Mean coverage | Mean positive fraction | SD | Min–max |
| --- | ---: | ---: | ---: | ---: |
| Isolation Forest | 100% | 9.51% | 0.69 pp | 7.84–10.16% |
| LOF | 0% | N/A | N/A | N/A |
| DBSCAN | 100% | 10.65% | 8.64 pp | 0.56–26.28% |
| HDBSCAN | 100% | 6.55% | 3.65 pp | 0.00–12.66% |

LOF abstained with duplicate_neighborhood in all 21 simulations,
including the longer design. Increasing the observation window alone
did not resolve the duplicate-neighborhood problem. This does not mean
LOF identified zero anomalies. The method is retained as an exploratory
comparison and its safeguard was not relaxed to force a result.

| Method pair | Runs with common scoring | Mean agreement | Mean positive Jaccard |
| --- | ---: | ---: | ---: |
| Isolation Forest / DBSCAN | 21 | 92.15% | 0.4433 |
| Isolation Forest / HDBSCAN | 21 | 91.62% | 0.3152 |
| DBSCAN / HDBSCAN | 21 | 92.96% | 0.4051 |
| Any pair involving LOF | 0 | N/A | N/A |

The pairs without LOF had full common coverage. High binary agreement is
largely influenced by the many negatives; the markedly smaller positive
Jaccard values show the methods often flag different observations.
Agreement is not predictive accuracy; none is a truth reference.

### Sensitivity to inspection design

| Design | Runs | IF positive | DBSCAN noise | HDBSCAN noise |
| --- | ---: | ---: | ---: | ---: |
| Ten days, routine inspections | 9 | 9.14% | 5.36% | 3.45% |
| Ten days, extra rounds and complaints | 9 | 9.73% | 19.12% | 9.41% |
| Ninety days, extra rounds and complaints | 3 | 9.96% | 1.12% | 7.27% |

The fixed DBSCAN radius is particularly sensitive to the inspection design.
The longer design also fixes the one-check probability at 0.25, so this
table does not isolate a causal effect of duration. Isolation Forest's
relatively stable flag fraction is partly imposed by its contamination
setting, not proof of stable detection quality. HDBSCAN has intermediate
variation in the selected configurations. The observed disagreements
motivate future study of conservative consensus and abstention, not
immediate combination or selection of a superior detector.

## Reproduction

From the Python project directory in the existing Python 3.13 environment:

```powershell
$env:MPLBACKEND = "Agg"
python -m reports.build_unsupervised_report
python -m pytest -q
```

The report writes `generated/unsupervised_methods.csv`,
`generated/unsupervised_pairs.csv`, and
`generated/unsupervised_comparison.png`.
Generated outputs are excluded from source control.

The reference experiment ran on Linux with Python 3.13.5,
scikit-learn 1.10.0, pandas 3.1.2 and Matplotlib 3.11.2.
Two independent executions produced byte-identical aggregate CSVs.
Version differences, especially for tied hierarchical clusters, may
change results; Windows verification should record its actual versions.

## Limits and next step

All results are in-sample and use synthetic observations, not actual
parking histories or verified labels. No prospective scoring, voting,
pseudo-label generation, model training, automatic enforcement or
production application changes were introduced. The comparison is
descriptive: no significance tests or claims about accuracy, real-world
generalization or independent violations are made.

Before introducing density-derived teacher labels, design and test
training-only preprocessing and genuinely out-of-sample scoring.
Preserve disagreements and unavailable labels, evaluate on chronological
partitions against the existing Isolation Forest-only baseline, and
retain independent human verification. Issue #16 remains open.
