"""Unit tests for supervised ensemble learning.

Verify supervised classifiers trained using Isolation Forest
pseudo-labels.

Design Pattern:
    None.

Pattern Rationale:
    Independent pytest functions verify individual model behaviours.

Typical Usage:
    Run with pytest to verify supervised model training.
"""
import pandas as pd
import pytest
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import (
    BaggingClassifier,
    RandomForestClassifier,
)
from sklearn.tree import DecisionTreeClassifier

from src.pseudo_labelling import (
    split_chronologically,
    fit_isolation_teacher,
    convert_isolation_labels,
)
from src.supervised_ensemble import (
    fit_decision_tree,
    fit_bagging_classifier,
    fit_random_forest,
    fit_majority_baseline,
)


def test_fit_decision_tree():
    """Verify that a Decision Tree learns binary pseudo-labels."""

    X_train = pd.DataFrame({
        "distinct_days_30d": list(range(1, 21)),
    })

    y_train = pd.Series([0] * 18 + [1] * 2)

    model = fit_decision_tree(
        X_train,
        y_train,
        random_state=42,
    )

    assert isinstance(model, DecisionTreeClassifier)
    assert set(model.classes_) == {0, 1}
    assert model.n_features_in_ == 1


def test_fit_bagging_classifier():
    """Verify that Bagging learns binary pseudo-labels."""

    X_train = pd.DataFrame({
        "distinct_days_30d": list(range(1, 21)),
    })

    y_train = pd.Series([0] * 18 + [1] * 2)

    model = fit_bagging_classifier(
        X_train,
        y_train,
        n_estimators=100,
        random_state=42,
    )

    assert isinstance(model, BaggingClassifier)
    assert len(model.estimators_) == 100
    assert set(model.classes_) == {0, 1}
    assert model.bootstrap is True


@pytest.mark.parametrize(
    "trainer",
    [
        fit_decision_tree,
        fit_bagging_classifier,
        fit_random_forest,
        fit_majority_baseline,
    ],
)
def test_reject_misaligned_training_data(trainer):
    """Verify that misaligned training indexes are rejected.

    Args:
        trainer: Supervised model training function under test.
    """
    X_train = pd.DataFrame({
        "distinct_days_30d": list(range(1, 21)),
    })

    y_train = pd.Series(
        [0] * 18 + [1] * 2,
        index=list(reversed(range(20))),
    )

    with pytest.raises(
            ValueError,
            match="Training feature and label indexes must match",
    ):
        trainer(X_train, y_train)


@pytest.mark.parametrize(
    "trainer",
    [
        fit_decision_tree,
        fit_bagging_classifier,
        fit_random_forest,
    ],
)
def test_model_reproducibility(trainer):
    """Verify reproducible predictions with a fixed random seed.

    Args:
        trainer: Supervised model training function under test.
    """
    X_train = pd.DataFrame({
        "distinct_days_30d": list(range(1, 21)),
    })

    y_train = pd.Series([0] * 18 + [1] * 2)

    X_test = pd.DataFrame({
        "distinct_days_30d": [3, 7, 12, 19, 25],
    })

    model_a = trainer(X_train, y_train, random_state=42)
    model_b = trainer(X_train, y_train, random_state=42)

    predictions_a = model_a.predict(X_test)
    predictions_b = model_b.predict(X_test)

    assert predictions_a.tolist() == predictions_b.tolist()


@pytest.mark.parametrize(
    "trainer",
    [
        fit_decision_tree,
        fit_bagging_classifier,
        fit_random_forest,
        fit_majority_baseline,
    ],
)
def test_train_with_teacher_pseudo_labels(trainer):
    """Verify supervised training with teacher-generated labels.

    Args:
        trainer: Supervised model training function under test.
    """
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

    y_train = pd.Series(
        convert_isolation_labels(
            teacher.predict(X_train).tolist()
        ),
        index=X_train.index,
    )

    y_test = pd.Series(
        convert_isolation_labels(
            teacher.predict(X_test).tolist()
        ),
        index=X_test.index,
    )

    model = trainer(X_train, y_train)

    predictions = model.predict(X_test)

    assert len(predictions) == len(y_test)
    assert set(predictions).issubset({0, 1})
    assert X_train.index.equals(y_train.index)
    assert X_test.index.equals(y_test.index)
    assert teacher.named_steps["standardscaler"].n_samples_seen_ == 20


def test_fit_random_forest():
    """Verify that Random Forest learns binary pseudo-labels."""

    X_train = pd.DataFrame({
        "distinct_days_30d": list(range(1, 21)),
        "same_day_distinct_checks": [1, 2] * 10,
        "area_completed_checks_day": [2] * 20,
        "observed_fraction_day": [0.5, 1.0] * 10,
    })

    y_train = pd.Series([0] * 18 + [1] * 2)

    model = fit_random_forest(
        X_train,
        y_train,
        n_estimators=100,
        random_state=42,
    )

    assert isinstance(model, RandomForestClassifier)
    assert len(model.estimators_) == 100
    assert set(model.classes_) == {0, 1}
    assert model.bootstrap is True
    assert model.max_features == "sqrt"
    assert model.n_features_in_ == 4

    assert all(
        tree.max_features_ == 2
        for tree in model.estimators_
    )


def test_fit_majority_baseline():
    """Verify that the baseline predicts the training majority."""

    X_train = pd.DataFrame({
        "distinct_days_30d": list(range(1, 21)),
    })

    y_train = pd.Series([0] * 18 + [1] * 2)

    X_test = pd.DataFrame({
        "distinct_days_30d": [2, 10, 19, 25],
    })

    model = fit_majority_baseline(
        X_train,
        y_train,
    )

    predictions = model.predict(X_test)

    assert isinstance(model, DummyClassifier)
    assert model.strategy == "most_frequent"
    assert predictions.tolist() == [0, 0, 0, 0]


def test_majority_baseline_predicts_anomaly_majority():
    """Verify that the baseline learns an anomaly majority."""

    X_train = pd.DataFrame({
        "distinct_days_30d": list(range(1, 21)),
    })

    y_train = pd.Series([0] * 2 + [1] * 18)

    X_test = pd.DataFrame({
        "distinct_days_30d": [2, 10, 19, 25],
    })

    model = fit_majority_baseline(
        X_train,
        y_train,
    )

    predictions = model.predict(X_test)

    assert predictions.tolist() == [1, 1, 1, 1]
