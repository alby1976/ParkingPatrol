"""Unit tests for supervised classification evaluation.

Design Pattern:
    None.

Pattern Rationale:
    Independent tests verify evaluation calculations.

Typical Usage:
    Run with pytest to verify classification metrics.
"""

import pytest

from src.supervised_evaluation import (
    calculate_classification_metrics,
    calculate_confusion_matrix,
    evaluate_predictions,
    evaluate_train_test,
    calculate_generalization_gap,
)


def test_calculate_classification_metrics():
    """Verify classification metrics against known results."""

    y_true = [0, 0, 0, 1, 1, 1]
    y_pred = [0, 0, 1, 0, 1, 1]

    metrics = calculate_classification_metrics(
        y_true,
        y_pred,
    )

    assert metrics["accuracy"] == pytest.approx(4 / 6)
    assert metrics["precision"] == pytest.approx(2 / 3)
    assert metrics["recall"] == pytest.approx(2 / 3)
    assert metrics["f1"] == pytest.approx(2 / 3)


def test_asymmetric_classification_metrics():
    """Verify classification metrics with different expected values."""

    y_true = [0, 0, 0, 0, 0, 1, 1, 1]
    y_pred = [0, 0, 0, 0, 1, 1, 0, 0]

    metrics = calculate_classification_metrics(
        y_true,
        y_pred,
    )

    assert metrics["accuracy"] == pytest.approx(5 / 8)
    assert metrics["precision"] == pytest.approx(1 / 2)
    assert metrics["recall"] == pytest.approx(1 / 3)
    assert metrics["f1"] == pytest.approx(2 / 5)


@pytest.mark.parametrize(
    "y_true, y_pred, expected_accuracy",
    [
        ([0, 0, 1, 1], [0, 0, 0, 0], 0.5),
        ([0, 0, 0, 0], [0, 0, 1, 1], 0.5),
        ([0, 0, 0, 0], [0, 0, 0, 0], 1.0),
    ],
)
def test_zero_positive_classification_metrics(
        y_true,
        y_pred,
        expected_accuracy,
):
    """Verify metrics when positive labels are absent."""

    metrics = calculate_classification_metrics(
        y_true,
        y_pred,
    )

    assert metrics["accuracy"] == pytest.approx(
        expected_accuracy
    )
    assert metrics["precision"] == 0.0
    assert metrics["recall"] == 0.0
    assert metrics["f1"] == 0.0


@pytest.mark.parametrize(
    "y_true, y_pred, expected_message",
    [
        (
                [],
                [],
                "Classification inputs must not be empty",
        ),
        (
                [0, 1],
                [0],
                "Classification inputs must have equal lengths",
        ),
        (
                [0, 2],
                [0, 1],
                "Classification labels must be binary",
        ),
        (
                [0, 1],
                [0, -1],
                "Classification labels must be binary",
        ),
    ],
)
def test_reject_invalid_classification_inputs(
        y_true,
        y_pred,
        expected_message,
):
    """Verify that invalid classification inputs are rejected."""

    with pytest.raises(
            ValueError,
            match=expected_message,
    ):
        calculate_classification_metrics(
            y_true,
            y_pred,
        )


def test_calculate_confusion_matrix():
    """Verify binary confusion matrix counts."""

    y_true = [0, 0, 0, 0, 0, 1, 1, 1]
    y_pred = [0, 0, 0, 0, 1, 1, 0, 0]

    result = calculate_confusion_matrix(
        y_true,
        y_pred,
    )

    assert result == {
        "tn": 4,
        "fp": 1,
        "fn": 2,
        "tp": 1,
    }


def test_evaluate_predictions():
    """Verify combined classification evaluation results."""

    y_true = [0, 0, 0, 0, 0, 1, 1, 1]
    y_pred = [0, 0, 0, 0, 1, 1, 0, 0]

    result = evaluate_predictions(
        y_true,
        y_pred,
    )

    assert result["metrics"]["accuracy"] == pytest.approx(5 / 8)
    assert result["metrics"]["precision"] == pytest.approx(1 / 2)
    assert result["metrics"]["recall"] == pytest.approx(1 / 3)
    assert result["metrics"]["f1"] == pytest.approx(2 / 5)

    assert result["confusion_matrix"] == {
        "tn": 4,
        "fp": 1,
        "fn": 2,
        "tp": 1,
    }

    assert result["sample_count"] == 8
    assert result["reference_positive_count"] == 3
    assert result["predicted_positive_count"] == 2


def test_evaluate_predictions_without_anomalies():
    """Verify evaluation when no anomalies are present."""

    y_true = [0, 0, 0, 0]
    y_pred = [0, 0, 0, 0]

    result = evaluate_predictions(y_true, y_pred)

    assert result["metrics"]["accuracy"] == 1.0
    assert result["metrics"]["precision"] == 0.0
    assert result["metrics"]["recall"] == 0.0
    assert result["metrics"]["f1"] == 0.0

    assert result["confusion_matrix"] == {
        "tn": 4,
        "fp": 0,
        "fn": 0,
        "tp": 0,
    }

    assert result["sample_count"] == 4
    assert result["reference_positive_count"] == 0
    assert result["predicted_positive_count"] == 0


def test_evaluate_train_test():
    """Verify separate training and testing evaluation."""

    result = evaluate_train_test(
        y_train_true=[0, 0, 1, 1],
        y_train_pred=[0, 0, 1, 1],
        y_test_true=[0, 0, 1, 1],
        y_test_pred=[0, 1, 0, 1],
    )

    assert result["train"]["metrics"]["accuracy"] == 1.0
    assert result["train"]["metrics"]["f1"] == 1.0

    assert result["test"]["metrics"]["accuracy"] == 0.5
    assert result["test"]["metrics"]["f1"] == 0.5

    assert result["train"]["sample_count"] == 4
    assert result["test"]["sample_count"] == 4


def test_calculate_generalization_gap():
    """Verify signed generalization gaps for all metrics."""

    train_metrics = {
        "accuracy": 0.95,
        "precision": 0.80,
        "recall": 0.80,
        "f1": 0.80,
    }

    test_metrics = {
        "accuracy": 0.85,
        "precision": 0.60,
        "recall": 0.90,
        "f1": 0.72,
    }

    gaps = calculate_generalization_gap(
        train_metrics,
        test_metrics,
    )

    assert gaps["accuracy"] == pytest.approx(0.10)
    assert gaps["precision"] == pytest.approx(0.20)
    assert gaps["recall"] == pytest.approx(-0.10)
    assert gaps["f1"] == pytest.approx(0.08)


def test_generalization_gap_identical_metrics():
    """Verify zero gaps when both partitions have equal metrics."""

    metrics = {
        "accuracy": 0.90,
        "precision": 0.80,
        "recall": 0.70,
        "f1": 0.75,
    }

    gaps = calculate_generalization_gap(
        metrics,
        metrics,
    )

    assert gaps == {
        "accuracy": 0.0,
        "precision": 0.0,
        "recall": 0.0,
        "f1": 0.0,
    }
