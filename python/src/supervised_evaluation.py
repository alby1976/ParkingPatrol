"""Evaluate supervised classifiers against anomaly pseudo-labels.

Design Pattern:
    None.

Pattern Rationale:
    Separate evaluation from model training to maintain
    low coupling and high cohesion.

Typical Usage:
    Compare supervised predictions against Isolation Forest
    pseudo-labels using classification metrics.
"""
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix,
)

def validate_classification_inputs(y_true: list[int], y_pred: list[int], ) -> None:
    """Validate binary classification inputs.

    Args:
        y_true: Reference binary pseudo-labels.
        y_pred: Predicted binary classification labels.

    Raises:
        ValueError: If either input is empty, input lengths
            differ, or labels contain values other than 0 or 1.
    """
    if len(y_true) == 0 or len(y_pred) == 0:
        raise ValueError("Classification inputs must not be empty")

    if len(y_true) != len(y_pred):
        raise ValueError("Classification inputs must have equal lengths")

    if not (set(y_true).issubset({0, 1}) and set(y_pred).issubset({0, 1})):
        raise ValueError("Classification labels must be binary")


def calculate_classification_metrics(
        y_true: list[int],
        y_pred: list[int],
) -> dict[str, float]:
    """Calculate binary classification performance metrics.

    Evaluate supervised predictions against reference
    pseudo-labels, treating anomalies as the positive class.

    Args:
        y_true: Reference binary pseudo-labels.
        y_pred: Predicted binary classification labels.

    Returns:
        A dictionary containing accuracy, precision,
        recall and F1-score.
    Raises:
        ValueError: If classification inputs are empty,
            have unequal lengths, or contain invalid labels.

    Note:
        Undefined precision, recall and F1-score are
        reported as zero. Pseudo-label agreement does not
        establish actual parking violation accuracy.
    """
    validate_classification_inputs(y_true, y_pred)
    return {"accuracy": float(accuracy_score(y_true, y_pred)),
            "precision": float(
                precision_score(
                    y_true, y_pred, pos_label=1, zero_division=0,
                )
            ),
            "recall": float(
                recall_score(
                    y_true, y_pred, pos_label=1, zero_division=0,
                )
            ),
            "f1": float(f1_score(y_true, y_pred, pos_label=1, zero_division=0, )), }


def calculate_confusion_matrix(
        y_true: list[int],
        y_pred: list[int],
) -> dict[str, int]:
    """Calculate binary classification confusion matrix counts.

    Compare predicted labels against reference pseudo-labels.

    Args:
        y_true: Reference binary pseudo-labels.
        y_pred: Predicted binary classification labels.

    Returns:
        Dictionary containing:
            tn: True negatives.
            fp: False positives.
            fn: False negatives.
            tp: True positives.

    Raises:
        ValueError: If inputs are empty, have unequal lengths,
            or contain labels other than 0 and 1.

    Note:
        Counts represent agreement with reference pseudo-labels,
        not independently verified parking violations.
    """
    validate_classification_inputs(y_true, y_pred)
    tn: int
    fp: int
    fn: int
    tp: int

    tn, fp, fn, tp = confusion_matrix(y_true, y_pred, labels=[0, 1], ).ravel()

    return {"tn": int(tn), "fp": int(fp), "fn": int(fn), "tp": int(tp), }


def evaluate_predictions(y_true: list[int], y_pred: list[int], ) -> dict:
    """Evaluate predictions using metrics and confusion counts.

    Combine binary classification metrics, confusion matrix
    counts and class distributions into a single result.

    Args:
        y_true: Reference binary pseudo-labels.
        y_pred: Predicted binary classification labels.

    Returns:
        Dictionary containing classification metrics,
        confusion matrix counts, total sample count,
        reference positive count and predicted positive count.

    Raises:
        ValueError: If classification inputs fail validation.

    Note:
        Evaluation measures agreement with reference
        pseudo-labels, not verified parking violations.
    """
    metrics = calculate_classification_metrics(y_true, y_pred, )

    counts = calculate_confusion_matrix(y_true, y_pred, )

    return {"metrics": metrics, "confusion_matrix": counts, "sample_count": len(y_true),
            "reference_positive_count": counts["tp"] + counts["fn"],
            "predicted_positive_count": counts["tp"] + counts["fp"], }


def evaluate_train_test(
        y_train_true: list[int],
        y_train_pred: list[int],
        y_test_true: list[int],
        y_test_pred: list[int],
) -> dict:
    """Evaluate training and testing predictions separately.

    Apply identical evaluation metrics to both partitions
    to support comparative model performance analysis.

    Args:
        y_train_true: Reference training pseudo-labels.
        y_train_pred: Predicted training labels.
        y_test_true: Reference testing pseudo-labels.
        y_test_pred: Predicted testing labels.

    Returns:
        Dictionary containing separate training and
        testing evaluation results.

    Raises:
        ValueError: If either partition fails classification
            input validation.

    Note:
        Chronological separation must be enforced before
        training and prediction. Evaluation measures
        agreement with reference pseudo-labels rather than
        verified parking violations.
    """
    return {"train": evaluate_predictions(y_train_true, y_train_pred, ),
            "test": evaluate_predictions(y_test_true, y_test_pred, ), }


def calculate_generalization_gap(
        train_metrics: dict[str, float],
        test_metrics: dict[str, float],
) -> dict[str, float]:
    """Calculate signed training-testing performance gaps.

    Subtract testing metrics from training metrics to
    support investigation of potential overfitting.

    Args:
        train_metrics: Classification metrics from training data.
        test_metrics: Classification metrics from testing data.

    Returns:
        Dictionary containing signed generalization gaps
        for accuracy, precision, recall and F1-score.

    Raises:
        KeyError: If a required classification metric is missing.

    Note:
        Positive values indicate higher training performance.
        Negative values indicate higher testing performance.
        A smaller gap alone does not establish better
        generalization or reduced overfitting.
    """
    return {metric: train_metrics[metric] - test_metrics[metric] for metric in
            ("accuracy", "precision", "recall", "f1")}
