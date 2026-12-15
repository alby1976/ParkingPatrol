"""Train supervised classifiers using anomaly pseudo-labels.

Provide experimental Decision Tree, Bagging and Random Forest
classifiers without treating pseudo-labels as verified violations.

Design Pattern:
    None.

Pattern Rationale:
    Independent training functions keep model implementation
    separate from data preparation and evaluation.

Typical Usage:
    Train supervised classifiers using validated historical
    features and Isolation Forest pseudo-labels.
"""

import pandas as pd
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import (
    BaggingClassifier,
    RandomForestClassifier,
)
from sklearn.tree import DecisionTreeClassifier

from src.pseudo_labelling import validate_training_labels


def validate_training_data(
        X_train: pd.DataFrame,
        y_train: pd.Series,
) -> None:
    """Validate supervised training features and pseudo-labels.

    Args:
        X_train: Historical numerical training features.
        y_train: Corresponding binary pseudo-labels.

    Raises:
        ValueError: If feature and label indexes do not match,
            or training labels fail validation.
    """
    if not X_train.index.equals(y_train.index):
        raise ValueError(
            "Training feature and label indexes must match"
        )

    validate_training_labels(y_train)


def fit_decision_tree(
        X_train: pd.DataFrame,
        y_train: pd.Series,
        *,
        random_state: int = 42,
) -> DecisionTreeClassifier:
    """Train a Decision Tree using binary pseudo-labels.

    Args:
        X_train: Historical training features.
        y_train: Corresponding binary pseudo-labels.
        random_state: Seed for reproducible model training.

    Returns:
        A fitted Decision Tree classifier.

    Raises:
        ValueError: If the training labels have insufficient
            samples, invalid classes, or incompatible training data.
    """
    validate_training_data(X_train, y_train)

    model: DecisionTreeClassifier = DecisionTreeClassifier(
        random_state=random_state,
    )

    model.fit(X_train, y_train)

    return model


def fit_bagging_classifier(
        X_train: pd.DataFrame,
        y_train: pd.Series,
        *,
        n_estimators: int = 100,
        random_state: int = 42,
) -> BaggingClassifier:
    """Train a Bagging classifier using binary pseudo-labels.

    Args:
        X_train: Historical training features.
        y_train: Corresponding binary pseudo-labels.
        n_estimators: Number of decision trees.
        random_state: Seed for reproducible model training.

    Returns:
        A fitted Bagging classifier.

    Raises:
        ValueError: If training labels contain insufficient
            samples or invalid classes, or model configuration
            or training data is invalid.
    """
    validate_training_data(X_train, y_train)

    model: BaggingClassifier = BaggingClassifier(
        estimator=DecisionTreeClassifier(
            random_state=random_state,
        ),
        n_estimators=n_estimators,
        bootstrap=True,
        random_state=random_state,
    )

    model.fit(X_train, y_train)

    return model


def fit_random_forest(
        X_train: pd.DataFrame,
        y_train: pd.Series,
        *,
        n_estimators: int = 100,
        random_state: int = 42,
) -> RandomForestClassifier:
    """Train a Random Forest using binary pseudo-labels.

    Uses bootstrap sampling and random feature selection
    at each split to promote diversity among decision trees.

    Args:
        X_train: Historical numerical training features.
        y_train: Corresponding binary pseudo-labels.
        n_estimators: Number of decision trees.
        random_state: Seed for reproducible model training.

    Returns:
        A fitted Random Forest classifier.

    Raises:
        ValueError: If training labels contain insufficient
            samples or invalid classes, or model configuration
            or training data is invalid.

    Note:
        Pseudo-labels represent anomaly model predictions,
        not independently verified parking violations.
    """
    validate_training_data(X_train, y_train)

    model: RandomForestClassifier = RandomForestClassifier(
        n_estimators=n_estimators,
        bootstrap=True,
        max_features="sqrt",
        random_state=random_state,
    )

    model.fit(X_train, y_train)

    return model


def fit_majority_baseline(
        X_train: pd.DataFrame,
        y_train: pd.Series,
) -> DummyClassifier:
    """Train a majority-class baseline classifier.

    Predict the most frequent class determined exclusively
    from training labels, regardless of feature values.

    Args:
        X_train: Historical numerical training features.
        y_train: Corresponding binary pseudo-labels.

    Returns:
        A fitted majority-class DummyClassifier.

    Raises:
        ValueError: If training data fails shared validation.

    Note:
        This classifier provides a comparison benchmark
        rather than a parking anomaly detection model.
    """
    validate_training_data(X_train, y_train)

    model: DummyClassifier = DummyClassifier(
        strategy="most_frequent",
    )

    model.fit(X_train, y_train)

    return model
