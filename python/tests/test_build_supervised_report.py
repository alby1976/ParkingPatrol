"""Verify reproducible supervised experiment reporting.

Design Pattern:
    None.

Pattern Rationale:
    Independent tests verify the structure and completeness
    of comparative experiment results.

Typical Usage:
    Run with pytest before generating supervised reports.
"""

from reports.build_supervised_report import collect_seed_results


def test_collect_seed_results():
    """Verify that every seed produces results for all four models."""

    seeds = [42, 19]

    results = collect_seed_results(seeds)

    assert len(results) == 8

    assert set(results["seed"]) == {42, 19}

    assert set(results["model"]) == {"majority", "decision_tree", "bagging", "random_forest", }

    assert not results.duplicated(["seed", "model"]).any()

    assert results["test_f1"].between(0, 1).all()
    assert results.columns.tolist() == ["seed", "model", "train_accuracy", "test_accuracy", "test_precision",
        "test_recall", "train_f1", "test_f1", "f1_gap", "false_positives", "false_negatives", "test_samples",
        "test_anomalies", ]

    assert not results.isna().any().any()

    for _, group in results.groupby("seed"):
        assert group["test_samples"].nunique() == 1
        assert group["test_anomalies"].nunique() == 1
