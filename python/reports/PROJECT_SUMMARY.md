# ParkingPatrol: Machine Learning for Unusual Parking Observation Patterns

**Albert Leung | DATA120 Mini Capstone | December 2026**

### Background and research objective

A Calgary medical clinic operates a 38-space, customer-only parking
lot. Staff record licence plates and timestamps approximately once
or twice daily. Because arrival and departure times are unavailable,
repeat sightings cannot establish continuous parking or violations.
This project investigates whether unsupervised and supervised machine
learning can identify unusual observation patterns for human review.

### Data and methodology

Approximately 10 days of initial real observations informed the
project design. Reproducible synthetic datasets support experimentation
without exposing customer information. Python, pandas and scikit-learn
are used for cleaning, exploratory analysis, feature engineering,
model training and evaluation.

A repeat-sighting rule provides an interpretable baseline. Isolation
Forest and Local Outlier Factor (LOF) explore unusual patterns.
Limited feature differentiation restricts meaningful LOF scoring.

Following instructor feedback, the project extends into supervised
learning. Isolation Forest generates binary pseudo-labels for
Decision Tree, Bagging and Random Forest classifiers.

Five 90-day synthetic simulations use chronological 60-day training
and 30-day testing partitions. The Isolation Forest teacher is fitted
exclusively on training observations to prevent temporal leakage.

### Results and practical application

Mean testing F1 scores were 0.9652 for Random Forest, 0.9589 for
Decision Tree and 0.9509 for Bagging. The majority-class baseline
achieved 82.31% accuracy but zero F1, demonstrating the limitations
of accuracy under class imbalance.

Random Forest is the preferred experimental classifier because of
its higher mean F1, lower variability and fewer false positives.
However, these results measure agreement with Isolation Forest,
not independently verified violations. Statistical significance
and real-world detection accuracy remain unestablished.

The proposed system prioritizes observations for staff verification,
rather than automating ticketing or towing.

### Related research

Ma et al. (2024) demonstrate the relevance of ML to parking
prediction. Breunig et al. (2000) and Liu et al. (2008) provide
anomaly detection foundations. Breiman (1996, 2001) provides the
basis for Bagging and Random Forest, enabling comparison of
individual and ensemble classifiers.

### References

Breiman, L. (1996). Bagging predictors. *Machine Learning, 24*,
123-140. https://doi.org/10.1007/BF00058655

Breiman, L. (2001). Random forests. *Machine Learning, 45*, 5-32.
https://doi.org/10.1023/A:1010933404324

Breunig, M. M., Kriegel, H.-P., Ng, R. T., & Sander, J. (2000).
LOF: Identifying density-based local outliers. *Proceedings of the
2000 ACM SIGMOD International Conference on Management of Data*,
93-104. https://doi.org/10.1145/342009.335388

Liu, F. T., Ting, K. M., & Zhou, Z.-H. (2008). Isolation forest. *2008 Eighth IEEE International Conference on Data
Mining*, 413-422.
https://doi.org/10.1109/ICDM.2008.17

Ma, C., Huang, X., & Li, J. (2024). A review of research on urban
parking prediction. *Journal of Traffic and Transportation
Engineering (English Edition), 11*(4), 700-720.
https://doi.org/10.1016/j.jtte.2023.11.004

*AI assistance is documented in the project AI-use log.
Research decisions, verification and conclusions remain the
student's responsibility.*