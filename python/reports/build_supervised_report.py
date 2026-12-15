"""Generate reproducible supervised learning reports.

Compare supervised classifiers trained using Isolation
Forest pseudo-labels across multiple synthetic datasets.

Design Pattern:
    None.

Pattern Rationale:
    Separate reporting from model training and evaluation.

Typical Usage:
    Collect comparative experimental results across
    multiple simulation seeds.
"""

from collections.abc import Sequence

import pandas as pd

from src.supervised_experiment import run_supervised_experiment
from src.synthetic_data import SyntheticConfig


def collect_seed_results(
        seeds: Sequence[int],
) -> pd.DataFrame:
    """Collect comparative model results across simulation seeds.

    Args:
        seeds: Random seeds for synthetic data generation.

    Returns:
        DataFrame containing one row per seed and classifier.

    Raises:
        NotImplementedError: Report collection is not yet implemented.
    """
    rows = []

    for seed in seeds:
        config = SyntheticConfig(
            days=90,
            seed=seed,
            one_check_probability=0.25,
            third_check_probability=0.25,
            complaint_probability=0.25,
            occupancy_rate=0.65,
        )

        results = run_supervised_experiment(
            config,
            training_days=60,
            contamination=0.10,
            random_state=42,
        )

        for model, result in results.items():
            train = result["train"]
            test = result["test"]

            rows.append({
                "seed": seed,
                "model": model,
                "train_accuracy": train["metrics"]["accuracy"],
                "test_accuracy": test["metrics"]["accuracy"],
                "test_precision": test["metrics"]["precision"],
                "test_recall": test["metrics"]["recall"],
                "train_f1": train["metrics"]["f1"],
                "test_f1": test["metrics"]["f1"],
                "f1_gap": result["generalization_gap"]["f1"],
                "false_positives": test["confusion_matrix"]["fp"],
                "false_negatives": test["confusion_matrix"]["fn"],
                "test_samples": test["sample_count"],
                "test_anomalies": test["reference_positive_count"],
            })

    return pd.DataFrame(rows)
