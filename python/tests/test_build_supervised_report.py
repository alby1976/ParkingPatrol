"""Verify reproducible supervised experiment reporting.

Design Pattern:
    None.

Pattern Rationale:
    Independent tests verify the structure and completeness
    of comparative experiment results.

Typical Usage:
    Run with pytest before generating supervised reports.
"""

import matplotlib.pyplot as plt
import pandas as pd
import pytest

from reports import build_supervised_report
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
                                        "test_recall", "train_f1", "test_f1", "f1_gap", "false_positives",
                                        "false_negatives", "test_samples",
                                        "test_anomalies", ]

    assert not results.isna().any().any()

    for _, group in results.groupby("seed"):
        assert group["test_samples"].nunique() == 1
        assert group["test_anomalies"].nunique() == 1




def test_create_f1_comparison_chart():
    """Verify the comparative F1 chart displays mean scores."""

    results = pd.DataFrame({
        "seed": [42, 19, 42, 19, 42, 19, 42, 19],
        "model": [
            "majority", "majority",
            "decision_tree", "decision_tree",
            "bagging", "bagging",
            "random_forest", "random_forest",
        ],
        "test_f1": [
            0.0, 0.0,
            0.7, 0.9,
            0.6, 0.8,
            0.85, 0.95,
        ],
    })

    figure = build_supervised_report.create_f1_comparison_chart(
        results
    )

    try:
        assert len(figure.axes) == 2

        heights = [
            bar.get_height()
            for bar in figure.axes[0].patches
        ]

        assert heights == pytest.approx(
            [0.0, 0.8, 0.7, 0.9]
        )
        collections = figure.axes[1].collections

        assert len(collections) == 4

        assert [item.get_label() for item in collections] == [
            "Majority",
            "Decision Tree",
            "Bagging",
            "Random Forest",
        ]
    finally:
        plt.close(figure)
