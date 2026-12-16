# Supervised Ensemble Learning Analysis

## 1. Research Objective

Investigate whether supervised tree-based classifiers can reproduce
Isolation Forest anomaly predictions when independently classified
parking observations are unavailable.

## 2. Methodology

The experiment uses a teacher-student learning approach.

Isolation Forest acts as the teacher, generating binary pseudo-labels:

- 0: Observation not flagged as anomalous.
- 1: Observation flagged as anomalous.

Four supervised classifiers are compared:

- Majority-class baseline
- Decision Tree
- Bagging Classifier
- Random Forest Classifier

Pseudo-labels do not represent confirmed parking violations.

## 3. Experimental Configuration

| Parameter                       | Value                   |
|---------------------------------|-------------------------|
| Parking capacity                | 38 stalls               |
| Simulation duration             | 90 calendar days        |
| Training period                 | 60 calendar days        |
| Testing period                  | 30 calendar days        |
| Occupancy rate                  | 65%                     |
| Isolation Forest contamination  | 0.10                    |
| Bagging estimators              | 100                     |
| Random Forest estimators        | 100                     |
| Random Forest feature selection | Square root             |
| Model random seed               | 42                      |
| Simulation seeds                | 42, 19, 120, 2026, 2027 |

The experiment uses synthetic observations rather than actual
customer information.

## 4. Data Leakage Prevention

Observations are separated chronologically before model training.

The Isolation Forest teacher and its preprocessing pipeline are
fitted exclusively on historical training observations.

The same fitted teacher generates pseudo-labels for both training
and testing observations.

Supervised classifiers are trained exclusively on the training
partition.

Anomaly scores, anomaly flags and model statuses are not included
as supervised training features.

Automated tests verify temporal separation, historical feature
stability and feature-label alignment.

## 5. Comparative Performance

The following results represent arithmetic means across five
synthetic simulations.

| Model             | Accuracy | Precision | Recall |     F1 |
|-------------------|---------:|----------:|-------:|-------:|
| Majority baseline |   0.8231 |    0.0000 | 0.0000 | 0.0000 |
| Decision Tree     |   0.9872 |    0.9716 | 0.9474 | 0.9589 |
| Bagging           |   0.9850 |    0.9719 | 0.9315 | 0.9509 |
| Random Forest     |   0.9889 |    0.9865 | 0.9455 | 0.9652 |

Random Forest achieved the highest mean testing F1, precision
and accuracy.

Decision Tree achieved slightly higher mean recall.

Bagging did not outperform the individual Decision Tree.

## 6. Class Imbalance

The majority-class baseline achieved 82.31% mean testing
accuracy despite failing to identify any reference anomalies.

This demonstrates why accuracy alone is insufficient for
evaluating imbalanced classification problems.

Precision, recall, F1 and confusion matrices provide additional
information about classifier performance.

Alternative class-weighting and resampling strategies were not
evaluated in this experiment.

## 7. Combined Confusion Matrix Results

Across five simulations, the testing partitions contained
5,246 synthetic vehicle-day observations, including 937
Isolation Forest reference anomalies.

| Model             |   TN | FP |  FN |  TP |
|-------------------|-----:|---:|----:|----:|
| Majority baseline | 4309 |  0 | 937 |   0 |
| Decision Tree     | 4287 | 22 |  45 | 892 |
| Bagging           | 4288 | 21 |  57 | 880 |
| Random Forest     | 4298 | 11 |  47 | 890 |

Random Forest produced the fewest total disagreements
with the Isolation Forest teacher.

These confusion matrix counts are not measurements against
verified parking violations.

## 8. Stability and Generalization

| Model             | Mean F1 | F1 Std. Dev. | Mean F1 Gap |
|-------------------|--------:|-------------:|------------:|
| Majority baseline |  0.0000 |       0.0000 |      0.0000 |
| Decision Tree     |  0.9589 |       0.0242 |      0.0411 |
| Bagging           |  0.9509 |       0.0301 |      0.0491 |
| Random Forest     |  0.9652 |       0.0158 |      0.0348 |

All three tree-based classifiers achieved perfect training
F1 but lower testing F1.

This suggests possible overfitting to the training pseudo-labels.

Random Forest demonstrated the smallest mean F1 gap and lowest
F1 variability among the tree-based classifiers.

### Comparative visualization

![Supervised model F1 comparison](supervised_f1_comparison.png)

Figure 1. Mean testing F1 with standard deviation and individual
results across five synthetic simulation seeds. Random Forest
demonstrates the highest mean F1 and lowest F1 variability among
the tree-based classifiers. Results measure agreement with
Isolation Forest pseudo-labels, not verified parking violations.

## 9. Research Conclusion

Random Forest is selected as the preferred experimental
supervised classifier because of its higher mean F1,
greater observed stability and fewer false positives.

Decision Tree is retained as an interpretable benchmark.

Isolation Forest remains the original anomaly detection teacher.

Random Forest did not outperform every alternative in every
simulation. Statistical significance has not been established.

## 10. Scientific and Practical Limitations

- Synthetic observations may not represent actual parking behaviour.
- Pseudo-labels are not independently verified classifications.
- Agreement with Isolation Forest does not establish real-world
  violation detection accuracy.
- Parking departure times and actual parking duration are unknown.
- Only five simulation seeds were evaluated.
- Model random seeds were held constant.
- Inspection schedules may introduce observation bias.
- LOF may be unable to produce meaningful scores when feature
  vectors are insufficiently differentiated.
- Human verification remains necessary before enforcement.

## 11. Future Research

- Compare DBSCAN and HDBSCAN clustering.
- Investigate consensus-based anomaly pseudo-labelling.
- Evaluate class weighting and resampling.
- Conduct contamination sensitivity analysis for the supervised
  extension.
- Obtain independently verified classifications where permitted.
- Evaluate generalization using additional simulation and model seeds.

## 12. Reproducibility

The comparative experiment is implemented in:

- src/pseudo_labelling.py
- src/supervised_ensemble.py
- src/supervised_evaluation.py
- src/supervised_experiment.py
- reports/build_supervised_report.py

Reproduce the seed results from the Python project directory:

```python
from reports.build_supervised_report import collect_seed_results

results = collect_seed_results([42, 19, 120, 2026, 2027])
print(results)
```

Full regression testing:

```powershell
python -m pytest -q
```

### Final software verification

- Python version: 3.13.14
- Regression tests: 140 passed in 14.29 seconds under coverage
- Coverage tool: coverage.py 7.18.0
- Overall statement and branch coverage: 87%

The pseudo-labelling, supervised ensemble, classification
evaluation and supervised reporting modules achieved 100%
coverage. Experiment orchestration achieved 87%.

Coverage results provide additional software quality evidence
but do not establish scientific validity or detection accuracy.

## 13. AI-Assisted Development

AI assistance supported methodology planning, programming guidance,
TDD, debugging, experimental reporting and interpretation.

Material assistance is documented through the project AI-use log
and student reading and acceptance workflow.

The student remains responsible for research decisions,
verification and final conclusions.

## 14. Related GitHub Issue

Refs #36