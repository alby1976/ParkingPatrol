"""Unit tests for Isolation Forest pseudo-labelling.

Verify the conversion of anomaly predictions into binary labels
for exploratory supervised learning.

Design Pattern:
    None.

Pattern Rationale:
    Simple pytest functions provide focused and independent tests
    without unnecessary architectural complexity.

Typical Usage:
    Run with pytest to verify pseudo-labelling behaviour.
"""
import pandas as pd
import pytest

from src.pseudo_labelling import (
    convert_isolation_labels,
    extract_scored_predictions,
    prepare_pseudo_labelled_data,
    validate_training_labels,
    split_chronologically,
    fit_isolation_teacher,
)


def test_convert_isolation_labels():
    """Verify conversion of Isolation Forest predictions."""

    # Arrange
    predictions = [1, -1, 1, -1]
    expected = [0, 1, 0, 1]

    # Act
    actual = convert_isolation_labels(predictions)

    # Assert
    assert actual == expected


def test_reject_invalid_prediction():
    """Verify that invalid Isolation Forest predictions are rejected."""

    predictions = [1, 2, -1]

    with pytest.raises(ValueError):
        convert_isolation_labels(predictions)


def test_empty_predictions():
    """Verify that empty predictions return an empty label list."""

    predictions = []

    actual = convert_isolation_labels(predictions)

    assert actual == predictions


def test_extract_scored_predictions():
    """Verify that unscored predictions are excluded."""

    predictions = [1, -1, 1, -1, 1]

    statuses = [
        "scored",
        "scored",
        "insufficient_coverage",
        "scored",
        "no_feature_variation",
    ]

    expected = [1, -1, -1]

    actual = extract_scored_predictions(predictions, statuses)

    assert actual == expected


def test_reject_mismatched_lengths():
    """Verify that unequal input lengths are rejected."""

    predictions = [1, -1, 1]
    statuses = ["scored", "scored"]

    with pytest.raises(ValueError):
        extract_scored_predictions(predictions, statuses)


def test_prepare_pseudo_labelled_data():
    """Verify that features and pseudo-labels remain aligned."""

    frame = pd.DataFrame({
        "distinct_days_30d": [2, 8, 3, 9],
        "anomaly_suspicious": [False, True, False, True],
        "model_status": [
            "scored",
            "scored",
            "insufficient_coverage",
            "scored",
        ],
    })

    X, y = prepare_pseudo_labelled_data(
        frame,
        feature_columns=["distinct_days_30d"],
    )

    assert X["distinct_days_30d"].tolist() == [2, 8, 9]
    assert y.tolist() == [0, 1, 1]
    assert X.index.equals(y.index)


def test_reject_target_leakage():
    """Verify that anomaly flags cannot become training features."""

    frame = pd.DataFrame({
        "distinct_days_30d": [2, 8],
        "anomaly_suspicious": [False, True],
        "model_status": ["scored", "scored"],
    })

    with pytest.raises(ValueError):
        prepare_pseudo_labelled_data(
            frame,
            feature_columns=["anomaly_suspicious"],
        )


def test_reject_insufficient_training_samples():
    """Verify that insufficient training samples are rejected."""

    labels = pd.Series([0, 1, 0])

    with pytest.raises(ValueError):
        validate_training_labels(
            labels,
            min_samples=20,
        )


def test_reject_single_class():
    """Verify that training labels must contain both classes."""

    labels = pd.Series([0] * 20)

    with pytest.raises(ValueError):
        validate_training_labels(
            labels,
            min_samples=20,
        )


def test_accept_valid_training_labels():
    """Verify that sufficient binary training labels are accepted."""

    labels = pd.Series([0] * 18 + [1] * 2)

    result = validate_training_labels(
        labels,
        min_samples=20,
    )

    assert result is None


def test_chronological_split():
    """Verify that training observations precede testing observations."""

    frame = pd.DataFrame({
        "day": [
            "2026-11-01",
            "2026-11-02",
            "2026-11-03",
            "2026-11-04",
        ],
        "distinct_days_30d": [1, 2, 3, 4],
    })

    train, test = split_chronologically(
        frame,
        cutoff="2026-11-03",
    )

    assert train["distinct_days_30d"].tolist() == [1, 2]
    assert test["distinct_days_30d"].tolist() == [3, 4]


def test_fit_isolation_teacher():
    """Verify that the teacher is fitted only on training observations."""

    X_train: pd.DataFrame = pd.DataFrame({
        "distinct_days_30d": list(range(1, 21)),
    })

    X_test: pd.DataFrame = pd.DataFrame({
        "distinct_days_30d": [100, 200, 300],
    })

    teacher = fit_isolation_teacher(
        X_train,
        contamination=0.10,
        random_state=42,
    )

    predictions = teacher.predict(X_test)

    scaler = teacher.named_steps["standardscaler"]

    assert scaler.n_samples_seen_ == len(X_train)
    assert teacher.named_steps["isolationforest"].max_samples_ == len(X_train)
    assert len(predictions) == 3
    assert set(predictions).issubset({-1, 1})


def test_reject_missing_observation_dates():
    """Verify that missing observation dates are rejected."""

    frame = pd.DataFrame({
        "day": ["2026-11-01", None, "2026-11-04"],
        "distinct_days_30d": [1, 2, 3],
    })

    with pytest.raises(
            ValueError,
            match="Observation dates must not be missing",
    ):        split_chronologically(
        frame,
        cutoff="2026-11-03",
    )


@pytest.mark.parametrize(
    "cutoff",
    ["2026-11-01", "2026-11-05"],
)
def test_reject_empty_partitions(cutoff):
    """Verify that empty training or testing partitions are rejected."""

    frame = pd.DataFrame({
        "day": ["2026-11-02", "2026-11-03"],
        "distinct_days_30d": [1, 2],
    })

    with pytest.raises(
            ValueError,
            match="Training and testing partitions must not be empty",
    ):
        split_chronologically(frame, cutoff=cutoff)


@pytest.mark.parametrize(
    "invalid_value",
    [float("nan"), float("inf"), float("-inf")],
)
def test_reject_nonfinite_teacher_features(invalid_value):
    """Verify that nonfinite teacher features are rejected.

    Args:
        invalid_value: Invalid numerical value to test.
    """
    X_train = pd.DataFrame({
        "distinct_days_30d": [1, 2, invalid_value, 4],
    })

    with pytest.raises(
            ValueError,
            match="Training features must contain finite values",
    ):
        fit_isolation_teacher(X_train)


def test_teacher_pipeline_no_temporal_leakage():
    """Verify that future observations do not affect teacher fitting."""

    frame = pd.DataFrame({
        "day": pd.date_range("2026-11-01", periods=30),
        "distinct_days_30d": list(range(1, 31)),
    })

    train, test = split_chronologically(
        frame,
        cutoff="2026-11-21",
    )

    X_train = train[["distinct_days_30d"]]
    X_test = test[["distinct_days_30d"]]

    teacher = fit_isolation_teacher(X_train)

    y_train = convert_isolation_labels(
        teacher.predict(X_train).tolist()
    )

    y_test = convert_isolation_labels(
        teacher.predict(X_test).tolist()
    )

    assert len(y_train) == 20
    assert len(y_test) == 10

    scaler = teacher.named_steps["standardscaler"]

    assert scaler.n_samples_seen_ == 20
    assert scaler.mean_[0] == pytest.approx(10.5)

    validate_training_labels(pd.Series(y_train))
